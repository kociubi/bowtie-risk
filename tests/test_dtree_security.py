import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, DTREE_URL, CHROME, out
import asyncio, json, tempfile
from playwright.async_api import async_playwright
# Decision tree page: hostile strings in every field, tampered storage, a malicious file, and CSP blocking network access.
P = lambda tag: [f'"><img src=x onerror=window.__pwn("{tag}")>', f"'><svg onload=window.__pwn('{tag}')>", f'</textarea><img src=x onerror=window.__pwn("{tag}")>', f'[x](javascript:window.__pwn("{tag}"))', f'<script>window.__pwn("{tag}")</script>']
INIT = """window.__hits=[]; window.__pwn=t=>window.__hits.push(t);
try { if (!sessionStorage.getItem('dt-seeded')) { localStorage.setItem('decision-trees.mode', '<img src=x onerror=__pwn("mode")>');
 localStorage.setItem('decision-trees.sections', '{bad'); localStorage.setItem('decision-trees.panel', '"><img src=x onerror=__pwn("panel")>'); } } catch(x) {}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []; msgs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: msgs.append(m.text))
        await pg.add_init_script(INIT)
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        print('tampered storage boot', await pg.evaluate("() => [window.__hits, mode]"))
        base = await pg.evaluate("""() => { const d = {title:'t', settings:defaultSettings(), actions:[], trees:[], cur:''}; for (const t of __dtree.TEMPLATES) __dtree.addTemplate(d, t); return JSON.parse(JSON.stringify(d)); }""")
        # a linked bowtie snapshot and barrier links, poisoned like everything else
        base['btLink'] = {'title':'bt', 'threats':[{'id':'t1', 'key':'phishing', 'label':'Phish', 'barriers':[{'id':'b1', 'key':'edr', 'label':'EDR', 'escalations':[{'barriers':[{'id':'b2', 'label':'esc'}]}]}]}],
                          'consequences':[{'id':'c1', 'key':'systems_encrypted', 'label':'C', 'barriers':[{'id':'b3', 'label':'B3'}]}]}
        base['actions'][1]['links'].append({'id':'b3', 'label':'B3', 'key':'not a key'})
        cnt = [0]
        def poison(o, path):
            if isinstance(o, dict):
                for k, v in list(o.items()):
                    if isinstance(v, str) and k not in ('id', 'actionId', 'cur'): cnt[0] += 1; o[k] = v + ' ' + ' '.join(P(path + '.' + k))
                    else: poison(v, path + '.' + k)
            elif isinstance(o, list):
                for i, v in enumerate(o): poison(v, path + f'[{i}]')
        poison(base, 'd')
        # hostile ids too: they must be replaced, not rendered
        base['trees'][0]['node']['children'][0]['id'] = '"><img src=x onerror=__pwn("id")>'
        base['actions'][0]['id'] = '<svg onload=__pwn("aid")>'
        print('poisoned strings', cnt[0])
        await pg.evaluate("(d) => { sessionStorage.setItem('dt-seeded', '1'); localStorage.setItem('decision-trees.v1', JSON.stringify(d)); }", base)
        await pg.reload(); await pg.wait_for_timeout(400)
        await pg.evaluate("() => { D.settings.showDesc = true; render(); }")
        steps = []
        for i in range(4):
            steps += [f"() => {{ D.cur = D.trees[{i}].id; __dtree.setMode('edit'); }}", "() => { let ids = []; walkNodes(tree().node, n => ids.push(n.id)); ids.slice(0, 6).forEach(id => __dtree.select(id)); }",
                      "() => __dtree.select(null)", "() => __dtree.setMode('view')", "() => { let ids = []; walkNodes(tree().node, n => ids.push(n.id)); ids.slice(0, 6).forEach(id => __dtree.select(id)); }",
                      "() => __dtree.setMode('table')", "() => document.querySelector('#tbl tbody td[data-row]')?.click()", "() => __dtree.setMode('present')",
                      "() => { for (let k = 0; k < 6; k++) document.querySelector('#walk .wchoices button')?.click(); }", "() => closeWalk()",
                      # barrier picker: every scope, with a search and a pick
                      "() => { __dtree.setMode('edit'); let id = null; walkNodes(tree().node, n => { if (!id && n.type === 'action') id = n.id; }); __dtree.select(id); document.querySelector('[data-lpopen]')?.click(); }",
                      "() => { for (const b of document.querySelectorAll('[data-lpscope]')) { b.click(); const q = document.querySelector('#lpQ'); if (q) { q.value = 'a'; q.dispatchEvent(new Event('input', {bubbles:true})); } document.querySelector('.lpitem:not([disabled])')?.click(); } }",
                      "() => document.querySelector('[data-lpclose]')?.click()"]
        for s in steps:
            try: await pg.evaluate(s)
            except Exception as e: print('step err', s[:50], str(e)[:80])
            await pg.wait_for_timeout(60)
        # hostile hash links from the Bowtie page
        for h in ['#barrier=%3Cimg%20src%3Dx%20onerror%3D__pwn(%22h1%22)%3E', '#root=%22%3E%3Csvg%20onload%3D__pwn(%22h2%22)%3E', '#tree=__proto__&barrier=constructor']:
            await pg.evaluate("(h) => { location.hash = h; }", h); await pg.wait_for_timeout(150)
        print('links kept', await pg.evaluate("() => [!!D.btLink, D.btLink.threats[0].barriers.length, D.actions.every(a => a.links.every(l => !l.key || /^[a-z][a-z0-9_]*$/.test(l.key)))]"))
        await pg.evaluate("() => { location.hash = ''; __dtree.setMode('edit'); }")
        for sel in ['#bTemplates', '#bHelp']:
            if sel != '#bHelp': await pg.click('#bFile')
            await pg.click(sel); await pg.wait_for_timeout(150); await pg.keyboard.press('Escape')
        svg = await pg.evaluate("() => exportSVGString()")
        hits = await pg.evaluate("() => window.__hits")
        print('HITS', sorted(set(hits)), len(hits))
        print('ids replaced', await pg.evaluate("() => [/^[A-Za-z0-9_-]+$/.test(D.trees[0].node.children[0].id), /^[A-Za-z0-9_-]+$/.test(D.actions[0].id)]"))
        print('svg has raw markup:', '<img' in svg or '<script' in svg)
        # a malicious file: prototype keys, bad enums, deep nesting, wrong types
        deep = {'type':'decision', 'label':'d', 'children':[]}; cur = deep
        for i in range(200): nxt = {'type':'action', 'children':[]}; cur['children'].append(nxt); cur = nxt
        bad = {'title':{'x':1}, 'settings':{'theme':'__proto__', '__proto__':{'polluted':1}, 'showDesc':'yes'}, 'cur':'constructor',
               'actions':[{'id':'__proto__', 'name':5, 'phase':'toString', 'disruption':'constructor', 'time':'__proto__', 'approval':'hasOwnProperty'}, 'junk', None],
               'trees':[{'id':'t1', 'side':'__proto__', 'node':{'type':'outcome', 'children':[deep, 'x', None]}}, 7]}
        f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump(bad, f); f.close()
        await pg.set_input_files('#file', f.name); await pg.wait_for_timeout(400)
        print('malicious file', await pg.evaluate("""() => { let depth = 0; walkNodes(D.trees[0].node, (n, p, d) => { depth = Math.max(depth, d); });
            return [D.title, D.settings.theme, D.settings.showDesc, D.actions[0].name, D.actions[0].phase, D.actions[0].disruption, D.actions[0].time, D.actions[0].approval, D.trees.length, D.trees[0].side, D.trees[0].node.type, depth <= 41, ({}).polluted]; }"""))
        # not JSON
        f2 = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); f2.write('{nope'); f2.close()
        await pg.set_input_files('#file', f2.name); await pg.wait_for_timeout(200)
        print('bad json', await pg.evaluate("() => document.querySelector('#toast').textContent.startsWith('Could not open')"))
        for bid in ['#bPng', '#bSvg', '#bFileName']:
            async with pg.expect_download() as d: await pg.click(bid)
            print(bid, (await d.value).suggested_filename)
        print('csp', await pg.evaluate("() => document.querySelector('meta[http-equiv=Content-Security-Policy]').content.includes(\"connect-src 'none'\")"))
        print('csp msgs', [m for m in msgs if 'Content Security' in m or 'Refused' in m])
        print('errors', errs)
        await b.close()
asyncio.run(main())
