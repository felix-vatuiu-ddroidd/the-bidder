# 05_bid-plan - appoint the team and plan backwards

One job: turn a Bid decision into named people, dates and a response outline.

## Inputs
- Working (this bid): `bids/{bid}/CONTEXT.md`
- Working (this bid): `bids/{bid}/04_or1-decision/check.md`
- Working (this bid): `bids/{bid}/04_or1-decision/or1-assessment.md`
- Working (this bid): `bids/{bid}/01_intake/requirements.md`
- Working (this bid): `bids/{bid}/01_intake/response-action-list.md`
- Working (this bid): `bids/{bid}/01_intake/key-dates.md`
- Reference (every bid): `../../_shared/roles-and-checks.md`
- Reference (every bid), blank starters: `../../_templates/bid-plan.md`, `../../_templates/response-outline.md`, `../../_templates/check.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: previous bids, the solution. No writing yet.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which.
2. Record the Bid Owner and team as appointed by people. Leave a role blank rather than guess a name. Set `bid_owner` and the planned hours by role in the bid record.
3. Plan backwards from the submission deadline, with review time and contingency. Say so plainly if it does not fit.
4. Draft the outline in the buyer's order. Put every Mandatory and Scored requirement in at least one row.
5. Fill Owner, Due and Depends on for every item in `01_intake/response-action-list.md` (edited in place: it has one home).
6. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/05_bid-plan/`:
- `bid-plan.md`
- `response-outline.md`
- `brief.md`: what the person needs to act on

## Check
At kickoff the Bid Owner walks the action list and confirms that every item has an owner, a due date and a person who has accepted it. Record it in `check.md`, copied from `_templates/check.md`; first line `pass` or `fail: <why>`.
