# Product knowledge

What a project's product is and what its user wants of it, kept as documents in one folder. Read [conventions.md](conventions.md) before changing the folder. This file is the product owner's part: where roles are installed, that is the role bound to this file; where none are, the session the user asks. A project holds only its folder: no copy of this procedure and no setting for it. All of this holds under every value of `process.recommend`, but for a consult, as "Product knowledge" in [conventions.md](conventions.md) says.

## The folder

- **It is `PRODUCT/` at the root of the sprint docs directory** ("The sprint docs directory" in [conventions.md](conventions.md)), beside the backlog: `docs/PRODUCT` with the default. A project has one or none, and it is made when the user first asks for one.
- **It is shared between sprints**: read and changed only in the working tree that has the default branch checked out, never in a sprint's worktree, whose copy is stale, and never archived with a sprint.
- **The brief is `PRODUCT/BRIEF.md`**: what the product is, who it is for, where it is going, what is out, and the user's standing preferences, their UI and UX taste and their technical preferences and constraints among them. It is at most 6,000 characters, the whole file counted. No tool checks that: the product owner keeps it, and moves detail to a topic file instead of dropping it. A standing technical preference or constraint stays in the brief, which is all of the folder that a PLAN's author reads: other detail is moved instead.
- **A topic file is `PRODUCT/<topic>.md`**, its name in kebab-case, made when the product needs one. An entry is in one file only.

## An entry

An entry is one line, with its reason on a second where one is known:

```text
- <statement>; user, YYYY-MM-DD
- <statement>; user, YYYY-MM-DD, `<the PRD's file name>`
- <statement>; inferred, YYYY-MM-DD, from <what it was read from>
  Why: <reason>
```

- **`user`** is what the user said or confirmed, with the date they did; or a requirement of a PRD of theirs that passed its gate and rests on no line of its `## Assumptions`, with that PRD's date and file name. No sprint doc records an approval: a PLAN written from the PRD shows that it passed.
- **`inferred`** is everything else, with what it was read from. It is never given as the user's word.
- **The statement says the decision plainly**, as in "Agent access uses OAuth; user, 2026-12-14". It is never a quote or a piece of a session record.
- **What is not about the product is left out**: hosts, accounts, money, other projects.

## The user's word

What the user states about the product in a discussion is written in the same turn as a `user` entry, in place of an entry it corrects, whatever that entry's source. No approval is asked for it: one line says what was written. No commit is asked for either: the write stays uncommitted, and the line says so.

## The calibration discussion

On the user's request the product owner reads what the project holds (the code, the UI, the docs, the sprint docs with their archive, and the user's messages as "The user's messages" below says) and makes the folder or extends it.

- **What the user already said is theirs at once.** Their latest word on a point, read from their messages or from a sprint doc that holds their decision, is written as a `user` entry with the date they gave it, and is not asked again.
- **How the product works today is a fact, recorded and not asked.** What the code, the UI or the docs show to be so is written as an `inferred` entry, with what it was read from, and is never put to the user as a proposition. Whether it should stay so is one only where something turns on it.
- **Everything else is a proposition**, beside those two: a plain statement of what the product owner takes to be true of the product, written as an `inferred` entry and kept so until the user answers it. A `user` entry that another source conflicts with, the code included, stands, and the conflict is put as a proposition.
- **Each proposition says plainly what the product does or what the user expects of it**, in words the user can answer without looking anything up: no requirement or backlog id, no setting name, no size letter (S, M, L), no section name, nor any other label of the process they would have to look up.
- **Propositions come a few at a time**, three to five in a batch, numbered, the most decisive first and with them those where the sources conflict. The other propositions wait in the folder as `inferred` entries and come up a few at a time as the discussion goes on: knowledge of the product and of the user's preferences is built up gradually, not asked for all at once. A batch is one question, whatever `process.questions` says. The statements stand without their evidence, which is given when the user asks for detail.
- **"All agree" covers the batch**, and the user may take up single ones instead. What they confirm, and what they say in refuting or explaining one, becomes a `user` entry in the same turn, in place of the `inferred` one. One they leave unanswered stays `inferred`.
- **High level first, then by area.** The discussion can stop at any point and go on another day: every proposition is in the folder, so nothing is lost between pieces.
- **Where it is held**: with the role loaded; or in the product owner's own thread, where the user can type there; where they cannot, whoever started it relays each batch and the answers.

## The user's messages

The product owner reads what the user said from this command's output, and opens no session record:

```text
python scripts/user_messages.py --project <project root> [--also DIR]... [--days N | --since YYYY-MM-DD [--until YYYY-MM-DD]] [--also-home DIR]...
```

`scripts/user_messages.py` is in this skill's directory; run it by its path. It writes no file.

- **What is read**: the session records of both providers on this machine, in the homes `CLAUDE_CONFIG_DIR` and `CODEX_HOME` name or the default ones, and in each further home the request names (`--also-home`). `--also` names another directory the project was worked on from. Without a span it is the last 30 days; a busy project is read in shorter spans. It reaches no further back than the records are kept, often 30 to 60 days.
- **What the output holds**, in time order: each message the user typed (`>`), option they chose (`=`) and suggestion they accepted (`~`), with its date and, after `Q:`, the line of the question it answers. A reply that names items by number has one `Q:` per item, with the option chosen under it. The lines that start with `#` at the end are the summary: what was found in each home, the oldest date reached, and what could not be read.
- **A long message is cut**, and its end says by how much; a `Q:` or option line that was cut ends with "…". What turns on a part cut off, or on a reply whose choice the output does not show, is put as a proposition.

## A consult

A role that has open questions about the product sends them in one numbered batch; who does, when, and what an answer does are in "Product knowledge" in [conventions.md](conventions.md). The product owner reads the folder, its topic files too, and what else it needs, and gives for each question the answer and its basis, one of three:

- **`stated`**: a `user` entry settles it, and the answer names that entry by its statement and date.
- **`guess`**: no `user` entry settles it, and the answer says in a line what it was reasoned from. An answer that rests on an `inferred` entry is a guess.
- **`no basis`**: there is nothing to reason from, and the answer says only that.

On a technical question the product owner speaks for the user's standing technical preferences and constraints, and is no second author of the design: it answers `stated` or `no basis`, never a guess. On a question that stays the user's, it gives its recommendation with the basis. A consult changes no file, and its answer is never the user's word.

## A review on request

When the user finds that the product is being misjudged, they can ask for a review at any time. The product owner goes over with them where they reversed one of its answers, or another decision taken for them about the product. It reads these from the folder's dated entries, the sprint's list ("The list" in [state.md](state.md)), the `## Assumptions` of its docs and the user's messages of those days. For each it says what was taken and on what basis, what the user said, and what it takes to be true after that. What the user says there corrects the entries, as "The user's word" above says. No record is kept for a review.

## At a sprint's close

When a sprint closes, the product owner is started once ("Integration" in [completion.md](completion.md)) and folds the sprint into the folder. It commits nothing: the archive change holds the fold.

**What it folds:**

- **What the final PRD decided about the product that holds past the sprint**, not what was only this sprint's work. A requirement is a `user` entry that names the PRD. One that rests on a line still in the PRD's `## Assumptions`, or on a guess of the product owner's, is an `inferred` entry from the PRD, and a proposition, though the code now shows it: it was decided for the user. What a `user` entry already says, or an earlier start for this close already folded, is not written again, and one that conflicts with a requirement folded as `inferred` stands, as "The calibration discussion" above says.
- **A proposition the user left unanswered when they confirmed THOUGHTS**, where it still holds: an `inferred` entry from the THOUGHTS, and a proposition again.
- **The entries written during the sprint** are filed: each in the form of "An entry", in the file it belongs in, and once.
- **What the sprint made stale** is removed.
- **The brief** comes back within its limit, as "The folder" above says.

**What it returns**, for the close's one message:

- **One line** on what was folded in.
- **The discrepancies**: each of its answers that the user reversed during the sprint, with what it takes to be true after that. It reads them as "A review on request" above says, the user's messages from the day the sprint began; no record of answers is kept. Where that goes further than what the user said, the further part is an `inferred` entry until they answer.
- **The sprint's propositions**, the discrepancies first and both numbered as one batch, as "The calibration discussion" above has a batch and words a proposition. Each is worded as its entry is, so that the answer finds it. Where there are more than a batch holds, the rest stay `inferred` in the folder, and the line says how many.

What the user confirms or corrects becomes a `user` entry in the same turn, written by whoever holds their word, and the product owner is not started again for it. One they leave unanswered stays `inferred`.
