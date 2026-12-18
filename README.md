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

Twenty-three ready-made scenarios, each a bowtie, its decision trees and a tabletop exercise built from reusable building blocks (roles, objectives, injects, decision points, return-to-operations stages and gates, re-enable ladders). They are marked **End-to-end set** in the Bowtie page's templates and listed in the Tabletop page's starter exercises.

| Area | Scenarios |
|---|---|
| Cybersecurity | Ransomware in corporate IT; business email compromise and payment fraud; cloud administrator account takeover; compromised software update from a trusted supplier; intrusion reaching the operations network |
| AMI | MDMS compromise with bulk remote disconnects; ransomware taking down the head-end; tampered meter firmware; regional collector backhaul outage; manipulated meter data reaching billing |
| AMI 2.0 | Malicious app on smart meters; unauthorized meter changes through the optical port |
| Data platform | Bulk data exfiltration; misconfigured storage or access; sensitive data without classification; insider or compromised account misuse; corrupted or poisoned data; ransomware or destruction of the platform; privacy or CEII violation |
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
  - Enterprise Data Platform (data lake, lakehouse and warehouse: bulk exfiltration, misconfigured storage and access, unclassified sensitive data, insider or compromised-account misuse, poisoned or corrupted data, ransomware or destruction of the platform, privacy and CEII violations; hosting-aware through the data platform system)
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

## Catalog of scenarios and building blocks

Everything built into the Bowtie page: the templates, the end-to-end scenario sets and the building-block library (threats, preventive and mitigating barriers, consequences and escalation factors, by category). The tables below are generated from the app, so they match it exactly. After changing templates or the library, refresh them with `python tools/gen_catalog.py --write`.

<!-- CATALOG:START (generated by tools/gen_catalog.py) -->
### Bowtie templates (39)


**Cybersecurity** (9)

| Template | Top event | Threats | Consequences | Systems (hosting-aware) |
|---|---|---|---|---|
| Ransomware | Ransomware executes in the corporate network | 5 | 5 | - |
| Customer data breach | Unauthorized access to customer data | 5 | 4 | - |
| Business email compromise | Fraudulent payment instruction accepted | 4 | 4 | - |
| Privileged account takeover | Privileged account compromised | 5 | 4 | - |
| Cloud data exposure | Data exposed to the public internet | 4 | 4 | - |
| DDoS on online services | Service overwhelmed and unavailable | 3 | 4 | - |
| Supply chain compromise | Malicious code or access via a trusted supplier | 3 | 4 | - |
| Insider data theft | Confidential data removed by an insider | 4 | 4 | - |
| OT / ICS historian compromise | Compromise of ICS data historian server | 5 | 6 | - |

**Electric Utility - AMI** (12)

| Template | Top event | Threats | Consequences | Systems (hosting-aware) |
|---|---|---|---|---|
| Cellular backhaul unavailable | Loss of backhaul between collectors and head-end | 7 | 7 | backhaul, NAN, HES, OMS / ADMS |
| Individual meter communication errors | Meter stops communicating with the head-end | 7 | 6 | NAN, HES, MDMS, CIS |
| Unauthorized remote disconnect | Unauthorized or erroneous remote disconnect executed | 6 | 5 | HES, CIS |
| MDMS compromise: bulk remote disconnects | Unauthorized remote disconnect commands sent from the MDMS | 4 | 5 | MDMS, HES, CIS |
| Defective firmware rollout | Defective firmware deployed to the meter population | 5 | 5 | HES, app manager |
| Head-end system outage | Head-end system unavailable | 6 | 5 | HES, MDMS, OMS / ADMS |
| Meter data integrity | Inaccurate meter data reaches billing | 5 | 4 | HES, MDMS, CIS, data platform |
| Malicious or faulty meter app | Untrusted or faulty code executes on meters | 5 | 5 | app manager, HES |
| Edge analytics & control errors | Edge app produces a wrong result or unsafe action | 6 | 4 | app manager |
| Customer privacy from high-resolution data | Customer behavioral data exposed or misused | 5 | 4 | app manager, MDMS, data platform |
| Manual meter access & reprogramming | Unauthorized or erroneous local meter change | 6 | 4 | HES |
| Manual meter reads | Inaccurate or missed manual read | 4 | 4 | MDMS, CIS |

**Electric Utility - Other** (2)

| Template | Top event | Threats | Consequences | Systems (hosting-aware) |
|---|---|---|---|---|
| Loss of SCADA communications | Loss of SCADA communications | 5 | 4 | SCADA / EMS |
| Substation physical intrusion | Physical intrusion at a substation | 4 | 4 | SCADA / EMS |

**Process safety** (1)

| Template | Top event | Threats | Consequences | Systems (hosting-aware) |
|---|---|---|---|---|
| Pipeline loss of containment | (builtin example) | 0 | 0 | - |

**Electric Utility - Grid Modernization** (8)

| Template | Top event | Threats | Consequences | Systems (hosting-aware) |
|---|---|---|---|---|
| Transformer load management | Transformer overload not detected or acted on | 5 | 4 | MDMS, data platform, OMS / ADMS, GIS |
| Volt/VAR optimization & CVR | Voltage control acts on wrong or missing data | 6 | 4 | OMS / ADMS, SCADA / EMS, HES, MDMS, GIS |
| Energy efficiency savings measurement | Reported savings are wrong | 4 | 3 | EE platform, MDMS, data platform, CIS |
| Demand response event failure | DR event fails to deliver the load reduction | 5 | 4 | DRMS, HES, CIS |
| DERMS dispatch & DER control | Unsafe or failed DER dispatch | 5 | 5 | DERMS, aggregators, OMS / ADMS, SCADA / EMS |
| Revenue assurance | Energy delivered but not billed correctly | 5 | 4 | MDMS, CIS, data platform |
| Retail choice & load settlement | Wrong or late load settlement | 5 | 4 | MDMS, settlement / EDI, CIS |
| Load research & load survey | Load research results are biased or wrong | 4 | 3 | load research, MDMS, data platform |

**Enterprise Data Platform** (7)

| Template | Top event | Threats | Consequences | Systems (hosting-aware) |
|---|---|---|---|---|
| Bulk data exfiltration from the data platform | Sensitive data exfiltrated or exposed from the data platform | 5 | 4 | data platform, MDMS, CIS |
| Misconfigured storage or access exposes lake data | Misconfigured storage or access exposes lake data | 4 | 4 | data platform, MDMS, CIS |
| Sensitive data held without classification | Sensitive data held without classification or handling controls | 5 | 4 | data platform, MDMS, CIS |
| Insider or compromised account misuses platform access | Insider or compromised account misuses platform access | 4 | 4 | data platform, MDMS, CIS |
| Corrupted or poisoned data drives wrong decisions | Corrupted or poisoned data drives wrong decisions | 4 | 4 | data platform, MDMS, CIS |
| Ransomware or destruction of the data platform | Ransomware or destruction takes the data platform offline | 5 | 4 | data platform, MDMS, CIS |
| Privacy or CEII violation from the data platform | Privacy or CEII regulatory violation from the data platform | 5 | 4 | data platform, MDMS, CIS |

### End-to-end scenario sets (23)

Each set links a bowtie to decision trees and a tabletop exercise (Risk Studio end-to-end mode).

| Set | Top event | Area | Trees |
|---|---|---|---|
| `ransomware` | Ransomware executes in the corporate network | Cybersecurity | 2 |
| `bec` | Fraudulent payment instruction accepted | Cybersecurity | 1 |
| `priv` | Privileged account compromised | Cybersecurity | 2 |
| `supply` | Malicious code or access via a trusted supplier | Cybersecurity | 1 |
| `ot` | Compromise of ICS data historian server | Cybersecurity | 2 |
| `ami_mdms_disconnect` | Unauthorized remote disconnect commands sent from the MDMS | AMI | 3 |
| `ami_hes` | Head-end system unavailable | AMI | 2 |
| `ami_firmware` | Defective firmware deployed to the meter population | AMI | 2 |
| `ami_backhaul` | Loss of backhaul between collectors and head-end | AMI | 1 |
| `ami_data` | Inaccurate meter data reaches billing | AMI | 1 |
| `di_app` | Untrusted or faulty code executes on meters | AMI 2.0 | 1 |
| `field_local` | Unauthorized or erroneous local meter change | AMI 2.0 | 1 |
| `gm_derms` | Unsafe or failed DER dispatch | Grid modernization | 1 |
| `grid_scada` | Loss of SCADA communications | Grid modernization | 2 |
| `grid_substation` | Physical intrusion at a substation | Grid modernization | 1 |
| `gm_dr` | DR event fails to deliver the load reduction | Grid modernization | 1 |
| `dp_exfil` | Sensitive data exfiltrated or exposed from the data platform | Data platform | 2 |
| `dp_misconfig` | Misconfigured storage or access exposes lake data | Data platform | 1 |
| `dp_classification` | Sensitive data held without classification or handling controls | Data platform | 1 |
| `dp_insider` | Insider or compromised account misuses platform access | Data platform | 2 |
| `dp_integrity` | Corrupted or poisoned data drives wrong decisions | Data platform | 1 |
| `dp_ransomware` | Ransomware or destruction takes the data platform offline | Data platform | 2 |
| `dp_privacy` | Privacy or CEII regulatory violation from the data platform | Data platform | 1 |

### Building blocks (library)

| Kind | Threats | Preventive barriers | Mitigating barriers | Consequences | Escalation factors | Total |
|---|---|---|---|---|---|---|
| Cybersecurity | 21 | 57 | 28 | 13 | 19 | 138 |
| Electric Utility - AMI | 55 | 78 | 30 | 27 | 20 | 210 |
| Electric Utility - Grid Modernization | 34 | 52 | 15 | 16 | 7 | 124 |
| Electric Utility - Other | 7 | 9 | 4 | 4 | 1 | 25 |
| Enterprise Data Platform | 18 | 32 | 9 | 10 | 7 | 76 |
| Hosting & cloud | 0 | 32 | 4 | 0 | 0 | 36 |

<details><summary><b>Cybersecurity</b></summary>

**Threats** (21)

- Phishing email (malicious link / attachment)
- Credential stuffing / password spraying
- Exploitation of unpatched internet-facing system
- Zero-day exploit
- Exposed remote access (RDP / VPN)
- Drive-by download / malvertising
- Infected removable media
- Compromised software update or dependency
- Compromised supplier / MSP remote access
- Malicious insider
- Employee error / misdirected data
- Cloud or system misconfiguration
- Lost or stolen laptop / phone
- Help-desk social engineering (vishing)
- Business email compromise / invoice fraud
- API abuse / broken access control
- Volumetric DDoS attack
- Leaked API keys / secrets in code
- Living off the land (abuse of built-in tools)
- Unauthorized physical access
- Session token theft (adversary-in-the-middle)

**Preventive barriers** (57)

- Email security gateway (sandbox, URL rewrite) *(Software / automation)*
- Block macros in files from the internet *(Software / automation)*
- Security awareness & phishing simulation *(Behavioral)*
- DNS / web filtering *(Software / automation)*
- Endpoint detection & response (EDR) *(Software / automation)*
- Multi-factor authentication *(Software / automation)*
- Phishing-resistant MFA (FIDO2 / passkeys) *(Software / automation)*
- Breached-password screening & passphrases *(Software / automation)*
- Login rate limiting & lockout *(Software / automation)*
- Conditional access (device & location) *(Software / automation)*
- Hardware & software asset inventory *(Procedural)*
- Vulnerability scanning & prioritization (KEV) *(Procedural)*
- Timely patching of critical vulnerabilities *(Procedural)*
- Web application firewall *(Software / automation)*
- External attack surface monitoring *(Software / automation)*
- Network segmentation *(Hardware)*
- Least privilege / no local admin *(Organizational)*
- Zero-trust remote access (no exposed RDP) *(Software / automation)*
- Browser hardening & isolation *(Software / automation)*
- Removable media control *(Software / automation)*
- Third-party security assessment *(Organizational)*
- SBOM & dependency scanning *(Software / automation)*
- Signed updates & integrity verification *(Software / automation)*
- Just-in-time, monitored vendor access *(Procedural)*
- Privileged access management (PAM) *(Software / automation)*
- Pre-employment screening *(Organizational)*
- Joiner-mover-leaver access reviews *(Procedural)*
- Data loss prevention (DLP) *(Software / automation)*
- User behavior analytics *(Software / automation)*
- Data classification & labeling *(Organizational)*
- External-recipient & mis-send warnings *(Software / automation)*
- Secure configuration baselines (CIS Benchmarks) *(Procedural)*
- Cloud security posture management (CSPM) *(Software / automation)*
- Infrastructure-as-code scanning & peer review *(Procedural)*
- Change management & approval *(Procedural)*
- Full-disk encryption *(Software / automation)*
- Mobile device management & remote wipe *(Software / automation)*
- Help-desk identity verification procedure *(Procedural)*
- Call-back verification for bank-detail changes *(Procedural)*
- Dual approval for payments *(Organizational)*
- SPF / DKIM / DMARC enforcement *(Software / automation)*
- API gateway with authN/Z & schema validation *(Software / automation)*
- Secure SDLC & code review *(Procedural)*
- Penetration testing *(Procedural)*
- Rate limiting & bot management *(Software / automation)*
- DDoS scrubbing service *(Software / automation)*
- CDN / edge caching *(Software / automation)*
- Capacity planning & autoscaling *(Organizational)*
- Secret scanning in repos & CI *(Software / automation)*
- Secrets vault (no hard-coded credentials) *(Software / automation)*
- Short-lived credentials & key rotation *(Software / automation)*
- Attack surface reduction rules *(Software / automation)*
- Application allow-listing *(Software / automation)*
- Badge access control *(Hardware)*
- Visitor sign-in & escort *(Procedural)*
- Network access control (802.1X) *(Software / automation)*
- Short session lifetime & token protection *(Software / automation)*

**Mitigating barriers** (28)

- EDR automated host isolation *(Software / automation)*
- 24/7 monitoring & alerting (SIEM / SOC) *(Organizational)*
- Incident response plan & playbooks *(Procedural)*
- IR retainer / external forensics *(Organizational)*
- Immutable, offline backups *(Software / automation)*
- Tested restores against RTO / RPO *(Procedural)*
- Business continuity & manual workarounds *(Organizational)*
- Disaster recovery failover *(Hardware)*
- Encryption of data at rest *(Software / automation)*
- Tokenization / pseudonymization *(Software / automation)*
- Egress filtering & exfiltration alerts *(Software / automation)*
- Segmentation limits lateral movement *(Hardware)*
- Crisis communications plan *(Procedural)*
- Breach notification procedure *(Procedural)*
- Legal counsel & regulator liaison *(Organizational)*
- Cyber insurance *(Organizational)*
- Mass credential reset & session revocation *(Procedural)*
- Bank fraud recall procedure *(Procedural)*
- Payment anomaly monitoring *(Software / automation)*
- Credit monitoring for affected customers *(Organizational)*
- Sever external connections (kill switch) *(Procedural)*
- Manual operation / safe state of OT *(Procedural)*
- Threat intelligence & IoC sharing *(Organizational)*
- Centralized, tamper-proof logging *(Software / automation)*
- High availability / redundancy *(Hardware)*
- Rebuild from known-good images *(Procedural)*
- Decryption tools (where available) *(Software / automation)*
- Domain / content takedown service *(Organizational)*

**Consequences** (13)

- Systems encrypted, operations disrupted *(critical)*
- Sensitive data exfiltrated or disclosed *(high)*
- Extortion / ransom demand *(high)*
- Regulatory penalties (GDPR, SEC, HIPAA…) *(high)*
- Reputational damage & customer churn *(high)*
- Direct financial loss (fraudulent payment) *(high)*
- Customer-facing service unavailable *(high)*
- Pivot into OT / safety or production impact *(critical)*
- Attacks on customers or partners using our identity *(medium)*
- Cost of investigation & recovery *(medium)*
- Loss of intellectual property *(high)*
- Attacker persistence & further compromise *(high)*
- Data deleted or corrupted *(high)*

**Escalation factors** (19)

- MFA exclusions / legacy auth still enabled
- MFA push fatigue
- Patch backlog / end-of-life systems
- Shadow IT / unknown assets
- EDR coverage gaps or agent tampering
- Alert fatigue / under-staffed SOC
- Backups share credentials or network with production
- Restores never tested at scale
- Training fatigue / new starters not yet trained
- Privilege creep
- Configuration drift
- Plans out of date / never exercised
- Key people unavailable during an incident
- Limited visibility into supplier security
- WAF rules left in monitor-only mode
- Logging gaps / short retention
- Urgency or authority pressure from “executives”
- Broad allow-list or filter exceptions
- Unencrypted copies in test or analytics environments

</details>

<details><summary><b>Electric Utility - AMI</b></summary>

**Threats** (55)

- Cellular carrier network outage
- Cell sites lose power during a grid outage
- SIM / APN / data-plan provisioning error
- Carrier technology sunset
- Collector / access point hardware or power failure
- Severe weather damages field telecom equipment
- Expired backhaul VPN or TLS certificates
- RF interference or jamming
- Poor RF coverage / mesh topology change
- Meter communication module (NIC) failure
- Meter installed but not provisioned in head-end
- Meter security key or certificate mismatch
- Meter de-energized (vacant premise or disconnected)
- Defective meter or NIC firmware
- Wrong image for meter type or hardware revision
- Interrupted or corrupted firmware download
- Malicious or tampered firmware image
- Meter tampering / energy theft
- Meter clock drift / time-sync error
- Wrong meter program or multiplier (CT/PT ratio)
- Integration / interface data loss
- Compromised MDMS administrator or operator account
- Exploited MDMS or cloud tenant vulnerability
- Compromised head-end operator account
- Exploitable vulnerability in head-end or MDMS
- Abuse of CIS / MDMS integration to send commands
- Attack on the meter network protocol (spoofing / replay)
- CIS error flags wrong accounts for disconnect
- Head-end server, storage or data-center failure
- Failed head-end / MDMS software upgrade
- Vendor-hosted (SaaS) head-end outage
- Ransomware in the AMI back office
- Head-end database corruption
- Malicious or vulnerable third-party meter app
- Compromised app marketplace or developer account
- Compromised app management platform
- Defective app update deployed fleet-wide
- App incompatible with meter firmware or hardware generation
- App exhausts meter CPU, memory or storage
- Abuse of peer-to-peer meter communication
- App issues an unsafe local control action
- Inaccurate edge analytics (false positives / negatives)
- High-resolution data reveals customer behavior
- App partner’s cloud receives meter data
- App license expires or partner discontinues the app
- Over-broad access to meter data in the data lake
- Lost or stolen field laptop / handheld with meter tools
- Shared or default optical-port passwords
- Wrong program loaded during manual reprogramming
- Unauthorized person accesses a meter locally
- Vulnerable field-tool software or outdated handheld OS
- Abuse of the meter’s HAN / Zigbee / Wi-Fi interface
- Manual read error (transcription or wrong meter)
- Premise access problems (locked gates, dogs, opt-out)
- Meter reader shortage or route backlog

**Preventive barriers** (78)

- Dual-SIM / multi-carrier modems *(Hardware)*
- Private LTE or fiber failover path *(Hardware)*
- Carrier SLA with outage notifications *(Organizational)*
- Carrier priority & backup-power commitments *(Organizational)*
- Backhaul link monitoring & alerting *(Software / automation)*
- SIM / connectivity management platform *(Procedural)*
- Network sunset migration plan *(Organizational)*
- AMI asset registry (device type, firmware, modem tech) *(Procedural)*
- Collector battery backup *(Hardware)*
- Overlapping collector coverage *(Hardware)*
- Collector health telemetry *(Software / automation)*
- Storm-hardened mounting & surge protection *(Hardware)*
- Spare equipment stock & rapid replacement *(Organizational)*
- Certificate lifecycle management & expiry alerts *(Software / automation)*
- RF spectrum monitoring *(Software / automation)*
- Frequency-hopping radios *(Hardware)*
- RF propagation study & network design *(Procedural)*
- Range extenders / relays in weak areas *(Hardware)*
- Daily non-communicating meter report & work queue *(Procedural)*
- Vendor quality program & sample testing on receipt *(Organizational)*
- Meter shop acceptance & accuracy testing *(Procedural)*
- Post-install commissioning check (first read) *(Procedural)*
- Field install app with barcode & GPS validation *(Software / automation)*
- Head-end ↔ MDMS ↔ CIS reconciliation *(Software / automation)*
- Premise status sync from CIS (vacant / disconnected) *(Software / automation)*
- Firmware acceptance testing in AMI lab *(Procedural)*
- Staged firmware rollout with pilot group *(Procedural)*
- Image compatibility & integrity checks *(Software / automation)*
- Dual firmware image bank (fallback image) *(Hardware)*
- Signed firmware verified by the meter *(Software / automation)*
- Meter seals & locking rings *(Passive)*
- Tamper & meter-removal alarms *(Software / automation)*
- Revenue protection analytics *(Software / automation)*
- Network time sync & DST validation *(Software / automation)*
- Validation, estimation & editing (VEE) rules *(Software / automation)*
- Meter program & multiplier audit *(Procedural)*
- Two-person approval for bulk commands *(Organizational)*
- Command rate limits & bulk-disconnect thresholds *(Software / automation)*
- Life-support / critical-care accounts blocked from remote disconnect *(Procedural)*
- Pre-disconnect exception review *(Procedural)*
- Disconnect commands require a matching CIS service order *(Software / automation)*
- AMI network segmented from corporate IT *(Hardware)*
- Authenticated & encrypted meter protocol (C12.22 / DLMS) *(Software / automation)*
- Device certificates for meters & collectors *(Software / automation)*
- High-availability head-end cluster *(Hardware)*
- Head-end application & interface monitoring *(Software / automation)*
- Production-like staging environment *(Procedural)*
- Tested rollback plan *(Procedural)*
- Vendor SLA & status notifications *(Organizational)*
- Offline head-end & MDMS backups *(Software / automation)*
- Vendor app review & certification (e.g. app lab) *(Organizational)*
- App sandbox / container isolation with resource limits *(Software / automation)*
- App permission model (least-privilege APIs) *(Software / automation)*
- Utility pilot on test meters before fleet deployment *(Procedural)*
- Staged app deployment by cohort *(Procedural)*
- Signed apps & deployment manifests verified by the meter *(Software / automation)*
- App SBOM & vulnerability disclosure from developers *(Organizational)*
- App health & resource telemetry *(Software / automation)*
- Mutually authenticated peer-to-peer messaging *(Software / automation)*
- Firmware safety limits apps cannot override *(Hardware)*
- Field validation of app analytics before operational use *(Procedural)*
- Edge data minimization (send insights, not raw data) *(Software / automation)*
- Privacy notice, consent & regulator approval *(Organizational)*
- Data-sharing agreement with app partners *(Organizational)*
- App license & entitlement tracking *(Procedural)*
- Masking & row-level security in the data platform *(Software / automation)*
- Named, short-lived credentials for field tools *(Software / automation)*
- Unique / rotated optical-port passwords *(Software / automation)*
- Optical-port access logged & alarmed to head-end *(Software / automation)*
- Controlled meter program library (version control) *(Procedural)*
- Read-back verification after programming *(Procedural)*
- Employee ID & dispatch verification for customers *(Procedural)*
- Managed field-tool inventory & updates *(Procedural)*
- Controlled HAN device joining *(Software / automation)*
- Handheld read validation (high/low checks, photo) *(Software / automation)*
- Customer appointments & premise access notes *(Procedural)*
- Route optimization & reader staffing plan *(Organizational)*
- Arc-flash PPE & meter-work procedures *(Procedural)*

**Mitigating barriers** (30)

- Meter on-board interval data storage *(Hardware)*
- Store-and-forward at collector *(Software / automation)*
- Automatic backfill of missed reads *(Software / automation)*
- VEE estimation in MDMS *(Software / automation)*
- Billing exception hold & review *(Procedural)*
- OMS fallback to customer calls, IVR & SCADA *(Procedural)*
- Manual / drive-by reads *(Procedural)*
- Field investigation work orders *(Procedural)*
- Customer communications & bill-explanation scripts *(Procedural)*
- Regulatory reporting & exemption filings *(Organizational)*
- Command anomaly detection & auto-halt *(Software / automation)*
- Rapid bulk reconnect procedure *(Procedural)*
- Coordination with grid control room *(Organizational)*
- Auto-halt when failure rate exceeds threshold *(Software / automation)*
- Firmware rollback to previous image *(Software / automation)*
- Field crew surge & meter exchange plan *(Organizational)*
- Vendor escalation & support SLA *(Organizational)*
- AMI incident response playbook *(Procedural)*
- Head-end disaster recovery failover *(Hardware)*
- Back-billing & revenue recovery process *(Procedural)*
- Suspend remote disconnect fleet-wide (capability kill switch) *(Software / automation)*
- Priority outreach to medically vulnerable customers *(Procedural)*
- Remote app disable / uninstall *(Software / automation)*
- Roll back to previous app version *(Software / automation)*
- App anomaly monitoring in app manager *(Software / automation)*
- Metrology & comms isolated from apps (safe fallback) *(Hardware)*
- Privacy incident response & regulator notification *(Procedural)*
- Investigate optical-port & tamper alarms *(Procedural)*
- Post-visit audit of field programming changes *(Procedural)*
- Lone-worker check-in & dog-awareness training *(Procedural)*

**Consequences** (27)

- Missed interval reads & data gaps *(medium)*
- Permanent data loss (meter memory overwritten) *(high)*
- Estimated or delayed customer bills *(medium)*
- Loss of outage visibility (last-gasp messages lost) *(high)*
- Premise outage not detected automatically *(medium)*
- Remote connect / disconnect unavailable *(medium)*
- Demand response / load control events not delivered *(medium)*
- Revenue loss (theft or unbilled usage) *(medium)*
- Customer complaints & billing disputes *(medium)*
- Missed regulatory performance metrics (read rate, billing accuracy) *(medium)*
- High field cost (truck rolls, meter exchanges) *(medium)*
- Customers disconnected without cause *(critical)*
- Safety impact (medical equipment, heating or cooling) *(critical)*
- Grid instability from sudden load change *(critical)*
- Meters bricked / non-communicating at scale *(high)*
- Inaccurate billing determinants *(high)*
- Remote disconnect relay malfunction *(high)*
- Malicious code spreads across the meter fleet *(critical)*
- Metrology accuracy or billing-grade data affected *(high)*
- Customer privacy breach (behavioral data exposed) *(high)*
- Edge app capabilities unavailable *(medium)*
- Wrong operational decisions from bad edge analytics *(high)*
- DER / EV load mis-operated (curtailment or overload) *(high)*
- Hazardous condition missed (loose neutral, hot socket) *(critical)*
- Unauthorized meter configuration change *(high)*
- Meter left non-communicating after field work *(medium)*
- Meter reader or technician injured *(high)*

**Escalation factors** (20)

- Grid outage outlasts battery autonomy
- Both SIMs ride the same underlying network
- Outage lasts longer than meter storage window
- Backfill congestion after reconnection
- Alarm flood during storms hides real failures
- Exception queues not worked (backlog)
- Single-vendor dependency for parts or fixes
- Lab does not reflect field meter mix
- Certificates missing from inventory
- Command thresholds overridden under pressure
- Life-support flags out of date
- VEE rules mis-configured
- Vegetation growth degrades RF paths
- Vendor app review does not cover utility-specific risks
- App permissions broaden over updates
- Mixed firmware & hardware generations in the fleet
- Field kits shared between crews or contractors
- Contractor installers with broad meter access
- Optical-port or tamper alarms not reviewed
- App partner uses undisclosed sub-processors

</details>

<details><summary><b>Electric Utility - Grid Modernization</b></summary>

**Threats** (34)

- Meter-to-transformer connectivity errors
- Missing or estimated interval data feeds the analytics
- Unplanned EV, heat-pump or solar growth on a transformer
- Wrong transformer ratings or thermal model
- Missing or inaccurate end-of-line voltage data
- Regulator, LTC or capacitor bank fails to operate
- Stale or wrong network model in ADMS / VVO
- Malicious setpoint or control commands to volt/VAR devices
- High DER penetration disturbs feeder voltage
- Wrong baseline or savings calculation (M&V)
- Program participant data missing or mismatched
- EE program implementer or vendor platform failure
- DR event dispatch fails to reach devices
- High customer opt-out or override during events
- Device-maker cloud outage or API change (thermostats, EV chargers)
- Malicious mass load switching through the DR platform
- Inaccurate DR baseline or settlement
- Loss of communications to DER (inverters, batteries, aggregators)
- Compromised DER aggregator or OEM cloud
- Wrong or changed inverter settings (IEEE 1547)
- DERMS dispatches on a wrong grid or DER model
- IEEE 2030.5 certificate or key problems
- Meter bypass, tampering or diversion
- Wrong billing setup (multiplier, rate, account status)
- Consumption on inactive or unbilled premises
- Revenue analytics miss losses or flag the wrong customers
- Late, missing or estimated settlement interval data
- Customer switching or enrollment error
- EDI / market transaction interface failure
- Wrong load profile assignment or profile model
- Customer data exposed through supplier data exchange
- Biased or outdated load research sample
- Load research meter data gaps or errors
- Expansion or weather-normalization method error

**Preventive barriers** (52)

- AMI-based connectivity validation (voltage correlation) *(Software / automation)*
- Field-to-GIS correction workflow *(Procedural)*
- Targeted field verification of flagged meters *(Procedural)*
- Data-quality flags carried into analytics *(Software / automation)*
- Minimum data-coverage rule before acting *(Procedural)*
- EV / solar / heat-pump detection from AMI data *(Software / automation)*
- DER interconnection & registration process *(Procedural)*
- Transformer overload alerts & planning queue *(Software / automation)*
- Transformer nameplate & asset data governance *(Organizational)*
- Model calibration against measured outcomes *(Procedural)*
- Bellwether / end-of-line voltage meters *(Hardware)*
- Voltage-read quality checks *(Software / automation)*
- Field device health monitoring (cap banks, regulators, LTCs) *(Software / automation)*
- Preventive maintenance of volt/VAR devices *(Procedural)*
- Network-model management & as-switched updates *(Procedural)*
- As-built / as-operated update process *(Procedural)*
- Hard limits on setpoints and voltage bands *(Software / automation)*
- Authenticated, signed control commands *(Software / automation)*
- Smart-inverter autonomous settings (volt-VAR / volt-watt) *(Software / automation)*
- DER telemetry & visibility in ADMS / DERMS *(Software / automation)*
- Documented M&V protocol (e.g. IPMVP / UMP) *(Procedural)*
- Independent evaluation (EM&V) review *(Organizational)*
- Interval data QC for M&V and baselines *(Procedural)*
- Enrollment-to-premise-to-meter reconciliation *(Procedural)*
- Program vendor KPIs & SLA reporting *(Organizational)*
- Data-sharing agreement & minimum necessary data *(Organizational)*
- Dispatch acknowledgment & device telemetry check *(Software / automation)*
- Multiple dispatch paths (AMI, cellular, OEM cloud) *(Hardware)*
- Regular test events before peak season *(Procedural)*
- Event design to limit fatigue (duration, frequency, pre-cooling) *(Procedural)*
- Customer notifications & incentives *(Organizational)*
- Third-party API monitoring & change notices *(Software / automation)*
- Ramp-rate and block-size limits on load control *(Software / automation)*
- Approved baseline methodology & audit *(Procedural)*
- Safe default / fallback DER settings on comms loss *(Software / automation)*
- Cybersecurity requirements for aggregators & OEMs *(Organizational)*
- Inverter settings verification at commissioning & periodically *(Procedural)*
- DER PKI with certificate lifecycle (IEEE 2030.5) *(Software / automation)*
- Feeder / transformer energy balance analysis *(Software / automation)*
- Billing exception & setup audits *(Procedural)*
- CT/PT ratio and multiplier verification *(Procedural)*
- Consumption-on-inactive-premise report *(Software / automation)*
- Investigation outcomes fed back into scoring *(Procedural)*
- Settlement data delivery monitoring vs. market deadlines *(Software / automation)*
- EDI transaction validation & rejection handling *(Software / automation)*
- Switching / enrollment reconciliation with suppliers *(Procedural)*
- Market interface availability monitoring *(Software / automation)*
- Annual load profile review & reassignment *(Procedural)*
- Statistically designed, refreshed sample *(Procedural)*
- Use full AMI census data where available *(Software / automation)*
- Load research meter audit & replacement tracking *(Procedural)*
- Peer review of methods & assumptions *(Organizational)*

**Mitigating barriers** (15)

- Load transfer / switching to relieve overloaded transformers *(Procedural)*
- Proactive transformer replacement program *(Organizational)*
- Revert to conventional voltage control (fallback mode) *(Software / automation)*
- Voltage complaint response process *(Procedural)*
- Restate savings & regulatory filing correction *(Procedural)*
- Diversified DR portfolio & reserve margin *(Organizational)*
- Emergency operating procedures (load shed, reserves) *(Procedural)*
- Settlement correction / resettlement process *(Procedural)*
- True-up and final settlement with actuals *(Procedural)*
- Curtail or disconnect DER group *(Software / automation)*
- Back-billing & recovery process *(Procedural)*
- Customer dispute & complaint handling *(Procedural)*
- Rate case / cost-of-service review *(Organizational)*
- Corrective action plan & regulator communication *(Procedural)*
- Make-safe response for hazardous tampering *(Procedural)*

**Consequences** (16)

- Transformer overload failure or fire *(high)*
- Customer outages from equipment failure *(medium)*
- Customer voltage outside ANSI C84.1 limits *(medium)*
- Damage to customer or utility equipment *(high)*
- Lost energy / demand savings (CVR, EE, DR) *(medium)*
- Missed regulatory savings targets or incentive penalties *(high)*
- Peak not reduced when needed (capacity shortfall) *(high)*
- Load rebound or sudden swing at event end *(medium)*
- Mass DER trip or uncontrolled export *(high)*
- Revenue leakage (unbilled or under-billed energy) *(high)*
- Wrong customer accused or back-billed *(high)*
- Market settlement errors & resettlement costs *(high)*
- Supplier / REP disputes & penalties *(medium)*
- Wrong cost allocation or rate design *(high)*
- Regulatory finding or penalty (PUC or market operator) *(high)*
- Fire or shock hazard at a tampered meter *(high)*

**Escalation factors** (7)

- Backlog of unresolved GIS corrections
- Extended heat wave beyond design assumptions
- AMI read latency too slow for operations
- OEM changes API or terms without notice
- Limited visibility into aggregator fleet
- Loss of specialist analysts
- Market rule or deadline change

</details>

<details><summary><b>Electric Utility - Other</b></summary>

**Threats** (7)

- SCADA telecom link failure
- Telecom site power failure
- Cyber attack on SCADA / EMS network
- Mis-configured network change
- Trespass, vandalism or copper theft
- Ballistic attack on transformers
- Insider misuse of site access

**Preventive barriers** (9)

- Redundant communication paths to RTUs *(Hardware)*
- Physically diverse routing *(Hardware)*
- Telecom link monitoring *(Software / automation)*
- Battery & generator backup at comms sites *(Hardware)*
- Electronic security perimeter & intermediate system *(Software / automation)*
- Hardened perimeter fencing & gates *(Passive)*
- Ballistic barriers / opaque fencing *(Passive)*
- Intrusion detection sensors *(Software / automation)*
- Monitored video surveillance *(Software / automation)*

**Mitigating barriers** (4)

- Manual field switching / staffed substations *(Procedural)*
- Backup control center *(Hardware)*
- Mutual assistance agreements *(Organizational)*
- Spare transformer program *(Organizational)*

**Consequences** (4)

- Loss of real-time grid visibility & control *(critical)*
- Damage to substation equipment *(critical)*
- Extended customer outage *(critical)*
- NERC reliability standard violation *(high)*

**Escalation factors** (1)

- Redundant paths share a common failure point

</details>

<details><summary><b>Enterprise Data Platform</b></summary>

**Threats** (18)

- Misconfigured storage exposes lake data publicly
- Over-broad access to lake, lakehouse or warehouse tables
- Stolen service principal, access key or token
- Compromised analyst or admin account
- Bulk query or export of sensitive data
- Insider misuse of data platform access
- Sensitive data lands in the platform unclassified
- Uncontrolled copies of sensitive data (sandboxes, extracts, notebooks)
- Compromised ingestion pipeline or ETL / ELT job
- Data poisoning or tampered source feed
- Model or notebook abuse (training-data leakage, prompt or code injection)
- Unpatched query engine, connector or platform component
- Ransomware or destructive attack on the platform and its storage
- Compromise at the platform vendor or a data-sharing partner
- Encryption key lost, expired or exposed
- Data kept beyond retention or purpose
- Data stored or processed in the wrong region or by unapproved parties
- Grid-sensitive data (CEII / BCSI) mixed with general analytics

**Preventive barriers** (32)

- Block public access & storage account / bucket policy guardrails *(Software / automation)*
- Private endpoints only; no public network path to storage *(Software / automation)*
- Storage and query access logging with alerting *(Software / automation)*
- Role- and attribute-based access control tied to classification *(Software / automation)*
- Periodic access recertification for datasets and groups *(Procedural)*
- Row-level security, column masking & dynamic data masking *(Software / automation)*
- Managed identities and short-lived tokens for pipelines *(Software / automation)*
- Privileged session controls and just-in-time admin access *(Software / automation)*
- Query guardrails (row limits, approval for large exports, no direct download) *(Software / automation)*
- Egress controls: restricted outbound endpoints and approved export paths *(Software / automation)*
- Purpose-based access and documented business justification *(Procedural)*
- Automated data discovery and classification (PII, CEII, payment) *(Software / automation)*
- Data classification policy and handling standard *(Organizational)*
- Ingestion gates: classify, mask or quarantine before landing *(Software / automation)*
- Governed sandboxes: no raw sensitive data, time-boxed, monitored *(Procedural)*
- Data lineage and catalog tracking of copies *(Software / automation)*
- Data-sharing governance: approvals, contracts, share inventory *(Organizational)*
- Pipeline code in version control with reviewed CI / CD *(Procedural)*
- Source authentication and schema / range validation at ingest *(Software / automation)*
- Data-quality rules, anomaly detection and reconciliation *(Software / automation)*
- Immutable raw zone (versioned, write-once) for replay *(Software / automation)*
- Model and notebook governance (approved libraries, data use review) *(Organizational)*
- Platform hardening baseline and network isolation of engines *(Procedural)*
- Protected cloud control plane (separate admin accounts, deletion locks) *(Software / automation)*
- Contractual security, breach notice and audit rights *(Organizational)*
- Key management governance: HSM / KMS, separation of duties *(Software / automation)*
- Protected key backup and recovery procedure *(Procedural)*
- Retention schedule enforced by lifecycle rules *(Procedural)*
- Data catalog and inventory of datasets, owners and regions *(Software / automation)*
- Verified deletion workflow (customer request and expiry) *(Procedural)*
- Region and residency policy enforced by platform controls *(Software / automation)*
- Separate CEII / BCSI zone with named-user access *(Software / automation)*

**Mitigating barriers** (9)

- User and data-activity monitoring (UEBA on queries and exports) *(Software / automation)*
- Immutable, isolated backups of data, catalog and metastore *(Software / automation)*
- Rapid credential revoke, key rotation and access freeze playbook *(Procedural)*
- Data exposure triage: what, whose, how long (access log review) *(Procedural)*
- Breach / privacy notification playbook (customers, regulators, E-ISAC) *(Procedural)*
- Replay from raw zone and rebuild of curated layers *(Procedural)*
- Restate and notify consumers of corrected data *(Procedural)*
- Model and report rollback / quarantine of affected outputs *(Procedural)*
- Legal hold and forensic preservation of platform logs *(Procedural)*

**Consequences** (10)

- Customer or usage data breach (PII, interval data) *(critical)*
- Exposure of CEII / BCSI (grid-sensitive data) *(critical)*
- Privacy regulator fines and state AG actions *(high)*
- NERC CIP / E-ISAC reporting and compliance findings *(high)*
- Wrong operational or financial decisions from bad data *(high)*
- Billing, settlement or regulatory reports based on bad data *(high)*
- Analytics, reporting and data feeds unavailable *(high)*
- Permanent loss of historical data *(critical)*
- Contract breach with partners, customers or regulators *(medium)*
- Loss of customer and regulator trust *(high)*

**Escalation factors** (7)

- Unknown datasets and orphaned shares
- Too many platform and storage administrators
- Platform logs not retained or not monitored
- Classification labels stale or inconsistent
- Data engineering staff turnover and tribal knowledge
- Analytics delivery pressure bypasses controls
- Multi-cloud and multi-tool sprawl

</details>

<details><summary><b>Hosting & cloud</b></summary>

**Preventive barriers** (32)

- Data-center UPS, generator & cooling redundancy *(Hardware)*
- High-availability cluster *(Hardware)*
- Patch & hardening program for on-prem servers *(Procedural)*
- Availability zones & paired-region DR (Azure) *(Hardware)*
- Azure Service Health & resource alerts *(Software / automation)*
- Azure Policy & Defender for Cloud guardrails *(Software / automation)*
- Entra ID Conditional Access & PIM for admins *(Software / automation)*
- Customer-managed keys (Azure Key Vault) *(Software / automation)*
- Customer-managed keys (AWS KMS) *(Software / automation)*
- Multi-AZ / multi-region deployment (AWS) *(Hardware)*
- Vendor SOC 2 Type II / ISO 27001 evidence reviewed *(Organizational)*
- Contractual RTO / RPO & DR test evidence *(Organizational)*
- Shared-responsibility matrix agreed with vendor *(Organizational)*
- Vendor admin access via MFA, PAM & approval *(Software / automation)*
- Private connectivity (ExpressRoute / Direct Connect / Cloud Interconnect) + VPN backup *(Hardware)*
- Multi-zone / multi-region deployment (Google Cloud) *(Hardware)*
- Customer-managed encryption keys (Google Cloud KMS) *(Software / automation)*
- Organization policies & Security Command Center (Google Cloud) *(Software / automation)*
- IT/OT DMZ with no direct IT-to-OT connections *(Hardware)*
- Controlled OT remote access (jump host, MFA, session recording) *(Software / automation)*
- Dedicated circuits / site-to-site VPN to vendor DC *(Hardware)*
- Utility tenant isolated from other vendor customers *(Software / automation)*
- Vendor-hosted logs streamed to utility SIEM *(Software / automation)*
- Vendor change notification & utility acceptance window *(Organizational)*
- Message queuing with replay between systems *(Software / automation)*
- Mutual TLS & certificate monitoring on integrations *(Software / automation)*
- End-to-end integration monitoring (message counts) *(Software / automation)*
- Network-service SLA with performance reporting *(Organizational)*
- Utility visibility into vendor NAN dashboards *(Software / automation)*
- Data residency controls (region pinning) *(Software / automation)*
- Data processing agreement & sub-processor approval *(Organizational)*
- Independent backups outside the hosting provider *(Software / automation)*

**Mitigating barriers** (4)

- Contractual incident notification & joint IR runbook *(Organizational)*
- Failover to secondary cloud region *(Hardware)*
- Secondary data-center failover *(Hardware)*
- Data export & vendor exit plan *(Organizational)*

</details>

<!-- CATALOG:END -->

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
