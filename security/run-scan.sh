#!/bin/sh
# Static security scan: extracts the inline <script> from ../index.html, ../decision-tree.html and ../tabletop.html and runs ESLint security rules on them.
# Usage: cd security && npm ci && sh run-scan.sh      Output: eslint-report.json and a summary on screen.
set -e
cd "$(dirname "$0")"
mkdir -p build
python3 - <<'PY'
for page, js in [('../index.html', 'build/app.js'), ('../decision-tree.html', 'build/decision-tree.js'), ('../tabletop.html', 'build/tabletop.js')]:
    s = open(page, encoding='utf-8').read()
    i = s.index('<script>') + len('<script>'); j = s.index('</script>', i)
    open(js, 'w', encoding='utf-8').write(s[i:j])
PY
npx eslint build/app.js build/decision-tree.js build/tabletop.js -f json -o eslint-report.json || true
python3 - <<'PY'
import json, collections
for f in json.load(open('eslint-report.json')):
    msgs = f['messages']; c = collections.Counter(m['ruleId'] for m in msgs)
    print(f"{f['filePath'].split('/')[-1]}: {len(msgs)} findings"); [print(f"  {n:4}  {r}") for r, n in c.most_common()]
PY
