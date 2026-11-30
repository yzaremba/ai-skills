"""Run the setup tests in parallel processes. Standard library only.

    python -B tools/setup/tests/run.py                 every test, 8 worker processes
    python -B tools/setup/tests/run.py -j 4 test_render test_entry
    python -B tools/setup/tests/run.py --by class      one unit per test class

Each unit, a test or with ``--by class`` a class, runs in a worker process of
its own, with its own scratch state, so the suite's wall time is that of its
slowest test. The summary is unittest's: each failure and error with its
traceback, then the counts and the wall time. Exit status 1 when a test
fails or errs, 0 otherwise. ``python -B -m unittest discover -s
tools/setup/tests`` still runs the same tests one after another.

A run with more than one worker queues on one machine-wide lock file, so two
such runs never share the machine: it takes an exclusive ``flock`` on
``/tmp/xdist-suite.lock``, a lock file that other repositories' suite scripts
share, and waits, after a line saying who holds it, when another run has it.
The environment variable ``TEST_XDIST_LOCK`` moves the file; set empty, it
disables the lock. ``-j 1`` takes no lock. Where ``fcntl`` is missing (Windows)
there is no lock. A lock file that cannot be opened stops the run, as ``flock``
does, except that a directory is not accepted. The wall time printed is the
run's, from after the lock is held.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import io
import os
import sys
import time
import traceback
import unittest
from contextlib import contextmanager
from pathlib import Path

try:
    import fcntl
except ImportError:  # Windows: no flock, so no lock
    fcntl = None

TESTS = Path(__file__).resolve().parent
ROOT = TESTS.parents[2]
WORKERS = 8
LOCK_FILE = "/tmp/xdist-suite.lock"
_lock_fd: int | None = None


def _lock_path(jobs: int) -> str | None:
    """The lock file a run with ``jobs`` workers takes, or None for no lock."""
    if jobs <= 1 or fcntl is None:
        return None
    return os.environ.get("TEST_XDIST_LOCK", LOCK_FILE) or None


def _holder(fd: int) -> str:
    """Who holds the lock on the open file ``fd``, from /proc/locks, as text."""
    try:
        st = os.fstat(fd)
        key = f"{os.major(st.st_dev):02x}:{os.minor(st.st_dev):02x}:{st.st_ino}"
        for line in Path("/proc/locks").read_text().splitlines():
            fields = line.split()
            if len(fields) > 5 and fields[1] == "FLOCK" and fields[5] == key:
                pid = fields[4]
                try:
                    where = os.readlink(f"/proc/{pid}/cwd")
                except OSError:
                    where = ""
                return f"pid {pid}" + (f" in {where}" if where else "")
    except OSError:
        pass
    return "pid unknown"


@contextmanager
def _suite_lock(jobs: int):
    """Hold the exclusive suite lock for a run with ``jobs`` workers; wait for it."""
    global _lock_fd
    path = _lock_path(jobs)
    if path is None:
        yield
        return
    try:
        fd = os.open(path, os.O_RDONLY | os.O_CREAT, 0o666)  # read-only, created if missing, like flock(1) on a file
    except OSError as error:
        raise SystemExit(f"run.py: cannot open the lock file {path}: {error.strerror}")
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"run.py: waiting for {path} (held by {_holder(fd)})", file=sys.stderr, flush=True)
            fcntl.flock(fd, fcntl.LOCK_EX)
        _lock_fd = fd
        print(f"run.py: holding {path}", file=sys.stderr, flush=True)
        yield
    finally:
        _lock_fd = None
        os.close(fd)


def _ready() -> None:
    if str(TESTS) not in sys.path:
        sys.path.insert(0, str(TESTS))
    os.chdir(ROOT)


def _walk(suite: unittest.TestSuite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from _walk(test)
        else:
            yield test


def _units(names: set[str], by: str) -> tuple[list[str], list[tuple[str, str]]]:
    _ready()
    suite = unittest.TestLoader().discover(str(TESTS), top_level_dir=str(TESTS))
    units: list[str] = []
    broken: list[tuple[str, str]] = []
    seen: set[str] = set()
    for test in _walk(suite):
        kind = type(test)
        if kind.__name__ == "_FailedTest":
            broken.append((test.id(), str(getattr(test, "_exception", "could not be loaded"))))
            continue
        if names and kind.__module__ not in names:
            continue
        unit = f"{kind.__module__}.{kind.__name__}"
        if by == "test":
            unit += f".{test._testMethodName}"
        if unit not in seen:
            seen.add(unit)
            units.append(unit)
    return units, broken


def _worker_init() -> None:
    """A forked worker drops its copy of the lock descriptor, so a worker, or a process
    a test leaks, never keeps the lock after the run ends."""
    global _lock_fd
    if _lock_fd is not None:
        os.close(_lock_fd)
        _lock_fd = None
    _ready()


def _run(unit: str) -> tuple[str, int, list[tuple[str, str]], int, float]:
    _ready()
    start = time.perf_counter()
    try:
        suite = unittest.TestLoader().loadTestsFromName(unit)
    except Exception:
        return unit, 0, [(unit, traceback.format_exc())], 0, time.perf_counter() - start
    result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    problems = [(str(test), text) for test, text in result.failures + result.errors]
    return unit, result.testsRun, problems, len(result.skipped), time.perf_counter() - start


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the setup tests in parallel processes.")
    parser.add_argument("names", nargs="*", help="test modules to run, such as test_render; all of them by default")
    parser.add_argument("-j", type=int, default=WORKERS, help=f"worker processes (default: {WORKERS}); more than one takes the suite lock")
    parser.add_argument("--by", choices=("test", "class"), default="test", help="what one worker runs at a time")
    parser.add_argument("--slowest", type=int, default=0, help="print the N slowest units")
    return parser


def main() -> int:
    args = _parser().parse_args()
    units, problems = _units(set(args.names), args.by)
    unknown = set(args.names) - {unit.split(".")[0] for unit in units}
    if unknown:
        print("no such test module:", ", ".join(sorted(unknown)), file=sys.stderr)
        return 2
    ran = skipped = 0
    timings: list[tuple[float, str]] = []
    with _suite_lock(args.j), concurrent.futures.ProcessPoolExecutor(
        max_workers=args.j, initializer=_worker_init
    ) as pool:
        start = time.perf_counter()
        for unit, count, bad, skips, seconds in pool.map(_run, units, chunksize=1):
            ran += count
            skipped += skips
            problems += bad
            timings.append((seconds, unit))
    for name, text in problems:
        print("=" * 70)
        print(name)
        print("-" * 70)
        print(text.rstrip())
    for seconds, unit in sorted(timings, reverse=True)[: args.slowest]:
        print(f"{seconds:7.1f}s  {unit}")
    wall = time.perf_counter() - start
    print(f"Ran {ran} tests in {wall:.1f}s across {args.j} processes")
    skipped_note = f" (skipped={skipped})" if skipped else ""
    print(("OK" if not problems else f"FAILED (problems={len(problems)})") + skipped_note)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
