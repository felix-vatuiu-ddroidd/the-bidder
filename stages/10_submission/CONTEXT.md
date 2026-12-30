# 10_submission - freeze, verify, submit

One job: send exactly the version that was approved, on time, and prove it.

## Inputs
- Working (this bid): `bids/{bid}/09_review/check.md`
- Working (this bid): `bids/{bid}/08_full-response/` (the approved working document and attachments)
- Working (this bid): `bids/{bid}/01_intake/response-action-list.md`
- Working (this bid): `bids/{bid}/01_intake/amendments.md`
- Working (this bid): `bids/{bid}/01_intake/key-dates.md`
- Reference (every bid): `references/submission-checklist.md`
- Reference (every bid), blank starters: `../../_templates/check.md`, `../../_templates/receipt.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: sections, drafts, the solution.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which.
2. Copy the approved files to `pack/`, named as the buyer requires.
3. Run `python _tools/bid.py freeze {bid}` to fingerprint the pack.
4. Write `brief.md` and show it in the conversation, as `action-brief.md` says, for the people who verify and approve.
5. Two people verify the pack and the Bid Owner approves it, as in the check below.
6. After it passes, rewrite `brief.md` for the named submitter and show it. The submitter runs `python _tools/bid.py freeze {bid}` with `--verify`, then sends the pack. An agent never submits.
7. Save the receipt and correspondence, and set the record's status to `submitted`.

## Outputs

To `bids/{bid}/10_submission/`:
- `pack/`
- `manifest.txt` (generated)
- `receipt.md` and the buyer's acknowledgement
- `brief.md`: what the person needs to act on

## Check
Before sending, the submitter and a second person open every file in `pack/` and walk the submission checklist against the action list and all amendments. The Bid Owner then gives final approval of that pack. Record all three names in `check.md`, copied from `_templates/check.md`; first line `pass` or `fail: <why>`.
