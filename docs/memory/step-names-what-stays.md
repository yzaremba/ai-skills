# A step that rewrites text or loosens a check names what stays

**Recorded:** 2026-12-02, sprint 09
**Roles:** the Architect (writing the step), the Coder (doing it), the Code Reviewer (checking it)

## What

A PLAN step that rewrites an existing passage names the sentences or clauses that must stay. A step that loosens a check names each report that stays, and asks for a test of each in its plainest form, not only in the form the step is about.

## Why

Sprint 09 met both. P5.1 rewrote a bullet of the convergence section and dropped two clauses nobody meant to remove; only the phase review caught it, as blocking. P3.3 loosened the check command's link rule, and the suite stayed green while a plain, slash-less `SPRINT83-x` link crashed the whole command. A rewrite or a loosening reads as complete when the new part is right; what it silently removes shows only in a test or a review that looks for it (`SPRINT09-PLAN-sprint-directories.md`, P3.3 and P5.4's notes).

## When it applies

Writing or doing a PLAN step that rewrites a passage of process or role text, or that narrows what a check reports.
