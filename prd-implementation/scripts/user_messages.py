#!/usr/bin/env python3
"""Print what the user typed or chose in a project's sessions.

Usage:
    python scripts/user_messages.py --project DIR [--also DIR]...
        [--days N | --since YYYY-MM-DD [--until YYYY-MM-DD]]

Reads the session records of Claude Code on this machine and prints, in
time order, each message the user typed and each option the user chose in
a dialog, with the line it answers. What a tool, a hook, another agent or
the program itself put in the user's place is left out. Nothing is ever
written.

--project DIR names the project's root. A session belongs to it when the
directory the session started in is DIR or lies below it, so a session in
a worktree inside the repository counts. --also DIR, repeatable, names a
further root, such as a worktree kept elsewhere or the place the project
was in before. A root need not exist. Windows, WSL and Linux spellings of
one directory are the same directory.
--days N goes back N days from today; 30 when no span is given. --since
and --until name the first and the last day instead. Days are local time
and both ends are included. Options are written in full: an abbreviation
is refused.

Output, one block per message:

    2026-12-14 21:03 claude-code
      Q: <the line the message answers, at most 200 characters>
      > <the message, at most 1,000 characters, then "[+N characters]">

">" marks a typed message and "~" a suggestion the user accepted. "="
marks an option chosen, or an answer typed, in a dialog, and its "Q:" is
the dialog's question. For the others "Q:" is taken from what the
assistant wrote since the message before: the last line that asks
something, else the last line; without such a text there is no "Q:". The
further lines of a message are indented under its first.

A summary follows, each line starting with "#": per home, the messages
and choices printed and the date of the oldest entry read; the lines
skipped because they are not a record; the homes that do not exist.

The records are the main session files under projects/ in the directory
CLAUDE_CONFIG_DIR names, or in ~/.claude. They reach back as far as the
program keeps them, 30 days by default. The files of dispatched agents
are not read.

Exit code 0, or 2 on arguments that cannot be used, with a message on
stderr. Standard library only; the same code on Linux and Windows. The
output is UTF-8 on both.
"""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DEFAULT_DAYS = 30
QUESTION_CHARS = 200
MESSAGE_CHARS = 1000

CLAUDE_CODE = "claude-code"

TYPED = ">"
CHOSEN = "="
SUGGESTED = "~"


class UsageError(Exception):
    """Arguments that cannot be used."""


# --- directories -----------------------------------------------------------

_DRIVE = re.compile(r"^([A-Za-z]):(?=/|$)")
_SHARE = re.compile(r"^//wsl(?:\.localhost|\$)/[^/]+(?=/|$)", re.I)
_MOUNT = "/mnt/"
_ON_DRIVE = re.compile(_MOUNT + r"[A-Za-z](?:/|$)")


def comparable(path: str) -> str:
    """One spelling for a directory, whichever system wrote it down."""
    text = path.replace("\\", "/")
    if text[:8].upper() == "//?/UNC/":
        text = "//" + text[8:]
    elif text.startswith("//?/"):
        text = text[4:]
    text = _SHARE.sub("", text)
    text = _DRIVE.sub(lambda match: _MOUNT + match[1], text)
    text = posixpath.normpath(text or "/")
    return text.lower() if _ON_DRIVE.match(text) else text


def project_roots(arguments: list[str]) -> set[str]:
    """The roots to compare with: each as given, and with its links followed."""
    roots = set()
    for argument in arguments:
        if not argument.strip() or "\0" in argument:
            raise UsageError("a project directory is empty or no path")
        as_given = comparable(argument)
        if as_given.startswith("/"):
            roots.add(as_given)
        else:
            roots.add(comparable(os.path.abspath(argument)))
        if os.path.isdir(argument):
            roots.add(comparable(os.path.realpath(argument)))
    return roots


def belongs(cwd: str, roots: set[str]) -> bool:
    directory = comparable(cwd)
    return any(directory == root or directory.startswith(root.rstrip("/") + "/") for root in roots)


# --- records ---------------------------------------------------------------

@dataclass(frozen=True)
class Span:
    """Days in local time, both ends included."""

    since: date
    until: date | None = None

    def holds(self, when: datetime) -> bool:
        day = when.astimezone().date()
        return self.since <= day and (self.until is None or day <= self.until)


@dataclass(frozen=True)
class Entry:
    """One thing the user typed or chose."""

    when: datetime
    provider: str
    mark: str
    text: str
    question: str | None


class Source:
    """What was read from one provider's home."""

    def __init__(self, provider: str, home: Path):
        self.provider = provider
        self.home = home
        self.found = home.is_dir()
        self.messages = 0
        self.choices = 0
        self.oldest: datetime | None = None
        self.unreadable_lines = 0
        self.unreadable_files = 0

    def saw(self, when: datetime) -> None:
        if self.oldest is None or when < self.oldest:
            self.oldest = when


def _dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _joined_text(content: Any) -> str:
    """The text of a message: a string, or the text blocks of a list."""
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    texts = (block.get("text") for block in content if isinstance(block, dict) and block.get("type") == "text")
    return "\n".join(text for text in texts if isinstance(text, str))


def _timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        when = datetime.fromisoformat(value)
        when = when if when.tzinfo else when.replace(tzinfo=timezone.utc)
        when.astimezone()  # a time the system cannot show is no time
    except (ValueError, OverflowError, OSError):
        return None
    return when


class Records:
    """Iterate the JSON objects of a JSONL file, counting what is not one."""

    def __init__(self, path: Path):
        self.path = path
        self.malformed = 0
        self.unreadable = False

    def __iter__(self) -> Iterator[dict]:
        try:
            with self.path.open(encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    try:
                        record = json.loads(line)
                    except (ValueError, RecursionError):
                        record = None
                    if isinstance(record, dict):
                        yield record
                    else:
                        self.malformed += 1
        except OSError:
            self.unreadable = True


# --- the question line -----------------------------------------------------

_FENCE = re.compile(r"(`{3,}|~{3,})")
# A URL ends before its trailing punctuation, so that "is it <url>?" asks.
_URL = re.compile(r"[a-z][a-z0-9+.-]*://\S*[^\s?.,;:!)\]}>\"'*_`]", re.I)


def _prose_lines(text: str) -> list[str]:
    """The lines that hold something, without the fenced code."""
    lines = []
    fence = None
    for line in text.splitlines():
        stripped = line.strip()
        match = _FENCE.match(stripped)
        if fence is not None:
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                fence = None
        elif match:
            fence = match[1]
        elif stripped:
            lines.append(" ".join(stripped.split()))
    return lines


def question_line(texts: list[str]) -> str | None:
    """The line a message answers, from the assistant's texts before it."""
    last = None
    for text in reversed(texts):
        lines = _prose_lines(text)
        for line in reversed(lines):
            if "?" in _URL.sub("", line):
                return line
        if last is None and lines:
            last = lines[-1]
    return last


# --- Claude Code -----------------------------------------------------------

_INSERTED = re.compile(r"<(ide_opened_file|browser_instruction)>.*?</\1>", re.S)
_COMMAND_NAME = re.compile(r"<command-name>(.*?)</command-name>", re.S)
_COMMAND_ARGS = re.compile(r"<command-args>(.*)</command-args>", re.S)


def claude_config_dir() -> Path:
    value = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(value) if value else Path.home() / ".claude"


def _claude_typed(record: dict) -> str | None:
    """The text of a message the user typed; None for any other record."""
    if record.get("type") == "user":
        if _dict(record.get("origin")).get("kind") != "human" or record.get("isMeta") is True:
            return None
        text = _joined_text(_dict(record.get("message")).get("content"))
    elif record.get("type") == "attachment":
        attachment = _dict(record.get("attachment"))
        if attachment.get("type") != "queued_command" or _dict(attachment.get("origin")).get("kind") != "human":
            return None
        text = _joined_text(attachment.get("prompt"))
    else:
        return None
    text = _INSERTED.sub("", text).strip()
    if text.startswith("<scheduled-task"):
        return None
    if text.startswith("<command-"):
        name, args = _COMMAND_NAME.search(text), _COMMAND_ARGS.search(text)
        if name:
            text = f"{name[1].strip()} {args[1].strip() if args else ''}".strip()
    return text or None


def _claude_choices(record: dict) -> list[tuple[str, str]]:
    """The questions of an answered dialog, each with its answer."""
    if record.get("type") != "user":
        return []
    choices = []
    for question, answer in _dict(_dict(record.get("toolUseResult")).get("answers")).items():
        if isinstance(answer, list):
            answer = ", ".join(str(part) for part in answer)
        if isinstance(answer, str) and answer.strip():
            choices.append((question, answer.strip()))
    return choices


def _claude_session(path: Path, roots: set[str], source: Source) -> Iterator[Entry]:
    """The entries of one session file, if the session is the project's."""
    records = Records(path)
    ours = False
    texts: list[str] = []
    for record in records:
        if not ours:
            cwd = record.get("cwd")
            if not isinstance(cwd, str) or not cwd:
                continue
            if not belongs(cwd, roots):
                return
            ours = True
        when = _timestamp(record.get("timestamp"))
        if when is not None:
            source.saw(when)
        if record.get("type") == "assistant":
            message = _dict(record.get("message"))
            if message.get("model") != "<synthetic>":
                texts.append(_joined_text(message.get("content")))
            continue
        typed = _claude_typed(record)
        choices = _claude_choices(record)
        if when is None:
            # The user's words without a time have no place in the output.
            source.unreadable_lines += typed is not None or bool(choices)
        else:
            for question, answer in choices:
                yield Entry(when, CLAUDE_CODE, CHOSEN, answer, " ".join(question.split()))
            if typed is not None:
                mark = SUGGESTED if record.get("promptSource") == "suggestion_accepted" else TYPED
                yield Entry(when, CLAUDE_CODE, mark, typed, question_line(texts))
        if typed is not None:
            texts = []
    if ours:
        source.unreadable_lines += records.malformed
    source.unreadable_files += records.unreadable


def _claude_files(source: Source, span: Span) -> Iterator[Path]:
    """The main session files that may hold an entry of the span."""
    try:
        directories = sorted((source.home / "projects").iterdir())
    except OSError:
        return
    for directory in directories:
        # A link names a directory that is met under its own name as well.
        if directory.is_symlink() or not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.jsonl")):
            try:
                if date.fromtimestamp(path.stat().st_mtime) >= span.since:
                    yield path
            except OSError:
                source.unreadable_files += 1


def read_claude(source: Source, roots: set[str], span: Span) -> Iterator[Entry]:
    for path in _claude_files(source, span):
        yield from _claude_session(path, roots, source)


# --- the command -----------------------------------------------------------

READERS = {CLAUDE_CODE: read_claude}


def collect(sources: list[Source], roots: set[str], span: Span) -> list[Entry]:
    """The span's entries in time order, one met twice kept once."""
    entries = []
    seen = set()
    for source in sources:
        for entry in READERS[source.provider](source, roots, span):
            if not span.holds(entry.when):
                continue
            choice = entry.mark == CHOSEN
            # One dialog can give two questions the same answer.
            key = (entry.provider, entry.when, entry.text, entry.question if choice else None)
            if key in seen:
                continue
            seen.add(key)
            entries.append(entry)
            if choice:
                source.choices += 1
            else:
                source.messages += 1
    return sorted(entries, key=lambda entry: entry.when)


def render_entry(entry: Entry) -> list[str]:
    lines = [f"{entry.when.astimezone():%Y-%m-%d %H:%M} {entry.provider}"]
    if entry.question:
        lines.append(f"  Q: {entry.question[:QUESTION_CHARS]}")
    text = entry.text[:MESSAGE_CHARS]
    if len(entry.text) > MESSAGE_CHARS:
        text += f" [+{len(entry.text) - MESSAGE_CHARS} characters]"
    first, *rest = text.splitlines()
    lines.append(f"  {entry.mark} {first}")
    lines.extend(f"    {line}".rstrip() for line in rest)
    return lines


def render_summary(sources: list[Source]) -> list[str]:
    lines = []
    for source in sources:
        if not source.found:
            lines.append(f"# {source.provider} {source.home}: home not found")
            continue
        oldest = f"{source.oldest.astimezone():%Y-%m-%d}" if source.oldest else "none"
        lines.append(f"# {source.provider} {source.home}: {source.messages} messages, {source.choices} choices; "
                     f"oldest entry read: {oldest}")
    lines.append(f"# lines skipped as unreadable: {sum(source.unreadable_lines for source in sources)}")
    files = sum(source.unreadable_files for source in sources)
    if files:
        lines.append(f"# files that could not be read: {files}")
    return lines


def _day(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value!r} is not a date as YYYY-MM-DD") from None


def _span(args: argparse.Namespace) -> Span:
    if args.since is None:
        if args.until is not None:
            raise UsageError("--until needs --since")
        days = DEFAULT_DAYS if args.days is None else args.days
        if days < 0:
            raise UsageError("--days is below 0")
        try:
            return Span(date.today() - timedelta(days=days))
        except OverflowError:
            raise UsageError("--days reaches back too far") from None
    if args.until is not None and args.until < args.since:
        raise UsageError("--until is before --since")
    return Span(args.since, args.until)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Print what the user typed or chose in a project's sessions, each with the line it answers.",
        epilog="The records are read from the directory CLAUDE_CONFIG_DIR names, or from ~/.claude.",
        allow_abbrev=False)
    parser.add_argument("--project", metavar="DIR", required=True, help="the project's root directory")
    parser.add_argument("--also", metavar="DIR", action="append", default=[],
                        help="a further root of the project; repeatable")
    start = parser.add_mutually_exclusive_group()
    start.add_argument("--days", metavar="N", type=int, help=f"go back N days from today (default: {DEFAULT_DAYS})")
    start.add_argument("--since", metavar="YYYY-MM-DD", type=_day, help="the first day, in local time")
    parser.add_argument("--until", metavar="YYYY-MM-DD", type=_day, help="the last day, with --since")
    return parser


def _write_utf8(text: str) -> None:
    """Write ``text`` to stdout as UTF-8 with LF, whatever the console's code page."""
    data = text.encode("utf-8", errors="replace")
    sys.stdout.flush()
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        span = _span(args)
        roots = project_roots([args.project, *args.also])
    except UsageError as exc:
        parser.error(str(exc))  # exits with 2, as argparse does for its own
    sources = [Source(CLAUDE_CODE, claude_config_dir())]
    lines = []
    for entry in collect(sources, roots, span):
        lines.extend(render_entry(entry))
    lines.extend(render_summary(sources))
    _write_utf8("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)
