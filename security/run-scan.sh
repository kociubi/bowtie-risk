#!/bin/sh
# Static security scan: extracts the inline <script> from ../index.html and runs ESLint security rules on it.
# Usage: cd security && npm ci && sh run-scan.sh      Output: eslint-report.json and a summary on screen.
set -e
cd "$(dirname "$0")"
mkdir -p build
python3 - <<'PY'
s = open('../index.html', encoding='utf-8').read()
i = s.index('<script>') + len('<script>'); j = s.index('</script>', i)
open('build/app.js', 'w', encoding='utf-8').write(s[i:j])
PY
npx eslint build/app.js -f json -o eslint-report.json || true
python3 - <<'PY'
import json, collections
msgs = json.load(open('eslint-report.json'))[0]['messages']
c = collections.Counter(m['ruleId'] for m in msgs)
print(f"{len(msgs)} findings"); [print(f"  {n:4}  {r}") for r, n in c.most_common()]
PY
