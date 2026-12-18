# Risk Studio

Browser-based tools for analyzing risk and planning the response: **bowtie diagrams**, **incident decision trees** and (experimental) **tabletop exercise planning**. No install, no server, no dependencies and no network access: open `index.html` in a browser.

The tools share one look, one File menu and a switch at the top left of every page, and they link to each other: decision trees start from a bowtie's threats and consequences, and their response actions point back to the bowtie's barriers.

| Page | File | What it is for |
|---|---|---|
| **Bowtie** | `index.html` | Map how a risk event happens and how it is prevented and mitigated |
| **Decision trees** | `decision-tree.html` | Decide which response measures to take during an incident, and in what order |
| **Tabletop** (experimental) | `tabletop.html` | Plan a tabletop exercise for a cyber incident or a business continuity event from a bowtie and decision trees |

## Standalone or end to end

Every page has a round mode button next to the page switch.

- **Standalone** (the default, gray): each page keeps its own document, as before. Pages link to each other only when you link them by hand.
- **End-to-end** (purple): the bowtie, its decision trees and its tabletop exercise belong to one **scenario**, and every page shows that scenario. The **Bowtie page is the entry point**: start a scenario there from a template, the guided builder or a file. A purple bar under the header names the scenario and links the pages in order (**1 Bowtie → 2 Decision trees → 3 Tabletop**). The trees always link the scenario's bowtie, and the tabletop always uses the scenario's bowtie and trees; the first time you open them they are built for you. Switch scenarios from the bar, and save or open a whole scenario as one `.scenario.json` file.

Switching modes never deletes anything: standalone documents and scenarios are stored separately, and old files and autosaves open as before.

### End-to-end sets

Sixteen ready-made scenarios, each a bowtie, its decision trees and a tabletop exercise built from reusable building blocks (roles, objectives, injects, decision points, return-to-operations stages and gates, re-enable ladders). They are marked **End-to-end set** in the Bowtie page's templates and listed in the Tabletop page's starter exercises.

| Area | Scenarios |
|---|---|
| Cybersecurity | Ransomware in corporate IT; business email compromise and payment fraud; cloud administrator account takeover; compromised software update from a trusted supplier; intrusion reaching the operations network |
| AMI | MDMS compromise with bulk remote disconnects; ransomware taking down the head-end; tampered meter firmware; regional collector backhaul outage; manipulated meter data reaching billing |
| AMI 2.0 | Malicious app on smart meters; unauthorized meter changes through the optical port |
| Grid modernization | Unsafe DER dispatch through an aggregator; loss of SCADA communications; physical attack on a substation; demand response platform failing before a peak |

The exercises adapt to where the bowtie says systems are hosted (set in the guided builder): a vendor-hosted system adds a vendor inject, a decision on the vendor connection and a vendor assurance gate; a cloud-hosted one adds a cloud tenant inject; on premises adds shared-infrastructure and backup questions. A bowtie with no set still gets a draft exercise built from its threat path and trees. Content is generic, written from public guidance (FEMA HSEEP, CISA Tabletop Exercise Packages, NIST SP 800-61r3, 800-84 and 800-34, NERC GridEx lessons, NERC CIP-008 and EOP-004); recovery target values are placeholders for your business impact analysis.

## Quick start

1. Download or clone this repository.
2. Open `index.html` in Chrome, Edge or Firefox.
3. Every page opens blank. Pick a template from **File ▸ New from template…** or use the guided builder, then use the **Bowtie / Decision trees / Tabletop** switch at the top left to move between the pages.
   Each page shows one document at a time: New, a template and Open replace it, and ask first (Cancel, Save first or Replace) if it has changes that are not saved to a file.
4. To keep all three pages on one scenario, click the mode button (Standalone) and turn on **End-to-end**, or pick **Start end-to-end →** on a template marked End-to-end set.

Work autosaves in the browser. Use the disk button next to **File** (or Ctrl+S) to save to a file, and **File ▸ Save As…** (Ctrl+Shift+S) to save a new copy. `examples/` has sample screenshots and a sample presentation PDF. The key user journeys, with diagrams, are in [docs/USER-JOURNEYS.md](docs/USER-JOURNEYS.md).

## Bowtie

- Automatic bowtie layout: hazard, top event, threats, preventive and mitigating barriers, consequences, escalation factors and their controls
- Barrier effectiveness, type, owner (picked from a reusable owner list), framework reference and implementation status (implemented / in progress / planned / not implemented)
- Template library and guided builder, grouped by category:
  - Cybersecurity (ransomware, data breach, BEC, privileged account takeover, cloud exposure, DDoS, supply chain, insider, OT historian)
  - Electric Utility - AMI (cellular backhaul loss, meter non-communication, remote disconnect, firmware, head-end outage, data integrity, AMI 2.0 / distributed intelligence meter apps, edge analytics, privacy, optical port reprogramming, manual reads)
  - Electric Utility - Grid Modernization (transformer load management, Volt/VAR optimization and CVR, energy efficiency M&V, demand response, DERMS and DER aggregators, revenue assurance, retail choice and load settlement, load research), with descriptions citing DOE, NREL, NERC/NATF, ERCOT and NRECA sources
  - Electric Utility - Other (loss of SCADA communications, substation physical intrusion)
- Hosting-aware tailoring: set where each system (HES, MDMS, CIS, data platform, NAN, etc.) is hosted (utility data center, on-premise OT network, corporate or vendor cloud on Azure, AWS or Google Cloud, SaaS), and threats, controls, owners and consequences adapt. Hosting shows on the application tags (dashed = vendor or third-party operated, cloud mark = cloud-hosted) and can be changed per app in the Applications panel
- Application tags on every box (HES, MDMS, CIS, NAN, IAM, EMAIL, ...) with a key at the bottom; auto-assigned in templates and editable per box; add your own applications (saved in the browser and in diagram files)
- Markdown descriptions with framework mapping (CIS v8, NIST CSF 2.0, NERC CIP, NISTIR 7628, IEC 62351, ANSI C12)
- Threat likelihood (with best-guess defaults) alongside consequence severity
- One primary type per threat (people, software, hardware, environment, third party, process) and consequence (financial, legal/regulatory, reputational, operational, customer, safety, privacy, environmental), shown as small icons with a key
- View-mode filters: likelihood, severity, application, owner, barrier status, effectiveness, text search
- Global search (🔍, Ctrl+K or /) across the diagram, library and templates, with results grouped by type
- Diagram, Table and Present areas with a View / Edit switch (View is read-only), each with a Help popup (`?`); collapsible side panel (`\`)
- Table mode: enter the bowtie as a grouped register (one row per barrier) with column groups for threat / consequence, barrier, escalation factor and escalation barrier. Edits update the diagram live; **Export to Excel** downloads both sides as an .xlsx workbook
- Presentation export to a paginated PDF (through the browser's print dialog) or to a PowerPoint deck of 16:9 slides with editable text
- Save and open JSON; export SVG and PNG

## Decision trees

For deciding which response measures to take during an incident and in what order. Some measures are more drastic, slower or harder to undo than others, and the trees make that visible.

- One tree per bowtie threat (prevention side) or consequence (mitigation side), built from triggers, decisions (questions with answers), actions and outcomes, with automatic left-to-right layout
- **If not possible** fallbacks: a dashed branch to a more drastic or slower option that replaces a step only when it cannot be done
- A shared action library: every action is rated once for disruption (1 to 5), time to implement, reversibility, evidence impact, adversary tip-off risk, approval level, effort, effectiveness and cost, and every tree that uses it shows the same ratings. Actions also record their framework reference
- **Linked to the bowtie**: each tree starts from a bowtie threat or consequence, and each action lists the bowtie barriers it supports. Starter actions come linked to Bowtie library barriers; link your own diagram (the one open on the Bowtie page, or a saved file) to pick from its threats, consequences and barriers too. On the Bowtie page, a selected barrier lists the response actions linked to it, a threat or consequence lists the trees that start from it, and **Open in Decision trees** jumps to them
- Trees have stable keys, so the tabletop planner can link a decision point to a tree and keep the link when the file is saved again
- Twenty-four starter trees built from published guidance where it exists:
  - Cybersecurity: ransomware (CISA #StopRansomware, CISA federal playbooks), business email compromise or account takeover, customer data breach (FTC Data Breach Response guide), privileged or cloud admin account takeover, DDoS (CISA, FBI and MS-ISAC DDoS guide), compromised software update (CISA and NIST supply chain guidance), insider data theft (CISA Insider Threat Mitigation Guide), cloud storage exposed to the public (AWS GuardDuty guidance), OT or control system compromise (CISA OT primary mitigations, NERC CIP-008-7)
  - Electric utility: AMI head-end system outage (NIST SP 800-34), loss of SCADA communications (NERC CIP-008-7), substation physical intrusion (NERC EOP-004-4), and trees based on common utility practice: unauthorized remote disconnects, containing a compromised MDMS, reconnecting wrongly disconnected customers, a defective meter firmware rollout, ransomware reaching the AMI back office, a tampered meter firmware image, a collector backhaul outage, suspect meter data reaching billing, a malicious or faulty meter app (AMI 2.0), an unauthorized local meter change, unsafe DER dispatch and a demand response platform failing before a peak
- Edit, View (filter actions, for example reversible and under 1 hour), Table (the action library as an editable register, with Excel export) and Walk through (step through a tree in an incident or tabletop exercise and export a timestamped decision log)
- Save and open JSON (several trees per file), SVG and PNG export, light, dark and print themes

## Tabletop exercise planner (experimental)

`tabletop.html` is for a facilitator who plans a tabletop exercise, for a cyber incident or business continuity, from a bowtie and its decision trees. It plans the exercise; running it live comes later, and the page may still change. The spec is in [docs/tabletop-planner-spec.md](docs/tabletop-planner-spec.md).

- Seven steps: **Setup** (objectives tagged with NIST CSF functions, roles, ground rules, agenda, recovery targets: RTO, RPO, MTD), **Scenario** (link a bowtie, pick the threat path, set each barrier to holds, degraded, fails or let players decide, narrative and facilitator-only ground truth), **Timeline** (modules of timed injects, discussion questions, decision points and branches; a branch forks on a decision or when a recovery target passes), **Decision points** (link decision trees by stable key, options from tree actions, time left against each target), **Return to operations** (stages with steps, gates with entry criteria and approvers, a re-enable ladder for functions switched off during containment), **Evaluation** (criteria per objective, timing milestones) and **Outputs**
- **Table** shows the Master Scenario Events List (MSEL); **Present** previews and exports the package: facilitator guide, participant handout, evaluator sheet and HSEEP-style after-action report and improvement plan (Word), briefing deck with one slide per inject (PowerPoint, 16:9) and the MSEL (Excel). Facilitator-only text never goes into the handout or deck
- Linked bowties and trees are copied into the exercise, so it prints without them; the planner never changes their files
- Starter exercise (the baseline case): an attacker takes over the MDMS and sends remote disconnects through the head-end, first by hand, then scripted in bulk. It comes with a matching bowtie template ("MDMS compromise: bulk remote disconnects") and decision trees. Recovery target values in it are placeholders
- Fifteen more exercises come with the end-to-end sets (see above), and any other bowtie gets a draft exercise in end-to-end mode
- Save and open `.tabletop.json`, View / Edit

## Shared features

- **Draft with AI** (experimental): the page writes a prompt for any chat AI (Copilot, ChatGPT, Gemini, Claude) and builds a bowtie, a decision tree or a whole tabletop exercise plan (from the linked bowtie's threat path and the linked trees' actions) from the pasted answer. The page itself stays offline.
- **Custom templates**: File ▸ Save as template, and a connected templates folder (see [custom-templates/README.md](custom-templates/README.md)) whose templates appear next to the built-in ones
- Autosave in the browser, undo and redo, and in-app Help (`?`) on every page
- Every new browser tab opens blank. **File ▸ Restore last session** brings back the draft that tab's page held last time; **File ▸ Clear data from this browser…** removes everything Risk Studio keeps in the browser (saved files are not touched)

## AI edition (Claude app)

[`ai-edition/`](ai-edition/README.md) builds a version of all three pages that runs as a Claude artifact, where **Ask Claude** builds or changes a bowtie, a decision tree or a tabletop exercise plan from a description. It adds to the pages at build time; the pages in this repository stay offline and unchanged.

## Tests

Automated browser tests (Playwright) live in [`tests/`](tests/). Run them with `python tests/run_all.py`; see [tests/README.md](tests/README.md).

## Security and dependencies

The pages have no dependencies and no network access. See [SECURITY.md](SECURITY.md) for the latest scan and security test results and [DEPENDENCIES.md](DEPENDENCIES.md) for the development-only tools used to test them.

## Notes

- Saved files and browser storage still use the `bowtie-studio` names from before the rename, so existing diagrams and links keep working.
- How it is built (pages, data, storage, links, exports, security, tests, with diagrams): [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
- Design notes for the decision tree page: [docs/decision-tree-notes.md](docs/decision-tree-notes.md).

## License

MIT. See [LICENSE](LICENSE).
