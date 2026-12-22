# Completion and archiving

Read [conventions.md](conventions.md) first. A sprint that closes with tasks still open follows "Sprint closure with residuals" there before anything below; open steps that only wait follow "Closing as code-complete". A sprint that will not finish is not closed here: [abandon.md](abandon.md).

A sprint closes in this order: its last open steps are settled, its work is **integrated** while the **lessons** are put to the user, and its docs are **archived**, the approved lessons with them. The build lead closes it.

## Closing as code-complete

A sprint whose only open steps wait on elapsed time or on an outside event does not stay open for them. On the user's word it closes as **code-complete**: each waiting step becomes an item in `DEFERRED.md`, and its PLAN step and TASKS line are closed as [deferred.md](deferred.md) says. Read that file before closing such a sprint. A `DEFERRED.md` still in the old form is converted first; if the user declines, the steps stay open and the sprint does not close as code-complete.

After that no checkbox is open, and the sprint is integrated and archived like a finished one, with one difference: the PLAN header's status and, in `DONE/README.md`, the sprint's Completed cell read `Code-complete YYYY-MM-DD`. When the sprint's last deferred item is closed, resolved or dropped, the cell becomes that day's date, without the qualifier; the PLAN's status stays, a record of how the sprint closed. A code-complete sprint is not abandoned later: what remains of it is settled item by item, as [deferred.md](deferred.md) says.

Its epic roadmap row becomes `Done`, like a finished sprint's: the code has landed, and the sprints that depend on it may start. What still waits is in `DEFERRED.md` and in the Completed cell, not in the row.

## Integration

The close starts only when, where the sprint gets a convergence pass, the pass has run and each of its gaps is built, declined by the user or, as that section says, kept, or the user's word skipped the pass ("The convergence pass" in [stage-3-implementation.md](stage-3-implementation.md)); STATE records which holds.

When no TASKS checkbox is open, the sprint's work is brought to the default branch before its docs are archived.

**The user's word to close the sprint authorizes the whole close**: the Ready commit, the merge to the default branch, the project's full checks there, the removal of the merged worktree and branch, the archive change and its commit. Nothing of it is asked again. It stops only on trouble: a merge conflict, a failing check (but for a chain, as step 2 says), or a removal that would need force. Still separate decisions of the user: any push, removing unmerged work, and closing as code-complete instead of finished.

When the close starts, put to the user in one message ("Questions to the user" in [conventions.md](conventions.md)) the lessons proposed ("Lessons" below) and any out-of-scope finds proposed as backlog items, each find priced (S, M or L as shorthand for the effort in time ("about an hour", "half a day"), and a recommendation; S defaults to fix now) and an unpriced one sent back first, unless they are already answered. Under `accept`, a find priced S is not in that message, but for one that is asked however small: it is fixed in the sprint's workspace before the Ready commit, as during the build, and listed as taken ("A find or a gap priced S" in [conventions.md](conventions.md)); the message holds only what is still asked. Integration does not wait for the answers; the archive change does.

1. **Ready.** First, a member worktree of a parallel group that STATE still lists is dealt with: a merged one is removed with `git worktree remove` and `git branch -d`, run from the sprint's workspace and never forced, and an unmerged one is put to the user. Integration waits for their answer. Then the PLAN header's status is set to `Completed YYYY-MM-DD`, or `Code-complete YYYY-MM-DD` for a sprint closed as code-complete, with the day of the Ready commit, which the `DONE/README.md` row repeats; an abandoned or superseded sprint keeps the status [abandon.md](abandon.md) gave it. STATE is written for the last time in the sprint's workspace, with `closing` on its "Written" line and the merge as its next action, and **the Ready commit** is made: it holds everything still uncommitted, the audit annotations, the skipped flips, that status and that STATE among it. The Ready commit is made on the word to close, under every commit cadence; under "at completion" it is the commit that cadence names, still made on that word. After it the sprint's workspace holds nothing uncommitted, and it stays that way: **from here until the archive change deletes it, STATE is not written in the sprint's worktree** ([state.md](state.md)), so a question to the user during the close leaves the worktree clean.
2. **Merge.** STATE is not written before it: the committed copy already names the merge as next. In the working tree that has the default branch checked out (if none has, ask the user): `git merge sprint/NN-slug`, never as a squash or a rebase, so that git can see the branch as merged. Then run the project's full checks there, unless the merge changes nothing they read: then skip them and tell the user directly that they were skipped. A conflict or a failing check is trouble: abandon a conflicting merge (`git merge --abort`), then stop and ask, as "Stop on trouble" in [stage-3-implementation.md](stage-3-implementation.md) says, except that after an aborted merge STATE is not written: the default branch has no copy yet, and the committed one still names the merge as next. In one case a failing check does not stop the close. Under `accept`, when the user's word names a chain that goes on from it ("close it, push and release"), the fix is made as a hotfix on the default branch, in the working tree that holds the merge, and committed there, that commit being asked when the word does not cover it; then the checks run again and the chain goes on, within the bounds of "A chain" in [conventions.md](conventions.md). A plain word to close is no chain, and a failing check stops it. If the user integrates another way, such as a pull request, wait until the default branch holds the sprint's work, then go on. **From the merge on, a close that has to stop is tracked in the copy of STATE on the default branch**, in that working tree. It may be left uncommitted there; the archive change deletes it.
3. **Remove the sprint's worktree and branch** with `git worktree remove <path>` and `git branch -d sprint/NN-slug`, run from the working tree that has the default branch checked out. Never with `--force` or `-D`. If either command refuses, that work is not finished: the worktree and branch stay, the copy of STATE on the default branch lists them with a one-line reason, and removing them by force is the user's call. The sprint is not archived and STATE is not deleted until the user has said what happens to them. A pull request merged as a squash or a rebase makes `git branch -d` refuse, because git cannot see the branch as merged into the default branch: that refusal goes to the user in the same way, and is not answered with `-D`. A branch pushed mid-sprint keeps a stale upstream, so `git branch -d` refuses after a clean merge: run `git branch --unset-upstream sprint/NN-slug` and `git branch -d` again, with no force and no push. A copy of the branch on a remote is left alone: deleting it is a push.
4. **Update the epic roadmap row**, when THOUGHTS carries `Epic: NN`: its Status becomes `Done`. The roadmap is a shared file, so this is written on the default branch, in the archive change below.

Not every sprint has a branch to merge:

- **In place, on a branch of its own.** There is one working tree: switch it to the default branch (`git switch <default branch>`) before step 2. There is no worktree to remove; step 3 is `git branch -d` alone. STATE follows the same rule: not written between the Ready commit and the merge.
- **In place, on the default branch.** This arises only for a sprint whose docs are in a separate repository, or one that predates the rule that a sprint gets its workspace right after the start commit. The work is already there. Steps 2 and 3 fall away; step 1 still holds.
- **Sprint docs in a separate repository.** The docs were committed on that repository's default branch all along, so nothing of the docs is merged. Steps 1 to 3 apply to the code, in its own repository, as far as it has a branch. STATE is in the docs repository, so writing it never dirties the code's worktree: it is written through the close as at any other time, and the audit annotations, the skipped flips, the PLAN header's status and STATE are committed there with the other sprint docs, not in the code's Ready commit. Step 4 and the archive change are made in the docs repository, on its default branch.

## Archiving

When **all TASKS checkboxes** are resolved (no `- [ ]` or `- [~]`) and the sprint is integrated:

1. Make **the archive change**, as one change **on the default branch**, in the working tree that has it checked out, once the user has answered on the lessons: delete the STATE file, which is never archived ([state.md](state.md)), then move the sprint's directory to `DONE/` in the sprint docs directory, whole, whatever else it holds (same names), a sprint whose docs still lie flat in the sprint docs directory getting its directory first, its docs moved into it as the step "Move the docs of each" of [layout-conversion.md](layout-conversion.md) moves them; update `DONE/README.md` with one row for the feature, its links into the directory; ensure **`SPRINT-INDEX.md`** still reflects the highest `NN` in use (it should match the archived sprint unless newer sprints exist in the sprint docs directory); for a sprint of an epic set its roadmap row's Status as above and nothing else; and write each lesson the user approved (with sprint docs in a separate repository the lessons are a change of their own: "Lessons" below).
2. **Commit** that change. The word to close covers this commit; a push of the default branch afterwards is a separate decision of the user.

The archive change updates no link in another sprint's docs or an epic's: a sprint doc names a doc outside its directory and never links it ("Links and names" in [conventions.md](conventions.md)), so the only link the change sets is the new row of `DONE/README.md`.

If the user has said to leave the directory where it is, it stays there and the rest of the change is still made: STATE is deleted, the roadmap row is set and the approved lessons are written.

`DONE/README.md`, the sprint index, the roadmap and `DEFERRED.md` with `DEFERRED-context.md` are shared between sprints, so they change on the default branch (see "Where each doc is written" in [conventions.md](conventions.md)). The sprint's directory is there too by now: the merge brought it, and that is why the move is made after the merge and not in the sprint's worktree.

## Lessons

When a sprint closes, whether finished, code-complete or abandoned, the build lead looks back once and **proposes** what is worth keeping: the lesson candidates the implementers' reports named, which STATE holds ([state.md](state.md)), and what the build lead saw itself, each passing the four tests of "Propose" in the `project-memory` skill's lifecycle.md; the build lead drops the failures of its implementers' candidates, and the Manager re-checks and shows the user only survivors, at most 3. They are put to the user when the close starts ("Integration" above), so that the approved ones are written in the archive change and committed with it. A build lead that cannot ask the user names them in the report of the change that writes the last STATE (step 1 of "Integration"); for an abandoned sprint, of the change that deletes it.

- **A lesson about the project** (a trap in the code, a check that would have caught a bug, a fact about a provider) is proposed for the project memory. The `project-memory` skill says what is worth recording and where and how such a lesson is written; follow it, and do not pick a place of your own. Where that skill is not installed, give the lesson in the closing message and write nothing.
- **A lesson about the process itself** (a rule that was missing, unclear or in the way) is proposed as a change to the process skills. It is the user's to accept: do not edit a skill on your own.
- **Nothing is written without the user's approval**, lesson by lesson, but for the lessons a standing instruction of the user's covers ("A standing instruction" in [conventions.md](conventions.md)). Put each to the user as one or two lines: what happened, and what to do differently.
- **The build lead writes each approved lesson**, its file and its index line, in the archive change; where roles are installed, whoever makes the archive change writes them. The project memory is shared between sprints and is in the project's repository: with sprint docs in a separate repository, the lessons are a change of their own on the project's default branch, committed as the archive change is.
- **"No lessons" is a fine outcome.** Say so in a line. Do not manufacture one to have something to propose, and do not restate what a PLAN annotation or `git log` already holds.

## `DONE/README.md` format

Create the file if missing. Use a table that includes THOUGHTS:

```markdown
# Completed features (sprints)

> **Index, not a changelog.** `Feature` is a short name (≤ ~100 chars) — what shipped, in a phrase. Scope, deviations, bugs found, live-verification notes and residuals live on the sprint's PLAN steps (`> Landed` / `> Bug fix` / `> Audit`) and in `git log`. Never extend a row.

| Sprint | Feature | THOUGHTS | PRD | Plan | Tasks | Completed |
|--------|---------|----------|-----|------|-------|-----------|
| 01 | Short name | [THOUGHTS](SPRINT01-slug/SPRINT01-THOUGHTS-slug.md) | [PRD](SPRINT01-slug/SPRINT01-PRD-slug.md) | [PLAN](SPRINT01-slug/SPRINT01-PLAN-slug.md) | [TASKS](SPRINT01-slug/SPRINT01-TASKS-slug.md) | YYYY-MM-DD |
```

Carry that blockquote into the file — the guard belongs where the drift happens, same as in SPRINT-INDEX.

**Feature is a short name, not a changelog.** A row records *that* a sprint shipped and *where its docs are*; the sprint's own docs record *what happened*. Outcome qualifiers (`Abandoned` / `Retracted` / `Superseded` / `Concluded` / `Code-complete`) go in the **Completed** cell, so the name stays a name. This table is an archive **index**; a row that grows into a paragraph is the same drift as a SPRINT-INDEX history log. **Trim rows you notice; never extend one** — and trim by cutting, not by relocating: the prose is already in the sprint docs and `git log`, so do not "rescue" it into an archived PLAN/PRD.

Long cells are also **fragile**, not just noisy: one unescaped `|` — easy to slip in inside inline code like `` `--flag-a|--flag-b` `` — splits the cell and silently shifts every link in that row into the wrong column. A short name has nowhere to hide one.

Until a project's archive is converted, it holds the flat sets beside the directories of sprints closed since: a row links a set where it is, and nothing reads the archive by its layout.
