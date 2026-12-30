# Setup questionnaire - agree the factory once

The process doc leaves these open. Until a row is answered, its file says `TO AGREE`.

| # | Decision | Write the answer in | Process doc | Blocks |
|---|---|---|---|---|
| 1 | Rule for each filter: geography, delivery location, language, technology, sector, ethics, eligibility, deadline, route to win | `stages/02_qualification/references/qualification-criteria.md` | 2.1 | every ROM: an unagreed mandatory filter is Unknown |
| 2 | Which filters are mandatory and which allow an exception | same file, Type column (current values are a proposal) | 2.1 | OR1 |
| 2a | The deal-value threshold (working value EUR 100k) and its exceptions | same file, F-09 and its notes | 2.4 | OR1 |
| 3 | What we deliver in-house, with a confirmed partner, or not at all | `_shared/technology-capability.md` | 2.2 | 02, 06 |
| 4 | Who sits in the OR1 group; who does each check, and their backup | `_shared/roles-and-checks.md` | 2.5, 3.1 | 03, 04, 09, 10 |
| 5 | Where previous bids, case studies and the component library live | `_shared/reusable-sources.md` | 3.3 | 06, 07 |
| 6 | Response voice: confirm the starting rules | `_shared/response-rules.md` | 3.3 | 07 |
| 7 | Approved storage for `bids/` | below | 2.9 | first live bid |
| 8 | Where the process doc lives, so its section numbers can be looked up | below | - | nothing |
| 9 | Which Dynamics 365 Sales columns hold the bid, and who owns them | [dynamics-fields](dynamics-fields.md) | Supporting the process | the Dynamics connector |

## Storage for `bids/`

`bids/` is ignored by Git. Keep it on approved, access-controlled storage: either place this workspace beside a synced SharePoint folder and link `bids/` to it, or keep `bids/` local and copy to SharePoint at each check. Decision: `TO AGREE`.

## Process doc

*ddroidd new business, lead generation and RFPs*. Link to it; do not copy it into this repository. Location: `TO AGREE`.
