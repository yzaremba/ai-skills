---
name: usage-cost
description: Show Claude Code usage + list-price cost across all sessions over a window (default last 24h). Aggregates the local JSONL session logs under ~/.claude/projects/ and prints a per-day bar chart, per-project totals, top-N sessions by cost, and token totals. Use when the user asks about Claude usage, cost, burn, billing, /usage, or "what did I spend on Claude". Args parsed as "[N]" or "[Nd]" (days; fractional ok), with word forms "today / week / month", and optional flags "top=N", "no-per-day", "no-top".
license: Apache-2.0
compatibility: claude-code (reads Claude Code's own session logs)
---

# Usage Cost

This skill is for Claude Code only: it reads Claude Code's own session logs.

Aggregates Claude Code session usage from `~/.claude/projects/**/*.jsonl` and surfaces totals + breakdowns over a configurable window. Cost is **public-API list price** — on Claude Pro / Max plans the real billing is the flat subscription, so these numbers are **relative-burn**, not an invoice preview.

## Location

- Python script: `scripts/usage_cost.py` in this skill's directory (Python stdlib only — no pip deps).

## How to invoke

From the skill directory:

```
python3 scripts/usage_cost.py [--days N] [--top N] [--no-per-day] [--no-top]
```

Or by absolute path (useful when wired into an agent slash command):

```
python3 <path-to-skill>/scripts/usage_cost.py [--days N] [...]
```

Defaults: `--days 1 --top 15` (last 24h, top 15 sessions by cost).

## Parsing the user's args

Take whatever the user typed after the skill name and map it:

- Bare number → `--days N` (e.g. `7` → `--days 7`, `0.5` → `--days 0.5`)
- `Nd` / `N day` / `N days` → `--days N`
- `Nh` / `Nhr` / `N hour` / `N hours` → `--days N/24`
- `24h` / `today` / `1d` → `--days 1`
- `week` → `--days 7`
- `month` → `--days 30`
- `top=N` or `--top N` → `--top N`
- `no-per-day` / `nopd` → `--no-per-day` (omits the daily bar chart)
- `no-top` → `--no-top` (omits the top-sessions table)

If args are empty, run with defaults. If args are ambiguous, ask the user.

## After running

The script prints six sections: window header, per-day breakdown (with bar chart), per-project totals, top-N sessions, token totals, and a pricing-reference footer.

Surface the raw output to the user verbatim (inside a fenced code block), then add 2–3 lines of interpretation if anything stands out:

- A single day or session that's a meaningful outlier
- Cache-read savings (cache_read tokens × (the model's input price − its cache-read price), e.g. $3.80/M on Opus 5.5 and 5.6 = list-price avoided vs uncached input)
- An unusual project consuming meaningful share

Do **not** invent context about what specific sessions did — session IDs are opaque without reading the JSONLs. If the user asks "what was session X about", read the first few lines of the matching `~/.claude/projects/*/X*.jsonl` to surface the first user prompt.

## Accounting

- **One response, counted once**: Claude Code writes a response on several log lines, each with the whole response's usage. The script keeps one line per `message.id`, the one with the latest timestamp, and the message counts are of distinct messages. If the same response is in more than one file with the same timestamp, one session gets it: a main session before a subagent, then the first by path. A line without an id counts on its own.
- **Strict in-window**: only assistant messages whose timestamp falls inside the window contribute to per-day, per-project, and per-session totals. A long-running session that started before the window is included with only its in-window portion.
- **Side effect**: "start UTC" in the top-sessions table is the **first in-window** message timestamp, not the session's true birth time. The alternative was inflated totals from pre-window activity.
- **Subagent JSONLs** under `**/subagents/` are included via `rglob` — they're real billable token use. Each subagent's log is a session of its own in the counts and the table.

## Pricing reference

USD per 1M tokens ([Anthropic public API list](https://platform.claude.com/docs/en/about-claude/pricing), as of 2026-12-22):

| Model | Input | Output | Cache read | Cache write 5m | Cache write 1h |
|---|---:|---:|---:|---:|---:|
| Fable 5.2                           | $8.00  | $40.00 | $0.20  | $10.00 | $16.00 |
| Fable 5.1                           | $10.00 | $50.00 | $0.25  | $12.50 | $20.00 |
| Fable 5                             | $10.00 | $50.00 | $1.00  | $12.50 | $20.00 |
| Opus 5.5, 5.6                       | $4.00  | $20.00 | $0.20  | $5.00  | $8.00  |
| Opus 4.5 to 4.8, 5                  | $5.00  | $25.00 | $0.50  | $6.25  | $10.00 |
| Opus 4, 4.1                         | $15.00 | $75.00 | $1.50  | $18.75 | $30.00 |
| Sonnet 5.5, 5.6                     | $2.00  | $10.00 | $0.10  | $2.50  | $4.00  |
| Sonnet 5                            | $2.00  | $10.00 | $0.20  | $2.50  | $4.00  |
| Sonnet 4, 4.5, 4.6                  | $3.00  | $15.00 | $0.30  | $3.75  | $6.00  |
| Haiku 5.5, prompt up to 100K tokens | $0.10  | $0.50  | $0.01  | $0.125 | $0.20  |
| Haiku 5.5, prompt over 100K tokens  | $0.50  | $2.50  | $0.05  | $0.625 | $1.00  |
| Haiku 4, 4.5                        | $1.00  | $5.00  | $0.10  | $1.25  | $2.00  |

Haiku 5.5 is priced per request by its prompt length, cache reads and writes included. The page does not list Haiku 4; it keeps the Haiku 4.5 rates. A model id not in the script's table is priced at the most expensive known rates ($15/$75), and a NOTE in the output lists it; Claude Code's own zero-token `<synthetic>` messages are left out of that note.

Edit the `PRICING` table (and `LONG_PROMPT_PRICING`, for a model priced by prompt length) in `scripts/usage_cost.py` when rates change or when adding models, and the table above with it.

## When *not* to use

- The user opened `/usage` (built-in settings panel in some clients) — that's a different command. Only run this skill if they explicitly ask for the data, or `/usage` left them wanting more detail.
- The user wants **real-money billing** — direct them to the Anthropic Console (`console.anthropic.com`) for invoiced usage.
