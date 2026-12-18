# Decision tree tool: handoff notes

Last updated 2026-12-12, at commit `da7e414` on `main`.

`decision-tree.html` is the incident decision tree page that sits next to the Bowtie page (`index.html`) in Risk Studio in this repo. It helps a response team choose which measures to take during an incident (cyber or non-cyber), and in what order, by showing how drastic, slow or irreversible each measure is. This note records what was decided, what was turned down, what is still open, and how the tests work.

Facts below were checked against the repo, the merged pull requests (#1 to #5) and the planning conversation with Ben. Anything marked *(inferred)* is a reading of the code or a suggestion, not something Ben decided.

## Where things are

| What | Where |
|---|---|
| Decision tree page | `decision-tree.html` (single file, about 1,800 lines, vanilla JS, no dependencies, no network) |
| Bowtie page | `index.html` (also links to the trees, see "Bowtie link") |
| Spec and research doc | [Incident decision tree tool: spec and research](https://claude.ai/artifact/UY3jTeyvXQ2vE8dw4Pv3Fy) (Claude Doc, 2026-12-11) |
| Browser tests | `tests/` (`test_dtree_basics.py`, `test_dtree_link.py`, `test_dtree_security.py` for this page) |
| Security scan | `security/run-scan.sh`, results in `security/SCAN-RESULTS.md` |
| User-facing summary | `README.md`, section "Decision trees (incident response)" |

## History

| PR | Merged | What it did |
|---|---|---|
| [#1](https://github.com/kociubi/risk-studio/pull/1) | 2026-12-11 | Added `decision-tree.html` with 4 starter trees, the shared action library, Edit / View / Table / Walk through modes, and the Bowtie / Decision trees switch on both pages |
| [#2](https://github.com/kociubi/risk-studio/pull/2) | 2026-12-11 | Real two-way linking with the bowtie (stable keys), 10 more starter trees (14 total), 43 more library actions |
| [#3](https://github.com/kociubi/risk-studio/pull/3) | 2026-12-11 | Bowtie PDF: every page landscape. Reverted by #4 |
| [#4](https://github.com/kociubi/risk-studio/pull/4) | 2026-12-11 | Reverted #3: back to landscape cover and portrait detail pages |
| [#5](https://github.com/kociubi/risk-studio/pull/5) | 2026-12-12 | Bowtie: Export PowerPoint in Present mode (all 16:9 landscape) |
| `da7e414` (direct commit) | 2026-12-12 | Bowtie: page numbers on PDF pages and PowerPoint slides |

PRs 3 to 5 and the page-number commit change the Bowtie page, not the decision tree page, but they came out of the same work.

## Decisions Ben made

1. **One tree per threat or consequence, not one per barrier.** Prevention-side trees start at a bowtie threat; mitigation-side trees start at a consequence. Reason: the question in an incident is "which measure do we take?", which is a choice between barriers. A per-barrier view is a filter of the bigger tree, so pivoting that way later is cheap; going the other way would not be.
2. **Actions live in a shared library.** Each action is rated once and referenced by trees by ID, so the same action ("disable VPN accounts") can appear in several trees and link to several barriers without copies.
3. **Ground the content in published guidance.** Ben has no in-house playbooks. Node types, rating scales and starter trees come from NIST SP 800-61r3, CISA's federal playbooks and #StopRansomware checklist, RE&CT, CISA COUN7ER / Eviction Strategies Tool, MITRE D3FEND, CISA SSVC, NIST SP 800-34 and NERC CIP-008-7 (sources and links in the spec doc). PR #2 added the CISA DDoS guide, FTC breach guide, CISA OT and supply chain guidance, CISA insider threat guide, AWS GuardDuty guidance and NERC EOP-004-4.
4. **Build it as a second page inside bowtie-risk (now risk-studio), not a new repo.** The spec proposed either; Ben chose the second page so the two tools share look, code and can link directly.
5. **Make the switch two-way.** After PR #1's first draft only had a small link from the bowtie, Ben asked for a clear button both ways. Both pages now have a **Bowtie / Decision trees** switch at the top left. Side effect: below about 1960px wide the toolbar uses short labels so the header fits on a 1920px screen.
6. **Approved the spec as written** (2026-12-11), including:
   - four node types: trigger, decision, action, outcome; branch types *then*, *answer*, *if not possible* (fallback) and *in parallel*
   - fixed rating scales: disruption 1 to 5, time to implement, reversibility, evidence impact, adversary tip-off risk, approval level, effort, effectiveness, cost (each starts at "Unknown")
   - **filter, don't score, for version 1.** Responders filter ("reversible, under 1 hour") and see the ladder from least to most drastic. A weighted score can come later, once the scales have been used on real trees, because the weights are an organizational judgment call.
7. **More scenarios in the same business areas** (cyber and electric utility) beyond the first four. PR #2 added ten; two of them (unauthorized remote disconnects, defective firmware rollout) are based on common utility practice because no published playbook was found.
8. **Stable-key linking design (PR #2).** Bowtie library threats, consequences and barriers keep a stable `key` in saved files (older files get keys restored from their labels). On the decision tree side: actions carry `links: [{key, id, label}]`, trees carry `rootKey` / `rootId`, and the file stores a trimmed `btLink` snapshot of the linked bowtie (threats, consequences, barriers, escalation barriers). Hash links `decision-tree.html#barrier=<key>` and `#root=<key>` open View mode on the right tree. Bowtie files are never modified by the decision tree page.
9. **Bowtie PDF keeps a landscape cover with portrait detail pages** (CSS named pages). The browser's print preview can show the wrong orientation, but the saved PDF is correct. `test_presentation_pdf` checks this: page 1 is 792 x 612 pt, every other page 612 x 792 pt.
10. **PowerPoint export is all 16:9 landscape** (Ben's request), built with an in-page ZIP and Office Open XML writer, no library.

## Features rejected or reverted

| Idea | Outcome |
|---|---|
| One decision tree per bowtie barrier | Rejected in favour of per threat / per consequence (decision 1) |
| A separate `decision-tree` repo | Rejected; built as a second page here (decision 4) |
| Automatic ranking / weighted score of actions | Deferred past version 1; filtering only (decision 6) |
| All-landscape bowtie PDF | Built in PR #3, reverted in PR #4 once Ben saw the problem was only in print preview. The "(continued) (continued)" fix from #3 was kept |
| The small "Decision trees ↗" text link on the Bowtie page | Replaced by the two-way switch (decision 5) |
| Free-text barrier field on actions as the only link | Superseded by real barrier links in PR #2; kept as "Barrier notes" |

## What the page does today

- **Trees:** 24 starter trees (this list was written for the first 14 and has not been updated), grouped as Cybersecurity (ransomware, BEC or account takeover, customer data breach, privileged or cloud admin takeover, DDoS, compromised software update, insider data theft, public cloud storage exposure, OT compromise) and Electric Utility (AMI head-end outage, loss of SCADA comms, unauthorized remote disconnects, defective firmware rollout, substation physical intrusion). Only the BEC tree is prevention-side; the other 13 are mitigation-side.
- **Library:** 80 starter actions in `LIB`, pre-linked to Bowtie library barriers through `LIB_LINKS`. The bowtie library labels are embedded as `BT` (barriers, threats, consequences).
- **Trees store:** name, side, domain (cyber or outage), root threat or consequence, linked bowtie, MTD, RTO, owner, description. Action nodes can carry a time box ("re-assess after 30 min").
- **Modes:** Edit; View (filters by disruption, time, reversibility, approval, phase, evidence impact, bowtie barrier and a text search; non-matching actions dim); Table (the library as an editable register, with a read-only linked-barriers column); Walk through (step through a tree, export a timestamped decision log).
- **Files:** JSON save and open (several trees per file), SVG and PNG export, localStorage autosave (`decision-trees.v1`, plus `decision-trees.mode`, `.panel`, `.sections`), undo and redo, light / dark / print themes.
- **Bowtie link, decision tree side:** "Use the bowtie open on the Bowtie page" (reads `bowtie-studio.v1` from localStorage) or "Link a bowtie file…"; each tree picks its root; each action shows barrier chips added from a picker.
- **Bowtie link, Bowtie page side:** a selected barrier lists linked response actions and the trees that use them; a threat or consequence lists trees that start from it; **Open in Decision trees →** follows the hash link.

## Open to-dos

Nothing below has been agreed with Ben as next work. The first group is from the spec doc but was not built; the rest are gaps noticed while writing this note.

**In the approved spec but not built** *(checked in the code)*
- [ ] Ocean theme (spec listed light, dark, ocean, print; only light, dark and print exist)
- [ ] Paginated PDF export for decision trees (the bowtie has it; this page has SVG and PNG only). PowerPoint export is also bowtie-only
- [ ] View filters by application, owner and adversary tip-off risk (the spec listed application and owner; text search covers owner partly)
- [ ] Action fields from the spec: applications (reusing the bowtie's app tags such as HES, MDMS, IAM), prerequisites, and separate framework fields (CSF 2.0, RE&CT ID, ATT&CK, D3FEND). Today there is one free-text `ref` field
- [ ] Outcome nodes: "next phase" and an optional link to another tree. Today outcomes have a label and description only
- [ ] Comparing an action's time to implement against the tree's RTO and MTD. Both are stored and mentioned in Help, but nothing compares them automatically *(inferred from the code)*

**Open questions and follow-ups** *(inferred)*
- [ ] More prevention-side trees: the split was last counted at 14 starter trees (13 mitigation-side); recount for the 24 now in the library
- [ ] Confirm the approval levels (Responder, Incident lead, IT or OT manager, Executive, Executive plus regulator or legal) match how decisions escalate in Ben's organization. The spec raised this; it is ticked in the doc but no answer is recorded
- [ ] The weighted score, if wanted after using the scales on real trees (decision 6)
- [ ] PowerPoint export has been checked with python-pptx and a LibreOffice render, not in PowerPoint itself
- [x] `security/SCAN-RESULTS.md` was rescanned on 2026-12-18 (section 8). Follow-up: two behavior tests (`e2e_mode`, `e2e_new_blank`) are intermittent; see that section
- [ ] Two utility trees (remote disconnects, firmware rollout) rest on common practice, not a published playbook. Worth a review by someone in AMI operations

## How the tests work

The tests are Python scripts that drive the pages in headless Chromium with Playwright. Each script prints what it checked. `tests/run_all.py` runs each script in a subprocess and marks it failed if it exits non-zero, prints a traceback, prints an `errors [...]` or `ERR [...]` line that is not empty, or (XSS tests) prints a `HITS` line that is not `HITS [] 0`.

```bash
pip install playwright
python3 tests/run_all.py                                  # everything (31 test files)
python3 tests/run_all.py dtree_basics dtree_link dtree_security   # just the decision tree tests
```

- **Browser:** set `CHROME_PATH` to an existing Chrome or Chromium, or run `python -m playwright install chromium`. In Claude's cloud containers `cdn.playwright.dev` is blocked, so use the preinstalled browser:
  `CHROME_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome python3 tests/run_all.py`
- **Settings** are in `tests/_common.py`: `APP_URL` (index.html, or `BOWTIE_APP`), `DTREE_URL` (decision-tree.html, or `DTREE_APP`), `CHROME` launch options, and `out(name)` for output files.
- **Output** (screenshots, PDFs, exports) goes to `tests/out/`, which is git-ignored.
- **Decision tree tests:**
  - `test_dtree_basics`: every starter tree builds; editing, undo, inline rename; View filters; Table mode; walk-through with an "if not possible" fallback; decision log export; save and reopen; SVG and PNG export; Help; links between the pages.
  - `test_dtree_link`: both pages together. Stable bowtie keys (and keys restored for older files), linking the bowtie open on the Bowtie page, picking a tree's root, adding and removing barrier links, the barrier filter, response actions shown on the Bowtie page, Open in Decision trees.
  - `test_dtree_security`: hostile strings in every field and id (2,940 in PR #2), a hostile linked bowtie and hostile hash links, across every mode (no script may run); tampered storage; a malicious file; invalid JSON; the Content Security Policy.
- **Last run:** the three decision tree tests passed on 2026-12-12 at `da7e414` (12.4 s, 6.0 s, 10.7 s). PR #5 reported the full suite at 30 of 30; `test_page_numbers` was added after that.
- **Security scan:** `cd security && npm ci && sh run-scan.sh` extracts the inline script from both pages and runs ESLint with `no-unsanitized` and `eslint-plugin-security`. Findings are triaged by hand in `security/SCAN-RESULTS.md`; the many `detect-object-injection` hits are lookups into the app's own constant tables.
- **Testing guidance from past work:** add a test file per feature in the same style, list it in the table in `tests/README.md`, and add new fields to `test_dtree_security`'s hostile-string coverage. Any file input must go through `normalize()` (type checks, length limits, whitelisted ids and keys) before use.

## Gotchas

- Bowtie IDs come from `uid()` and are random on every load, even for templates. Cross-file links must use the stable `key`, with `id` only as a hint for a specific saved diagram.
- Never insert file or user text as HTML without `esc()` or the `md()` renderer; the security tests will catch it.
- The page has a strict Content Security Policy (`default-src 'none'`, `connect-src 'none'`). Anything that needs the network will silently fail, by design.
- The browser print preview for the bowtie PDF can show the wrong page orientation; check the saved file, not the preview.
