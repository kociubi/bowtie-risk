# Security scan results

**Date:** 2026-12-18 (section 8: rescan and full test run at commit `f7180f7`) · earlier: 2026-12-16 (section 7: one document per page and cross-page hand-overs), 2026-12-14 · **App version:** end-to-end mode and exercise templates (index.html, decision-tree.html and tabletop.html); sections 1 to 4 are from the 2026-12-12 scan after commit `edd2bbe`, section 5 covers the tabletop page (2026-12-13) and section 6 the end-to-end changes, rescanned on all three pages · **Result:** no exploitable issues found

Three kinds of checks were run: a static scan of the code, automated browser security tests, and a manual review.

## 1. Static scan (ESLint security rules)

Tools: ESLint 9.39.5 with [eslint-plugin-no-unsanitized](https://github.com/mozilla/eslint-plugin-no-unsanitized) 4.1.5 (Mozilla, flags unsafe HTML insertion) and [eslint-plugin-security](https://github.com/eslint-community/eslint-plugin-security) 4.2.1, plus the core `no-eval`, `no-implied-eval`, `no-new-func` and `no-script-url` rules. Reproduce with `cd security && npm ci && sh run-scan.sh`. Raw output: [eslint-report.json](eslint-report.json). The scan covers both pages; the table below is for `index.html`, and the decision tree page has its own section further down.

| Rule | Findings | Triage |
|---|---|---|
| no-eval, no-implied-eval, no-new-func, no-script-url | 0 | No dynamic code execution anywhere. |
| no-unsanitized/property and /method (innerHTML, insertAdjacentHTML) | 20 | Reviewed each one. Every value from a diagram, file or user is passed through `esc()` (HTML escaping) or the `md()` renderer, which escapes first and only turns http(s) links into anchors (opened with rel="noopener"). The remaining strings are fixed markup. Confirmed dynamically by the XSS test below. **No issue.** |
| security/detect-object-injection (`obj[key]`) | 266 | Known noisy rule. Lookups are into the app's own constant tables (library, categories, hosting options), and the PowerPoint export's numeric byte and table indexes. Keys that come from opened files are checked with an own-property test (`own()`), so names like `__proto__` or `constructor` are rejected before use. **No issue.** |

## 2. Automated security tests (in `tests/`)

All 28 tests pass, including these security tests:

| Test | Result |
|---|---|
| test_security_xss | 471 hostile strings (script tags, event handlers, `javascript:` links, broken-out attributes) placed in every field of an opened file, then every mode, panel, Table view, Help and the presentation are opened. **0 scripts executed**; SVG export contains no live markup. |
| test_security_csp_and_bad_files | The Content Security Policy blocks all network requests; malformed JSON, wrong types and hostile ids or settings are rejected or cleaned. **Pass.** |
| test_security_tampered_storage | Hostile values written to the browser's saved settings (mode, table view, sections) are ignored. **Pass.** |
| test_custom_apps_and_malicious_file | Custom apps with hostile names, codes, colors and ids are cleaned before use. **Pass.** |
| test_dtree_security | Decision tree page: 2,940 hostile strings in every field of all fourteen starter trees, a linked bowtie and its barrier links, plus hostile ids and hostile `#barrier=` / `#root=` links from the Bowtie page, then every tree in every mode (Edit, View, Table, Walk through), Templates and Help. **0 scripts executed**; ids are replaced; SVG export contains no live markup. Tampered saved settings, a file with `__proto__` keys, bad ratings and 200-level nesting, and invalid JSON are all rejected or cleaned. **Pass.** |

## 3. Manual review

- **No network access:** the page's Content Security Policy is `default-src 'none'` with `connect-src 'none'`, so the app cannot send diagram data anywhere, even if a script were injected. Links in descriptions open only when clicked.
- **No third-party code:** the app is one HTML file with no libraries, CDNs, fonts, trackers or analytics.
- **Data stays local:** diagrams live in the browser's local storage and in JSON files the user saves. Nothing is uploaded.
- **Opening files:** every field is type-checked, length-limited and whitelisted (ids, settings, categories, likelihood, severity, effectiveness, status, hosting, apps) before use.
- **Exports:** SVG and PNG exports are built from escaped text. The PDF is printed by the browser. The Excel and PowerPoint exports are built in the page; cell text is written as inline strings (never formulas) with characters XML does not allow removed.
- **Saving to files and folders (Chrome and Edge):** Save, Save As and auto-save write only to a file the user picked, and auto-save never asks for new permission. A connected templates folder is only read for `.json` files under 5 MB and written only by Save as template; the folder handle is kept in IndexedDB. Template files are data: they go through the same `normalize()` checks as opening a file, and their names, categories and descriptions are escaped. No code is ever loaded from the folder (test_custom_templates checks hostile template names).

## 4. Decision tree page (`decision-tree.html`)

Same design as `index.html`: one file, the same Content Security Policy (no network access), no third-party code, data kept in local storage and saved JSON files.

| Rule | Findings | Triage |
|---|---|---|
| no-eval, no-implied-eval, no-new-func, no-script-url | 0 | No dynamic code execution. |
| no-unsanitized/property (innerHTML) | 11 | Every value from a file or the user goes through `esc()` or `md()`; the rest is fixed markup. Confirmed by test_dtree_security. **No issue.** |
| security/detect-object-injection | 49 | Lookups into the page's constant tables (rating scales, phases, node types, the Bowtie library key catalog). Ratings, ids and settings from opened files are checked with `own()` and an id pattern; bowtie keys must match `^[a-z][a-z0-9_]{0,59}$`; panel and table edits only write to an allow-list of field names. **No issue.** |

### Residual notes (accepted)

- The PowerPoint export builds the .pptx in the page (no network, no library). Text goes into the slide XML escaped, with characters XML does not allow removed; test_pptx_export checks hostile labels stay plain text and every part parses.
- The CSP allows inline script and style, which a single-file app needs. The strict escaping above is what prevents injection; the network block limits the impact if anything were missed.
- Diagrams in local storage are not encrypted, so anyone using the same browser profile can read them. Don't store secrets in a diagram.
- The two pages read each other's local storage to show links (the Bowtie page lists the response actions linked to a barrier; the decision tree page can link the bowtie open on the Bowtie page). Both treat that data as untrusted and check and escape it like an opened file.

## 5. Tabletop planner (`tabletop.html`)

Same design as the other two pages: one file, the same Content Security Policy (no network access), no third-party code, data kept in local storage and saved `.tabletop.json` files. Scan of 2026-12-13 (ESLint as above, `build/tabletop.js`); the full browser suite (43 tests) passes.

| Rule | Findings | Triage |
|---|---|---|
| no-eval, no-implied-eval, no-new-func, no-script-url | 0 | No dynamic code execution. |
| no-unsanitized/property (innerHTML) | 7 | The work area, side panel, timeline drawing and modal. Every value from an exercise, a linked bowtie or tree file, or the user goes through `esc()`; the rest is fixed markup. Confirmed by test_tabletop_security. **No issue.** |
| security/detect-unsafe-regex | 2 | The exercise clock (`T+1:20`) and duration (`4h`) parsers. Both patterns are anchored, have no nested repetition, and their input is cut to 40 characters first. **No issue.** |
| security/detect-object-injection | 61 | Lookups into the page's constant tables (steps, delivery types, play states, rating labels). Enum values, ids and keys from opened or linked files are checked with `own()`, `pick()` and id or key patterns. Form fields name a path into the exercise (`data-p="modules.0.items.2.title"`); each segment must match a short name or index pattern, `__proto__`, `constructor` and `prototype` are refused, every step must be an own property, and only existing string fields can be written. **No issue.** |

| Test | Result |
|---|---|
| test_tabletop_security | 643 hostile strings in every field of the baseline exercise and its linked bowtie and tree copies, plus hostile ids, tree keys, node ids, play-state keys and values, enum values and a `__proto__` key; tampered saved settings and storage; junk files; hostile linked bowtie and tree files. Every step, Table, Present, View mode and every output preview are opened. **0 scripts executed**; crafted field paths cannot reach outside the exercise; the participant handout and briefing deck contain no facilitator-only text (ground truth, expected actions, notes); Word, PowerPoint and Excel exports keep hostile text as text (Excel cells are inline strings, never formulas); the CSP refuses network requests. **Pass.** |
| test_tabletop_link | Linked files of the wrong type are refused; a newer trees file with new node ids keeps decision points linked by key, label and action key. **Pass.** |

- The planner reads the Bowtie page's and Decision trees' local storage only when the user clicks **Use the bowtie / trees open in…**, and treats that data as untrusted like an opened file. It never writes to the other pages' storage or files.
- **Open in Bowtie** hands the exercise's bowtie over through local storage (`tabletop.handoff`, removed once read). The Bowtie page accepts only a built-in template id or a bowtie file, runs the file through the same `normalize()` as an opened file, and asks before replacing a different bowtie. test_tabletop_handoff checks a hostile handed-over file: 0 scripts executed.
- The participant handout and deck are built from player-facing fields only. Ground truth, expected actions and facilitator notes go only into the facilitator guide, evaluator sheet and MSEL.


## 6. End-to-end mode and exercise templates (2026-12-14)

The scenario workspace code (`RS`, copied into all three pages from `shared/workspace.js`), the new decision trees and the tabletop building blocks and exercise templates. Rescan of all three pages with the same tools:

| Page | Before | After | New findings, triaged |
|---|---|---|---|
| index.html | 310 | 330 | +2 no-unsanitized/property: the scenario bar and the mode button. Scenario names, ids and summaries pass through the bar's own HTML escaping; the rest is fixed markup. +18 detect-object-injection: lookups into the scenario list and `RS.SETS` (keys checked with an own-property test and id or key patterns). **No issue.** |
| decision-tree.html | 76 | 94 | Same two bar findings; the rest are constant-table lookups in the new library actions and trees. **No issue.** |
| tabletop.html | 72 | 106 | Same two bar findings; +32 detect-object-injection in the building blocks and `composeExercise()`, which look up their own constant tables (roles, objectives, injects, decisions, stages, ladders, hosting labels) by keys written in the page, and the bowtie's hosting map, which is filtered to known system keys and hosting values (`hostMap()`). **No issue.** |

Design points checked by hand:

- **Storage.** End-to-end mode reads only `riskstudio.mode`, `riskstudio.workspaces` and `riskstudio.ws.<id>.<kind>`. Scenario ids must match `^w[a-z0-9]{4,30}$`, seeds a key pattern, names are cut to 120 characters, and duplicates and junk entries are dropped (`readList()`). Each page still runs its own `normalize()` on every document it loads, so a tampered scenario is handled like a tampered autosave. Standalone keys are never written in end-to-end mode.
- **Scenario files** (`.scenario.json`) are checked for format and shape (`importBundle()`), capped at 8 MB, and stored for the pages to normalize; they never run code. A file's seed is checked like any other seed.
- **No new network access.** The CSP is unchanged; downloads use blob links as before.

| Test | Result |
|---|---|
| test_e2e_security | A tampered scenario list (hostile names and seeds, bad and duplicate ids, `__proto__`), hostile documents in a scenario's storage, a hostile rename, and a scenario file with hostile strings in every document opened on each page (all seven tabletop steps walked): **0 scripts executed**; bad ids dropped; a junk mode value falls back to standalone; malformed scenario files and prototype tricks refused; no network requests. **Pass.** |
| test_e2e_mode, test_e2e_sets | Behavior tests; the sets test also confirms that no set's participant handout or deck contains the facilitator-only ground truth. **Pass.** |

## 7. One document per page, cross-page hand-overs (2026-12-16)

Blank start, the Cancel / Save first / Replace guard (`RS.guard()`), the "unsaved" mark in storage, starter trees that start a new file, and the new links from the tabletop planner to the Decision trees page (Open tree ↗, Open in Decision trees) and from a bowtie item to a starter tree. Rescan of all three pages with the same tools:

| Page | Before | After | Notes |
|---|---|---|---|
| index.html | 336 | 336 | No new findings. |
| decision-tree.html | 104 | 104 | No new findings. The new dialogs go through `openModal()`; every value in them is escaped (`esc()`) or a constant from the starter library. |
| tabletop.html | 106 | 106 | No new findings. |

Design points checked by hand:

- **New link parameters** on the Decision trees page (`#open=tabletop&tree=&node=&n=&tpl=&label=`): `tree` and `node` are cut in length and only compared with keys and ids already in the file; `n` must be one to four digits; `tpl` ids are only looked up in the page's own starter list; `label` is cut to 200 characters and only used as a file title, which is escaped wherever it is shown. A link cannot inject markup or reach object prototypes.
- **The trees hand-over** (`tabletop.handoff.trees`) is removed as soon as it is read. A file in it goes through the page's `normalize()` like any opened file; anything that is not an object is ignored. The planner's copy of a linked trees file (`trees.file`) is never rendered in the planner and is dropped in end-to-end mode.
- **The "unsaved" mark** (`<document key>.unsaved`) is only compared with `'1'`; a tampered value just changes whether the page asks before replacing.
- **Replace guard** text: the document name is escaped (`RS` escaping helper). No new network access; the CSP is unchanged.

| Test | Result |
|---|---|
| test_tabletop_open_tree | A hand-over file with hostile strings in its title, actions, links and tree, a `__proto__` current tree and a non-object hand-over: **0 scripts executed**, the file is cleaned and the step is selected by id. **Pass.** |
| test_blank_and_replace | Behavior test for blank start and the replace guard on all three pages. **Pass.** |

## 8. Rescan and full test run (2026-12-18)

Commit `f7180f7` (after the "Open blank in new tabs, Restore last session, Clear data" change). Same tools and versions as section 1; `npm audit` on `security/package-lock.json`: **0 known vulnerabilities**.

| Page | Before | After | New findings, triaged |
|---|---|---|---|
| index.html | 336 | 339 | +3 detect-object-injection in the shared workspace code (`LEGACY[kind]`): keys come from `Object.keys(LEGACY)`, a constant table in the page. **No issue.** |
| decision-tree.html | 104 | 107 | The same +3 in the shared code. **No issue.** |
| tabletop.html | 106 | 111 | The same +3, plus +1 no-unsanitized/property (`fitPath()` sets `outerHTML` to the Path view drawing: every label and title in `pathSVG()` goes through `esc()` or `svgLines()`, which escapes; numbers are computed). +4 detect-object-injection: the `PLAY` constant table and numeric lane and row indexes in the Path view and timeline. **No issue.** |

Also noted for completeness, present in earlier scans but not listed above: 2 `detect-non-literal-regexp` (index.html and decision-tree.html, the search highlighter). The pattern is a join of search terms that pass through `reEsc()` first, so it is a list of literal strings. **No issue.**

**Tests:** the three full runs that opened the pages as `file://` URLs passed 58, 58 and 57 of the 60 tests, and which tests failed changed from run to run (`e2e_mode`, `e2e_new_blank`, `blank_new_tab`, `tabletop_open_tree`, `e2e_fresh_start`, `tabletop_handoff`, and once the security test `tabletop_security`, when a tampered-storage value did not arrive). None of these failures was a security finding.

**Cause:** headless Chromium on `file://` pages. A minimal pair of pages with no Risk Studio code, one writing to `localStorage` and then navigating to the other, found the write missing or the storage empty on the next page in 6 of 80 navigations (2 to 8 of 60 or 80 in other configurations, with delays of 0 to 500 ms, a persistent profile and site isolation off), and 0 of 80 over `http://127.0.0.1`. The app already works around this with a short pause before it navigates (see `go()` in `shared/workspace.js`), which narrows the window but does not close it in headless Chromium. Whether a person using Chrome from disk can hit the same loss was not tested.

**Fix, in a separate pull request:** the test suite serves the repository from a throwaway local server (`tests/_common.py`; `RS_TEST_FILE=1` restores `file://`). With it, two consecutive full runs passed 60 of 60, including all security tests; the two tests that count network requests ignore the local server's own address and still fail on any other.
