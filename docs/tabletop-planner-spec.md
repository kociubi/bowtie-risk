# Tabletop exercise planner: spec

Draft for review, 2026-12-13. Living version: the project's Claude Doc "Tabletop exercise planner: spec". No code yet.

A third page, `tabletop.html`, lets a facilitator plan a discussion-based tabletop exercise (cyber incident or business continuity) from a bowtie and its decision trees, and export the full exercise package. Live run comes later.

## What it is

The planner is a facilitator's build tool. It turns a bowtie (what can go wrong, and which barriers should stop it) and its decision trees (which response measures to take, in what order) into a ready-to-run exercise package.

- **Who uses it:** the exercise facilitator or planning team. Players never open it in v1; they get the exported handout and slides.
- **Exercise types:** cybersecurity incident, or business continuity (an outage of a process or system, whatever the cause). Both use the same steps; business continuity leans harder on recovery targets.
- **Format:** discussion-based tabletop, following the U.S. Homeland Security Exercise and Evaluation Program (HSEEP) structure: objectives, modules, injects, discussion questions, evaluation, after-action report (AAR) and improvement plan (IP).
- **Same app, third page:** `tabletop.html` sits next to `index.html` (Bowtie Studio) and `decision-tree.html`. Single file, offline, no dependencies, same look.
- **Reference example:** Ben's nine-scenario AMI tabletop series. Its structure (three modules, about nine timed injects, objectives tagged to NIST CSF functions, P / PwC / N / N/O ratings, timing milestones, AAR in 2 weeks and IP in 4) is the template for this design. Its scenario content is TLP:AMBER, so it is not quoted here and does not ship in the public repo.

## Facilitator flow

```mermaid
flowchart LR
  BT[Bowtie Studio] --> S2[2 Scenario<br/>threat path, barrier play]
  BT --> S3
  DT[Decision trees] --> S4
  S1[1 Setup<br/>objectives, roles, RTOs] --> S2 --> S3[3 Timeline<br/>injects, branches] --> S4[4 Decisions<br/>tree links, RTO/RPO/MTD] --> S5[5 Evaluation<br/>criteria, milestones] --> S6[6 Outputs]
  S4 -. options pick branches .-> S3
  S6 --> OUT[Facilitator guide, handout, deck, MSEL, evaluator sheet, AAR / IP template]
```

The bowtie feeds the scenario and the draft injects; the decision trees feed the decision points, whose options can pick a branch in the timeline. Recovery targets entered in Setup show up as decision factors and as time-triggered branches.

## The six steps

The page shows the steps as tabs down the side panel, in order, with a tick when a step has its minimum content. The facilitator can jump between them freely.

### 1. Setup

- Title, exercise type (cyber or business continuity), format (half-day or full-day), date, location, sponsor, classification label (for example TLP:AMBER, printed on every output page).
- **Objectives:** 3 to 10, each with an optional NIST CSF 2.0 function tag (Govern, Identify, Protect, Detect, Respond, Recover) and the capability it tests.
- **Scope:** systems in play (picked from the bowtie's application tags, such as HES, MDMS, OMS), and out-of-scope notes.
- **Participants:** player groups and roles (for example technical response, operations, executive, vendor), plus exercise staff (facilitator, evaluators, scribe, observers). Roles, not names, so the plan can be reused.
- **Ground rules:** a starter list (no-fault, respond with today's real plans, parking lot, information handling), editable.
- **Agenda:** generated from the modules, with welcome, briefing, breaks and hot wash added; times editable.

### 2. Scenario

- Link a bowtie: the one open in Bowtie Studio, a saved file, or a library template. The planner stores a trimmed snapshot, as the tree page does.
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

### 5. Evaluation

- Each objective gets evaluation criteria (what "performed" looks like), the injects and decision points where evidence is expected, and the evaluator track (technical, executive, both).
- **Rating scale:** P (performed), PwC (performed with challenges), N (not performed), N/O (not observed).
- **Timing milestones:** a starter list (first anomaly recognized, incident declared, incident command stood up, executive notified, vendor escalated, first containment decision, first external report, first customer message, return to operations agreed), editable, each optionally with a target time.
- **Decision log** columns for evaluators to fill by hand.

### 6. Outputs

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

  "evaluation": { "scale": ["P", "PwC", "N", "N/O"], "milestones": [{ "name": "Incident declared", "target": "" }] },
  "agenda": [{ "at": "0:00", "segment": "Welcome and ground rules" }],
  "aar": { "dueDays": 14, "ipDueDays": 28 }
}
```

**Keys and links.**

- Bowtie items use the stable `key` that Bowtie Studio already keeps on library threats, consequences and barriers (keys are restored from labels for older files).
- Trees need one small addition on the tree page: a stable tree `key`, set to the starter template id (for example `ransomware`) for starter trees and generated once and saved for user trees. Library actions already have stable keys (for example `brief`).
- A decision option's `actionKey` points at a library action, so the guide can print its disruption, time to implement and reversibility.
- Hash links in the same style as today: `tabletop.html#inject=<id>`, and `decision-tree.html#root=<key>` from a decision point. Bowtie Studio and the tree page show nothing new in v1, but a later "used in exercises" list could read the planner's autosave.

**Time.** Exercise clock times are stored as `T+h:mm` offsets (or `D2 T+3:00` for multi-day), with an optional start wall-clock time for printing. Targets accept `30m`, `4h`, `3d`.

## Fit with the existing pages

| Convention today | In the planner |
| --- | --- |
| **Page switch** (blue, top left): Bowtie / Decision trees | Becomes three segments: Bowtie / Decision trees / Tabletop, on all three pages. Short labels below about 1960px wide, as now |
| **Areas** (indigo): Diagram, Table, Present (Walk through on the tree page) | **Plan** (the six steps in the side panel, timeline drawn in the main area), **Table** (MSEL: one row per inject, decision point and branch, editable), **Present** (preview of the outputs, page by page) |
| **View / Edit switch** (teal / amber), remembered per page | Same. View is a read-only review of the plan; Edit allows changes |
| **File ▾ menu**: New, templates, Open, Save As, Save as template, auto-save every 5 minutes; disk icon is Save (Ctrl+S), orange dot when unsaved; writes back through the File System Access API in Chrome and Edge | Same menu. "Starter exercises…" in place of templates; a generic starter ships in the repo, and private ones (such as the AMI series) load from a connected templates folder |
| **Exports**: paginated PDF through the print dialog (landscape cover, portrait pages), PowerPoint 16:9 with the in-page writer, Excel in Table | Same code paths. PDF for the guide, handout, evaluator sheet and AAR template; PowerPoint for the briefing deck; Excel for the MSEL. Pages and slides numbered |
| **Linking** another page's data: "use the one open in this browser" (localStorage) or "link a file…" | Same two choices for the bowtie (`bowtie-studio.v1`) and the trees (`decision-trees.v1`) |
| **Autosave, undo / redo, themes** (light, dark, print), Help (`?`) per area, global search (Ctrl+K) | Same. Autosave key `tabletop.v1`; search covers injects, questions and notes |
| **Security**: strict Content Security Policy with no network, `esc()` / `md()` for all text, `normalize()` on every file read | Same. Every new field joins the hostile-string tests; the facilitator-only ground truth and notes are never written to player outputs, with a test that checks it |

The AI edition can add "Ask Claude to draft injects" later; v1 stays offline like the other pages.

## Outputs

All outputs carry the classification label in the header and footer of every page or slide. "Facilitator only" content never reaches a player output.

| Output | Format | Audience | Contents |
| --- | --- | --- | --- |
| Facilitator guide | PDF | Facilitator, staff | Purpose, objectives, scope, roles, ground rules, agenda, scenario narrative and ground truth, path bowtie with failed barriers marked, MSEL by module with branches and target checks, discussion questions, decision points with tree excerpts and factors, facilitator notes |
| Participant handout | PDF | Players | Purpose, objectives, ground rules, agenda, roles, a short scenario starter. No injects ahead of time, no ground truth |
| Briefing deck | PowerPoint and PDF | Everyone, on screen | Title, ground rules, agenda, scenario starter, then one slide per inject and per decision point (question, options, factors), module title slides, hot wash slide |
| MSEL | Excel | Facilitator, controllers | One row per inject, decision point and branch: time, module, title, delivery, audience, expected actions, objectives |
| Evaluator sheet | PDF | Evaluators | Objectives with criteria and P / PwC / N / N/O boxes, evidence column, timing milestones, decision log |
| AAR / IP template | PDF (Word later) | Exercise lead | See below |

**After-action report and improvement plan template.** Follows the HSEEP layout. Prefilled from the plan: exercise overview (name, date, type, sponsor, scope, participants by group), objectives with their CSF tags, scenario summary (player-facing narrative and the bowtie path), timeline of modules, and the list of decision points. Left blank for hand entry: rating per objective, strengths, areas for improvement, observations by objective, analysis of timing milestones, and the improvement plan table (finding, corrective action, capability, owner, start date, due date, status). Default due dates print as "AAR within 14 days, IP within 28 days". The live run will fill the blanks later.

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

This case is close to one of the AMI research scenarios, but it starts at the MDMS in the cloud tenant rather than at the head-end, and it is written here from your description, so it can go in the public repo as the generic starter.

## Version 1 and later

| Area | Version 1 | Later |
| --- | --- | --- |
| Setup | All fields above, recovery targets list, generated agenda | Reusable recovery target library shared across exercises; BIA import from Excel |
| Scenario | Link one bowtie, pick the path, set barrier play states, narrative and ground truth, path view | Several bowties in one exercise (chained campaigns, like a full-day capstone) |
| Timeline | Modules, injects, discussion questions, generate draft injects from the path, decision and time branches, timeline and MSEL table | Drag to retime; per-group inject routing; attachments (mock emails, screenshots) |
| Decision points | Link a tree and starting node, options from tree actions, recovery target factors, option leads to a branch | Show the whole tree inline and walk it during the run |
| Evaluation | Criteria per objective, P / PwC / N / N/O, milestones with targets, decision log | Scoring in the app during the run |
| Outputs | Facilitator guide, handout, evaluator sheet, AAR / IP template as PDF; deck as PowerPoint; MSEL as Excel | Word export of the AAR; prefilled AAR from a live run |
| Starters | One generic cyber and one generic business continuity starter in the repo; private starters from a templates folder | Starter packs by sector |
| Live run | Not in v1 | Facilitator console: exercise clock, inject release, automatic time branches, decision log, evaluator scoring, AAR filled from the run |
| Other pages | Three-way page switch; stable tree keys on the tree page | "Used in exercises" on bowtie barriers and trees; barrier status "gap found in exercise" fed back from the AAR |

**Tests for v1** (same style as today): `test_tabletop_basics` (build an exercise through all six steps, save and reopen, every output builds), `test_tabletop_link` (bowtie and tree links by key, snapshots, branches and target checks), `test_tabletop_security` (hostile strings in every field, hostile linked files, tampered storage, no facilitator-only text in player outputs), plus the page switch test on all three pages. Run the security scan when v1 is done.

## Open questions for Ben

- [ ] **AMI series as starters:** ship the nine AMI scenarios as private starter exercises (loaded from your templates folder, never committed), or keep them out entirely and ship only the generic starters?
- [ ] **Recovery targets:** type them in per exercise (v1 plan), or keep a reusable list from day one?
- [ ] **Business continuity scenarios:** is the bowtie with an outage as the top event enough, or do you also want a scenario that starts from a recovery target list alone, with no bowtie?
- [ ] **One bowtie per exercise in v1:** fine, with chained multi-bowtie campaigns later?
- [ ] **Deck format:** one slide per inject (good for projection), or one slide per module with all its injects?
- [ ] **AAR format:** PDF in v1 is enough, or is Word needed now so it can be filled in electronically?
- [ ] **Branches:** two tracks per fork enough, or do you need three or more (for example early, on time, late)?
- [ ] **Generic starters:** which two? Suggestion: ransomware on a core business system (cyber) and loss of a data center (business continuity).
- [ ] **Build approach:** straight to a v1 pull request, or an experimental branch and draft PR first, as you did for search?
