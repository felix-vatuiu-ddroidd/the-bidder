---
title: "{bid}"
description: "{Buyer: what they are buying, in one line}"
status: qualifying   # qualifying, bidding, submitted, shortlisted, won, lost, no-bid, withdrawn
bid_owner: "not appointed (OR2)"
crm: ""
tooling_version: "{version}"
created: {date}
---

# {bid} - bid record

{Two sentences: the buyer and the need.}

Stage progress is whatever exists on disk: run `python _tools/bid.py status {bid}`.

## Next action

{One action, one person, one date. Keep this current: it is what someone taking over reads first.}

## Presales hours

One row per role in each phase, entered by the people who spent the hours. Planned and Forecast start at 05.

| Phase | Role | Planned | Actual | Forecast |
|---|---|---|---|---|
| Qualification (01 to 04) | | | | |
| Technical analysis (05, 06) | | | | |
| Response (07, 08) | | | | |
| Review and submission (09, 10) | | | | |

## Links

- Buyer portal:
- Pricing documents (Commercial):
- Approved pack:

## Outcome

{Reason for no-bid, not shortlisted, loss or win; buyer feedback; lessons; reopening condition.}
