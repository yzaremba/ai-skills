# Stage 3 — PLAN and TASKS

Read [conventions.md](conventions.md) before creating the files. This stage starts only after the user has explicitly signalled that the PRD is final enough to proceed. Executing the plan is the second half of this stage: [stage-3-implementation.md](stage-3-implementation.md).

- **Explore the codebase** before writing the plan so steps reference real paths and patterns.
- **Product knowledge.** Where the project has it, read its brief before writing the PLAN, as "Product knowledge" in [conventions.md](conventions.md) says.
- **The design and the user's technical preferences.**
  - The design is the author's, within the user's technical preferences and constraints that the product knowledge holds as `user` entries. An `inferred` one binds nothing; it may back a choice, named as inferred.
  - Where the author finds such a preference costly or wrong for the sprint, the PLAN is written to the preference, and both views go to the user at the gate, each with what it would save over the other: under `accept` as a line of the PLAN's `## Assumptions`, read first there with the questions; under `true` and `false` as a question.
  - The author consults nobody. A choice of the PLAN that turns on the product is a line of `## Assumptions` like any other, or under `true` and `false` a question. Whoever the PLAN comes back to takes those to a consult before the PLAN's review, as "Product knowledge" in [conventions.md](conventions.md) says, and the answers come back to the author, who changes the PLAN where an answer does and writes each basis into its line.
- Create `SPRINTXX-PLAN-<Description>.md` and `SPRINTXX-TASKS-<Description>.md`, in the sprint's directory, in the sprint's worktree or branch, where the PRD was written.
- Cross-link **PRD, PLAN, and TASKS** in each file's header (and link back to THOUGHTS where useful for traceability). These links stay within the sprint's directory; an epic doc, another sprint's doc or any other doc is named by its file name in backticks, never linked ("Links and names" in [conventions.md](conventions.md)). A path into the code is written in backticks, from the project root, never as a link.

## PLAN file structure

- **Header**: title, the `**Process:**` field in the first line under the title (`<the version>`, as "The process version" in [conventions.md](conventions.md) states it), links to THOUGHTS, PRD, TASKS, status, last-updated date. The status line is `**Status:** In progress` from the first draft until the close sets it ([completion.md](completion.md), "Integration", step 1; [abandon.md](abandon.md)); a close that goes back to the build sets it back to `In progress`. No approval is written in it: a gate passes by the user's word, not by the file. A change of status does not bump `Last updated:`.
- **Phases**: one phase per outcome of the PRD, in the PRD's order, and the phase's heading names its outcome, as in `## Phase 2 — O2: notes on a trade`. No phase holds groundwork alone: what several outcomes need is built in the first phase that needs it. The one exception is the convergence phase, headed `## Phase N — Convergence`, the last phase, which a build adds for what follows from its convergence pass; it has no outcome of its own. An outcome is one phase however large; one that is too large for a phase is a question about the PRD, never two phases. A PRD with the `Process:` line, from 3.0 on, is held to outcomes; one without it is not held to them, is not rewritten, and what this file says of phases and their outcomes does not bind its PLAN.
- **Steps**: unique IDs `P<phase>.<step>` where `<phase>` and `<step>` are **integers** (e.g. `P1.1`, `P3.4`). Do **not** use letters or words for `<phase>` (no `PA.1`, `PWATCHDOG.1`) — phases can still be *named* conceptually in the heading (e.g. "Phase 2 — O2: notes on a trade"), but the ID is always numeric.
- **Step content**: what to do, files to touch, snippets or SQL if helpful, edge cases, in about a page or less; size a step to what a fresh Coder finishes in about forty responses (a Coder re-reads its whole context every turn), and split a larger one where the work splits; use `> Depends on: P1.2` when order matters
- **Marks**: `> Covers: <ids>` on every step; `> Parallel: <letter>`, `> Tag: light` and `> Tag: hard`, optional, as "Marks on a step" below says
- **External-contract steps**: cite the primary source and the date it was checked; pin the endpoint or version, auth, transfer or pagination, schema and failure behaviour the step depends on. The step's check says what runs against the provider and what against a fake; a proof program beyond that is not a step.
- **Cross-cutting concerns**: transactions, errors, performance, etc.
- **Assumptions**: what the PLAN's author takes while planning is the PLAN's `## Assumptions` section, as "Questions to the user" in [conventions.md](conventions.md) says; under `accept` that holds too for a decision its review raises, and "Plan details" there says what is asked after the gate. In a PLAN with the `Process:` line, from 3.0 on, when a change of the PRD says otherwise than an assumption of the PLAN, the amendment that follows removes or narrows that line.
- **The shortest path**: the fewest steps that meet the requirements; when a phase's steps are done, its outcome's "Try it" can be done, and so can those of the phases before it. Verification is each step's own check and, at the end, the user using the result: no step builds a harness, controller, ledger or evidence store to verify or record other steps, and a document is a step only when the user asked for the document. A change that removes or narrows a requirement removes or shortens steps and adds none.

## Marks on a step

Every step carries `> Covers:`, and besides it and `> Depends on:` a step may carry three optional marks. Each is a blockquote line of its own, directly under the step's heading. **A step with none of the three is serial and gets a fresh implementer**: it runs alone, in order, with an implementer that has done no other step. How the marks are acted on is in [stage-3-implementation.md](stage-3-implementation.md).

- **`> Covers: <ids>`** — the ids of the PRD requirements the step carries, separated by commas, as the PRD numbers them: `> Covers: R2.1, R2.3`. It is the first of a step's marks, directly under the heading.
  - Each requirement id of the PRD is in at least one step's `> Covers:`, or the PLAN says why not.
  - A step of the convergence phase may cite an outcome id, or the word `unrequested` where it removes work nothing asked for on the user's word. A gap's step names its gap by id and kind (`missing`, `partial`, `contradicts` or `unrequested`) in its body; a step that closes no gap cites its requirement and names neither.
  - Groundwork cites the requirement it serves. A step that would serve none is not written: the PLAN's author puts it to the user.
  - A PLAN without the `Process:` line is from before versions, is not rewritten and is outside the mark whole: none of its steps needs `> Covers:`, one added by an amendment included, and a step that carries it changes nothing for the others. A PLAN with the line, from 3.0 on, carries `> Covers:` on every step.
- **`> Parallel: <letter>`** — one capital letter. Steps of one phase that carry the same letter are a **group** and may run at the same time.
  - A group holds steps of **one phase only**. The same letter in another phase is another group.
  - **At most three** of its steps run at a time. A larger group is allowed; its other steps wait their turn.
  - Marking a group is a **positive claim by the PLAN's author** that its steps touch separate files and do not depend on each other. Make it only after checking both. A missing `Parallel` mark costs speed; a wrong one costs a merge conflict and a step done twice.
- **`> Tag: light`** — the step may share an implementer with the light steps next to it. Such a **light run** is sequential, stays within one phase, holds about five steps at most, and ends at any failure or review finding.
- **`> Tag: hard`** — the step asks for the stronger implementer, which costs several times a standard one, and the reviews and fixes of a hard step cost more again. The PLAN's author decides it while planning, by these tests, and names the one the step meets in its body:
  - **A shared invariant.** The step must keep a rule true across several writers or readers: concurrency, locking, ordering, idempotency, or a recovery, rebuild or correction path.
  - **A contract others build on.** A schema, a file or wire format, a migration or a public interface: a mistake in it is repeated in every later step.
  - **An effect that cannot be undone.** A money path, a deletion, a change of production state.
  - **Not reasons:** size, the number of files, a long test run, an unfamiliar domain with a clear spec, a design the PLAN leaves open, or a document: a step that writes only a document meets no test. A step whose design is left open is unfinished: settle the design in the step's body before the PLAN is final, and tag it only if it then meets a test. A step that meets a test and also touches more than about eight files, or has more than about six behaviours to verify, is split first, and only the part that meets the test is tagged.

How they combine:

- **`> Depends on:` stays the only ordering relation**, and it holds whatever else a step carries. No step of a group depends on another step of the same group, directly or through other steps. A group starts when every dependency of every one of its steps is `[x]`, and a step that depends on a step of a group waits until the whole group has joined.
- **A step carries at most one `Tag`**: `light` or `hard`, never both.
- **A step may carry `Parallel` and a `Tag`.** `Parallel` with `hard`: that step of the group gets the stronger implementer. `Parallel` with `light`: each step of a running group has an implementer of its own, so `light` takes effect only when the group runs serially.
- The marks are in the PLAN. A TASKS line repeats one of them, `hard` ("TASKS file structure" below), and no other. The PLAN is the source: whoever adds or removes a step's `> Tag: hard` changes that step's TASKS line in the same change.

Example, headings and marks only: P2.2 and P2.3 are group A, P2.4 waits for the group, and P2.5 and P2.6 may share one implementer.

```markdown
### P2.2 — Add the `trade_notes` table and its migration

> Covers: R2.1
> Depends on: P2.1
> Parallel: A
> Tag: hard

### P2.3 — Add a notes panel to the trade screen

> Covers: R2.2
> Depends on: P2.1
> Parallel: A

### P2.4 — Load and save notes from the panel

> Covers: R2.3
> Depends on: P2.2, P2.3

### P2.5 — Add the notes strings to both locale files

> Covers: R2.2
> Tag: light

### P2.6 — Document the notes endpoint in the API reference

> Covers: R2.4
> Tag: light
```

## TASKS file structure

- **Header**: title, the `**Process:**` field in the first line under the title (as in the PLAN's header), links to PLAN, PRD, THOUGHTS, last-updated date
- **Grouped by phase**, matching PLAN
- Each line: `- [ ] **P1.1** — short description` (bold ID matches PLAN), at most 150 characters
- A step that carries `> Tag: hard` shows it directly after the ID: `- [ ] **P1.1** **[hard]** — short description`. The tag counts toward the 150 characters. Every other step's line has no tag: `Covers`, `light` and `Parallel` are not shown.

The task lifecycle, TASKS-line discipline, the format limits and "Last updated" hygiene are in [conventions.md](conventions.md). They apply from the first line written here: a new TASKS line is short, and it stays that way.

## Example (PLAN step and TASKS line)

PLAN:

```markdown
### P2.3 — Add `trades_for_position()` to `TradeRepository`

> Covers: R2.1
> Depends on: P2.1

In `src/repositories/trade_repository.py`:
- New method returning trades for a given accountId + symbol, ordered by trade_date ASC

### P2.4 — Add the `position_id` column to `trades` and its migration

> Covers: R2.1
> Depends on: P2.1
> Tag: hard
```

TASKS:

```markdown
- [ ] **P2.3** — Add `trades_for_position()` to `TradeRepository`
- [ ] **P2.4** **[hard]** — Add the `position_id` column to `trades` and its migration
```

After done: `- [x] **P2.3** — …` and `- [x] **P2.4** **[hard]** — …`

Next: [stage-3-implementation.md](stage-3-implementation.md), when the user asks to implement.
