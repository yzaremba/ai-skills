# Moving a project's sprints under way into their directories (one time)

A sprint started before sprints had a directory keeps its docs flat in the sprint docs directory: `SPRINT07-THOUGHTS-mobile-layout.md` beside the other sprints' files. This procedure moves each such sprint into the directory "A sprint's directory" in [conventions.md](conventions.md) defines. Read that section first.

- **It runs once per project, on the user's word.** The check command ([deferred.md](deferred.md)) reports each sprint whose docs lie flat; with no such report there is nothing to move.
- **It changes the places, never the files.** The change holds moves and nothing else of a moved file: no link, no word and no line of it is edited. STATE of a sprint in a worktree is the one file written again, as step 3 says.
- **Its commit is the user's decision.** Propose one commit for each working tree the change touched, holding exactly that tree's moves.
- **It is one file**, named only from the table of [SKILL.md](../SKILL.md), from the check command's note and description of its notes ([deferred.md](deferred.md)) and from one binding row, so that it can be removed whole.

## Procedure

1. **Find the flat sprints.** The check command's notes name each one, in the sprint docs directory and in each sprint's worktree. Check that the files to move have no uncommitted change other than the sprint's own; if they have, ask the user before going on.
2. **Move the docs of each.** Where the sprint's docs are written ("Where each doc is written" in [conventions.md](conventions.md)), create `SPRINTNN-<slug>/`, and from the sprint docs directory `git mv` each of its five docs that exists into it, keeping the name: `git mv SPRINT07-PRD-mobile-layout.md SPRINT07-mobile-layout/`. A file git does not track is moved with a plain move instead. A file already in the directory under the same name is put to the user. No other file is moved: not the index, the backlog, `DONE/` or a hotfix's STATE.
3. **A sprint whose docs are in its worktree** is moved in that workspace, and whoever keeps STATE writes it again there, so that it names the files by their places. The copy of its THOUGHTS that the start commit left on the default branch is moved the same way in the working tree that has the default branch checked out, so that the two meet at the merge.
4. **Verify and stop.** The check command gives no note for a flat sprint. `git status`, in each working tree changed, shows the moves and a worktree's STATE, and nothing else. Tell the user which sprints were moved, and propose the commits.
