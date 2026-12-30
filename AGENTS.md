# ddroidd RFP response workspace

Turns a published or invited RFP into an OR1 decision and, on Bid, a submitted response. One folder per bid; the same ten checked stages every time.

## Where things live

| Folder | What it holds |
|---|---|
| `stages/` | the ten stage contracts, in order: what to read, do, write and check |
| `bids/` | one record per bid: buyer pack plus each stage's output. Confidential, not in Git |
| `_shared/` | rules used by several stages |
| `_templates/` | blank starters: every output starts as a copy |
| `_tools/` | `bid.py` (new, status, checks), `links.py`, `index.py` |
| `_skills/` | `bid-intake`, the first stage as an installable skill; built by `_tools/build_skill.py` |
| `setup/` | the decisions to agree before the first live bid |

`{bid}` in any path is the bid's folder name, e.g. `2027-01-buyer-topic`.

## Route by what just happened

| If | Do | Then |
|---|---|---|
| the workspace is new | [questionnaire](setup/questionnaire.md) | write answers where each row says |
| a new RFP arrived | `python _tools/bid.py new {bid}`, put the buyer's files in `bids/{bid}/00_buyer-pack/` | [01_intake](stages/01_intake/CONTEXT.md) |
| a stage has done its work | show the person its `brief.md`, as [action-brief](_shared/action-brief.md) says | stop at its check |
| a stage's `check.md` starts with `pass` | bring the bid record's hours and next action up to date, name the row of [crm-writeback](_shared/crm-writeback.md) a person now updates, then run the next stage named by `status` | stop at its check |
| a stage's `check.md` starts with `fail` | fix what it names, in that stage | check again |
| the buyer sent an amendment or answers | [01_intake](stages/01_intake/CONTEXT.md), "When the buyer changes something" | redo each reopened stage |
| the buyer replied after submission | set `status` in the bid record to `shortlisted`, `won` or `lost`; complete Outcome, asking for feedback on a loss | shortlisted or won: continue in OR3, outside this workspace |
| taking over a bid, or asked for status | `python _tools/bid.py status {bid}`, which also shows the brief waiting for an answer, then `bids/{bid}/CONTEXT.md` | report what exists |
| changing a contract, rule or template | [CONTEXT.md](CONTEXT.md), "Changing the workspace" | commit |

## The one rule

Nothing moves to the next stage until the last one's check passes. Agents prepare and recommend; people decide, approve and submit.
