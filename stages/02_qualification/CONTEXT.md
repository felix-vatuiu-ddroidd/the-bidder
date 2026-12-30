# 02_qualification - apply the agreed filters

One job: give every criterion a Pass, Fail or Unknown with evidence.

## Inputs
- Working (this bid): `bids/{bid}/01_intake/check.md`
- Working (this bid): `bids/{bid}/01_intake/intake-summary.md`
- Working (this bid): `bids/{bid}/01_intake/requirements.md`
- Working (this bid): `bids/{bid}/01_intake/key-dates.md`
- Working (this bid): `bids/{bid}/01_intake/questions.md`
- Reference (every bid): `references/qualification-criteria.md`
- Reference (every bid): `../../_shared/technology-capability.md`
- Reference (every bid): `../../_shared/evidence-rules.md`
- Reference (every bid), blank starters: `../../_templates/qualification.md`
- Reference (every bid): `../../_shared/action-brief.md`
- Reference (every bid), blank starter: `../../_templates/brief.md`

Do NOT load: the raw buyer pack (go back to 01 if something is missing), estimates.

## Process
1. If a working input is missing, or the previous check did not pass, stop and say which.
2. Add one row per criterion, with the same ID. Judge only against the written rule; a rule marked `TO AGREE` gives Unknown.
3. List each required technology and version, mandatory or preferred, and look it up in the capability list.
4. For each Fail or Unknown, say what would change the verdict and log the question.
5. Run `python _tools/bid.py qualify {bid}`.
6. Write `brief.md` and show it in the conversation, as `action-brief.md` says.

## Outputs

To `bids/{bid}/02_qualification/`:
- `qualification.md`
- `check.md` (written by the script; after an OR1 Clarify it also files that decision as `04_or1-decision/check-clarify-N.md`, so OR1 is due again)
- `brief.md`: what the person needs to act on

## Check
`_tools/bid.py qualify` confirms every criterion has a valid verdict with evidence, and writes `check.md`. A `pass` means the assessment is complete, not that the opportunity is good; its second line names the next stage.
