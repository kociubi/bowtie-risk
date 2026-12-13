# Security scan results

**Date:** 2026-12-12 · **App version:** after commit `edd2bbe`, with custom templates (index.html and decision-tree.html) · **Result:** no exploitable issues found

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
