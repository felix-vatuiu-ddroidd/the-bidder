# 09_review - independent review, every comment closed

One job: find what an evaluator would mark down, and resolve it.

## Inputs
- Working (this bid): `bids/{bid}/08_full-response/check.md`
- Working (this bid): `bids/{bid}/08_full-response/response.md` or the working document beside it
- Working (this bid): `bids/{bid}/08_full-response/compliance-matrix.md`
- Working (this bid): `bids/{bid}/01_intake/requirements.md`
- Working (this bid): `bids/{bid}/06_solution/prior-commitments.md`
- Reference (every bid): `references/quality-checklist.md`
- Reference (every bid), blank starters: `../../_templates/review-log.md`, `../../_templates/check.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: drafts, the solution's reasoning. The evaluator won't have them either.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which.
2. Write `brief.md` and show it in the conversation, as `action-brief.md` says, telling each reviewer what to read and by when.
3. Each reviewer works alone against the requirements and quality checklist, and logs comments with a severity.
4. The Bid Owner resolves each: changed (where) or not accepted (why).
5. Make changes in `08_full-response/sections/`, then repeat its assemble and coverage steps and refresh the working document.
6. Rewrite `brief.md` for the final review meeting and show it.

## Outputs

To `bids/{bid}/09_review/`:
- `review-log.md`
- `brief.md`: what the person needs to act on

## Check
The final review meeting confirms that every comment has a resolution and agrees the exact version to submit. Record it in `check.md`, copied from `_templates/check.md`; first line `pass` or `fail: <why>`. Name the version and everyone who signed off. Final approval of the exact pack comes at stage 10.

The pass covers that version only. If anything in `08_full-response/` changes afterwards, change the first line of this `check.md`, and of stage 10's if it exists, to `fail: <what changed>`. `assemble` does this when the assembled text differs; for attachments and the working document, do it by hand.

An agent may add a first-pass review, logged as reviewer `agent`. It never replaces an independent person.
