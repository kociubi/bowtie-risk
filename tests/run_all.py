"""Run every browser test and report pass/fail.

Usage:  python tests/run_all.py [name ...]      (names like t5 xss; default: all)
Needs:  pip install playwright && python -m playwright install chromium   (or set CHROME_PATH)

Each test drives index.html in headless Chromium and prints what it checked. A test fails if it
exits non-zero, raises, reports page errors (a line starting "errors [" that is not "errors []"),
or the XSS test reports any script execution (HITS not empty).
"""
import pathlib, re, subprocess, sys, time
HERE = pathlib.Path(__file__).resolve().parent
tests = sorted(HERE.glob('test_*.py'))
if len(sys.argv) > 1:
    want = {a.removeprefix('test_').removesuffix('.py') for a in sys.argv[1:]}
    tests = [t for t in tests if t.stem.removeprefix('test_') in want]
failed = []
for t in tests:
    t0 = time.time()
    r = subprocess.run([sys.executable, str(t)], capture_output=True, text=True, timeout=600)
    outp = r.stdout + r.stderr
    bad = r.returncode != 0 or 'Traceback' in outp
    bad |= any(re.match(r"\s*(errors|ERR)\s*\[(?!\s*\])", l) for l in outp.splitlines())
    bad |= any(l.startswith('HITS') and not re.match(r"HITS \[\] 0", l) for l in outp.splitlines())
    print(f"{'FAIL' if bad else 'ok  '}  {t.stem:<18} {time.time() - t0:5.1f}s")
    if bad:
        failed.append(t.stem); print('\n'.join('      ' + l for l in outp.strip().splitlines()[-15:]))
print(f"\n{len(tests) - len(failed)} passed, {len(failed)} failed" + (f": {', '.join(failed)}" if failed else ''))
sys.exit(1 if failed else 0)
