# Tabletop exercise planner: spec

Dec 13, 2026 · Status: version 1 built on the `experimental/tabletop-planner` branch (`tabletop.html`) · Design record: the open questions at the end were not all answered in the build

A third page, `tabletop.html`, lets a facilitator plan a discussion-based tabletop exercise (cyber incident or business continuity) from a bowtie and its decision trees, and export the full exercise package. Live run comes later.

## What it is

The planner is a facilitator's build tool. It turns a bowtie (what can go wrong, and which barriers should stop it) and its decision trees (which response measures to take, in what order) into a ready-to-run exercise package.

- **Who uses it:** the exercise facilitator or planning team. Players never open it in v1; they get the exported handout and slides.
- **Exercise types:** cybersecurity incident, or business continuity (an outage of a process or system, whatever the cause). Both use the same steps; business continuity leans harder on recovery targets.
- **Format:** discussion-based tabletop, following the U.S. Homeland Security Exercise and Evaluation Program (HSEEP) structure: objectives, modules, injects, discussion questions, evaluation, after-action report (AAR) and improvement plan (IP).
- **Same app, third page:** `tabletop.html` sits next to `index.html` (the Bowtie page) and `decision-tree.html`. Single file, offline, no dependencies, same look.
- **Reference example:** Ben's nine-scenario AMI tabletop series. Its structure (three modules, about nine timed injects, objectives tagged to NIST CSF functions, P / PwC / N / N/O ratings, timing milestones, AAR in 2 weeks and IP in 4) is the template for this design. Its scenario content is TLP:AMBER, so it is not quoted here and does not ship in the public repo.

## Facilitator flow

```mermaid
flowchart LR
  BT[Bowtie page] --> S2[2 Scenario<br/>threat path, barrier play]
  DT[Decision trees] --> S4
  S1[1 Setup<br/>objectives, roles, recovery targets] --> S2 --> S3[3 Timeline<br/>injects, branches] --> S4[4 Decision points<br/>tree links, RTO/RPO/MTD] --> S5[5 Return to operations<br/>stages, gates, re-enable ladder] --> S6[6 Evaluation<br/>criteria, milestones] --> S7[7 Outputs]
  S4 -. options pick branches .-> S3
  S7 --> OUT[Word: guide, handout, evaluator sheet, AAR / IP<br/>PowerPoint: one slide per inject<br/>Excel: MSEL]
```

The bowtie feeds the scenario and the draft injects; the decision trees feed the decision points, whose options can pick a branch in the timeline, and the return-to-operations stages. Recovery targets entered in Setup show up as decision factors and as time-triggered branches.

## The seven steps

The page shows the steps as tabs down the side panel, in order, with a tick when a step has its minimum content. The facilitator can jump between them freely.

### 1. Setup

- Title, exercise type (cyber or business continuity), format (half-day or full-day), date, location, sponsor, classification label (for example TLP:AMBER, printed on every output page).
- **Objectives:** 3 to 10, each with an optional NIST CSF 2.0 function tag (Govern, Identify, Protect, Detect, Respond, Recover) and the capability it tests.
- **Scope:** systems in play (picked from the bowtie's application tags, such as HES, MDMS, OMS), and out-of-scope notes.
- **Participants:** player groups and roles (for example technical response, operations, executive, vendor), plus exercise staff (facilitator, evaluators, scribe, observers). Roles, not names, so the plan can be reused.
- **Ground rules:** a starter list (no-fault, respond with today's real plans, parking lot, information handling), editable.
- **Agenda:** generated from the modules, with welcome, briefing, breaks and hot wash added; times editable.

### 2. Scenario

- Link a bowtie: the one open on the Bowtie page, a saved file, or a library template. The planner stores a trimmed snapshot, as the tree page does.
- **Threat path:** pick the threat (or threats) that starts it and the consequence(s) it reaches.
- **Barrier outcomes:** every barrier on that path gets a play state: *holds*, *fails*, *degraded* or *unknown (let players decide)*. Failing barriers are what make the story move; holding barriers become good-news injects.
- **Narrative:** a short player-facing summary, and a separate **facilitator-only ground truth** (what is really going on), which never appears in player outputs.
- A small read-only bowtie view highlights the chosen path, with failed barriers marked.

### 3. Timeline (injects in modules)

- **Modules** default to Detection and escalation, Containment and coordination, and Recovery and return to operations. Add, rename or reorder them.
- **Injects:** each has an exercise clock time (for example T+0:20 or 14:45 on day 1), a title, the player-facing text, delivery method (verbal, email, phone call, video, document), audience (player groups), expected actions, a facilitator note, and links to the bowtie items it exercises.
- **Generate from the bowtie:** one draft inject per step along the path (threat appears, each failed preventive barrier, top event, each failed or degraded mitigating barrier, consequence lands). The facilitator edits the wording.
- **Discussion questions** per module, with links to objectives.
- **Branches:** a fork in the timeline with a condition and two or more tracks, each track a short list of injects that rejoin the main line or end the module. Conditions are either a *decision* ("if players choose to cut the MDMS-to-HES link") or a *time target* ("if the system is not restored by T+12h"). See Recovery targets.
- Shown as a lane per module on a horizontal time axis, with forks drawn as split lanes; a Table view gives the Master Scenario Events List (MSEL) as rows.

### 4. Decision points

- A decision point sits on the timeline at a time or after an inject. It holds the question to put to players, who holds the authority, and the options.
- **Link a decision tree:** pick a tree from a linked trees file (or the starter trees). The point can name the tree's starting node, so the guide prints that part of the tree. Options can be filled from the tree's answers and actions, with each action's disruption, time to implement and reversibility shown as prompts.
- **Decision factors:** the recovery targets that bear on the choice, plus free-text factors (cost, safety, legal, customer impact).
- An option can point to a branch track, so the decision drives the timeline.

### 5. Return to operations

Getting back to normal gets its own step. Most published tabletop templates stop at containment or a short recovery module; this step borrows from contingency planning practice (the recovery and reconstitution phases in NIST SP 800-34) and is added on purpose, even though HSEEP does not require it.

- **Stages separated by gates.** Restoration runs in stages. Each gate has entry criteria (what must be true before going further, such as containment confirmed or credentials rotated), the role that approves it, and the recovery target it serves.
- **Steps in each stage:** action, owner role, prerequisites, verification (how the team knows it worked), rollback if it fails, linked bowtie barriers (usually the ones being restored) and linked decision tree actions.
- **Re-enable ladder.** Functions switched off during containment come back in rungs, for example manual with approval, then rate-limited, then normal. Each rung names the evidence needed and how long to wait before the next.
- **Reconciliation.** Checks that systems agree again after the incident: records that disagree, backlog to replay, data lost inside the RPO to re-enter.
- **Heightened monitoring.** How long, what is watched, and what sends the team back to containment (drawn as a branch back).
- **Customer and stakeholder steps:** corrections, fee waivers, notices that service is back.
- **Exit criteria (all clear):** what closes the incident and hands back to normal operations, and which residual risks are accepted by whom.

**In the exercise,** the last module plays the gates as injects and decision points ("the vendor asks to turn the function back on: do the gate's criteria hold?"). Stages can be timed against RTO and MTD, and a gate that fails is a branch. **In the outputs,** the guide gets a return-to-operations runbook appendix, the deck a slide per gate, and the AAR a return-to-operations section where each gate is rated and gaps become improvement plan rows.

### 6. Evaluation

- Each objective gets evaluation criteria (what "performed" looks like), the injects and decision points where evidence is expected, and the evaluator track (technical, executive, both).
- **Rating scale:** P (performed), PwC (performed with challenges), N (not performed), N/O (not observed).
- **Timing milestones:** a starter list (first anomaly recognized, incident declared, incident command stood up, executive notified, vendor escalated, first containment decision, first external report, first customer message, return to operations agreed), editable, each optionally with a target time.
- **Decision log** columns for evaluators to fill by hand.

### 7. Outputs

One click builds the package: facilitator guide, participant handout, slide deck, evaluator sheet and AAR / IP template (details below).

## Recovery targets (RTO, RPO, MTD)

Recovery targets live in the plan as decision factors and as time-triggered branches, not as a separate dashboard.

- **Recovery Time Objective (RTO):** target time to restore a process or system.
- **Recovery Point Objective (RPO):** how much data can be lost, measured back from the incident.
- **Maximum Tolerable Downtime (MTD):** the point where the outage itself causes serious harm. RTO must sit inside MTD.

**Where they are entered.** A *recovery targets* list in Setup: one row per process or system (name, linked application tag, RTO, RPO, MTD, source such as "BIA 2026", owner). Trees already store RTO and MTD; when a linked tree has them, the planner offers them as defaults.

**As decision factors.** A decision point lists the targets that bear on it, for example "MDMS RPO 4h" or "billing MTD 72h". The guide prints each with the time left at that point on the exercise clock, for example "HES down 6h: RTO 4h passed, MTD in 6h".

**As time-triggered branches.** The planner can add a *target check* to the timeline at any RTO or MTD: "At T+12h (HES MTD): if restoration is not done, go to the escalation track; otherwise the recovery track." In planning this is a fork the facilitator chooses at run time. In the live run later, the clock picks the branch.

**Checks the planner does.** It warns when RTO is greater than MTD, when a linked tree action's time to implement would push past a target at the point it is used, and when no inject reaches a target that the objectives mention. This also covers the RTO / MTD comparison left open in the decision tree spec.

## Data model

One exercise per file, saved as `*.tabletop.json` with `format: "tabletop"`, `version: 1`. Links to the other pages follow the tree page's rule: point at a **stable key**, keep the random `id` only as a hint for one saved file, keep a label for display, and store a trimmed snapshot so the exercise still prints when the source file is not open. The planner never writes to bowtie or tree files.

```json
{
  "format": "tabletop", "version": 1,
  "title": "", "type": "cyber | continuity", "format_length": "half-day | full-day",
  "date": "", "location": "", "sponsor": "", "classification": "TLP:AMBER",
  "objectives": [{ "id": "o1", "text": "", "csf": "DE", "criteria": "", "track": "technical | executive | both" }],
  "scope": { "apps": ["HES", "MDMS"], "notes": "" },
  "roles": [{ "id": "r1", "group": "Technical response", "name": "SOC manager", "kind": "player | facilitator | evaluator | scribe | observer" }],
  "groundRules": [""],
  "targets": [{ "id": "t1", "name": "HES", "app": "HES", "rto": "4h", "rpo": "1h", "mtd": "12h", "source": "BIA 2026", "owner": "" }],

  "bowtie": {
    "label": "", "file": "",
    "snapshot": { "hazard": "", "topEvent": "", "threats": [], "consequences": [] },
    "path": { "threats": [{ "key": "", "id": "", "label": "" }], "consequences": [] },
    "barrierPlay": [{ "key": "", "id": "", "label": "", "state": "holds | fails | degraded | open" }]
  },
  "trees": { "label": "", "snapshot": [{ "key": "", "name": "", "rootKey": "", "nodes": [] }] },
  "narrative": "", "groundTruth": "",

  "modules": [{
    "id": "m1", "name": "Detection and escalation", "start": "T+0:00", "questions": [{ "text": "", "objectives": ["o1"] }],
    "items": [
      { "kind": "inject", "id": "i1", "at": "T+0:20", "title": "", "text": "", "delivery": "email",
        "audience": ["r1"], "expected": "", "note": "", "links": [{ "key": "", "label": "" }], "objectives": ["o1"] },
      { "kind": "decision", "id": "d1", "at": "T+1:10", "question": "", "authority": "r3",
        "tree": { "key": "", "nodeId": "" }, "factors": [{ "target": "t1", "which": "rto" }], "freeFactors": [""],
        "options": [{ "text": "", "actionKey": "", "goTo": "b1:track2" }] },
      { "kind": "branch", "id": "b1", "at": "T+12:00",
        "when": { "type": "decision | time", "decision": "d1", "target": "t1", "which": "mtd" },
        "tracks": [{ "id": "track1", "name": "Restored in time", "items": [], "then": "rejoin | end-module" }] }
    ]
  }],

  "returnToOps": { "stages": [{ "id": "s1", "name": "", "steps": [{ "text": "", "owner": "r2", "prereq": "", "verify": "", "rollback": "", "links": [], "actionKey": "" }],
      "gate": { "name": "", "criteria": [""], "approver": "r3", "target": "t1", "onFail": "b2" } }],
    "ladder": [{ "function": "Remote disconnect", "rungs": [{ "text": "", "evidence": "", "wait": "7d" }] }],
    "monitoring": { "length": "24h", "watch": "" }, "exit": [""] },
  "evaluation": { "scale": ["P", "PwC", "N", "N/O"], "milestones": [{ "name": "Incident declared", "target": "" }] },
  "agenda": [{ "at": "0:00", "segment": "Welcome and ground rules" }],
  "aar": { "dueDays": 14, "ipDueDays": 28 }
}
```

**Keys and links.**

- Bowtie items use the stable `key` that the Bowtie page already keeps on library threats, consequences and barriers (keys are restored from labels for older files).
- Trees need one small addition on the tree page: a stable tree `key`, set to the starter template id (for example `ransomware`) for starter trees and generated once and saved for user trees. Library actions already have stable keys (for example `brief`).
- A decision option's `actionKey` points at a library action, so the guide can print its disruption, time to implement and reversibility.
- Hash links in the same style as today: `tabletop.html#inject=<id>`, and `decision-tree.html#root=<key>` from a decision point. The Bowtie page and the tree page show nothing new in v1, but a later "used in exercises" list could read the planner's autosave.

**Time.** Exercise clock times are stored as `T+h:mm` offsets (or `D2 T+3:00` for multi-day), with an optional start wall-clock time for printing. Targets accept `30m`, `4h`, `3d`.

## Fit with the existing pages

| Convention today | In the planner |
| --- | --- |
| **Page switch** (blue, top left): Bowtie / Decision trees | Becomes three segments: Bowtie / Decision trees / Tabletop, on all three pages. Short labels below about 1960px wide, as now |
| **Areas** (indigo): Diagram, Table, Present (Walk through on the tree page) | **Plan** (the seven steps in the side panel, timeline drawn in the main area), **Table** (MSEL: one row per inject, decision point and branch, editable), **Present** (preview of the outputs, page by page) |
| **View / Edit switch** (teal / amber), remembered per page | Same. View is a read-only review of the plan; Edit allows changes |
| **File ▾ menu**: New, templates, Open, Save As, Save as template, auto-save every 5 minutes; disk icon is Save (Ctrl+S), orange dot when unsaved; writes back through the File System Access API in Chrome and Edge | Same menu. "Starter exercises…" in place of templates; a generic starter ships in the repo, and private ones (such as the AMI series) load from a connected templates folder |
| **Exports**: paginated PDF through the print dialog (landscape cover, portrait pages), PowerPoint 16:9 with the in-page writer, Excel in Table | Same code paths. Word (.docx) for the guide, handout, evaluator sheet and AAR / IP, from a new in-page Word writer that reuses the PowerPoint export's ZIP code; PowerPoint for the briefing deck, one slide per inject; Excel for the MSEL. Pages and slides numbered |
| **Linking** another page's data: "use the one open in this browser" (localStorage) or "link a file…" | Same two choices for the bowtie (`bowtie-studio.v1`) and the trees (`decision-trees.v1`) |
| **Autosave, undo / redo, themes** (light, dark, print), Help (`?`) per area, global search (Ctrl+K) | Same. Autosave key `tabletop.v1`; search covers injects, questions and notes |
| **Security**: strict Content Security Policy with no network, `esc()` / `md()` for all text, `normalize()` on every file read | Same. Every new field joins the hostile-string tests; the facilitator-only ground truth and notes are never written to player outputs, with a test that checks it |

The AI edition now adds Ask Claude for tabletop exercise plans (see the README); v1 itself stays offline like the other pages.

## Outputs

All outputs carry the classification label in the header and footer of every page or slide. "Facilitator only" content never reaches a player output.

| Output | Format | Audience | Contents |
| --- | --- | --- | --- |
| Facilitator guide | Word | Facilitator, staff | Purpose, objectives, scope, roles, ground rules, agenda, scenario narrative and ground truth, path bowtie with failed barriers marked, MSEL by module with branches and target checks, discussion questions, decision points with tree excerpts and factors, return-to-operations runbook appendix, facilitator notes |
| Participant handout | Word | Players | Purpose, objectives, ground rules, agenda, roles, a short scenario starter. No injects ahead of time, no ground truth |
| Briefing deck | PowerPoint | Everyone, on screen | Title, ground rules, agenda, scenario starter, module title slides, then one slide per inject, one per decision point (question, options, factors) and one per return-to-operations gate, hot wash slide |
| MSEL | Excel | Facilitator, controllers | One row per inject, decision point, branch and gate: time, module, title, delivery, audience, expected actions, objectives |
| Evaluator sheet | Word | Evaluators | Objectives with criteria and P / PwC / N / N/O boxes, evidence column, timing milestones, decision log, gate checklist |
| AAR / IP template | Word | Exercise lead | See below |

Word files can be saved as PDF from Word when a fixed copy is needed.

**After-action report and improvement plan template.** Follows the HSEEP layout. Prefilled from the plan: exercise overview (name, date, type, sponsor, scope, participants by group), objectives with their CSF tags, scenario summary (player-facing narrative and the bowtie path), timeline of modules, and the list of decision points. Left blank for hand entry: rating per objective, strengths, areas for improvement, observations by objective, analysis of timing milestones, and the improvement plan table (finding, corrective action, capability, owner, start date, due date, status). Default due dates print as "AAR within 14 days, IP within 28 days". It also has a return-to-operations section listing each gate for rating. Delivered as a Word file so it can be filled in on screen. The live run will fill the blanks later.

## Baseline test case: MDMS compromise leads to bulk remote disconnects

This is the case every v1 feature is tested against. An attacker gains control of the Meter Data Management System (MDMS) and uses its link to the head-end system (HES) to send remote disconnect commands: first a few by hand, then a script that sends them in bulk. Recovery target values below are placeholders to set from the utility's business impact analysis.

### Bowtie

| Part | Content (library key where one exists) |
| --- | --- |
| Hazard | Remote connect / disconnect capability in the AMI system |
| Top event | Unauthorized remote disconnect commands sent from the MDMS |
| Threats | Compromised MDMS administrator or operator account; exploited MDMS or cloud tenant vulnerability; abuse of the MDMS-to-HES integration service account (`u_integration_abuse`); malicious insider (`insider_malicious`) |
| Preventive barriers | Phishing-resistant MFA and PAM for MDMS admins (`mfa_phish`, `pam`); pre-disconnect exception review, including a matching CIS service order (`u_disconnect_review`); two-person approval for bulk commands (`u_cmd_approval`); command rate limits and bulk-disconnect thresholds at the HES (`u_cmd_limits`); life-support accounts blocked from remote disconnect (`u_lifesupport_flag`); least-privilege integration account (`least_priv`) |
| Consequences | Customers lose power, including medically vulnerable customers; safety risk (heat, cold, medical equipment); regulatory violation and reporting; reputational harm; grid stress when many meters reconnect at once (cold load pickup) |
| Mitigating barriers | Command anomaly detection and auto-halt (`u_cmd_anomaly`); suspend the remote disconnect function or cut the MDMS-to-HES integration (`kill_switch`); rapid bulk reconnect procedure (`u_rapid_reconnect`); coordination with the grid control room (`u_grid_coord`); priority outreach to medically vulnerable customers; customer communications (`u_customer_comms`); regulatory reporting (`u_reg_report`); AMI incident response playbook (`u_ami_ir`) |

**Play states for the exercise:** MFA *fails* (credential phished), service order check *fails* (the MDMS path skips it), bulk threshold *degraded* (set too high to catch a slow script), anomaly detection *open* (players say whether they would see it), life-support block *holds* for flagged accounts but some medically vulnerable customers are not flagged.

### Decision trees

- **Starter tree "Unauthorized remote disconnects"** (already on the tree page) as the main response tree, rooted at the top event's consequence.
- **New tree: "Contain a compromised MDMS"**, mitigation side. Trigger: disconnects with no service order traced to MDMS. Decision: is the source one account or the integration itself? Actions, least to most drastic: disable the account and revoke its sessions; rotate the integration credential; block disconnect commands from the MDMS at the HES; suspend remote disconnect for the whole fleet; cut the MDMS-to-HES connection (loses meter reads and billing data flow too). "If not possible" fallback: ask the HES vendor to suspend commands.
- **New tree: "Reconnect wrongly disconnected customers"**. Decision: is the attacker contained? If not, field crews reconnect priority customers by hand. If so, staged bulk reconnect in batches agreed with the grid control room, medically vulnerable customers first.

### Tabletop plan

| Clock | Item | Content |
| --- | --- | --- |
|  | **Module 1: Detection and escalation** |  |
| T+0:00 | Inject | Call center gets three calls from customers whose power is off; accounts are paid and have no service order |
| T+0:25 | Inject | Metering operations finds 14 remote disconnects in the HES log over the last hour, all issued through the MDMS integration |
| T+0:45 | Decision point | Is this an incident? Who declares it? Tree: "Unauthorized remote disconnects", first decision. Factors: number of customers affected, any medically vulnerable customers |
|  | **Module 2: Bulk disconnects and containment** |  |
| T+1:10 | Inject | Disconnects jump to several hundred in ten minutes in one area; MDMS audit log shows a scripted job under an admin account |
| T+1:20 | Decision point | Which containment step? Tree: "Contain a compromised MDMS". Factors: MDMS RTO (placeholder 8h), billing data RPO (placeholder 24h), cost of losing reads |
| T+1:20 | Branch (decision) | Track A: the team suspends remote disconnect fleet-wide (disconnects stop). Track B: the team only disables the account (a second account resumes disconnects at T+1:50) |
| T+2:00 | Inject | A customer on home oxygen is among those disconnected and is not flagged in CIS |
| T+2:15 | Decision point | External reporting: regulator, E-ISAC, law enforcement, cyber insurer. Who approves the first public statement? |
|  | **Module 3: Reconnect and return to operations** |  |
| T+3:00 | Decision point | Reconnect now or wait until containment is confirmed? Tree: "Reconnect wrongly disconnected customers". Factors: customer reconnect target (placeholder 4h), grid control room limits on load per batch |
| T+4:00 | Branch (time) | Target check at the reconnect target: if reconnects are not done, go to the field crew track; otherwise the restoration track |
| T+6:00 | Inject | Forensics confirm the credential was phished; the vendor asks when to turn remote disconnect back on |
| T+6:15 | Decision point | What evidence is needed before remote disconnect and the MDMS link are restored? |

**Objectives (draft):** detect unauthorized disconnects from customer and log signals (Detect); declare and escalate within a set time (Respond); contain at the right level without losing more function than needed (Respond); protect medically vulnerable customers (Respond); report externally on time (Govern); reconnect safely with grid coordination (Recover); set criteria to restore remote disconnect (Recover).

### Return to operations

Module 3 plays these stages. Reconnecting customers starts before containment is confirmed; everything else waits for a gate. Monitoring windows are placeholders.

| Stage | Steps | Gate to pass before the next stage |
| --- | --- | --- |
| 1. Restore customers | Field crews reconnect medically vulnerable customers first; once MDMS disconnect commands are blocked at the HES, bulk reconnect in batches agreed with the grid control room; read back meter status to confirm | **Containment confirmed:** compromised accounts disabled, all MDMS admin and integration credentials rotated, entry path found and closed, no unauthorized commands for a monitoring window (placeholder 24h). Approved by the incident lead and CISO |
| 2. Restore the MDMS-to-HES link | Reconnect with a new least-privilege integration account; data flow first (reads and events), then commands other than disconnect; watch message counts and command logs | Message counts match expected; no unexpected commands |
| 3. Reconcile | Compare connect status in HES, MDMS and CIS for every affected meter and fix mismatches; replay missed reads (RPO gap); billing corrections and fee waivers; update life-support flags, including customers found during the incident | **Remote disconnect may come back:** the failed barriers are fixed or covered (two-person approval for bulk commands, lower bulk thresholds, service-order check, life-support flags). Approved by the metering manager and CISO |
| 4. Re-enable ladder | Single disconnects with two-person approval only, then rate-limited batches, then the normal schedule; each rung after a clean period (placeholder 7 days) | **All clear:** monitoring period ends clean; regulator and customers updated; residual risks accepted by a named role; AAR scheduled |

A failed gate is a branch back to containment, for example a second unauthorized command during the monitoring window.

This case is close to one of the AMI research scenarios, but it starts at the MDMS in the cloud tenant rather than at the head-end, and it is written here from your description, so it can go in the public repo as the generic starter.

## End-to-end mode and exercise templates (added Dec 14, 2026)

Ben found the pages hard to use end to end: the Bowtie page could have one scenario open while the tabletop planned another. Now there are two modes, chosen with a button next to the page switch on every page:

- **Standalone** keeps the behavior above: each page has its own document, linked by hand.
- **End-to-end** groups one bowtie, its decision trees and its exercise into a **scenario**. The Bowtie page is the entry point; the trees and the exercise always follow its bowtie, and a bar under the header names the scenario and links the three pages in order. Scenarios can be switched, renamed, deleted, and saved or opened as one `.scenario.json` file. The "Open in Bowtie" handoff and the link buttons are replaced by the scenario note in this mode.

**Templates and building blocks.** The planner now has reusable blocks (roles, objectives with CSF tags and criteria, injects, decision points, return-to-operations stages with gates, re-enable ladders) and fifteen ready-made exercises built from them, one per end-to-end set, besides the MDMS baseline: cybersecurity (ransomware, BEC, cloud admin takeover, supply chain, OT intrusion), AMI (head-end ransomware, tampered firmware, backhaul outage, manipulated meter data), AMI 2.0 (malicious meter app, optical-port changes) and grid modernization (DER aggregator dispatch, SCADA communications loss, substation attack, DR platform failure). Exercises adapt to the bowtie's hosting choices. Any other bowtie gets a draft. The AMI research series stays private: the sets use only generic content written from public guidance, not its scenario details.

## Version 1 and later

| Area | Version 1 | Later |
| --- | --- | --- |
| Setup | All fields above, recovery targets list, generated agenda | Reusable recovery target library shared across exercises; BIA import from Excel |
| Scenario | Link one bowtie, pick the path, set barrier play states, narrative and ground truth, path view | Several bowties in one exercise (chained campaigns, like a full-day capstone) |
| Timeline | Modules, injects, discussion questions, generate draft injects from the path, decision and time branches, timeline and MSEL table | Drag to retime; per-group inject routing; attachments (mock emails, screenshots) |
| Decision points | Link a tree and starting node, options from tree actions, recovery target factors, option leads to a branch | Show the whole tree inline and walk it during the run |
| Evaluation | Criteria per objective, P / PwC / N / N/O, milestones with targets, decision log | Scoring in the app during the run |
| Outputs | Facilitator guide, handout, evaluator sheet, AAR / IP template as Word; deck as PowerPoint, one slide per inject; MSEL as Excel. Return-to-operations stages, gates and re-enable ladder | PDF straight from the page; prefilled AAR from a live run; gate sign-off during the run |
| Starters | One generic cyber and one generic business continuity starter in the repo; private starters from a templates folder | Starter packs by sector |
| Live run | Not in v1 | Facilitator console: exercise clock, inject release, automatic time branches, decision log, evaluator scoring, AAR filled from the run |
| Other pages | Three-way page switch; stable tree keys on the tree page | "Used in exercises" on bowtie barriers and trees; barrier status "gap found in exercise" fed back from the AAR |

**Tests for v1** (same style as today): `test_tabletop_basics` (build an exercise through all six steps, save and reopen, every output builds), `test_tabletop_link` (bowtie and tree links by key, snapshots, branches and target checks), `test_tabletop_security` (hostile strings in every field, hostile linked files, tampered storage, no facilitator-only text in player outputs), plus the page switch test on all three pages. Run the security scan when v1 is done.

## Open questions for Ben

Decided on 2026-12-13: one slide per inject; Word over PDF for documents; return to operations is a full step even beyond the public standards; build v1 on an experimental branch with a draft pull request.

- [ ] **AMI series as starters:** ship the nine AMI scenarios as private starter exercises (loaded from your templates folder, never committed), or keep them out entirely and ship only the generic starters?
- [ ] **Recovery targets:** type them in per exercise (v1 plan), or keep a reusable list from day one?
- [ ] **Business continuity scenarios:** is the bowtie with an outage as the top event enough, or do you also want a scenario that starts from a recovery target list alone, with no bowtie?
- [ ] **One bowtie per exercise in v1:** fine, with chained multi-bowtie campaigns later?
- [ ] **Branches:** two tracks per fork enough, or do you need three or more (for example early, on time, late)?
- [ ] **Generic starters:** the MDMS disconnect case ships as the cyber starter; for business continuity, loss of a data center?
- [ ] **Placeholder targets in the baseline case:** MDMS RTO 8h, billing RPO 24h, reconnect 4h, 24h containment window, 7 days per re-enable rung. Replace with your real numbers?
