# 08_full-response - complete and assemble

One job: finish every section and assemble one response that meets the buyer's rules.

## Inputs
- Working (this bid): `bids/{bid}/07_draft/sections/` (one at a time)
- Working (this bid): `bids/{bid}/07_draft/check.md`
- Working (this bid): `bids/{bid}/05_bid-plan/response-outline.md`
- Working (this bid): `bids/{bid}/01_intake/requirements.md` (only the rows this section answers)
- Working (this bid): `bids/{bid}/01_intake/response-action-list.md`
- Working (this bid): `bids/{bid}/06_solution/solution.md` (when a fact is needed)
- Reference (every bid): `../../_shared/response-rules.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: other bids, new solution ideas.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which.
2. Copy `07_draft/sections/` to `08_full-response/sections/` and work only on the copy.
3. Close the checkpoint's points and every `TO CONFIRM`, then set each section to `complete`.
4. Place non-section files, including Commercial's pricing documents, in `attachments/`. Never open or edit pricing.
5. Run `python _tools/bid.py assemble {bid}`, then `python _tools/bid.py coverage {bid} 08_full-response`.
6. Produce the working document in the buyer's mandated template and format from `response.md`.
7. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/08_full-response/`:
- `sections/`
- `attachments/`
- `response.md` (generated)
- `compliance-matrix.md` (generated)
- the working document, in the buyer's format
- `check.md` (written by the script)
- `brief.md`: what the person needs to act on

## Check
`_tools/bid.py coverage` confirms that every Mandatory and Scored requirement is answered, every outline file exists and is within its word limit, and no `TO CONFIRM` or amount remains. It writes `check.md`. Page limits need the rendered document: stage 10 checks them.
