# Bowtie Risk (Bowtie Studio)

A single-file, browser-based tool for building bowtie risk diagrams. No install, no server, no dependencies: open `index.html` in a browser.

## Features
- Automatic bowtie layout: hazard, top event, threats, preventive and mitigating barriers, consequences, escalation factors and their controls
- Barrier effectiveness, type, owner (picked from a reusable owner list), framework reference and implementation status (implemented / in progress / planned / not implemented)
- Template library and guided builder, grouped by category:
  - Cybersecurity (ransomware, data breach, BEC, privileged account takeover, cloud exposure, DDoS, supply chain, insider, OT historian)
  - Electric Utility - AMI (cellular backhaul loss, meter non-communication, remote disconnect, firmware, head-end outage, data integrity, AMI 2.0 / distributed intelligence meter apps, edge analytics, privacy, optical port reprogramming, manual reads)
  - Electric Utility - Grid Modernization (transformer load management, Volt/VAR optimization & CVR, energy efficiency M&V, demand response, DERMS & DER aggregators, revenue assurance, retail choice & load settlement, load research), with descriptions citing DOE, NREL, NERC/NATF, ERCOT and NRECA sources
  - Electric Utility - Other (loss of SCADA communications, substation physical intrusion)
- Hosting-aware tailoring: set where each system (HES, MDMS, CIS, data platform, NAN, etc.) is hosted (utility data center, on-premise OT network, corporate or vendor cloud on Azure, AWS or Google Cloud, SaaS), and threats, controls, owners and consequences adapt. Hosting is shown on the application tags (dashed = vendor / third-party operated, cloud mark = cloud-hosted) and can be changed per app in the Applications panel
- Application tags on every box (HES, MDMS, CIS, NAN, IAM, EMAIL, ...) with a key at the bottom; auto-assigned in templates and editable per box; add your own applications (saved in the browser and in diagram files)
- Markdown descriptions with framework mapping (CIS v8, NIST CSF 2.0, NERC CIP, NISTIR 7628, IEC 62351, ANSI C12)
- Threat likelihood (with best-guess defaults) alongside consequence severity
- One primary type per threat (people, software, hardware, environment, third party, process) and consequence (financial, legal/regulatory, reputational, operational, customer, safety, privacy, environmental), shown as small icons with a key
- View-mode filters: likelihood, severity, application, owner, barrier status, effectiveness, text search
- Edit, View, Table and Present modes, each with a Help popup (`?`), including how to read a bowtie in View mode; collapsible side panel (`\`)
- Table mode: enter the bowtie as a grouped register (one row per barrier, threat or consequence cells spanning their barriers) with column groups for threat / consequence, barrier, escalation factor and escalation barrier. Columns follow the Show settings; edits update the diagram live
- Presentation export to paginated PDF (via the browser's print dialog)
- Save/open JSON; export SVG and PNG; autosave in browser local storage

## Use
Open `index.html` in Chrome, Edge or Firefox. Diagrams autosave in the browser; use **Save** to keep a JSON copy.

`examples/` has sample screenshots and a sample presentation PDF.

## License
MIT. See [LICENSE](LICENSE).

## Tests

Automated browser tests (Playwright) live in [`tests/`](tests/). Run them with `python tests/run_all.py`; see [tests/README.md](tests/README.md).

## Security and dependencies

The app has no dependencies and no network access. See [SECURITY.md](SECURITY.md) for the latest scan and security test results and [DEPENDENCIES.md](DEPENDENCIES.md) for the development-only tools used to test it.
