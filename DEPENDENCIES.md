# Dependencies

## The app (index.html)

**None.** The app is plain HTML, CSS and JavaScript written for this project. It loads no libraries, frameworks, CDNs, web fonts, images or analytics, and its Content Security Policy blocks all network requests. It uses only built-in browser features (SVG, local storage, the print dialog for PDF).

Links to external references (NIST, CIS, NERC, DOE, NREL, ERCOT, vendor documents and others) appear only as citations inside descriptions; nothing is fetched from them.

## Development and testing only

These are not shipped with the app and are only needed to run the tests or the security scan.

| Package | Version | License | Used for | Source |
|---|---|---|---|---|
| Python | 3.10+ (tested on 3.13) | PSF-2.0 | Runs the test suite | https://www.python.org |
| Playwright for Python | 1.66 (tested) | Apache-2.0 | Drives a headless browser in `tests/` | https://github.com/microsoft/playwright-python |
| Chromium | bundled with Playwright | BSD-3-Clause and others | Headless browser for tests | https://www.chromium.org |
| openpyxl | 3.1 (tested) | MIT | Reads the exported Excel files in `tests/test_table_excel.py` | https://foss.heptapod.net/openpyxl/openpyxl |
| LibreOffice (optional) | any | MPL-2.0 | If installed, the Excel test also checks that LibreOffice opens the file | https://www.libreoffice.org |
| Node.js | 18+ (tested on 22) | MIT | Runs the security scan | https://nodejs.org |
| ESLint | 9.39.5 | MIT | Static analysis in `security/` | https://eslint.org |
| eslint-plugin-no-unsanitized | 4.1.5 | MPL-2.0 | Flags unsafe HTML insertion | https://github.com/mozilla/eslint-plugin-no-unsanitized |
| eslint-plugin-security | 4.2.1 | Apache-2.0 | Flags common JavaScript security issues | https://github.com/eslint-community/eslint-plugin-security |

The exact scan tool versions, including their own dependencies, are pinned in [security/package-lock.json](security/package-lock.json). `npm audit` on that lock file reported 0 known vulnerabilities on 2026-12-11.

## License

Bowtie Studio itself is released under the [MIT License](LICENSE).
