# Stop a suite run by process id, its workers included

**Recorded:** 2026-12-01, sprint 08
**Roles:** all (whoever starts or stops a run of the setup suite)

## What

To stop a run of `tools/setup/tests/run.py`, stop it by its own process id, and each of its worker processes by theirs. Never use `pkill -f` or any other pattern on the suite's path. Start one background waiter per run.

## Why

`pkill -f tools/setup/tests/run.py` matches every session's run on the machine, also another worktree's or another agent's. Stopping `run.py` by its id alone leaves its eight workers running. Sprint 08 saw both: a pattern kill in P4.4 while another session was working with the suite on `main`, and eight leftover workers after P5.4.

## When it applies

Stopping, restarting or timing out a run of the setup suite, above all while another session or worktree may be running it.
