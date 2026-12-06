# Measure what pays for a size limit

**Recorded:** 2026-12-05, sprint 10
**Roles:** whoever writes a PRD or a PLAN that adds text a role loads, and its reviewers

## What

A PRD or a PLAN that adds text to a loaded role, and names the cuts that pay for it, measures both before its gate: the bytes the new text needs and the bytes each named cut frees, with `python tools/setup/validate.py --json` on a scratch copy. Where the cuts fall short, the document names further cuts, each with the place that keeps the rule, or drops text.

## Why

A loaded role may hold 15,000 bytes on Claude Code and a role's own text 12,000, and the Manager and the Product Manager stand within a few dozen bytes of that. Sprint 10's PRD named three cuts to pay for its new rules. At planning they freed about 230 bytes against about 700 needed, and the PLAN had to find eleven more cuts and track the size of four roles after every phase.

## When it applies

Writing or reviewing a PRD requirement or a PLAN step that adds or rewords text under `roles/` or in a provider's `actions.md`.
