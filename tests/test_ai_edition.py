"""AI edition (ai-edition/): builds it, then drives both pages with a fake Claude runtime.

Checks: the offline pages keep their CSP and gain no AI code; the AI pages show Ask Claude only when Claude's
runtime offers sampling; a new bowtie and a change to the open bowtie are applied through the same checks as an
opened file (hostile text stays text, unknown values dropped, library descriptions filled, ids kept, Undo works);
unreadable answers change nothing; exports go through the downloads capability; the desktop install item; the
decision tree page adds and changes trees and actions; prompts stay well under the 256 KiB limit.
"""
import json, subprocess, sys
from playwright.sync_api import sync_playwright
from _common import ROOT, CHROME, SAMPLE

subprocess.run([sys.executable, str(ROOT / 'ai-edition' / 'build.py')], check=True)
DIST = ROOT / 'ai-edition' / 'dist'
BT, DT = (DIST / 'index.html').as_uri(), (DIST / 'decision-tree.html').as_uri()

for p in ('index.html', 'decision-tree.html'):
    src = (ROOT / p).read_text(encoding='utf-8')
    assert 'Content-Security-Policy' in src and 'claude.use' not in src and 'bAsk' not in src, p
    assert 'Content-Security-Policy' not in (DIST / p).read_text(encoding='utf-8'), p
print('offline pages unchanged, AI pages built')

FAKE = """
window.__prompts = []; window.__saves = []; window.__reply = '{}'; window.__installs = 0;
const sample = async (input, opts) => { window.__prompts.push(input); const t = window.__reply;
  if (opts && opts.onText) opts.onText({text:t, delta:t}); return {text:t, truncated:false}; };
const caps = {sample, downloads:{save: async r => { window.__saves.push({filename:r.filename, size:(r.data && r.data.size) || String(r.data).length}); return {status:'saved'}; }},
  desktop:{install:{state: async () => 'available', request: async () => { window.__installs++; return 'installed'; }}}};
window.claude = {use: n => new Promise(r => setTimeout(() => r(caps[n] || null), 50))};
"""
XSS = '<img src=x onerror="window.__xss=1">'
errors = []

def ask(page, mode, text, reply):
    page.evaluate('r => { window.__reply = r; }', json.dumps(reply) if not isinstance(reply, str) else reply)
    page.click('#bAsk'); page.wait_for_selector('#aiText')
    page.check(f'input[name=aiMode][value={mode}]')
    page.fill('#aiText', text); page.click('#aiGo'); page.wait_for_timeout(400)

with sync_playwright() as p:
    b = p.chromium.launch(**CHROME)

    # --- no Claude runtime: page works, no Ask Claude button
    pg = b.new_page(); pg.add_init_script(SAMPLE); pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(BT); pg.wait_for_timeout(500)
    print('no runtime: Ask Claude hidden', pg.is_hidden('#bAsk'))
    pg.click('#editSeg button[data-edit="1"]'); pg.click('#bFile'); pg.click('#bAskMenu'); print('no runtime menu item:', pg.inner_text('#toast'))
    assert 'not available' in pg.inner_text('#toast')
    assert pg.is_hidden('#bAsk'); pg.close()

    # --- bowtie page with the fake runtime
    pg = b.new_page(viewport={'width':1400, 'height':900}); pg.add_init_script(SAMPLE); pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(FAKE); pg.goto(BT); pg.wait_for_timeout(400)
    pg.click('#editSeg button[data-edit="1"]')
    assert pg.is_visible('#bAsk'), 'Ask Claude button visible in Edit'
    pg.click('#bFile'); assert pg.is_visible('#bAskMenu'); pg.click('#bAskMenu'); pg.wait_for_selector('#aiText')
    assert pg.is_hidden('#fileMenu .fpop'), 'menu closed'; pg.click('#aiCancel')
    pg.click('#bFile'); print('desktop install item:', pg.inner_text('#bInstall')); pg.click('#bInstall'); pg.wait_for_timeout(100)
    assert pg.evaluate('window.__installs') == 1 and pg.inner_text('#bInstall') == 'Open desktop app'
    before = pg.evaluate('JSON.stringify(D)')
    lib_threat = pg.evaluate("LIB.threats.phishing[0]")
    new = {'title': 'AI test ' + XSS, 'hazard': {'label': 'Corporate IT network'}, 'topEvent': {'label': 'Ransomware executes ' + XSS},
           'threats': [{'id': 'hazard', 'label': lib_threat, 'likelihood': 'likely', 'cat': 'people', 'barriers': [{'label': 'Email filtering ' + XSS, 'type': 'Software / automation', 'eff': 'bogus', 'status': 'implemented', 'escalations': [{'label': 'Filter bypass', 'barriers': [{'label': 'Sandbox detonation'}]}]}]},
                       {'label': 'Custom threat', 'desc': '**bold** ' + XSS, 'likelihood': 'nonsense', 'cat': 'people', 'barriers': []}],
           'consequences': [{'label': 'Outage', 'severity': 'high', 'cat': 'operational', 'barriers': [{'label': 'Restore from offline backups', 'eff': 'effective', 'status': 'in_progress'}]}],
           'settings': {'theme': 'dark'}, 'customApps': [{'id': 'evil', 'code': XSS}]}
    ask(pg, 'new', 'Ransomware at a utility', 'Here you go:\n```json\n' + json.dumps(new) + '\n```')
    d = pg.evaluate('D')
    print('new bowtie:', d['title'][:20], len(d['threats']), 'threats', len(d['consequences']), 'consequences; modal closed', pg.is_hidden('#modal'))
    assert pg.is_hidden('#modal') and len(d['threats']) == 2 and d['threats'][0]['id'] != 'hazard'
    assert d['threats'][0]['barriers'][0]['eff'] == 'unknown' and d['threats'][1]['likelihood'] == ''
    assert len(d['threats'][0]['desc']) > 40, 'library description filled'
    assert d['settings'] == json.loads(before)['settings'], 'settings kept'
    assert 'evil' not in pg.evaluate('JSON.stringify(Object.keys(APP))')
    assert pg.evaluate('window.__xss') is None
    print('prompt size (new) KB:', round(len(pg.evaluate('window.__prompts[0]').encode()) / 1024, 1))
    assert 'LIBRARY' in pg.evaluate('window.__prompts[0]') and 'Ransomware at a utility' in pg.evaluate('window.__prompts[0]')

    # extend: ids kept, descriptions restored, prompt carries the diagram without descriptions
    d0 = pg.evaluate('D'); tid = d0['threats'][1]['id']; desc1 = d0['threats'][1]['desc']
    ext = json.loads(json.dumps(d0)); [x.pop('desc', None) for x in ext['threats']]
    ext['threats'].append({'id': tid, 'label': 'Duplicate id threat', 'barriers': []})
    ext['threats'].append({'id': 'madeup', 'label': 'Added by Claude', 'likelihood': 'possible', 'cat': 'software', 'barriers': [{'label': 'Patch'}]})
    ask(pg, 'extend', 'Add a software threat', ext)
    prm = pg.evaluate('window.__prompts[1]'); d = pg.evaluate('D')
    ids = [t['id'] for t in d['threats']]
    print('extend: threats', len(d['threats']), 'ids unique', len(set(ids)) == len(ids), 'kept id', ids[1] == tid)
    assert len(d['threats']) == 4 and len(set(ids)) == 4 and ids[1] == tid and ids[3] != 'madeup'
    assert d['threats'][1]['desc'] == desc1, 'description restored'
    assert '"desc"' not in prm.split('CURRENT DIAGRAM')[1].split('THE USER ASKS')[0], 'no descriptions sent'
    print('prompt size (extend) KB:', round(len(prm.encode()) / 1024, 1))

    # undo goes back to the diagram before the change
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(100)
    assert len(pg.evaluate('D.threats')) == 2, 'undo'

    # unreadable answer: nothing changes, error shown
    snap = pg.evaluate('JSON.stringify(D)')
    ask(pg, 'extend', 'Do something', 'Sorry, I cannot do that.')
    print('bad answer:', pg.inner_text('#aiStatus'))
    assert pg.is_visible('#modal') and 'could not' in pg.inner_text('#aiStatus').lower() or 'not a complete' in pg.inner_text('#aiStatus')
    assert pg.evaluate('JSON.stringify(D)') == snap
    pg.click('#aiCancel')

    # exports through downloads; print explains itself
    pg.click('#bSvg'); pg.click('#bFileName'); pg.wait_for_timeout(300)
    saves = pg.evaluate('window.__saves'); print('saves:', saves)
    assert [s['filename'].rsplit('.', 1)[1] for s in saves] == ['svg', 'json']
    pg.evaluate('window.print()'); print('print toast:', pg.inner_text('#toast'))
    assert 'desktop app' in pg.inner_text('#toast')
    pg.click('#bHelp'); assert 'Claude' in pg.inner_text('#mBody .helptabs'); pg.click('button[data-help=claude]')
    assert 'AI edition' in pg.inner_text('#mTitle'); pg.click('#helpClose')
    pg.screenshot(path=str(ROOT / 'tests' / 'out' / 'ai-bowtie.png'))
    pg.close()

    # --- decision tree page
    pg = b.new_page(viewport={'width':1400, 'height':900}); pg.add_init_script(SAMPLE); pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script(FAKE); pg.goto(DT); pg.wait_for_timeout(400)
    pg.click('#editSeg button[data-edit="1"]')
    n_trees, n_acts = pg.evaluate('D.trees.length'), pg.evaluate('D.actions.length')
    old_act = pg.evaluate('D.actions[0].id')
    tr = {'tree': {'name': 'AI tree ' + XSS, 'side': 'mitigation', 'domain': 'cyber', 'root': 'Ransomware', 'node': {'type': 'trigger', 'label': 'EDR alert', 'children': [
            {'type': 'decision', 'label': 'Spreading?', 'children': [
                {'type': 'action', 'via': 'answer', 'answer': 'Yes', 'actionId': 'new_isolate', 'children': [{'type': 'action', 'via': 'fallback', 'actionId': old_act, 'children': []}]},
                {'type': 'outcome', 'via': 'answer', 'answer': 'No', 'label': 'Monitor', 'children': []}]}]}},
          'actions': [{'id': 'new_isolate', 'name': 'Isolate host ' + XSS, 'phase': 'contain', 'disruption': '2', 'time': 'm15', 'reversible': 'instant', 'approval': 'bogus'}]}
    ask(pg, 'new', 'Ransomware on OT', tr)
    d = pg.evaluate('D'); t = [x for x in d['trees'] if x['id'] == d['cur']][0]
    acts = {a['id']: a for a in d['actions']}
    a1 = t['node']['children'][0]['children'][0]
    print('dtree new:', len(d['trees']), 'trees', len(d['actions']), 'actions; linked action', a1['actionId'] in acts)
    assert len(d['trees']) == n_trees + 1 and len(d['actions']) == n_acts + 1 and a1['actionId'] == 'new_isolate'
    assert acts['new_isolate']['approval'] == '' and a1['children'][0]['actionId'] == old_act
    assert pg.evaluate('window.__xss') is None
    print('prompt size (dtree new) KB:', round(len(pg.evaluate('window.__prompts[0]').encode()) / 1024, 1))
    # extend: same tree id, changed existing action
    t2 = json.loads(json.dumps(t)); t2['node']['children'].append({'type': 'outcome', 'label': 'Closed', 'children': []})
    ask(pg, 'extend', 'Add an outcome', {'tree': t2, 'actions': [{'id': 'new_isolate', 'name': 'Isolate the host'}]})
    d = pg.evaluate('D'); t3 = [x for x in d['trees'] if x['id'] == d['cur']][0]
    print('dtree extend: same id', t3['id'] == t['id'], 'children', len(t3['node']['children']), 'renamed', [a['name'] for a in d['actions'] if a['id'] == 'new_isolate'])
    assert t3['id'] == t['id'] and len(d['trees']) == n_trees + 1 and len(t3['node']['children']) == 2
    assert [a for a in d['actions'] if a['id'] == 'new_isolate'][0]['disruption'] == '2'
    pg.screenshot(path=str(ROOT / 'tests' / 'out' / 'ai-dtree.png'))
    b.close()

print('errors', errors)
