# Conventions for sprint docs

These hold in every stage. Read this file before creating, renaming or editing any sprint doc. Where no roles are installed, the session that leads takes the Manager's part in this file and in [state.md](state.md).

## The outcome, and nothing beyond it

The sprint is done when the user's stated outcome is met and the user can use it. Everything else is cost.

- **Nothing is built to prove, record or guard the work unless the user asked for it**: no harness, controller, proposal document, receipt, ledger, evidence archive, hash list, review of an action, or check beyond the one a step names. A step's own check, its one adversarial pass and the sprint's one convergence pass are the proof; acceptance is the user using the result.
- **The smallest change that meets the spec.** A requirement, step, round, check, document or safeguard the spec does not hold is put to the user, with what it costs and what it buys, and until their word comes it is not done (but for a find or a gap priced S under `accept`, as "Questions to the user" says): as a **spec gap** when the stated outcome or a requirement needs it and no step covers it, for a PLAN amendment in this sprint; otherwise as a **scope increase**, named as one. A gap the outcome needs is not a scope increase, and it does not go to the backlog for being outside the step that found it.
- **Fixing now is always on offer.** A larger find ("Small finds" below) proposed for the backlog or the deferred file is put beside fixing it in this sprint, priced as "Every offer is priced" below says, counted beside a change already planned when it can ride along. Under `accept` a find priced S is proposed for neither: it is fixed ("Small finds" below). Whoever stops offers "stop here" and "cut to what the outcome needs" beside the fixes, with what the step has cost. During a build, where the PRD carries the `Process:` line, from 3.0 on, "cut to what the outcome needs" names the phase to stop after and the outcomes that leaves out, as in "stop after phase 2, without O3 and O4"; a sprint stopped so closes as "Sprint closure with residuals" says.
- **Every offer is priced.** An item offered for the backlog, the deferred file or as out of scope carries an effort in time ("about an hour", "half a day"; S, M or L is shorthand) and a recommendation; S defaults to "fix now". An unpriced offer is incomplete: the Manager sends it back to the role that made it before it reaches the user.
- **Proof past the step's size stops.** When proving or verifying a step costs more than the step (attempts, harness code, time), the role stops and puts it to the user with what it has cost, "ship as is" on offer.
- **Removing a requirement shrinks the plan**: steps go or get shorter, and none is added.
- **A PLAN step says what to build**, in about a page or less, and is not extended with what happened: that goes in its one annotation and the commit log, never as narrative, evidence, hashes or receipts in the body.

## Small finds

A **small find** is a fix that needs no decision: what the code or text should do is not in doubt, and the fix is a few lines anywhere in the repository, related to the task or not. A one-line bug fix outside the sprint's scope is one, and so is a stale comment. A missing test is not one: a test nobody asked for is a check, which "The outcome, and nothing beyond it" leaves to the user. Every other find is a **larger find**.

- **Fixed in the current pass, with no question**, but for a fix that under `accept` goes to the user however small ("A find or a gap priced S" in "Questions to the user"). Several are batched into one change. Whoever may change that file under the role limits fixes them: in a sprint, the build lead hands the batch to an implementer, and it rides the next review the cadence holds.
- **The heads-up is one line, not a stop**: it lists the finds and says they are fixed on the current branch. When a fix cannot wait for the sprint to merge, the line adds that "trunk" puts it on the default branch instead.
- **Their own commit**, `fix (incidental): <what>`, on the current branch, where the sprint's commit cadence covers it. Under "don't commit" they stay uncommitted and are listed. Outside a sprint the commit needs the same word as that work's other commits. A commit to the default branch needs the user's word for that commit, and their "trunk" is that word.
- **"Trunk" is a hotfix.** No role commits on the default branch during a build, so on "trunk" the Manager briefs a hotfix on the default branch, and the fix leaves the sprint's batch.
- **A find in code made outside a build** rides the next build or hotfix in the session, and the heads-up says so. No agent is dispatched for it alone before the session's next stop. If nothing has carried it by then, the Manager offers there to fix it now as a hotfix, which starts on the user's word. Under `accept` the Manager starts that one hotfix itself, with all the finds `accept` takes in one batch, and lists it; its commit still needs the word "Their own commit" above asks for.
- **A larger find** goes to the user, with fixing it now as the first option ("Fixing now is always on offer" above), but for one priced S under `accept`, which is fixed now and listed, as "A find or a gap priced S" in "Questions to the user" says.
- **A find of a few lines that needed a decision** is a larger find: it goes to the user, or under `accept` is decided as "A find or a gap priced S" says, and once decided it is fixed as a small find, with no requirement and no step, riding the next review or, after the last, named in the build lead's report. A gap, which stays a step, is not one, nor is a find whose fix changes what a requirement says: that is a change of the PRD.

## The sprint docs directory

Every sprint doc is in **the sprint docs directory**. It is the setting `process.docs_dir`: a path relative to the project root, `docs/` by default, which may lead outside the project's repository. Read it before the first sprint doc is touched in a session:

```text
python scripts/settings.py process --project <project root>
```

`scripts/settings.py` is in this skill's directory; run it by its path, with the Python the session has. The project is only the directory named with `--project`, never the working directory. The same run gives `process.questions`, `process.recommend` and `process.density` (see "Questions to the user" below).

- **The project root is the main working tree of the project's repository**, never a sprint's or a group member's worktree: the first entry of `git worktree list`. Name it with `--project` from wherever the session works. The project's own settings files are there and may be absent from a worktree, and `process.docs_dir` resolves against it.
- **In a sprint's worktree** the sprint's own directory is at that same path inside the worktree, when the sprint docs directory is inside the repository. A directory outside the repository is one place, the same from every worktree.
- **If the script exits with an error, stop and report it**: a settings file is wrong, and the defaults would hide that. The defaults (`docs`, `all-together`, `true`, `brief`) are used only when no Python 3.11 or later can start the script; say so then.

File names below are written without a directory. A sprint's docs are in its directory in the sprint docs directory (see "A sprint's directory" below), and `DONE/` is the archive directory inside the sprint docs directory.

## Sprint numbering (`SPRINT-INDEX.md`)

- **`SPRINT-INDEX.md` is the preferred source** for which two-digit sprint number `NN` to use next. Read it before creating a new sprint set.
- **The index is a pointer, not a historical log.** It carries exactly one fact — the latest assigned `NN` — plus the update rules. Assigning a new number **overwrites that value**; it never appends. Do **not** add per-sprint descriptions, slugs, scope summaries, "what `NN` was" history, or a derived "next sprint = `NN+1`" field (a second copy of the same fact drifts from the first). Filenames already map `NN` → slug, each sprint's own docs carry its scope, `DONE/README.md` lists completed work, and `git log` carries the chronology — an index entry is a fourth copy that outlives and contradicts all three.
- This is a **recurring drift**: sessions keep appending a line about the sprint they just opened. If you find accumulated history here, **delete it in the same change** as whatever else you are doing to the file — do not preserve it "for context" and do not migrate it elsewhere; it is already recorded.
- If the index is missing, outdated, or contradicts filenames, **reconcile**: set **Latest assigned sprint `NN`** to the maximum `NN` appearing in any `SPRINTNN-*` file or directory name in the sprint docs directory and its `DONE/`, then use `NN + 1` (two digits) for a **brand-new** sprint. After creating the first file of a new sprint, update the index.
- If the index is absent, create it when starting or tidying sprint docs.
- **The whole file is this**, with the number in place of `07`. An index that holds the same one fact in another layout, such as a table, is left in its layout: only the number is overwritten.

```markdown
# Sprint index

Latest assigned sprint `NN`: `07`

> **A pointer, not a log.** This file carries one fact, the latest assigned `NN`. Assigning a number overwrites the value above and appends nothing: no per-sprint descriptions, slugs or history.
```

## File naming

All related files for one sprint feature use this pattern:

`SPRINTXX-<TYPE>-<Description>.md`, in the sprint's directory, `SPRINTXX-<Description>/`

- **SPRINTXX** — two-digit sprint number (`01`, `02`, …). Take `NN` from **SPRINT-INDEX** (see above); only fall back to scanning the sprint docs directory and its `DONE/` for `SPRINTXX-*` names if needed.
- **TYPE** — one of: `THOUGHTS`, `PRD`, `PLAN`, `TASKS`, `STATE` (uppercase as shown). `STATE` exists only while the sprint is being implemented; its content and rules are in [state.md](state.md).
- **Description** — short kebab-case slug; **use the same slug** for every file in the set so they group together (e.g. `mobile-layout`). It should match the **Slug** line in THOUGHTS (normalize casing to kebab-case). Prefer **domain-qualified** slugs over generic ones (`mobile-layout`, not bare `layout`) so they stay distinct across the sprint docs directory — not enforced globally, but it avoids ambiguous `*-<slug>.md` families. For sprints that belong to an epic, the slug must be unique **within that epic's ROADMAP** (see the `epic-implementation` skill).

Examples, with the default directory: `docs/SPRINT01-mobile-layout/SPRINT01-THOUGHTS-mobile-layout.md`, `docs/SPRINT01-mobile-layout/SPRINT01-PRD-mobile-layout.md`.

Legacy files matching `PRD-*.md` without a sprint prefix may still exist; prefer the sprint pattern for new work.

## A sprint's directory

Each sprint has one directory, `SPRINTNN-<slug>/`, in the sprint docs directory. It holds the sprint's THOUGHTS, PRD, PLAN, TASKS and STATE under their full names, as in `SPRINT07-mobile-layout/SPRINT07-PRD-mobile-layout.md`. The start commit makes it, with the THOUGHTS file in it.

- **Any other file may be put there** and is archived with the directory. None is made by default: a role writes one only when a PLAN step or the user asks. No sub-folder and no file name is set aside. The check command checks the five docs and ignores the rest.
- **What sprints share stays at the root of the sprint docs directory**: `SPRINT-INDEX.md`, `EPIC-INDEX.md`, `BACKLOG.md` with `BACKLOG/`, `DEFERRED.md`, `DEFERRED-context.md`, and `DONE/` with its README. A hotfix's STATE has no sprint and stays there too.
- This holds for every sprint started from this text, in any project.

## The process version

The sprint process has one version, `major.minor`, and it is `3.2`. This is the one place the process's version is stated, and the other files name this section and hold no copy of it; "from 3.0 on" and the like elsewhere name the version a rule binds from and do not change when the version is raised.

- **The major number is raised** when documents already written need a conversion. **The minor number is raised** when a rule binds only documents written after it.
- **Each of a sprint's five docs and of an epic's three carries the version** as the field `Process:` of its header. The field gives the version whose form the file is in. It is set when the file is written and changes only when the file is brought to a newer form. A hotfix's STATE is the exception: it carries none.
- **A file without the field is from before versions.**

## Links and names

Files carry the names of artifacts, not paths to them. A sprint's own docs sit together in its directory and move together: the close moves the directory into `DONE/` as one, so a link between two of them survives that move. Any other relative link breaks when either side moves. **A file that is not archived together with its target names it and never links it.**

- **A sprint doc links only within its own directory**: the THOUGHTS, PRD, PLAN, TASKS and STATE of the same sprint, and any extra document in the directory, by bare file name, as in `[PRD](SPRINT07-PRD-mobile-layout.md)`; a file in a sub-folder of the directory by its path below it, as in `[notes](research/notes.md)`.
- **Any other doc is named, never linked**: by its file name in backticks, as in `` `SPRINT06-PLAN-export-formats.md` ``. That holds for another sprint's doc, active or archived; an epic doc; a backlog item document, which is deleted when its item is plucked; the shared files (`BACKLOG.md`, `DEFERRED.md`, `SPRINT-INDEX.md`, `DONE/README.md`); and the project's other docs, in the sprint docs directory or outside it. A name survives the archive and is found by searching; a path does not. A name that says nothing on its own, `README.md` or `index.md`, is given with its path from the project root, as in `` `docs/DONE/README.md` ``.
- **Anything else outside the directory, such as code, data or an image, is a path in backticks** from the project root, as in `` `src/export/csv_writer.py` ``, never a link.
- **Files that are never archived with a sprint name its docs too**: `BACKLOG.md` item text, the item documents in `BACKLOG/`, `DEFERRED.md`, `DEFERRED-context.md` and the lessons of the project memory name a sprint's or an epic's doc and do not link it.
- **Closing a sprint updates no link in another doc.** A doc that names an archived doc stays right as it is.
- **The exceptions are shared files, which keep their links**: the rows of `DONE/README.md`, which link into the archived directories; the item links of `BACKLOG.md`, into `BACKLOG/`, which is never archived; and the indexes, where they link.
- A URL and an anchor in the same file are not relative links, and stay links.

The check command reports these links in an active sprint's THOUGHTS, PRD, PLAN, TASKS or STATE, in the sprint docs directory and in the sprint's worktree:
- a link to a doc of another sprint (`link-other-sprint`);
- a link to an epic doc or into an epic's directory (`link-epic-doc`);
- any other relative link out of the directory (`link-outside-set`).

Each comes with the name or the path to write in its place. In `BACKLOG.md`, the item documents and `DEFERRED-context.md` it reports links to sprint and epic docs and links into any sprint's or epic's directory; the item links of `BACKLOG.md` stay. It leaves out the archive: a doc in `DONE/` is not rewritten.

**Whoever next works on a sprint fixes the check's violations in that sprint's docs**, in the sprint's workspace (its worktree or branch) and never in the default branch's copy, each doc by its owner: the Product Manager for THOUGHTS and PRD, the build lead for PLAN, TASKS and STATE. That holds for a sprint still in design, with only THOUGHTS or a PRD, as for one being built ([stage-3-implementation.md](stage-3-implementation.md), "Picking up a sprint in progress").

## Where each doc is written

| Doc | Written on | Commit |
|-----|------------|--------|
| The start of a sprint: its directory with the first THOUGHTS file in it, and the index bump, with the other changes that belong to starting it: the plucked backlog items, the deleted item documents of those items and, for a sprint of an epic, its roadmap row | The default branch | One local commit, which starting the sprint authorizes |
| Everything later for that sprint: later THOUGHTS edits, more brainstorming included, then PRD, PLAN, TASKS, STATE | The sprint's worktree, or the sprint's branch when it works in place | Each a separate decision of the user; during implementation the commit cadence, chosen or taken as the default, is that decision (a push stays a separate decision of the user), and at the close the word to close |
| Files shared between sprints: the backlog (`BACKLOG.md`) with its item documents (`BACKLOG/B<n>-<slug>.md`), the deferred file (`DEFERRED.md`) with the context file its conversion makes (`DEFERRED-context.md`), the epic roadmap, the archive index (`DONE/README.md`), the sprint index | The default branch only, at any time, also while a sprint is active | Each a separate decision of the user |

- An extra file in the sprint's directory is one of the sprint's own docs: written in the sprint's workspace, committed with the others, and moved by the archive change.
- **Starting a sprint authorizes exactly that one local commit.** It holds the changes in the table's first row and nothing else: commit only those files, by name. It is made in the working tree that has the default branch checked out; if none has, ask the user. Pushing it, and every later commit, stay separate decisions.
- **The sprint's worktree or branch is made right after the start commit**, as "The sprint's workspace" below says, and all further work on the sprint's own docs happens there. A session picking the sprint up finds it with `git worktree list` and `git branch --list 'sprint/*'`, or in the check command's report ([deferred.md](deferred.md)), which names each sprint branch, where it is checked out and which of its docs are there.
- **A shared file is never changed in a sprint worktree.** The copy there is a stale one. Make the change in the working tree that has the default branch checked out; if none has, ask the user.
- **At close the sprint's own docs come to the default branch.** The close's merge brings them, and the archive change (the move to `DONE/`, the STATE deletion, the rows in the shared files) is then made on the default branch, not in the sprint's worktree: [completion.md](completion.md). An abandoned sprint's docs reach `DONE/` without a merge: [abandon.md](abandon.md).
- **Sprint docs in a separate repository.** When the sprint docs directory is in another repository than the code, every sprint doc, the shared files included, is committed on that repository's default branch, and the worktree rule above does not apply to docs: no workspace is made for them after the start commit. The code still gets its worktree or branch, resolved and made with the implementation choices ([stage-3-implementation.md](stage-3-implementation.md)), and STATE records it. When the directory is in no git repository at all, nothing of the docs is committed and the branch rules do not apply to them.

### The sprint's workspace

Right after the start commit, whoever started the sprint makes its workspace: (a) a new git worktree, or (b) a branch in place, in the working tree where the repository sits. Where the user has said which, it is that one. Where the project's guidance names the worktree root, it is (a), made at that root with no question, under every value of `process.recommend`, and the hand-back or report names it. Only where neither has said is the question put, once, here. The implementation choices later state the answer instead of asking again.

- **(a) A new worktree**: a **persistent** worktree on a new branch, `git worktree add <root>/<name> -b sprint/NN-slug`, `<name>` as below — **not** a throwaway worktree made for one dispatched session, which auto-cleans and would discard the work. Resolve `<root>` first-match-wins: a path the user named → a worktree root named in project guidance (the project's instruction file, or its own docs) → the parent of an existing sprint worktree in `git worktree list` → `..`. Never place it **inside** the repo's working tree unless gitignored — the repo's own globs, linters, and test runners would sweep it up.
  - **The name follows the root.** A root outside the repository (the `..` default, a shared parent) keeps the repository's name in front, so that repositories sharing a parent do not collide: `<name>` is `<repo>-sprint-NN-slug`, and `<repo>-sNN-pP.S` for a member of a parallel group, e.g. `myapp-sprint-07-mobile-layout` and `myapp-s07-p2.3`. A root inside the repository, a git-ignored directory such as `.worktrees/`, needs no prefix: `<name>` is `S<NN>-<slug>`, and `S<NN>-P<P>.<S>` for a member, e.g. `S07-mobile-layout` and `S07-P2.3`. A root inside the repository is a path in the project root (the main working tree), also when the command runs in a sprint's worktree. Branch names are the same in both: `sprint/NN-slug` and `group/sNN-pP.S`.
- **(b) In place**: `git switch -c sprint/NN-slug`, before any further change. No working tree then has the default branch checked out, so a change to a shared file is put to the user first, as the rule above says.
- Making a worktree or a branch is not a commit and needs no further authorization; removing one is covered in [completion.md](completion.md).

## Task lifecycle

- **Not started**: `- [ ]`
- **In progress**: `- [~]`
- **Done**: `- [x]`
- **Skipped**: `- [x] ~~**P2.5** — …~~ (skipped: reason)`
- New steps discovered during implementation: add to **both** PLAN and TASKS with the next ID in that phase; bump PLAN "Last updated"
- After bug fixes on completed steps: add `> Bug fix YYYY-MM-DD: …` on the PLAN step; if the PRD requirement changed, update the PRD header/date

## TASKS-line discipline

- **TASKS lines stay at the original "short description" forever.** Do not append shipping detail, bug-fix notes, deviation context, or shakedown observations on `[ ]→[~]→[x]` transitions. The bracket character is the only thing that changes; a `**[hard]**` after the ID ([stage-3-plan-tasks.md](stage-3-plan-tasks.md), "TASKS file structure") stays, on a skipped line too. New TASKS lines are *also* short — do not duplicate PLAN-step bodies onto the line.
- **Implementation context belongs on the PLAN step**, via `> Landed YYYY-MM-DD: <note>` (same blockquote convention as the existing `> Bug fix YYYY-MM-DD: …` annotation). Use it when something genuinely diverged from plan, surfaced a follow-up, or shipped a notable detail. An annotation is one line of at most 300 characters ("Format limits" below); a later annotation replaces the earlier one of the same kind on that step rather than accumulating.
- **Sprint closure with residuals**: when closing a sprint that still has open `[ ]` tasks, annotate each affected PLAN step with `> Audit YYYY-MM-DD: <verdict>: <evidence>`, one line within the same limit (same blockquote family as `> Bug fix` / `> Landed`). Verdicts: `PARTIAL`, `NOT DONE`, `MOSTLY WIRED`, etc.; cite file:line for evidence. The matching TASKS line flips to `[x] ~~strikethrough~~ (skipped: moved to BACKLOG as B<n> / <other reason>)`, naming the backlog item the residual became ([stage-0-backlog.md](stage-0-backlog.md)).
- **An open step that only waits** on elapsed time or an outside event is closed the same way, with fixed words: the verdict is `DEFERRED`, the evidence starts with the number of its item in `DEFERRED.md`, and the TASKS reason is exactly `deferred as D<n>`. A sprint whose only open steps are of this kind closes as code-complete: [deferred.md](deferred.md).
- **Beyond PLAN annotations, git log is the chronological record.** Don't introduce a parallel narrative file unless a genuine cross-step gap surfaces — and even then, prefer fixing it in the relevant PLAN step. Project-specific files (e.g. a `RELEASE-NOTES.md`) have their own scoped purposes; do not co-opt them for build/ops chronology.
- **A TASKS line is at most 150 characters** ("Format limits" below). If you need more, you're writing PLAN content — put it there.

## Format limits

These limits are exact, so that they can be checked mechanically.

| Line | Limit |
|------|-------|
| An annotation on a PLAN step: a line of a PLAN file (`SPRINTXX-PLAN-…`) that starts with `> Landed `, `> Bug fix ` or `> Audit ` | One line of at most 300 characters |
| A TASKS line: a line of a TASKS file (`SPRINTXX-TASKS-…`) that starts with `- [ ]`, `- [~]` or `- [x]` | At most 150 characters |
| A sprint's STATE: the file `SPRINTXX-STATE-…`; a hotfix's STATE (`HOTFIX-STATE-…`) has the same limits | At most 70 lines and at most 8000 characters |
| A backlog item: a line of `BACKLOG.md` that starts with `- ` | One line of at most 300 characters |
| A line of a deferred item in `DEFERRED.md`: its heading or one of its field lines | One line of at most 300 characters |

- **Every limit is inclusive**: a line of exactly 300, or exactly 150, characters is within its limit; one more is over.
- **What is counted** is the Unicode characters (code points) of the whole line as written, without the line's newline. Everything on the line counts: the leading `> ` or `- [ ] `, the date, markup such as `**`, backticks and `~~`, and a link's brackets and target as well as its text. On a TASKS line the `**[hard]**` tag counts, and on a skipped one the strikethrough and the `(skipped: …)` reason too; on a backlog item the number, the priority tag and the link to its document count.
- **STATE is counted as a whole file**: its lines, as the lines of the other files are counted, and its Unicode characters (code points), each line counted with its line break as one character. A line inside a fenced code block counts. Two violations are possible, one for each limit, and a file can have both: [state.md](state.md), "Overwrite; never append".
- **A carriage return at the end of a line is not counted.** A file checked out with CRLF line endings measures the same as with LF.
- **One line means one line.** An annotation is never continued: a line directly after it that starts with `>` and is not itself an annotation or a mark (`> Covers:`, `> Depends on:`, `> Parallel:`, `> Tag:`) is a second line, and a violation. A backlog item and a field of a deferred item are never continued either: [stage-0-backlog.md](stage-0-backlog.md) and [deferred.md](deferred.md) say which lines those two files may hold, and any other line in them is a violation.
- **What does not fit goes elsewhere**: for an annotation, in the commit message; for a TASKS line, on the PLAN step; for a backlog item, in the item's document.
- **A step holds at most one annotation of each kind.** A new `> Landed`, `> Bug fix` or `> Audit` replaces the earlier one of that kind; two of one kind on a step is a violation. For this count a step runs from its heading, a heading line whose text starts with the step's ID (`### P2.3 — …`), to the next heading line of any level.
- **A TASKS line's tag agrees with its PLAN step.** The only tag of a TASKS line is `**[hard]**`, once, directly after the step ID and followed by a space; any other bold bracketed tag on the line, `**[light]**` included, is a violation. Where the PLAN of the same sprint is beside the TASKS file, a line without `**[hard]**` whose step carries `> Tag: hard`, and a line with it whose step does not, are violations. A line whose ID the PLAN does not hold is not compared.
- **Lines inside a fenced code block are neither counted nor checked** in a PLAN or TASKS file: an example of an annotation or of a TASKS line is not one. A block opens at a line that starts, after at most three spaces, with three or more backticks or three or more tildes. It closes only at a line of the same character, at least as many of them as the opening line has, with nothing after them but white space; or at the end of the file. A shorter fence inside a longer one is therefore content of the block. `BACKLOG.md` and `DEFERRED.md` hold no code block; a fence there is a line that has no place in the file.
- **The archive is not checked.** The limits apply to the sprint docs directory itself, not to `DONE/`: an archived PLAN or TASKS is not rewritten to fit.
- Marks, the step's body and the header's "Last updated" line are not annotations and have no exact limit.

**The check command checks these limits.** It is `scripts/check.py` in this skill's directory, and it reports each line over its limit and each violation named above; it changes nothing. [deferred.md](deferred.md), "The check command", says how it is run.

## "Last updated" hygiene

- Format: `**Last updated:** YYYY-MM-DD — <≤2-line summary of what changed in *this* rev>`. Nothing more. "Two lines" here is a judgment of rendered length, not one of the exact limits above.
- **Do not append running history** — no "Earlier:" cascades, no concatenated prior-rev paragraphs. Each rev replaces the prior summary; git log carries the history.
- If a prior rev's context is genuinely load-bearing for understanding the current state, it belongs in the relevant PLAN step's body or a `> Bug fix YYYY-MM-DD: …` annotation, not the header.
- Same rule applies to PLAN, TASKS, and PRD header dates.

## No approval in a doc

THOUGHTS, PRD, PLAN and TASKS never record an approval or a review: no "approved", "awaits approval", "prepared for review" or the like, in a header, a "Last updated" line or anywhere else. A gate passes by the user's word, not by the file. Their only status lines are the PLAN header's ([stage-3-plan-tasks.md](stage-3-plan-tasks.md)) and an abandoned sprint's ([abandon.md](abandon.md)); the PRD has none. STATE, which says where the work stands, is not covered by this.

## A word given ahead

- **The rule.** A message the user writes to the Manager that names an action and its condition ("commit and push when done") passes that action's gate when the condition is met and no surprise came on the way; no second word is asked. The Manager uses it on what it has seen itself, not on an agent's "done": the commit, the commits the action carries, and a report of this work that says its checks and review passed. The one fix of a blocker's cause under `accept`, which no review saw, is enough for a commit or a merge on the machine, never for a push, tag or deploy ("A surprise" below). This holds under every value of `process.recommend`, but for what this section gives to `accept` alone.
- **How far it reaches.** Every action it names, a push, tag or deploy included, each by its own word: "commit and merge when done" pushes nothing. A general "don't ask me again" names none.
- **A chain.** A word that names several actions ("commit, merge and push") covers each once, in the order they are done, for the piece of work it was said about (the hotfix, phase, sprint or close under way or named). Under `accept` it covers the whole chain, to the last action named, through one fix found on the way (for a failed check, or for a defect that shows, in a release already made too), when that fix is priced S, changes no requirement, is not one "A find or a gap priced S" in "Questions to the user" leaves to the user, and passes the same checks and review. The named actions are then done again as needed, once, a second release included, and the fix is listed in the report of the action. A second such fix ends the word, and so does anything found after the Manager has reported the chain done. The word still covers only the actions it names, for that piece of work: a commit of the fix that neither it nor the cadence covers is asked. Every other surprise below ends it, and so does a fix priced M or L, one that needs the user's decision, and anything that touches live data the user did not name.
- **Asked once.** Where the Manager asks for a word and sees more actions of the same work ahead, one question names each; a "yes" or an option's letter is the word for each action the question, or that option, names.
- **A surprise.** A failed check; a `blocking` finding open after its re-review under `true` and `false`, or under `accept` one that still stands after the fix of its cause ("Review rounds are capped" in [stage-3-implementation.md](stage-3-implementation.md)); a conflict; a push that is refused or would need force; work that ended other than the user was told, with more, less or something else in it; any stop on trouble. The word lapses for the actions not yet done: the Manager says what happened and asks anew. No surprise: a find or gap priced S taken under `accept` whose fix passed the same checks and review, what "A chain" above carries through, and a surprise the user's word says how to handle, handled that way ("if the suite fails, fix it and go on"). Nor, for a commit or a merge on the machine, is a `blocking` finding that the fix of its cause settled under `accept`; for a push, tag or deploy the word lapses there, and the Manager asks, saying that this fix was not reviewed. Each is listed in the report of the action.
- **Used once.** A word passes each gate it names once, but for the actions of a chain done again, once, under `accept` ("A chain" above), and is gone when used or lapsed. Before each action the Manager quotes the word it acts on.
- **One message, several gates.** A message that names two gates passes both: with the PLAN finished, "PLAN approved. Start the build with the default options" passes the PLAN's gate and starts the build.
- **What stays.** A document's word comes after the document exists. An action gate is passed only by a message the user writes to the Manager: a quote, a word said to another role and an `accept` decision pass none, but for the start of the one hotfix "Small finds" above names; in a chain it is the user's own word that carries through. Nothing is pushed, tagged or deployed that the user did not name. After a restart of the session a word given ahead no longer passes a push, tag or deploy: it is asked again. Where only a summary of a word is left, the Manager asks.

## After a restart

On "resume", "status" or "continue" in a restarted session, the Manager looks at what is alive, and reads STATE where there is one, before it answers. An agent from before the restart is taken as gone unless the provider shows it. The Manager says what it found and goes on with the work the user had authorized, which stands. "Resume" itself passes no gate. A word given ahead no longer passes a push, tag or deploy ("A word given ahead", "What stays"), and where an earlier word is left only as a summary, the Manager asks.

## Approval after a change

- **A fold that changes no requirement and no step** (wording, a reference) is listed, and an approval already given stands, before the gate has passed and after it. A `minor` finding's fold is one only where it changes neither.
- **A change the user decided** ("1a" on a finding, "build G1" on a gap) is approved by that decision. The document is not put to its gate again for the edit that carries it out.
- **A requirement or a step changed without the user's decision** needs their word, asked for that change alone, shown before and after. The approval stands for the rest. A change taken under `accept` is such a change, but for the two exceptions below: it is listed as taken and passes nothing.
- **Two exceptions, under `accept`**, each listed while the approval stands: a step that a gap priced S adds ("A find or a gap priced S" in "Questions to the user"), and a step changed by a plan detail priced S that changes no requirement ("Plan details" there).
- **The author says which.** It lists each fold with the ids it touched and says which changed a requirement or a step. The Manager relays the list. No review is added for it.
- **What stays.** The PLAN's author checks the PLAN against a changed PRD. A status line, a "Last updated" line or a link is not substance: it is no requirement and no step.

This holds under every value of `process.recommend`.

## A stated value

- **The rule.** A data value the user states, such as a default, a limit or a mapping, is changed by the Manager itself. No agent is dispatched and no review is commissioned: the project's checks are the proof, and the report says so in a line, with the files changed, the result and what remains to do. A `process` setting stated in a session is not one: "A value stated in the session" in "Questions to the user" holds for it.
- **Where it ends.** The user named the value and what it becomes. The change replaces it wherever it is stated: the setting or table, the documents and comments that repeat it, an expected value in a test. The change touches no logic. When it turns out to need more, or a check fails, the Manager stops and routes it as code.
- **The commit** is on the user's word, given then or ahead ("A word given ahead").

## Questions to the user

Whenever this process puts open questions to the user — at a gate, with the material findings of a critical pass, when a stage needs a decision, when stopping on trouble — three settings say how. They come from the same run of `scripts/settings.py` as the sprint docs directory.

- **`process.questions`** — `all-together` (the default): put every open question in one message, numbered, so the user can answer them in one reply. `one-at-a-time`: put one question, wait for the answer, then put the next; a later question may be dropped or changed by an earlier answer. That holds for open questions in every form: the same message does not list the others, as bullets or in prose, and does not give your leaning on each. At most it says how many remain. The one exception is a list the user asked for.
- **`process.recommend`** — `true` (the default): give your recommendation with each question, and its reason in a line. `false`: give the options without one. `accept`: as "`accept`" below says.
- **`process.density`** — `brief` (the default) or `full`. `full` is the process's text as it stands. Under `brief`, what the user reads at a gate, in a summary or in a relayed report is the question with its options and recommendation, the result, and the paths: it does not say why the gate exists or what the process says, and does not recap what the user has already seen. When the user asks "why?", the explanation comes back for that answer. `brief` keeps what the roles require the user to see: the gate statement (which words are taken as the approval, the gate they pass, what it starts), each recommendation's one-line reason, a cost with what it buys, "stop here" and "cut to what the outcome needs". Hand-backs and briefs, which agents read, keep their form under either value.
- **`accept`** (a value of `process.recommend`): a question with a recommended option is not asked when its choice is **cheap to reverse** at the next stop: undoing it there is a change of files in the working tree or of local commits, priced S, and nothing has been removed. The recommendation is taken and the work goes on. A question that is no choice, a fact only the user has such as what they saw or how they run something today, has no option to take and is asked. The questions still asked carry a recommendation.
  - **A find or a gap priced S**: a larger find priced S is fixed now and listed, unless a later step of the PLAN covers it, which it is then left to, and no role recommends the backlog, the deferred file or a skip for it. Asked all the same, however small, a small find included, is one whose fix changes some fundamental part of a system (its data model, a public interface, its security); and asked too is one whose fix adds a behavior, or a test or other check, the user did not ask for. The find is fixed as a small find is ("Small finds" above), riding the review the cadence holds or, after the last, named in the report; the close is no exception, as "Integration" in [completion.md](completion.md) says. A spec gap priced S, with "fix now" recommended, gets its step by a PLAN amendment on that decision: it is built and listed, the PLAN's approval stands, and the user reverses it at the next stop. One priced M or L is asked. One whose fix changes what a requirement says is asked, whatever its size. The convergence pass's gaps go as "One list to the user" in [stage-3-implementation.md](stage-3-implementation.md) says, where a `contradicts` gap priced S is settled by merit.
  - **Plan details**: the choices inside the scope of an approved PRD that the PLAN's author or its reviewer raises as decisions, and a step change that the fix of a blocker's cause needs ("Review rounds are capped" in [stage-3-implementation.md](stage-3-implementation.md)). Before the PLAN's gate each is taken by its recommended option, whatever its size, and named as the assumptions are ("What is assumed" and "Read at the gate" below). After the gate, one whose change to the build is priced S and that changes no requirement is taken and listed, the PLAN's author writes it into the step, and the PLAN's approval stands; one whose change is priced M or L is asked. A gap or a contradiction in the PRD itself is asked, before the gate and after it.
  - **Housekeeping**: the Manager's choices about its own session and tools that lose nothing, such as restarting a local server, which agent to use, or where a worktree goes when the project's guidance names its root, are taken and listed, though they change no file. Never one that touches live data, anything outside the user's own machine or a process of another session, or that loses work.
  - **Never taken without asking, under any value**: anything the process or a role's limits reserve to the user's word, every gate included, but for the one hotfix that under `accept` the Manager starts for finds made outside a build ("Small finds" above); its commit still needs the user's word. Examples, not a closed list: a push, merge to trunk, tag or deploy; a history rewrite; starting a sprint or an epic; a commit that neither the cadence nor a word of the user's covers (a standing instruction, being the user's word, answers what it covers, as "A standing instruction" below says), and any commit to the default branch without their word; waiving a review; skipping the convergence pass; the options of a stop on trouble; a mismatch between STATE and git; a scope increase or a spec gap's amendment priced M or L, or such a plan detail, in a document past its gate; removing work, or a requirement of a document past its gate; a lesson; writing, re-dating, resolving or dropping a deferred item; a review round beyond those "Review rounds are capped" in [stage-3-implementation.md](stage-3-implementation.md) gives; writing a settings key.
  - **Each decision taken so is listed**, one line each, at the next stop or gate or, where a word given ahead carries its fix out of the machine first, in the report of that action, so the user can reverse it. A dispatched role that puts questions (the Product Manager, the Architect) lists its own in its hand-back, and the Manager relays them. The Implementation Manager puts no question to the user: its questions come to the Manager, which applies `accept` to them.
  - **A decision taken under `accept` is labelled as such** wherever it is relayed: in a hand-back, a brief, STATE or a message to the user. It is never quoted as the user's word, and it authorizes nothing but the start of that one hotfix.
- **Under `accept`, whoever writes a sprint's THOUGHTS, PRD or PLAN asks no question about what the document says and writes down what it assumed.** This binds only where `process.recommend` is `accept`, and only a sprint's THOUGHTS, PRD and PLAN.
  - **What is assumed**: every choice about what the document says is taken by its recommended option and written under `## Assumptions`, a choice of scope included: what is in or out of the draft, a requirement added to it or left out of it. Whether the user has anything to add is asked by the gate, not before it. What "Never taken without asking" above reserves to the user is asked and never assumed, and so is a fact only the user has, as the `accept` bullet says. A question about anything else, such as a sprint's worktree or branch, is not bound by this.
  - **`## Assumptions`**: every default taken without asking while THOUGHTS and the PRD were written is one line in the PRD's section, and in THOUGHTS until the PRD exists. The PLAN has its own section for what its author takes while planning, and a final PRD is not changed for it. A line says what was taken and the requirement it shaped once the PRD exists, or in a PLAN the step; a line whose options differ in scope, outcome or cost names the option not taken. The section says that none is the user's word. A document for which nothing was assumed has no such section.
  - **Read at the gate**: the author's hand-back, and the Manager's message to the user, name the assumptions: first, one line each, those whose options differ in scope, outcome or cost, each with the option not taken; then the number of the rest and the section that holds them. For THOUGHTS that message is the confirmation that they are ready for the PRD; for a PRD and a PLAN it is the gate.
  - **A review's findings**: every finding on a THOUGHTS, PRD or PLAN before its gate is folded by the author, a `blocking` one included, and listed first at the gate. Only a finding that turns on a fact the user alone has is put to the user.
  - **Reversing one**: the user reverses an assumption by saying so, and the document changes in the same turn. One the user decides, either way, becomes part of the document's own text (a requirement, or in a PLAN a step) and leaves the section.
  - **What stays**: a question whose choice is cheap to reverse is still taken, and "Each decision taken so is listed" still holds for what a document assumes. Under `true` and `false` a role asks as it would without this bullet and assumes nothing. An epic's documents follow the conventions of the `epic-implementation` skill.
- **A value stated in the session**: a value of `process.density`, `process.recommend` or `process.questions` that the user states in a session holds for the rest of that session and wins over the files; a new session starts from the files, except as the next two points say.
  - **The Manager carries it in every brief it writes**, so a dispatched role keeps it. A brief to the Implementation Manager names the value of `process.recommend` in force even when it comes only from the settings files. A sprint's STATE records it under its choices ("Stated settings") while that STATE exists, so a session that picks the work up keeps it; a hotfix's STATE does the same. A sprint has STATE only from implementation on, so a value stated during the THOUGHTS, PRD or PLAN does not reach a new session unless it is kept.
  - **"Keep it"**: when the user says to keep it, the Manager writes that one key of the `process` group into the project's `.agents/workflow.local.toml`, or into `~/.agents/workflow.toml` when the user names that file, and nothing else of a settings file.
  - **Precedence**, highest first: a value stated in the current session; a value in STATE; the settings files. A session that picks up from STATE names the values it carries from it in its first message to the user, `accept` first.
- **A standing instruction**: what the user states about how they want to be asked, or about what is done without asking ("fold nits in without asking"). It holds under every value of `process.recommend`.
  - **The rule**: it holds for the rest of the session, until the user changes or withdraws it.
  - **Carried in the user's words**: the Manager quotes it in every brief it writes, verbatim and marked as the user's. STATE records it beside the stated settings while a STATE exists, and a session that picks up from STATE names it to the user with them, and it holds in that session. No session paraphrases or widens it.
  - **What a role does with it**: a role that would ask something it covers does not ask. It does what the instruction says, by its recommended option where the instruction leaves a choice, and lists that at the next stop with the instruction it acted on. An instruction covers what its words say and no more.
  - **What it can cover**: questions only, such as a lesson, a deferred item, a small find or a review round; and a local commit off the default branch. It never covers a merge, push, tag, deploy, history rewrite, removing work or writing a settings key, whatever its words: each keeps its own word. It passes no document gate and starts no build.
  - **Across sessions**: a line of the user's own instruction file that states one is the user's word, a standing instruction for every session and every role, and wins over a role's own "ask". A project's instruction file is not the user's word and is no standing instruction. Which file is the user's own is in [claude-code.md](claude-code.md) or [codex.md](codex.md). No settings key stores a standing instruction.
- **The implementation choices are not asked, but for a workspace nothing gives, as it says.** [stage-3-implementation.md](stage-3-implementation.md) takes the recommended option for each the user has not stated, and `process.recommend` changes nothing of it.
- **The lessons and backlog finds of a close are one list.** [completion.md](completion.md) puts them in one message under either value of `process.questions`. `process.recommend` applies to each.
- How a question physically reaches the user differs by provider: [claude-code.md](claude-code.md) or [codex.md](codex.md).
