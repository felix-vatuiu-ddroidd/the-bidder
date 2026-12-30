# Dynamics 365 Sales fields - what to add to the Opportunity table

Proposal, not yet agreed. What is sent at each check is owned by [crm-writeback](../_shared/crm-writeback.md); this file says which column it goes in. Until the Dynamics connector exists, a person types these in.

## Standard columns to use as they are

Checked against Microsoft's Opportunity table reference on 2026-12-30.

| Display name | Logical name | Use it for | Filled in |
|---|---|---|---|
| Topic (required, 300 characters) | `name` | buyer and what they are buying | by Sales, before intake |
| Potential Customer (required) | `customerid` | the buyer | by Sales, before intake |
| Owner (required) | `ownerid` | the salesperson; the Bid Owner has a separate column | by Sales, before intake |
| Customer Need (2,000 characters) | `customerneed` | the buyer's need, summarised | after 01 |
| Final Decision Date (date only) | `finaldecisiondate` | when the buyer decides | after 01 |
| Est. revenue | `estimatedvalue` | deal value; entered by Commercial, never by an agent | by Commercial |
| Status, Status Reason | `statecode`, `statuscode` | open, won or lost, and why | when the bid closes |

## Columns to add

`python _tools/dynamics_setup.py` reads this table and makes everything in this section: `plan` shows the changes, `apply` makes them. Run it again after an edit, or on another environment. Give Type as written here, and list only the options in a Choice row.

Dynamics has no standard submission deadline, question deadline or Bid / Clarify / No bid result. It does have a yes/no "Decide Go/No-Go" (`pursuitdecision`); leave it unused, because it cannot hold Clarify.

| Display name | Type | Values or format | Filled in |
|---|---|---|---|
| Bid status | Choice | Not started, Ready for intake, Qualifying, Bidding, Submitted, Shortlisted, Closed | Sales sets Ready for intake; the rest after checks |
| Opportunity source | Text, 200 | where it came from: introducer, partner, portal, outreach | by Sales, before intake |
| Next action | Text, 300 | one action, one person, one date | after every check |
| Bid reference | Text, 100 | the bid's folder name, e.g. `2027-01-buyer-topic` | when the bid is created |
| Bid folder | Text, URL format, 500 | link to the SharePoint folder | after 01 |
| Question deadline | Date and time | the buyer's cutoff | after 01 |
| Submission deadline | Date and time | the buyer's cutoff | after 01 |
| Buyer time zone | Text, 60 | as the buyer wrote it | after 01 |
| Dates verified by | Lookup to User | who checked both dates against the buyer pack | after 01 |
| Open questions | Multiline text, 4,000 | questions still waiting on the buyer or on us | after 01, 02, 03 |
| Filter result | Choice | All pass, Fail, Unknown | after 02 |
| Effort low | Decimal | person-days | after 03 |
| Effort high | Decimal | person-days | after 03 |
| Key assumptions | Multiline text, 4,000 | what the estimate rests on | after 03 |
| OR1 decision | Choice | Bid, Clarify, No bid | after 04 |
| OR1 reason | Multiline text, 2,000 | reason, and what would reopen it | after 04 |
| Bid Owner | Lookup to User | | after 05 |
| Presales hours planned | Decimal | total; hours by role stay in the bid record | after 05 |
| Presales hours actual | Decimal | total so far, No bid and lost included | after every check |
| Submitted on | Date and time | from the receipt | after 10 |
| Buyer feedback | Multiline text, 4,000 | reason and feedback | after the buyer's reply |

It also makes these:

1. Adds a Status Reason called **No bid** under Lost, so No bids are not counted as competitive losses.
2. Turns on auditing for opportunities: it keeps the old value when a date is amended.
3. Puts the new columns on a tab called **Bid** of every active Opportunity main form.

## Left out for now

Team, milestones, checkpoint results, forecast, review findings, lessons, date backups. Until two real bids show which are worth a column, they stay in the bid record, reached through Bid folder. Add an opportunity note where [crm-writeback](../_shared/crm-writeback.md) asks for one of them.

## To agree

| # | Question | Suggested answer |
|---|---|---|
| 1 | Who may change a verified deadline? | the person who verifies intake, and the Bid Owner |
| 2 | Who sets Ready for intake? | the opportunity's owner in Sales |
| 3 | Who records the buyer's reply? | the opportunity's owner in Sales |
| 4 | Who maintains these columns? | `TO AGREE`: the Dynamics administrator |
