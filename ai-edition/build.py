#!/usr/bin/env python3
"""Build the AI edition of Risk Studio (Bowtie and Decision trees) for publishing as a Claude artifact.

Reads the offline pages at the repo root (index.html, decision-tree.html, tabletop.html), which stay unchanged, and writes
ai-edition/dist/index.html, decision-tree.html and tabletop.html with the AI panel added:

  * src/prelude.js  runs before the app (hides the File System Access pickers, which fail in Claude's frame)
  * src/ai.css      styles for the Ask Claude button and dialog
  * src/bowtie.js, src/dtree.js or src/tabletop.js  page adapter (prompt, how Claude's answer is applied)
  * src/core.js     shared: Ask Claude dialog (sample), exports (downloads), desktop app install (desktop)

The offline pages' Content-Security-Policy meta tag is removed: inside Claude the artifact host applies its own
policy, which blocks network access to other hosts, and the page needs Claude's runtime to reach the sample,
downloads and desktop capabilities.

Usage:  python ai-edition/build.py
"""
import pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = HERE / 'src'
DIST = HERE / 'dist'

PAGES = [
    ('index.html', 'bowtie.js', 'Bowtie · Risk Studio (AI edition)',
     'A bowtie risk diagram editor with an Ask Claude panel. Describe a risk scenario, such as ransomware or an '
     'AMI head-end outage, and Claude drafts the threats, barriers and consequences, which you then edit, filter, '
     'present and export. Also known as a bow-tie analysis or barrier diagram tool.'),
    ('decision-tree.html', 'dtree.js', 'Decision trees · Risk Studio (AI edition)',
     'An incident response decision tree editor with an Ask Claude panel. Describe an incident and Claude drafts a '
     'tree of decisions, actions and fallbacks with rated response actions, linked to a bowtie diagram. Also known '
     'as an incident playbook or runbook builder.'),
    ('tabletop.html', 'tabletop.js', 'Tabletop · Risk Studio (AI edition)',
     'A tabletop exercise planner with an Ask Claude panel. Describe an exercise and Claude drafts objectives, '
     'injects, decision points, branches and return-to-operations gates from a linked bowtie and decision trees; '
     'export the facilitator guide, handout and AAR (Word), a deck with one slide per inject and the MSEL (Excel).'),
]


def read(name):
    return (SRC / name).read_text(encoding='utf-8')


def script(code):
    if '</script' in code.lower():
        sys.exit('build: "</script" found in injected code')
    return '<script>\n' + code + '\n</script>\n'


def build(page, adapter, title, search):
    html = (ROOT / page).read_text(encoding='utf-8')
    html, n = re.subn(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', html, count=1)
    if n != 1:
        sys.exit(f'build: no CSP meta tag found in {page}')
    html, n = re.subn(r'<title>[^<]*</title>',
                      lambda m: f'<title>{title}</title>\n<meta name="claude:search" content="{search}">\n'
                                + script(read('prelude.js')), html, count=1)
    if n != 1:
        sys.exit(f'build: no <title> in {page}')
    if html.count('</head>') != 1 or not re.search(r'</script>\s*</body>\s*</html>\s*$', html):
        sys.exit(f'build: unexpected </head> or page ending in {page}')
    html = html.replace('</head>', '<style>\n' + read('ai.css') + '</style>\n</head>')
    ai = "(() => {\n'use strict';\n" + read(adapter) + '\n' + read('core.js') + '\n})();'
    i = html.rindex('</body>')  # the page's own last </body> (the app's scripts also contain the text "</body>")
    html = html[:i] + script(ai) + html[i:]
    DIST.mkdir(exist_ok=True)
    (DIST / page).write_text(html, encoding='utf-8')
    print(f'built {DIST / page} ({len(html.encode()) // 1024} KB)')


if __name__ == '__main__':
    for p in PAGES:
        build(*p)
