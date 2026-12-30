# Action brief - what every stage shows the person at the end

The outputs hold everything; the brief holds only what a person must act on. It is a reading aid, not a source: every point comes from this stage's outputs or an earlier one, and nothing appears only here.

## Rules
- Write it last, to `brief.md` in the stage's folder, from `_templates/brief.md`. Replace the old one on every rerun.
- Run `python _tools/bid.py brief {bid} {stage}` and fix what it lists. Then show the whole brief in the conversation, not just a link to it.
- Start with the action. At most 5 points and 200 words. Plain words, for someone who hasn't opened the files.
- Order the points by consequence: what could stop the bid, then deadlines, then decisions. If more than 5 matter, say how many are left and where they are.
- Each point says what is true, what to do about it, and where to check it, in brackets at the end.
- Say what is unknown, unread or assumed. Never make a result sound better than the outputs do.
- If nothing is needed, write `Nothing to approve` as the action and still give the points worth knowing.
- `By` is a date someone set or the buyer's deadline, otherwise `not set`. Take who acts from `roles-and-checks.md`; while that says `TO AGREE`, write `not agreed yet`.
- If a stage stops early (missing input, failed check), say in the conversation what is missing, who can supply it and what happens next. Don't save a brief.

## What to put in it

| Stage | The person's action | Points to choose from |
|---|---|---|
| 01 | verify dates and Mandatory items | submission deadline and time zone; what could stop us; conflicting dates; files not read, quotes not confirmed; ask for the hours |
| 02 | answer what blocks a verdict | each Fail and Unknown on a mandatory filter; who can answer; whether the ROM is skipped |
| 03 | validate the ROM | the range; the assumptions that move it most; what is excluded |
| 04 | decide Bid, Clarify or No bid | the recommendation; the case against; failed or unknown filters; the range; the date a decision is needed by |
| 05 | confirm owners and dates at kickoff | roles and items without an owner; whether the plan fits the deadline; the first dates due |
| 06 | approve scope, estimate and team | the main choice and why; movement from the ROM; departures from earlier commitments; weak spots; what Commercial must supply |
| 07 | decide whether it can be finished on time | requirements not covered; `TO CONFIRM` facts and who has them; weakest section |
| 08 | fix gaps, or nothing to approve | problems the script found; pages that need a visual check; who reviews next |
| 09 | first: review alone. Then: agree the version | first: what to read, by when. Then: comments not accepted and why; the exact version |
| 10 | first: verify and approve the pack. Then: send it | deadline and channel; number of files; amendments since; who sends; the receipt to save |

Never put price, margin or deal value in a brief: link to Commercial's file.
