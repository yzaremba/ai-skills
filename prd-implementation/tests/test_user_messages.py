"""Tests of scripts/user_messages.py, on records the tests write.

Run from the repository root:

    python -B -m unittest discover -s prd-implementation/tests
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "user_messages.py"

sys.path.insert(0, str(SCRIPT.parent))
import user_messages  # noqa: E402

HUMAN = {"kind": "human"}
DAY = "2026-03-10"
# Paths of a machine are built from parts, so that this file holds none.
MOUNT = "/".join(["", "mnt", "q"])
DRIVE = "Q" + ":"
HOST_HOME = "/".join(["", "home", "someone"])


def at(clock: str, day: str = DAY) -> str:
    """A local day and time as the records write it: ISO, in UTC."""
    local = datetime.fromisoformat(f"{day} {clock}").astimezone()
    return local.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        self.home = self.tmp / "claude home"
        self.project = self.tmp / "project"
        self.project.mkdir()
        (self.home / "projects").mkdir(parents=True)

    def user(self, clock, content, origin=HUMAN, day=DAY, **more):
        record = {"type": "user", "timestamp": at(clock, day), "cwd": str(self.project),
                  "message": {"role": "user", "content": content}, **more}
        if origin is not None:
            record["origin"] = origin
        return record

    def said(self, clock, text, model="some-model"):
        return {"type": "assistant", "timestamp": at(clock), "cwd": str(self.project),
                "message": {"role": "assistant", "model": model, "content": [{"type": "text", "text": text}]}}

    def queued(self, clock, prompt, origin=HUMAN):
        return {"type": "attachment", "timestamp": at(clock), "cwd": str(self.project),
                "attachment": {"type": "queued_command", "prompt": prompt, "origin": origin}}

    def dialog(self, clock, answers):
        return self.user(clock, [{"type": "tool_result", "content": "answered"}], origin=None,
                         toolUseResult={"questions": [], "answers": answers})

    def write(self, *records, name="p/session.jsonl"):
        """Write a session file; a record given as bytes is written as it is."""
        path = self.home / "projects" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [r if isinstance(r, bytes) else json.dumps(r, ensure_ascii=False).encode() + b"\n" for r in records]
        path.write_bytes(b"".join(lines))
        return path

    def environment(self):
        return mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": str(self.home)})

    def run_command(self, *arguments, span=("--since", DAY, "--until", DAY), project=None):
        """Exit code, stdout decoded, stderr."""
        out, err = io.TextIOWrapper(io.BytesIO(), encoding="ascii"), io.StringIO()
        code = 0
        with self.environment(), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = user_messages.main(["--project", str(project or self.project), *span, *arguments])
            except SystemExit as exc:
                code = exc.code
        return code, out.buffer.getvalue().decode("utf-8"), err.getvalue()

    def body(self, *arguments, **options):
        """The blocks printed, without the summary."""
        code, out, err = self.run_command(*arguments, **options)
        self.assertEqual((code, err), (0, ""))
        return "".join(line for line in out.splitlines(keepends=True) if not line.startswith("#"))

    def summary(self, *arguments, **options):
        return [line for line in self.run_command(*arguments, **options)[1].splitlines() if line.startswith("#")]


class Kept(Base):
    def test_a_typed_message_with_its_question(self):
        self.write(self.said("09:00", "All done.\nShall I start?"), self.user("09:05", "yes\n\n  please", promptSource="typed"))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  Q: Shall I start?\n  > yes\n\n      please\n")

    def test_a_list_with_an_opened_file(self):
        self.write(self.user("09:05", [
            {"type": "text", "text": "<ide_opened_file>The file a.py is open.\nMaybe.</ide_opened_file>"},
            {"type": "image", "source": {}},
            {"type": "text", "text": "look at this"},
            {"type": "text", "text": "<browser_instruction>use it</browser_instruction>and that"}]))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  > look at this\n    and that\n")

    def test_a_queued_message(self):
        self.write(self.queued("09:05", "also the docs"), self.queued("09:06", [{"type": "text", "text": "and tests"}]))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  > also the docs\n"
                                      f"{DAY} 09:06 claude-code\n  > and tests\n")

    def test_a_slash_command(self):
        name = "<command-message>plan</command-message>\n<command-name>/plan</command-name>"
        self.write(self.user("09:05", name + "\n<command-args>the garden\nshed</command-args>"), self.user("09:06", name))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  > /plan the garden\n    shed\n"
                                      f"{DAY} 09:06 claude-code\n  > /plan\n")

    def test_dialog_answers(self):
        self.write(self.said("09:00", "Unrelated?"), self.dialog("09:05", {"Which colour?": "Green", "Which\nsize?": "a bit larger"}))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  Q: Which colour?\n  = Green\n"
                                      f"{DAY} 09:05 claude-code\n  Q: Which size?\n  = a bit larger\n")
        self.assertIn(": 0 messages, 2 choices; ", self.summary()[0])

    def test_one_answer_to_two_questions_is_two_choices(self):
        self.write(self.dialog("09:05", {"First?": "Yes", "Second?": "Yes"}))
        self.assertEqual(self.body().count("= Yes"), 2)

    def test_an_accepted_suggestion(self):
        self.write(self.user("09:05", "go on", promptSource="suggestion_accepted"))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  ~ go on\n")

    def test_the_output_is_utf8_whatever_the_code_page(self):
        self.write(self.user("09:05", "naïve → 雪 \U0001d4b3"), b'{"type":"user","timestamp":"%s","cwd":%s,"origin":'
                   b'{"kind":"human"},"message":{"content":"half \\ud800 pair"}}\n'
                   % (at("09:06").encode(), json.dumps(str(self.project)).encode()))
        with self.environment(), mock.patch.dict(os.environ, {"PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}):
            done = subprocess.run([sys.executable, "-B", str(SCRIPT), "--project", str(self.project), "--since", DAY],
                                  capture_output=True, check=True)
        self.assertIn("  > naïve → 雪 \U0001d4b3\n".encode(), done.stdout)
        self.assertIn(b"  > half ? pair\n", done.stdout)
        self.assertNotIn(b"\r", done.stdout)


class Dropped(Base):
    def test_what_the_user_did_not_type(self):
        self.write(
            self.user("09:01", [{"type": "tool_result", "content": "output"}], origin=None),
            self.user("09:02", "a hint", isMeta=True),
            self.user("09:03", "from an agent", origin={"kind": "peer"}),
            self.user("09:04", "a task ended", origin={"kind": "task-notification"}),
            self.user("09:05", "who knows", origin={"kind": "unclassified"}),
            self.user("09:06", "The story so far", origin=None, isCompactSummary=True),
            self.user("09:07", [{"type": "text", "text": "[Request interrupted by user]"}], origin=None),
            self.user("09:08", '<scheduled-task name="x">do it</scheduled-task>'),
            self.user("09:09", "<ide_opened_file>only this</ide_opened_file>"),
            self.queued("09:10", "a queued note", origin={"kind": "task-notification"}),
            {"type": "attachment", "timestamp": at("09:11"), "attachment": {"type": "file", "origin": HUMAN, "prompt": "no"}},
            self.user("09:12", "an odd origin", origin="human"))
        self.assertEqual(self.body(), "")

    def test_a_dispatched_agents_file(self):
        self.write(self.user("09:05", "kept"))
        self.write(self.user("09:06", "dropped"), name="p/session/subagents/agent-1.jsonl")
        self.write(self.user("09:07", "dropped"), name="p/subagents/agent-2.jsonl")
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  > kept\n")


class Sessions(Base):
    def test_the_project_is_the_first_cwd_not_the_directory_name(self):
        elsewhere = str(self.tmp / "project-two")
        self.write({"type": "summary"}, self.user("09:05", "ours"), {**self.user("09:06", "moved"), "cwd": elsewhere},
                   name="some-other-name/a.jsonl")
        self.write({**self.user("09:07", "theirs"), "cwd": elsewhere}, self.user("09:08", "came in"),
                   b"broken\n", name="project/b.jsonl")
        body = self.body()
        self.assertEqual([line for line in body.splitlines() if ">" in line], ["  > ours", "  > moved"])
        self.assertIn("# lines skipped as unreadable: 0", self.summary())

    def test_a_worktree_below_the_root(self):
        self.write({**self.user("09:05", "in the worktree"), "cwd": str(self.project / ".worktrees" / "S01-x")})
        self.assertIn("> in the worktree", self.body())

    def test_a_further_root(self):
        other = self.tmp / "gone"
        self.write({**self.user("09:05", "from there"), "cwd": str(other)})
        self.assertEqual(self.body(), "")
        self.assertIn("> from there", self.body("--also", str(other)))

    def test_one_spelling_for_a_directory(self):
        comparable = user_messages.comparable
        tail = "/Work/Thing"
        slashes = "\\" * 2
        for spelling in (DRIVE + tail, DRIVE.lower() + tail + "/", (DRIVE + tail).replace("/", "\\"),
                         slashes + "?\\" + (DRIVE + tail).replace("/", "\\"), MOUNT.upper().replace("MNT", "mnt") + tail):
            self.assertEqual(comparable(spelling), MOUNT + tail.lower(), spelling)
        self.assertEqual(comparable(DRIVE + "\\"), MOUNT)
        for host in ("wsl" + "$", "wsl" + ".localhost", "WSL" + ".LocalHost"):
            for start in (slashes, slashes + "?\\UNC\\"):
                share = start + "\\".join([host, "Distro"])
                self.assertEqual(comparable(share + HOST_HOME.replace("/", "\\") + "\\Work"), HOST_HOME + "/Work")
                self.assertEqual(comparable(share), "/")
        self.assertNotEqual(comparable(HOST_HOME + "/Work"), comparable(HOST_HOME + "/work"))

    def test_below_is_by_whole_names(self):
        self.assertTrue(user_messages.belongs(HOST_HOME + "/a/b", {HOST_HOME + "/a"}))
        self.assertFalse(user_messages.belongs(HOST_HOME + "/ab", {HOST_HOME + "/a"}))
        self.assertTrue(user_messages.belongs(HOST_HOME, {"/"}))

    def test_a_linked_project_directory_is_skipped(self):
        target = self.tmp / "kept elsewhere"
        target.mkdir()
        link = self.home / "projects" / "linked"
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"this system cannot make the link: {exc}")
        self.write(self.user("09:05", "under a link"), name="linked/a.jsonl")
        self.assertEqual(self.body(), "")

    def test_the_span_is_whole_local_days(self):
        self.write(self.user("23:59", "too early", day="2026-03-09"), self.user("00:00", "first"),
                   self.user("23:59", "last"), self.user("00:00", "too late", day="2026-03-11"))
        self.assertEqual(self.body(), f"{DAY} 00:00 claude-code\n  > first\n{DAY} 23:59 claude-code\n  > last\n")

    def test_days_back_from_today(self):
        now = datetime.now()
        days = {back: (now - timedelta(days=back)).strftime("%Y-%m-%d") for back in (0, 2, 3, 30, 31)}
        self.write(*(self.user("00:00", f"back {back}", day=day) for back, day in days.items()))
        self.assertEqual([line[4:] for line in self.body(span=("--days", "2")).splitlines() if ">" in line],
                         ["back 2", "back 0"])
        self.assertEqual([line[4:] for line in self.body(span=()).splitlines() if ">" in line],
                         ["back 30", "back 3", "back 2", "back 0"])

    def test_a_file_last_changed_before_the_span_is_not_opened(self):
        path = self.write(self.user("09:05", "not looked at"))
        before = datetime.fromisoformat("2026-03-09 12:00").timestamp()
        os.utime(path, (before, before))
        self.assertEqual(self.body(), "")
        self.assertTrue(self.summary()[0].endswith("oldest entry read: none"))

    def test_an_entry_in_two_files_is_printed_once(self):
        first = self.user("09:05", "said once")
        self.write(first, self.dialog("09:06", {"Which?": "This"}))
        self.write(first, self.dialog("09:06", {"Which?": "This"}), self.user("09:07", "said once"), name="q/fork.jsonl")
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  > said once\n"
                                      f"{DAY} 09:06 claude-code\n  Q: Which?\n  = This\n"
                                      f"{DAY} 09:07 claude-code\n  > said once\n")
        self.assertIn(": 2 messages, 1 choices; ", self.summary()[0])

    def test_sessions_are_merged_in_time_order(self):
        self.write(self.user("09:05", "one"), self.user("09:15", "three"), name="p/a.jsonl")
        self.write(self.user("09:10", "two"), name="p/b.jsonl")
        self.assertEqual([line[4:] for line in self.body().splitlines() if ">" in line], ["one", "two", "three"])


class Summary(Base):
    def test_unreadable_lines_are_counted_and_the_rest_is_read(self):
        cut = json.dumps(self.user("09:07", "cut off")).encode()[:-20]
        self.write(self.user("09:05", "before", day="2026-03-08"), b"\0" * 50 + b"\n", b"\xff not text\n", b"[1]\n", b"\n",
                   {**self.user("09:06", "no time"), "timestamp": "whenever"}, self.user("09:06", "after"), cut)
        self.assertEqual(self.body(), f"{DAY} 09:06 claude-code\n  > after\n")
        self.assertEqual(self.summary(), [
            f"# claude-code {self.home}: 1 messages, 0 choices; oldest entry read: 2026-03-08",
            "# lines skipped as unreadable: 5"])

    def test_records_of_an_odd_shape_are_passed_over(self):
        self.write(self.user("09:01", None), {**self.user("09:02", "x"), "message": "text"},
                   self.user("09:03", ["text", {"type": "text"}]), self.user("09:04", "x", origin=None, toolUseResult="text"),
                   self.dialog("09:05", ["Green"]), self.dialog("09:06", {"Which?": None, "Else?": " "}),
                   self.queued("09:07", None), {"type": "attachment", "attachment": None, "timestamp": at("09:08")},
                   self.user("09:09", "fine"))
        self.assertEqual(self.body(), f"{DAY} 09:09 claude-code\n  > fine\n")

    def test_a_home_that_does_not_exist(self):
        self.home = self.tmp / "nowhere"
        code, out, _ = self.run_command()
        self.assertEqual(code, 0)
        self.assertEqual(out, f"# claude-code {self.home}: home not found\n# lines skipped as unreadable: 0\n")

    def test_the_home_is_the_users_unless_the_variable_names_one(self):
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": ""}):
            self.assertEqual(user_messages.claude_config_dir(), Path.home() / ".claude")


class QuestionLine(Base):
    def question(self, *texts):
        return user_messages.question_line(list(texts))

    def test_the_last_line_that_asks(self):
        self.assertEqual(self.question("One?\nTwo?\nDone."), "Two?")
        self.assertEqual(self.question("1. Which   one?  (a or b)\n\nThanks"), "1. Which one? (a or b)")

    def test_the_latest_text_that_asks(self):
        self.assertEqual(self.question("Old?", "Newer?", "Working on it."), "Newer?")

    def test_the_last_line_where_none_asks(self):
        self.assertEqual(self.question("First.", "Second.\nThird.\n", "```\ncode\n```"), "Third.")

    def test_no_text_no_question(self):
        self.assertIsNone(self.question())
        self.assertIsNone(self.question("", "```\ncode?\n```"))

    def test_fenced_code_is_left_out(self):
        self.assertEqual(self.question("Go?\n```sh\nls a?\n```\nEnd."), "Go?")
        self.assertEqual(self.question("Go?\n~~~~\n~~~\nb?\n~~~~\nEnd."), "Go?")

    def test_a_question_mark_in_a_url(self):
        self.assertEqual(self.question("Go?\nSee https://example.org/a?b=1&c=2 for it."), "Go?")
        self.assertEqual(self.question("Go?\nIs it https://example.org/a?"), "Is it https://example.org/a?")
        self.assertEqual(self.question("Go?\nIs it [this](https://example.org/a?b=1)?"),
                         "Is it [this](https://example.org/a?b=1)?")

    def test_only_what_was_said_since_the_previous_message(self):
        self.write(self.said("09:00", "Ready?"), self.user("09:01", "yes"), self.user("09:02", "and quickly"),
                   self.said("09:03", "Started. Which one?"), self.dialog("09:04", {"Dialog?": "This"}),
                   self.said("09:05", "No response requested?", model="<synthetic>"),
                   self.user("09:06", "a note", origin={"kind": "peer"}), self.user("09:07", "the first"))
        self.assertEqual([line for line in self.body().splitlines() if line.startswith("  ")],
                         ["  Q: Ready?", "  > yes", "  > and quickly", "  Q: Dialog?", "  = This",
                          "  Q: Started. Which one?", "  > the first"])

    def test_the_cuts(self):
        self.write(self.said("09:00", "q" * 250 + "?"), self.user("09:05", "m" * 1000), self.user("09:06", "m" * 1012))
        self.assertEqual(self.body(), f"{DAY} 09:05 claude-code\n  Q: {'q' * 200}\n  > {'m' * 1000}\n"
                                      f"{DAY} 09:06 claude-code\n  > {'m' * 1000} [+12 characters]\n")


class Arguments(Base):
    def test_arguments_that_cannot_be_used(self):
        for span, message in ((("--days", "-1"), "below 0"), (("--days", "x"), "--days"),
                              (("--days", "9" * 7), "too far"), (("--days", "9" * 30), "too far"),
                              (("--days", "3", "--since", DAY), "not allowed with"),
                              (("--until", DAY), "needs --since"), (("--days", "3", "--until", DAY), "needs --since"),
                              (("--since", DAY, "--until", "2026-03-09"), "before --since"),
                              (("--since", "10.03.2026"), "not a date"), (("--since", "2026-02-30"), "not a date"),
                              (("--also", ""), "empty"), (("--al", "x"), "unrecognized")):
            with self.subTest(span):
                code, out, err = self.run_command(span=span)
                self.assertEqual((code, out), (2, ""))
                self.assertIn(message, err)

    def test_the_project_is_required(self):
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as raised:
            user_messages.main([])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("--project", err.getvalue())


if __name__ == "__main__":
    unittest.main()
