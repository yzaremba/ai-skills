# Edit every copy of a file or a rule

**Recorded:** 2026-12-05, sprint 10 (first recorded 2026-10-29, after sprint 03)
**Roles:** the Coder, the reviewers, and whoever writes a PLAN step that edits a file or a rule stated in several places

## What

A step that edits a file kept byte-identical in several places (the `scripts/settings.py` launchers of the skills, for one) searches the repository for every copy and edits them all; it does not trust the step's file list.

The same holds for a rule that several texts state in their own words. A step that changes a rule, or gives it an exception, in one text names every other text that states it: the shared role parts under `roles/_shared/`, the role files, each skill's `SKILL.md` and conventions, `docs/agent-roles-framework.md`, `README.md` and the slides. Search by a phrase of the rule, not by the file list.

## Why

Sprint 03's P2.1 named two of the three `settings.py` launchers. The third, in `project-memory/scripts/`, was found only because `validate` refuses launchers that differ ("launcher-identical"). Each skill carries its own copy because a skill reaches no path outside its own directory.

In sprint 10 the reviews of phases 1, 2 and 3 each found a copy of a reworded rule that the step had missed: the exception for a small gap's step given to `gates.md` and not to `gates-owning.md` or `SKILL.md`, a push rule left on a slide, and more in the framework doc. No check compares these copies, so only a search finds them.

## When it applies

Writing, carrying out or reviewing a step that changes `settings.py` or any other file that `validate` or a test keeps identical across units, or that changes the wording of a gate, a limit or any other rule of the roles and the process skills.
