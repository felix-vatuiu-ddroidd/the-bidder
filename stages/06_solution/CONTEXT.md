# 06_solution - the approach, sized and staffed

One job: settle what we propose, the effort, the team and the timeline before anyone writes prose.

## Inputs
- Working (this bid): `bids/{bid}/01_intake/requirements.md`
- Working (this bid): `bids/{bid}/01_intake/questions.md`
- Working (this bid): `bids/{bid}/03_rom/rom.md` (absent if OR1 approved an exception without one)
- Working (this bid): `bids/{bid}/05_bid-plan/check.md`
- Working (this bid): `bids/{bid}/05_bid-plan/response-outline.md`
- Reference (every bid): `../../_shared/estimation-rules.md`
- Reference (every bid): `../../_shared/technology-capability.md`
- Reference (every bid): `../../_shared/reusable-sources.md` (then only the items this bid needs)
- Reference (every bid): `../../_shared/response-rules.md`
- Reference (every bid), blank starters: `../../_templates/solution.md`, `../../_templates/estimate.md`, `../../_templates/team-and-timeline.md`, `../../_templates/prior-commitments.md`, `../../_templates/check.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: the whole component library, drafts from other bids. On a large RFP, take one workstream at a time.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which.
2. Write the approach. For each significant decision give the options and why the chosen one wins.
3. Map every Mandatory and Scored requirement to how it is met and the evidence.
4. Estimate by work package, then derive team shape and timeline. Explain any move from the ROM.
5. Find earlier responses to this buyer. Compare scope assumptions and commitments; record each deviation.
6. List weak spots and better alternatives for the checkpoint. Do not hide them in the text.
7. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/06_solution/`:
- `solution.md`
- `estimate.md`
- `team-and-timeline.md`
- `prior-commitments.md`
- `brief.md`: what the person needs to act on

## Check
The technical and commercial checkpoint: technical, delivery and Commercial review scope, estimate, team, budget, price and margin together, using the validation checklist in `estimation-rules.md`. Price and margin stay in Commercial's file. Record it in `check.md`, copied from `_templates/check.md`; first line `pass` or `fail: <why>`.
