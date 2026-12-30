# 03_rom - rough order of magnitude

One job: size the work well enough to decide whether to pursue it.

## Inputs
- Working (this bid): `bids/{bid}/02_qualification/qualification.md`
- Working (this bid): `bids/{bid}/02_qualification/check.md`
- Working (this bid): `bids/{bid}/01_intake/intake-summary.md`
- Working (this bid): `bids/{bid}/01_intake/requirements.md`
- Reference (every bid): `../../_shared/estimation-rules.md`
- Reference (every bid): `../../_shared/technology-capability.md`
- Reference (every bid), blank starters: `../../_templates/rom.md`, `../../_templates/check.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: previous bids, a detailed design. This is qualification, not solution.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which. If `02_qualification/check.md` names `04_or1-decision` as next, do not produce a ROM.
2. State scope, exclusions and integrations.
3. Estimate by role as ranges, each tied to an assumption.
4. Reconcile effort, team and duration.
5. Log a question for any fact that would move the high end materially.
6. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/03_rom/`:
- `rom.md`: one page at most
- `brief.md`: what the person needs to act on

## Check
Someone who did not write it applies the validation checklist in `estimation-rules.md`. A material gap is a `fail` and returns here. Record it in `check.md`, copied from `_templates/check.md`; first line `pass` or `fail: <why>`.
