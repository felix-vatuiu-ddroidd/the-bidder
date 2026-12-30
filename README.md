# The Bidder

ddroidd uses this workspace to decide whether to respond to a request for proposal (RFP) and, if the decision is **Bid**, prepare and submit the response. Each opportunity has a confidential folder under `bids/` that records the evidence, decisions and next action.

**Agents prepare and recommend. People decide, approve and submit.** Each stage stops at a check. Only a recorded pass lets work move forward.

## Who hands what to whom

Follow the arrows to see what each stakeholder receives. **OR1** ends with the decision to bid. **OR2** starts when the Bid Owner brings the team together.

```mermaid
flowchart TD
    buyer([Buyer]) -->|RFP and attachments| intake
    subgraph OR1["OR1 · Assess the opportunity"]
        intake["01 Intake<br/>Intake lead and verifier check dates and requirements"]
        qualify{"02 Qualification<br/>Script checks the evidence<br/>Any mandatory Fail or Unknown?"}
        rom["03 Rough order of magnitude (ROM)<br/>Independent validator checks the effort range"]
        decide{"04 OR1 decision<br/>OR1 group reviews the assessment"}
        intake -->|Verified requirements and open questions| qualify
        qualify -->|No| rom
        rom -->|Validated range and assumptions| decide
        qualify -->|Yes · send findings without a ROM| decide
        decide -->|Clarify| question["Intake lead gets the missing fact<br/>and records it in questions.md"]
        question -->|Reassess with new evidence| qualify
        decide -->|No bid| closed([Record the reason and hours, then close])
    end
    decide -->|Bid| plan
    subgraph OR2["OR2 · Prepare and submit the response"]
        plan["05 Bid plan<br/>Bid Owner confirms owners and dates at kickoff"]
        solution["06 Solution<br/>Bid Owner, technical, delivery and Commercial<br/>review scope, effort and staffing"]
        draft["07 Draft<br/>Section owners give the Bid Owner a partial response"]
        full["08 Full response<br/>Team assembles the response and runs coverage checks"]
        review["09 Review<br/>Independent reviewers log comments for the Bid Owner"]
        pack["10 Submission<br/>Submitter and a second person verify every file"]
        approve["Bid Owner approves the exact pack"]
        send["Named submitter verifies the manifest and sends the pack"]
        plan -->|Assignments and response outline| solution
        solution -->|Agreed scope, estimate and team| draft
        draft -->|Bid Owner confirms the deadline is achievable| full
        full -->|Checked response and compliance matrix| review
        review -->|Bid Owner sends changes to authors| full
        review -->|Final review meeting agrees the version| pack
        pack -->|Verified pack| approve
        approve -->|Recorded approval| send
    end
    send -->|Approved files via the required channel| recipient([Buyer])
    recipient -->|Receipt, then outcome| record["Team updates the bid record and CRM"]
```

The person handling intake runs the assessment until the OR1 decision. After **Bid**, the Bid Owner confirms the team. The named submitter handles both buyer questions and final submission. Commercial owns deal value, price and margin. Keep those figures in Commercial's file and link to it from the brief.

## How a handoff works

1. **Prepare the evidence.** Follow the [stage contract](CONTEXT.md) and copy the relevant [templates](_templates/) into the bid's stage folder. Each contract lists the files the next person can rely on.
2. **Ask for action.** The agent shows the full [action brief](_shared/action-brief.md) in the conversation and saves it as `brief.md`. It tells the recipient what to do, by when and where to check the evidence.
3. **Record the result.** The [designated reviewer](_shared/roles-and-checks.md) records `pass` or `fail: <reason>` in `check.md`. Scripts write the checks at [02](stages/02_qualification/CONTEXT.md) and [08](stages/08_full-response/CONTEXT.md). A pass at 02 means the evidence is complete. Only the [OR1 group](stages/04_or1-decision/CONTEXT.md) can authorise a bid.
4. **Update the record.** After a pass, update hours and the next action in `bids/{bid}/CONTEXT.md`. A person confirms the [applicable CRM fields](_shared/crm-writeback.md) and links to the documents in approved storage. Run `status` to find the next stage.

### When something changes

- **A check fails.** Fix the issue in that stage and repeat its check. At OR1, **Clarify** sends the answer back through qualification and **No bid** closes the record.
- **The buyer changes the RFP.** Keep both versions, log the amendment and reopen each affected stage using the [intake procedure](stages/01_intake/CONTEXT.md#when-the-buyer-changes-something).
- **The response changes after sign-off.** Reopen [review](stages/09_review/CONTEXT.md) and any existing [submission approval](stages/10_submission/CONTEXT.md). Approval covers only the version reviewed.
- **The buyer replies after submission.** Record the outcome as `shortlisted`, `won` or `lost`. Ask for feedback on a loss. Shortlisted and won opportunities continue in OR3 outside this workspace.

## Start or resume a bid

Use the chat window to start or resume a bid. The agent manages the files and runs the checks in the background. You review the results and make decisions in chat.

**Before the first live bid**, ask the agent to walk you through the [setup questionnaire](setup/questionnaire.md). Agree on qualification rules, reviewers, backups and approved storage. Confidential bid files stay out of Git.

### Start a new bid

Attach the buyer's documents or tell the agent where to find them in approved storage.

> Start a new bid for Acme's payroll system using the attached RFP and appendices.

The agent creates the bid record, extracts requirements and deadlines, then shows the intake brief in chat. The verifier checks the dates and mandatory requirements against the original documents before qualification begins.

### Resume an existing bid

Give the buyer's name and project, or use the bid ID if you know it.

> Pick up the Acme payroll bid. Where did we leave off, and who needs to do what next?

The agent checks the bid record, summarises progress and shows any pending brief. If a check is waiting for someone, the agent explains what that person needs to verify or decide before work can continue.
