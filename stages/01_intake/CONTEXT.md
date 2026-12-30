# 01_intake - turn the buyer pack into a baseline

One job: extract what the buyer asks for, by when and in what form.

## Inputs
- Working (this bid): `bids/{bid}/CONTEXT.md`
- Working (this bid): `bids/{bid}/00_buyer-pack/` (one document at a time)
- Reference (every bid): `../../_shared/evidence-rules.md`
- Reference (every bid), blank starters: `../../_templates/intake-summary.md`, `../../_templates/requirements.md`, `../../_templates/response-action-list.md`, `../../_templates/key-dates.md`, `../../_templates/questions.md`, `../../_templates/amendments.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: previous bids, solution ideas, other bids. This stage records; it does not solve.

## Process
1. If `00_buyer-pack/` is empty, stop.
2. List every file in the source register. Read each in full and mark it read.
3. Write the brief, then every requirement with its class and source.
4. Build the response action list in the buyer's order: sections, page and word limits and what counts towards them, templates, formatting, attachments, evidence, signatures, pricing schedules, submission channel, file rules.
5. Fill in the key dates, leaving `Verified by` empty.
6. Log every ambiguity and missing fact as a question.
7. Update the title line, description and next action in the bid record. Ask whoever is on intake for their hours; never estimate them.
8. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/01_intake/`:
- `intake-summary.md`
- `requirements.md`
- `response-action-list.md`
- `key-dates.md`
- `questions.md` (the bid's one question log; later stages add to it)
- `amendments.md`
- `brief.md`: what the person needs to act on

## Check
A person opens the buyer pack beside the outputs, confirms every date (signing `Verified by`) and every Mandatory item, and looks for one requirement the extraction missed. Record it in `check.md`, copied from `_templates/check.md`; first line `pass` or `fail: <why>`.

## When the buyer changes something

1. Save the new file in `00_buyer-pack/` without replacing the old one, and log it in `amendments.md` with old and new values.
2. Update requirements, action list, key dates and questions. New items get new IDs; withdrawn ones are marked withdrawn, never deleted.
3. For every later stage it affects, change the first line of that stage's `check.md` to `fail: AM-NN <what changed>`. If scope changed, that includes `06_solution`.
4. Tell the Bid Owner, and repeat this stage's check.
