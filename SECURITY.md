# Security

Bowtie Studio is a single HTML file that runs entirely in your browser. It has no server, no account, no third-party code and no network access: its Content Security Policy blocks every outgoing request. Diagrams are kept in your browser's local storage and in the JSON files you save.

- **Latest scan and test results:** [security/SCAN-RESULTS.md](security/SCAN-RESULTS.md)
- **Run the static scan:** `cd security && npm ci && sh run-scan.sh`
- **Run the security tests:** `python tests/run_all.py security_xss security_csp_and_bad_files security_tampered_storage custom_apps_and_malicious_file dtree_security tabletop_security`
- **Dependencies:** [DEPENDENCIES.md](DEPENDENCIES.md)

## Reporting a vulnerability

Please open a [GitHub security advisory](../../security/advisories/new) (preferred) or an issue without exploit details, and we will follow up there.
