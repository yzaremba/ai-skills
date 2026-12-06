# Stop or wait on a suite run by process id, its workers included

**Recorded:** 2026-12-05, sprint 10 (first recorded 2026-12-01, sprint 08)
**Roles:** all (whoever starts, waits on or stops a run of the setup suite)

## What

To stop a run of `tools/setup/tests/run.py`, stop it by its own process id, and each of its worker processes by theirs. Never use `pkill -f` or any other pattern on the suite's path. Start one background waiter per run.

To wait on a run, wait on its own completion or on the last line of its log. Never loop on `pgrep -f tests/run.py` or any other pattern: the pattern matches the loop's own command line, so the wait never ends.

## Why

`pkill -f tools/setup/tests/run.py` matches every session's run on the machine, also another worktree's or another agent's. Stopping `run.py` by its id alone leaves its eight workers running. Sprint 08 saw both: a pattern kill in P4.4 while another session was working with the suite on `main`, and eight leftover workers after P5.4.

In sprint 10 two Coders, in phases 4 and 5, waited with a `pgrep -f` loop that matched itself. Each hung long after its suite had passed and reported only when the loop was killed.

## When it applies

Starting, waiting on, stopping, restarting or timing out a run of the setup suite, above all while another session or worktree may be running it.
