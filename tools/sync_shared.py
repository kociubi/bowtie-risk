"""Copy the shared scenario workspace code into the three pages.

The pages stay single, self-contained files, so shared code is copied in rather than loaded.
Source: shared/workspace.js and shared/workspace.css. Each page holds a copy between markers:
  /*RS-CSS-BEGIN*/ ... /*RS-CSS-END*/        at the end of the page's <style>
  /*RS-SHARED-BEGIN*/ ... /*RS-SHARED-END*/  at the start of the page's main <script>
Run after editing the source:  python tools/sync_shared.py
Check only (used by tests):    python tools/sync_shared.py --check
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ['index.html', 'decision-tree.html', 'tabletop.html']
JS = (ROOT / 'shared' / 'workspace.js').read_text(encoding='utf-8').strip()
CSS = (ROOT / 'shared' / 'workspace.css').read_text(encoding='utf-8').strip()
BLOCKS = [('/*RS-CSS-BEGIN*/', '/*RS-CSS-END*/', CSS, '</style>'), ('/*RS-SHARED-BEGIN*/', '/*RS-SHARED-END*/', JS, '<script>\n')]

def apply(html):
    for begin, end, body, anchor in BLOCKS:
        block = begin + '\n' + body + '\n' + end
        if begin in html:
            html = re.sub(re.escape(begin) + r'.*?' + re.escape(end), lambda m: block, html, count=1, flags=re.S)
        elif anchor == '</style>':
            html = html.replace('</style>', block + '\n</style>', 1)
        else:
            i = html.index('<script>\n') + len('<script>\n')
            html = html[:i] + block + '\n' + html[i:]
    return html

def main():
    check = '--check' in sys.argv
    stale = []
    for p in PAGES:
        f = ROOT / p
        old = f.read_text(encoding='utf-8')
        new = apply(old)
        if new != old:
            stale.append(p)
            if not check:
                f.write_text(new, encoding='utf-8')
    if check:
        print('stale: ' + ', '.join(stale) if stale else 'all pages up to date')
        sys.exit(1 if stale else 0)
    print('updated: ' + ', '.join(stale) if stale else 'nothing to update')

if __name__ == '__main__':
    main()
