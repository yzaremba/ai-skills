"""The suite runner (run.py): its default worker count and its machine-wide suite lock.

Every lock here is a file in a temporary directory, never the real lock file.
"""
from __future__ import annotations

# The tests directory is on sys.path however this file is run (by path, by dotted name, discover, run.py).
import sys as _sys
from pathlib import Path as _Path
_sys.path[:0] = {str(_Path(__file__).resolve().parent)} - set(_sys.path)

import concurrent.futures
import contextlib
import io
import multiprocessing
import os
import sys
import tempfile
import time
import threading
import unittest
from pathlib import Path
from unittest import mock

import run

needs_flock = unittest.skipIf(run.fcntl is None, "no fcntl on this platform")


def _free(path: str) -> bool:
    """True when nothing holds the lock on ``path``."""
    fd = os.open(path, os.O_RDONLY | os.O_CREAT, 0o666)
    try:
        run.fcntl.flock(fd, run.fcntl.LOCK_EX | run.fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False
    finally:
        os.close(fd)


class RunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lock = str(Path(tmp.name) / "suite.lock")

    def env(self, **values):
        patcher = mock.patch.dict(os.environ, values)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_default_is_eight_workers_and_j_wins(self):
        self.assertEqual(run._parser().parse_args([]).j, 8)
        self.assertEqual(run._parser().parse_args(["-j", "3"]).j, 3)

    @needs_flock
    def test_lock_path(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("TEST_XDIST_LOCK", None)
            self.assertEqual(run._lock_path(8), "/tmp/xdist-suite.lock")
        self.env(TEST_XDIST_LOCK=self.lock)
        self.assertEqual(run._lock_path(8), self.lock)
        self.assertEqual(run._lock_path(2), self.lock)
        self.assertIsNone(run._lock_path(1))
        self.env(TEST_XDIST_LOCK="")
        self.assertIsNone(run._lock_path(8))

    def test_no_lock_without_fcntl(self):
        with mock.patch.object(run, "fcntl", None):
            self.assertIsNone(run._lock_path(8))

    @needs_flock
    def test_held_during_the_run_and_free_after_it_even_on_failure(self):
        self.env(TEST_XDIST_LOCK=self.lock)
        with contextlib.redirect_stderr(io.StringIO()):
            with run._suite_lock(8):
                self.assertFalse(_free(self.lock))
            self.assertTrue(_free(self.lock))
            with self.assertRaises(KeyboardInterrupt):
                with run._suite_lock(8):
                    raise KeyboardInterrupt
            self.assertTrue(_free(self.lock))

    @needs_flock
    def test_no_lock_for_one_worker_or_an_empty_variable(self):
        for jobs, value in ((1, self.lock), (8, "")):
            self.env(TEST_XDIST_LOCK=value)
            with run._suite_lock(jobs):
                self.assertFalse(os.path.exists(self.lock))

    @needs_flock
    def test_waits_for_a_holder_and_says_so(self):
        self.env(TEST_XDIST_LOCK=self.lock)
        holder = os.open(self.lock, os.O_RDONLY | os.O_CREAT, 0o666)

        def close_holder():
            if holder is not None:
                os.close(holder)

        self.addCleanup(close_holder)
        run.fcntl.flock(holder, run.fcntl.LOCK_EX)
        got = threading.Event()
        err = io.StringIO()

        def take():
            with run._suite_lock(8):
                got.set()

        with contextlib.redirect_stderr(err):
            thread = threading.Thread(target=take, daemon=True)
            thread.start()
            deadline = time.monotonic() + 10
            while "waiting for" not in err.getvalue() and time.monotonic() < deadline:
                time.sleep(0.05)
            self.assertFalse(got.is_set())
            self.assertIn(f"waiting for {self.lock} (held by pid", err.getvalue())
            self.assertNotIn("pid unknown", err.getvalue())
            os.close(holder)
            holder = None
            thread.join(10)
        self.assertTrue(got.is_set())
        self.assertTrue(_free(self.lock))

    def test_main_takes_the_lock_and_gives_workers_the_init(self):
        taken, pools = [], []

        @contextlib.contextmanager
        def lock(jobs):
            taken.append(jobs)
            yield

        class Pool:
            def __init__(self, **kwargs):
                pools.append(kwargs)

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def map(self, fn, units, chunksize):
                return iter([(unit, 1, [], 0, 0.1) for unit in units])

        with mock.patch.object(run, "_suite_lock", lock), \
                mock.patch.object(run.concurrent.futures, "ProcessPoolExecutor", Pool), \
                mock.patch.object(run, "_units", return_value=(["a.B.c"], [])), \
                mock.patch.object(sys, "argv", ["run.py", "-j", "3"]), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run.main(), 0)
        self.assertEqual(taken, [3])
        self.assertEqual(pools, [{"max_workers": 3, "initializer": run._worker_init}])

    @needs_flock
    def test_a_lock_file_that_cannot_be_opened_stops_the_run(self):
        self.env(TEST_XDIST_LOCK=str(Path(self.lock) / "no" / "such"))
        with self.assertRaises(SystemExit) as caught:
            with run._suite_lock(8):
                self.fail("ran without the lock")
        self.assertIn("cannot open the lock file", str(caught.exception))

    @needs_flock
    @unittest.skipUnless("fork" in multiprocessing.get_all_start_methods(), "no fork")
    def test_a_forked_worker_does_not_keep_the_lock(self):
        self.env(TEST_XDIST_LOCK=self.lock)
        context = multiprocessing.get_context("fork")
        with contextlib.redirect_stderr(io.StringIO()):
            with run._suite_lock(8):
                pool = concurrent.futures.ProcessPoolExecutor(
                    max_workers=1, initializer=run._worker_init, mp_context=context
                )
                pool.submit(int).result()
            try:
                self.assertTrue(_free(self.lock))
            finally:
                pool.shutdown()


if __name__ == "__main__":
    unittest.main()
