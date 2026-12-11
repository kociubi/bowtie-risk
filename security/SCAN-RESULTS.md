# Security scan results

**Date:** 2026-12-11 · **App version:** commit `d93bbd6` (index.html) · **Result:** no exploitable issues found

Three kinds of checks were run: a static scan of the code, automated browser security tests, and a manual review.

## 1. Static scan (ESLint security rules)

Tools: ESLint 9.39.5 with [eslint-plugin-no-unsanitized](https://github.com/mozilla/eslint-plugin-no-unsanitized) 4.1.5 (Mozilla, flags unsafe HTML insertion) and [eslint-plugin-security](https://github.com/eslint-community/eslint-plugin-security) 4.2.1, plus the core `no-eval`, `no-implied-eval`, `no-new-func` and `no-script-url` rules. Reproduce with `cd security && npm ci && sh run-scan.sh`. Raw output: [eslint-report.json](eslint-report.json).

| Rule | Findings | Triage |
|---|---|---|
| no-eval, no-implied-eval, no-new-func, no-script-url | 0 | No dynamic code execution anywhere. |
| no-unsanitized/property and /method (innerHTML, insertAdjacentHTML) | 18 | Reviewed each one. Every value from a diagram, file or user is passed through `esc()` (HTML escaping) or the `md()` renderer, which escapes first and only turns http(s) links into anchors (opened with rel="noopener"). The remaining strings are fixed markup. Confirmed dynamically by the XSS test below. **No issue.** |
| security/detect-object-injection (`obj[key]`) | 240 | Known noisy rule. Lookups are into the app's own constant tables (library, categories, hosting options). Keys that come from opened files are checked with an own-property test (`own()`), so names like `__proto__` or `constructor` are rejected before use. **No issue.** |

## 2. Automated security tests (in `tests/`)

All 26 tests pass, including these security tests:

| Test | Result |
|---|---|
| test_security_xss | 471 hostile strings (script tags, event handlers, `javascript:` links, broken-out attributes) placed in every field of an opened file, then every mode, panel, Table view, Help and the presentation are opened. **0 scripts executed**; SVG export contains no live markup. |
| test_security_csp_and_bad_files | The Content Security Policy blocks all network requests; malformed JSON, wrong types and hostile ids or settings are rejected or cleaned. **Pass.** |
| test_security_tampered_storage | Hostile values written to the browser's saved settings (mode, table view, sections) are ignored. **Pass.** |
| test_custom_apps_and_malicious_file | Custom apps with hostile names, codes, colors and ids are cleaned before use. **Pass.** |

## 3. Manual review

- **No network access:** the page's Content Security Policy is `default-src 'none'` with `connect-src 'none'`, so the app cannot send diagram data anywhere, even if a script were injected. Links in descriptions open only when clicked.
- **No third-party code:** the app is one HTML file with no libraries, CDNs, fonts, trackers or analytics.
- **Data stays local:** diagrams live in the browser's local storage and in JSON files the user saves. Nothing is uploaded.
- **Opening files:** every field is type-checked, length-limited and whitelisted (ids, settings, categories, likelihood, severity, effectiveness, status, hosting, apps) before use.
- **Exports:** SVG and PNG exports are built from escaped text. The PDF is printed by the browser.

### Residual notes (accepted)

- The CSP allows inline script and style, which a single-file app needs. The strict escaping above is what prevents injection; the network block limits the impact if anything were missed.
- Diagrams in local storage are not encrypted, so anyone using the same browser profile can read them. Don't store secrets in a diagram.
