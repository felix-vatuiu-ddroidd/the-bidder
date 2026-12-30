# 04_or1-decision - give the group one report

One job: consolidate the evidence into a report the OR1 group can decide on.

## Inputs
- Working (this bid): `bids/{bid}/01_intake/intake-summary.md`
- Working (this bid): `bids/{bid}/01_intake/key-dates.md`
- Working (this bid): `bids/{bid}/01_intake/questions.md`
- Working (this bid): `bids/{bid}/02_qualification/qualification.md`
- Working (this bid): `bids/{bid}/02_qualification/check.md`
- Working (this bid): `bids/{bid}/03_rom/rom.md` (absent if a filter stopped it)
- Working (this bid): `bids/{bid}/03_rom/check.md` (absent if a filter stopped it)
- Reference (every bid): `../../_shared/roles-and-checks.md`
- Reference (every bid): `../02_qualification/references/qualification-criteria.md` (F-09 and its notes)
- Reference (every bid), blank starters: `../../_templates/or1-assessment.md`, `../../_templates/or1-decision.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: the raw buyer pack, other bids' assessments.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which. If a ROM exists, its check must have passed.
2. Fill in the assessment. Every statement traces to an input.
3. Link the commercial range if Commercial supplied one. Never derive a value or margin. Compare the deal value with the F-09 threshold; below it, name the exception that applies or say none does.
4. Write the case against, whatever the recommendation.
5. Recommend Bid, Clarify or No bid. If one fact would change the answer, recommend Clarify and name it.
6. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/04_or1-decision/`:
- `or1-assessment.md`: two pages at most
- `check.md`: the decision, copied from `_templates/or1-decision.md`
- `brief.md`: what the person needs to act on

## Check
The OR1 group meets and decides. A person writes the decision in `check.md`: `pass: Bid`, `fail: Clarify` or `fail: No bid`, with the rationale. The agent never fills this in.

## After the decision

- **Bid:** set the record's status to `bidding` and go to `05_bid-plan`.
- **Clarify:** get the answer into `questions.md`. If it changes scope or effort and a ROM exists, change the first line of `03_rom/check.md` to `fail: Q-NNN <what changed>`. Then rerun from `02_qualification`; OR1 decides again.
- **No bid:** set the status to `no-bid` and complete Outcome and the actual hours in the bid record.
