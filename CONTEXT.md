# RFP response workspace - the pipeline

OR1 (01 to 04): capture it, qualify it, size it, decide. OR2 (05 to 10): plan it, solve it, write it, review it, submit it.

| Stage | Job | Check | Process doc |
|---|---|---|---|
| `01_intake` | extract requirements, actions, dates | person verifies against the source | 2.6 |
| `02_qualification` | apply the agreed filters | script | 2.1, 2.2 |
| `03_rom` | rough order of magnitude | person who did not write it | 2.3, 2.7 |
| `04_or1-decision` | assessment report | OR1 group: Bid, Clarify, No bid | 2.5, 2.7 |
| `05_bid-plan` | team, milestones, response outline | Bid Owner at kickoff | 3.1 |
| `06_solution` | approach, estimate, team and timeline | technical and commercial checkpoint | 3.2 |
| `07_draft` | sections to about 60% | mid-point checkpoint | 3.3 |
| `08_full-response` | complete and assemble | script | 3.4 |
| `09_review` | independent review, comments resolved | final review meeting agrees the version | 3.4 |
| `10_submission` | freeze, verify, submit | final approval of the exact pack, before sending | 3.4 |

"Process doc" is *ddroidd new business, lead generation and RFPs*; its location is in the [questionnaire](setup/questionnaire.md), row 8. Lead generation (section 1) and OR3 (section 4) are not stages here: after submission the bid record keeps only the outcome.

Every stage ends by showing the person a short [action brief](_shared/action-brief.md): what to do, the few facts that matter, how to answer. It stays beside the outputs as `brief.md`.

Two branches, both decided by a file a person can read:
- `02_qualification` with a mandatory Fail or Unknown skips `03_rom` and goes to `04_or1-decision` (Diagram 2).
- OR1 Clarify returns to `02_qualification` once the answer is in, then to OR1 again; No bid closes the record.

Factory (stable): `stages/`, `_shared/`, `_templates/`, `_tools/`.
Product (per bid): `bids/{bid}/`, whose folders carry the stage names.

## Where this departs from ICM, and why

- **Outputs sit in `bids/{bid}/NN_stage/`, not `stages/NN_stage/output/`.** Several bids run at once, and buyer documents must stay out of the tooling repository (2.9).
- **People write `check.md` too**, not only scripts. Approvals must survive a handover and be auditable (2.9, 3.4).
- **01, 06, 07 and 08 can exceed 8,000 tokens** on a large RFP. Their contracts say to work one document or one section at a time.

## Changing the workspace

1. Edit the contract, rule or template. A fact has one home: link to it, don't copy it.
2. Run `python _tools/bid.py contracts` and `python _tools/links.py`.
3. Run `python _tools/build_skill.py`, then upload or install the skill again: copies outside this folder do not update themselves.
4. Commit. Each bid records the version it started on.

To test repeatability (2.8), create a second record for the same RFP, run 01 to 04 without looking at the first, and compare requirements, verdicts, assumptions and completeness. Expect comparable evidence and decisions, not identical estimates.
