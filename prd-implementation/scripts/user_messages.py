#!/usr/bin/env python3
"""Print what the user typed or chose in a project's sessions.

Usage:
    python scripts/user_messages.py --project DIR [--also DIR]...
        [--days N | --since YYYY-MM-DD [--until YYYY-MM-DD]]
        [--also-home DIR]...

Reads the session records of Claude Code and Codex on this machine and
prints, in time order, each message the user typed and each option the user chose in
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
and both ends are included. --also-home DIR, repeatable, names a further
home directory of the user, such as the one on the other side of WSL,
whose .claude and .codex are read as well. Options are written in full:
an abbreviation is refused.

Output, one block per message:

    2026-12-14 21:03 claude-code
      Q: <the line the message answers, at most 200 characters, "…" the
         last of a cut one>
      > <the message, at most 1,000 characters, then "[+N characters]">

">" marks a typed message and "~" a suggestion the user accepted. "="
marks an option chosen, or an answer typed, in a dialog, and its "Q:" is
the dialog's question. For the others "Q:" is taken from what the
assistant wrote since the message before: the last line that asks
something, else the last line; without such a text there is no "Q:". A
reply that names items by number, as "1a 2b" or in lines that start with
a number, has a "Q:" for each item the assistant's texts hold a line for,
and under it the option whose letter the reply names, where it has a line
of its own or the item's line is cut before its end; it is cut as a "Q:"
is. The further lines of a message are indented under its first.

A summary follows, each line starting with "#": per home, the messages
and choices printed, the date of the oldest entry read, the number of
directories that could not be read, and the number of compressed files, of
any project, that may hold a message of the span and are not read; the
homes that do not exist; the lines skipped because they are not a record;
the number of files that could not be read.

The records are the main session files under projects/ in the directory
CLAUDE_CONFIG_DIR names, or in ~/.claude, and those under sessions/ in
the directory CODEX_HOME names, or in ~/.codex. They reach back as far as
each program keeps them, 30 days by default on Claude Code. The sessions
of dispatched agents and those a script started are not read.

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
import stat
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DEFAULT_DAYS = 30
QUESTION_CHARS = 200
MESSAGE_CHARS = 1000

CLAUDE_CODE = "claude-code"
CODEX = "codex"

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
    # Each line it answers, with the lines of the options it names there.
    questions: tuple[tuple[str, ...], ...]


class Source:
    """What was read from one provider's home."""

    def __init__(self, provider: str, home: Path):
        self.provider = provider
        self.home = home
        try:
            self.found = stat.S_ISDIR(os.stat(home).st_mode)
        except (FileNotFoundError, NotADirectoryError):
            self.found = False
        except OSError:
            self.found = True  # it is there; reading it counts the failure
        self.messages = 0
        self.choices = 0
        self.oldest: datetime | None = None
        self.unreadable_lines = 0
        self.unreadable_files = 0
        self.unreadable_directories = 0
        self.compressed_files = 0

    def saw(self, when: datetime) -> None:
        if self.oldest is None or when < self.oldest:
            self.oldest = when

    def listed(self, directory: Path) -> list[Path]:
        """What a directory of the home holds; nothing where it is none."""
        try:
            return sorted(directory / name for name in os.listdir(directory))
        except (FileNotFoundError, NotADirectoryError):
            return []
        except OSError:
            self.unreadable_directories += 1
            return []


def _dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _joined_text(content: Any) -> str:
    """The text of a message: a string, or the text blocks of a list."""
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    texts = (block.get("text") for block in content if isinstance(block, dict) and block.get("type") in ("text", "Text"))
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
    """Iterate the JSON objects of a JSONL file, counting what is not one.

    With ``needles``, a line that holds none of them is not parsed: it is
    passed over, and counted when its ends show that it is no object.
    """

    def __init__(self, path: Path, needles: tuple[str, ...] = ()):
        self.path = path
        self.needles = needles
        self.malformed = 0
        self.unreadable = False

    def __iter__(self) -> Iterator[dict]:
        try:
            with self.path.open(encoding="utf-8", errors="replace") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    if self.needles and not any(needle in line for needle in self.needles):
                        self.malformed += not (line[0] == "{" and line[-1] == "}")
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


# "1", "(1)", "1." at the start of a line or after an item; not "1.5", "10:30", "50%".
_ITEM = re.compile(r"\(?(\d{1,2})(?![\d%]|[.,:/-]\d)")
_JOINED_LETTER = re.compile(r"[.):]?\(?([A-Za-z])\)?(?![\w'’])")
# "1 a" and "1 a+ 2 b" name an option, "1 a good idea" and "1 A+ results" do not.
_APART_LETTER = re.compile(r"[.):]?\s+\(?([A-Za-z])\)?(?=\+\d|\+?(?:\s*(?:$|[,;.:()–—-])|\s+(?:\d|(?:and|but|if|or|with)\b)))")
_NO_LETTER = re.compile(r"(?:yes|no|ok)\b|[.):]*(?:\+?(?=[\s,;–—-]|$)|\+(?=\d{1,2}[a-f](?![\w'’])))", re.I)
_BETWEEN = re.compile(r"\+?[\s,;.]*(?:and\s+)?")
_ONE_WORD = re.compile(r"(?:\s*[A-Za-z]+)?[\s,;]+|(?<=\+)")
_ANYWHERE = re.compile(r"(?<![\w.:/#$€£-])(\d{1,2})([a-f])(?![\w'’])")


def named_items(text: str) -> dict[int, list[str]]:
    """The items a reply names by number, each with its options' letters."""
    items: dict[int, list[str]] = {}

    def name(number: int, letter: str | None) -> None:
        letters = items.setdefault(number, [])
        if letter and letter.lower() not in letters:
            letters.append(letter.lower())

    for line in text.splitlines():
        line = line.strip()
        position, previous = 0, None
        while item := _ITEM.match(line, position):
            number = int(item[1])
            lettered = _JOINED_LETTER.match(line, item.end()) or _APART_LETTER.match(line, item.end())
            if lettered:
                name(number, lettered[1])
                previous = number
                position = _BETWEEN.match(line, lettered.end()).end()
                continue
            # Inside a line a bare number is an item only as the next one, at
            # most a word later: "1 yes 2 no".
            bare = _NO_LETTER.match(line, item.end())
            if not bare or previous not in (None, number - 1):
                break
            name(number, None)
            previous = number
            following = _ONE_WORD.match(line, bare.end())
            if not following:
                break
            position = following.end()
        for match in _ANYWHERE.finditer(line, position):
            name(int(match[1]), match[2])
    return items


_LIST_MARK = r"(?:[-*+>|#]+\s+)*"
# "2." and its like first; "2 files" starts with the number as well.
_NUMBERED = (re.compile(_LIST_MARK + r"[*_]*\(?(\d{1,2})(?:[*_]*[.):](?!\d)|[*_]+|\s*\||\s+[–—-]\s)"),
             re.compile(_LIST_MARK + r"[*_]*(\d{1,2})\s"))


def _option_line(lines: list[str], letter: str) -> str | None:
    """The first line that starts with the letter as "a)", "(a)", "a." or in bold."""
    option = re.compile(_LIST_MARK + rf"(?:[*_]*\(?{letter}[*_]*[.)](?!\w)"
                        rf"|(?:\*\*|__)\(?{letter}\)?(?:\*\*|__|\s*[:(–—-]))", re.I)
    return next((line for line in lines if option.match(line)), None)


def _option_inside(line: str, letter: str) -> str | None:
    """The option "(a) ..." of an item's own line, where the cut would lose it."""
    option = re.search(rf"\({letter}\).*?(?=[\s,;]*(?:\b(?:and|or)\s*)?\([a-z]\)|$)", line, re.I)
    # The cut takes the character at its place as well, for its "…".
    lost = option and len(line) > QUESTION_CHARS and option.end() >= QUESTION_CHARS
    return option[0] if lost else None


def _item_lines(texts: list[list[str]], number: int, letters: list[str]) -> tuple[str, ...] | None:
    """The latest line that starts with the number, and its options' lines."""
    for numbered in _NUMBERED:
        for lines in reversed(texts):
            following = len(lines)
            for index in range(len(lines) - 1, -1, -1):
                match = numbered.match(lines[index])
                if not match:
                    continue
                if int(match[1]) == number:
                    options = (_option_line(lines[index + 1:following], letter) or _option_inside(lines[index], letter)
                               for letter in letters)
                    return lines[index], *(option for option in options if option)
                following = index
    return None


def answered_lines(reply: str, texts: list[str]) -> tuple[tuple[str, ...], ...]:
    """The lines a typed message answers: one per item it names, else one."""
    items = named_items(reply)
    if items:
        prose = [_prose_lines(text) for text in texts]
        found = [_item_lines(prose, number, letters) for number, letters in items.items()]
        if any(found):
            return tuple(lines for lines in found if lines)
    line = question_line(texts)
    return ((line,),) if line else ()


def _choices(pairs: Iterator[tuple[Any, Any]]) -> list[tuple[str, str]]:
    """The questions that were answered, each on one line with its answer."""
    choices = []
    for question, answer in pairs:
        if isinstance(answer, list):
            answer = ", ".join(str(part) for part in answer)
        if isinstance(answer, str) and answer.strip():
            choices.append((" ".join(question.split()) if isinstance(question, str) else "", answer.strip()))
    return choices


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
    return _choices(iter(_dict(_dict(record.get("toolUseResult")).get("answers")).items()))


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
                yield Entry(when, CLAUDE_CODE, CHOSEN, answer, ((question,),))
            if typed is not None:
                mark = SUGGESTED if record.get("promptSource") == "suggestion_accepted" else TYPED
                yield Entry(when, CLAUDE_CODE, mark, typed, answered_lines(typed, texts))
        if typed is not None:
            texts = []
    if ours:
        source.unreadable_lines += records.malformed
    source.unreadable_files += records.unreadable


def _claude_files(source: Source, span: Span) -> Iterator[Path]:
    """The main session files that may hold an entry of the span."""
    for directory in source.listed(source.home / "projects"):
        # A link names a directory that is met under its own name as well.
        if os.path.islink(directory):
            continue
        for path in source.listed(directory):
            if not path.name.endswith(".jsonl"):
                continue
            try:
                if date.fromtimestamp(path.stat().st_mtime) >= span.since:
                    yield path
            except OSError:
                source.unreadable_files += 1


def read_claude(source: Source, roots: set[str], span: Span) -> Iterator[Entry]:
    for path in _claude_files(source, span):
        yield from _claude_session(path, roots, source)


# --- Codex -----------------------------------------------------------------

_CODEX_NEEDLES = ('"UserMessage"', '"AgentMessage"', '"user_message"', '"agent_message"',
                  '"session_meta"')
_QUESTION_REPLY = re.compile(r"<(send_user_message_question_reply)\b[^>]*>(.*)</\1>", re.S)
_ATTACHED = re.compile(r"# Files mentioned by the user:\n.*?^## My request[^\n]*:[ \t]*\n", re.S | re.M)


def codex_home() -> Path:
    value = os.environ.get("CODEX_HOME")
    return Path(value) if value else Path.home() / ".codex"


def _codex_reply(text: str) -> list[tuple[str, str]] | None:
    """The questions of an answered dialog; None for any other text."""
    match = _QUESTION_REPLY.fullmatch(text)
    if not match:
        return None
    try:
        answers = json.loads(match[2])
    except (ValueError, RecursionError):
        return None
    if not isinstance(answers, list):
        return None
    return _choices((_dict(answer).get("question"), _dict(answer).get("answer")) for answer in answers)


def _codex_session(path: Path, roots: set[str], source: Source) -> Iterator[Entry]:
    """The entries of one rollout, if the user held it on the project."""
    records = Records(path, _CODEX_NEEDLES)
    ours = False
    texts: list[str] = []
    for record in records:
        payload = _dict(record.get("payload"))
        when = _timestamp(record.get("timestamp"))
        if not ours:
            if record.get("type") != "session_meta":
                continue
            cwd = payload.get("cwd")
            if (payload.get("thread_source") != "user" or payload.get("source") == "exec"
                    or not isinstance(cwd, str) or not cwd or not belongs(cwd, roots)):
                return
            ours = True
        if when is not None:
            source.saw(when)
        if record.get("type") != "event_msg":
            continue
        client = None
        if payload.get("type") == "agent_message":  # the layout of 0.145, as the next
            texts.append(_joined_text(payload.get("message")))
            continue
        if payload.get("type") == "user_message":
            text = _joined_text(payload.get("message"))
        elif payload.get("type") == "item_completed":
            item = _dict(payload.get("item"))
            text = _joined_text(item.get("content"))
            if item.get("type") == "AgentMessage":
                texts.append(text)
            if item.get("type") != "UserMessage":
                continue
            client = item.get("client_id")
        else:
            continue
        text = text.strip()
        choices = _codex_reply(text)
        if choices is None and isinstance(client, str) and client[14:15] == "7":
            continue  # queued by another agent or a watcher
        text = _ATTACHED.sub("", text, count=1).strip() if text.startswith("# Files") else text
        if not (choices or (choices is None and text)):
            continue
        if when is None:
            source.unreadable_lines += 1
        elif choices is not None:
            for question, answer in choices:
                yield Entry(when, CODEX, CHOSEN, answer, ((question,),) if question else ())
        else:
            yield Entry(when, CODEX, TYPED, text, answered_lines(text, texts))
        if choices is None:
            texts = []
    if ours:
        source.unreadable_lines += records.malformed
    source.unreadable_files += records.unreadable


def read_codex(source: Source, roots: set[str], span: Span) -> Iterator[Entry]:
    """The entries of the rollouts that may hold one of the span."""
    paths = [source.home / "sessions"]
    for _ in ("year", "month", "day", "file"):
        paths = [path for directory in paths for path in source.listed(directory)]
    for path in paths:
        if not (path.name.startswith("rollout-") and path.name.endswith((".jsonl", ".jsonl.zst"))):
            continue
        try:
            if date.fromtimestamp(path.stat().st_mtime) < span.since:
                continue
        except OSError:
            source.unreadable_files += 1
            continue
        if path.name.endswith(".jsonl.zst"):
            source.compressed_files += 1
        else:
            yield from _codex_session(path, roots, source)


# --- the command -----------------------------------------------------------

Reader = Callable[[Source, set[str], Span], Iterator[Entry]]
READERS: dict[str, Reader] = {CLAUDE_CODE: read_claude, CODEX: read_codex}


def find_sources(also_homes: list[str]) -> list[Source]:
    """This machine's homes and the further ones, one named twice kept once."""
    homes = [(CLAUDE_CODE, claude_config_dir()), (CODEX, codex_home())]
    for directory in also_homes:
        if not directory.strip() or "\0" in directory:
            raise UsageError("a further home is empty or no path")
        homes += [(CLAUDE_CODE, Path(directory) / ".claude"), (CODEX, Path(directory) / ".codex")]
    sources = {}
    for provider, home in homes:
        sources.setdefault((provider, os.path.realpath(home)), Source(provider, home))
    return list(sources.values())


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
            key = (entry.provider, entry.when, entry.text, entry.questions if choice else None)
            if key in seen:
                continue
            seen.add(key)
            entries.append(entry)
            if choice:
                source.choices += 1
            else:
                source.messages += 1
    return sorted(entries, key=lambda entry: entry.when)


def _cut(line: str) -> str:
    return line if len(line) <= QUESTION_CHARS else line[:QUESTION_CHARS - 1] + "…"


def render_entry(entry: Entry) -> list[str]:
    lines = [f"{entry.when.astimezone():%Y-%m-%d %H:%M} {entry.provider}"]
    for question, *options in entry.questions:
        lines.append(f"  Q: {_cut(question)}")
        lines.extend(f"     {_cut(option)}" for option in options)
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
                     f"oldest entry read: {oldest}"
                     + (f"; directories that could not be read: {source.unreadable_directories}"
                        if source.unreadable_directories else "")
                     + (f"; compressed files not read: {source.compressed_files}" if source.compressed_files else ""))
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
        epilog="The records are read from the directories CLAUDE_CONFIG_DIR and CODEX_HOME name, "
               "or from ~/.claude and ~/.codex, and from each further home.",
        allow_abbrev=False)
    parser.add_argument("--project", metavar="DIR", required=True, help="the project's root directory")
    parser.add_argument("--also", metavar="DIR", action="append", default=[],
                        help="a further root of the project; repeatable")
    start = parser.add_mutually_exclusive_group()
    start.add_argument("--days", metavar="N", type=int, help=f"go back N days from today (default: {DEFAULT_DAYS})")
    start.add_argument("--since", metavar="YYYY-MM-DD", type=_day, help="the first day, in local time")
    parser.add_argument("--until", metavar="YYYY-MM-DD", type=_day, help="the last day, with --since")
    parser.add_argument("--also-home", metavar="DIR", action="append", default=[],
                        help="a further home directory, whose .claude and .codex are read as well; repeatable")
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
        sources = find_sources(args.also_home)
    except UsageError as exc:
        parser.error(str(exc))  # exits with 2, as argparse does for its own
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
