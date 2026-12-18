import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import LOCAL_URLS, NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME, out
import asyncio, json
from playwright.async_api import async_playwright
# End-to-end mode security: tampered scenario list and mode keys, hostile scenario names, hostile documents inside a
# scenario's storage and inside a scenario file. No script may run, bad ids are dropped, pages still load, the CSP
# still blocks the network, and hostile text from a scenario file stays text on all three pages.
X = lambda tag: f'"><img src=x onerror=window.__pwn("{tag}")>'
INIT = """window.__hits=[]; window.__pwn=t=>window.__hits.push(t);"""
async def settle(pg):
    # the page reloads or navigates a moment after the click (it lets a storage write land first), so let that start, then wait for the load
    await pg.wait_for_timeout(350); await pg.wait_for_load_state('load')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1500, 'height':900}); await ctx.add_init_script(NO_FS_API); await ctx.add_init_script(INIT)
        pg = await ctx.new_page(); errs = []; reqs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('requestfinished', lambda r: reqs.append(r.url) if not r.url.startswith(LOCAL_URLS) else None)
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        # tampered list: hostile names and seeds, bad ids, a prototype key, duplicates, wrong types
        good = 'wabcdef12345'
        lst = {'active': good, 'list': [{'id': good, 'name': X('name'), 'seed': X('seed'), 'created': X('c')}, {'id': '"><x', 'name': 'bad id'}, {'id': '__proto__', 'name': 'proto'},
               {'id': good, 'name': 'duplicate'}, 'junk', None, {'id': 'wzzzzzz99999', 'name': {'x': 1}}]}
        await pg.evaluate("""([lst, good, x]) => { localStorage.setItem('riskstudio.mode', 'e2e'); localStorage.setItem('riskstudio.workspaces', JSON.stringify(lst));
            const t = TEMPLATES.find(t => t.id === 'ransomware'); const d = buildFromSpec(Object.assign({}, t)); d.title = x; d.threats[0].label = x;
            localStorage.setItem('riskstudio.ws.' + good + '.bowtie', JSON.stringify(d));
            localStorage.setItem('riskstudio.ws.' + good + '.trees', '{broken'); localStorage.setItem('riskstudio.ws.' + good + '.tabletop', JSON.stringify({format:'tabletop', title:x, modules:'nope', bowtie:{label:x, threats:[{key:'__proto__', label:x, barriers:[{key:x, label:x}]}]}})); }""", [lst, good, X('doc')])
        for url in (APP_URL, DTREE_URL, TABLETOP_URL):
            await pg.goto(url); await pg.wait_for_timeout(400)
            s = await pg.evaluate("() => [window.__hits, RS.isOn(), RS.list().map(w => w.id), document.querySelectorAll('#wsbar img, #wsbar svg[onload]').length, document.querySelector('#wsSel').options.length]")
            print(url.rsplit('/', 1)[1], s); assert s[0] == [] and s[1] and s[2] == [good, 'wzzzzzz99999'] and s[3] == 0 and s[4] == 2, s
        # the tabletop rebuilt itself from the scenario (its stored document was damaged), with the hostile bowtie text as text
        t = await pg.evaluate("() => [__tabletop.X.modules.length > 0, __tabletop.X.bowtie.label.includes('<img'), document.body.innerHTML.includes('<img src=\"x\" onerror')]")
        print('tabletop', t); assert t == [True, True, False], t
        # rename to a hostile name through the menu: shown as text
        await pg.click('#wsMore'); await pg.click('[data-ws="rename"]'); await pg.fill('#wsNewName', X('rename')); await pg.click('#mFoot [data-wsb="1"]'); await pg.wait_for_timeout(100)
        r = await pg.evaluate("() => [window.__hits, document.querySelector('#wsSel').selectedOptions[0].textContent.includes('<img'), RS.active().name.length <= 120]")
        print('rename', r); assert r == [[], True, True], r
        # a scenario file full of hostile strings in every document opens as a new scenario; no script runs anywhere
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        bundle = await pg.evaluate("""x => { const t = TEMPLATES.find(t => t.id === 'ami_mdms_disconnect'); const d = buildFromSpec(Object.assign({}, t));
            const poison = o => { if (Array.isArray(o)) o.forEach(poison); else if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (typeof o[k] === 'string' && !/^(id|key|type|eff|status|cat|likelihood|severity)$/.test(k)) o[k] += x; else poison(o[k]); } };
            poison(d); return {format:'risk-studio-scenario', version:1, name:x, seed:x, bowtie:d, trees:{title:x, actions:[{id:'a1', key:'brief', name:x}], trees:[{id:'t1', key:x, name:x, node:{id:'n1', type:'trigger', label:x, children:[{id:'n2', type:'action', actionId:'a1', children:[]}]}}]},
              tabletop:{format:'tabletop', title:x, narrative:x, groundTruth:x, objectives:[{id:'o1', text:x, csf:x}], modules:[{id:'m1', name:x, items:[{kind:'inject', id:'i1', at:x, title:x, text:x, links:[{key:x, label:x}]}]}]}}; }""", X('bundle'))
        await pg.evaluate("t => openText(t, 'evil.scenario.json')", json.dumps(bundle)); await settle(pg); await pg.wait_for_timeout(400)
        assert await pg.evaluate("() => RS.active().seed") == '', 'hostile seed kept'
        for url in (APP_URL, DTREE_URL, TABLETOP_URL):
            await pg.goto(url); await pg.wait_for_timeout(400)
            if url == TABLETOP_URL:
                for st in ('setup', 'scenario', 'timeline', 'decisions', 'rto', 'evaluation', 'outputs'):
                    await pg.evaluate("s => __tabletop.setStep(s)", st); await pg.wait_for_timeout(60)
            h = await pg.evaluate("() => window.__hits"); print('bundle', url.rsplit('/', 1)[1], h); assert h == [], h
        # mode key junk falls back to standalone; scenario keys for unknown ids are never read
        await pg.evaluate("() => { localStorage.setItem('riskstudio.mode', '<img src=x onerror=__pwn(1)>'); }")
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        m = await pg.evaluate("() => [window.__hits, RS.isOn(), RS.key('bowtie')]"); print('junk mode', m); assert m == [[], False, 'bowtie-studio.v1'], m
        # importBundle refuses prototype tricks and wrong shapes
        bad = await pg.evaluate("""() => [RS.importBundle(JSON.parse('{"format":"risk-studio-scenario","__proto__":{"bowtie":1}}')), RS.importBundle([1]), RS.importBundle('x'), RS.importBundle({format:'risk-studio-scenario', bowtie:[]}), ({}).bowtie]""")
        print('refused', bad); assert all(isinstance(v, str) and v for v in bad[:4]) and bad[4] is None, bad
        print('network', reqs); assert reqs == []
        print('HITS', [], 0)
        print('errors', errs)
        await b.close()
asyncio.run(main())
