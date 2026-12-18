import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import LOCAL_BASE, NO_FS_API, TABLETOP_URL, CHROME, out, SAMPLE
import asyncio, json, zipfile, re
from playwright.async_api import async_playwright
# Tabletop planner: hostile strings in every field (exercise file, linked bowtie and trees), hostile ids and paths,
# tampered storage, no facilitator-only text in player outputs, exports keep hostile text as text, CSP blocks network.
P = lambda tag: [f'"><img src=x onerror=window.__pwn("{tag}")>', f"'><svg onload=window.__pwn('{tag}')>", f'</textarea><img src=x onerror=window.__pwn("{tag}")>', f'<script>window.__pwn("{tag}")</script>', '=HYPERLINK("http://x")']
INIT = """window.__hits=[]; window.__pwn=t=>window.__hits.push(t);
try { if (!sessionStorage.getItem('tt-seeded')) { localStorage.setItem('tabletop.mode', '<img src=x onerror=__pwn("mode")>:edit');
 localStorage.setItem('tabletop.step', '"><img src=x onerror=__pwn("step")>'); localStorage.setItem('tabletop.panel', '"><img src=x onerror=__pwn("panel")>');
 localStorage.setItem('tabletop.v1', '{broken'); } } catch(x) {}"""
SECRET = ['GROUNDTRUTH-SECRET', 'EXPECTED-SECRET', 'NOTE-SECRET']
def texts(path):
    with zipfile.ZipFile(path) as z:
        return ''.join(z.read(n).decode('utf-8', 'replace') for n in z.namelist() if n.endswith('.xml'))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []; reqs = []; msgs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('requestfinished', lambda r: reqs.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:') + ((LOCAL_BASE,) if LOCAL_BASE else ())) else None); pg.on('console', lambda m: msgs.append(m.text))
        await pg.add_init_script(INIT)
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        boot = await pg.evaluate("() => [window.__hits, __tabletop.X.title]"); print('tampered storage boot', boot); assert boot[0] == [] and boot[1].startswith('MDMS')
        base = await pg.evaluate("() => JSON.parse(JSON.stringify(__tabletop.X))")
        # facilitator-only markers
        base['groundTruth'] = SECRET[0]
        for m in base['modules']:
            for it in m['items']:
                if it['kind'] == 'inject': it['expected'] = SECRET[1]
                it['note'] = SECRET[2]
        cnt = [0]
        def poison(o, path):
            if isinstance(o, dict):
                for k, v in list(o.items()):
                    if isinstance(v, str) and k not in ('id', 'kind', 'type', 'which', 'delivery', 'csf', 'track', 'then', 'time', 'rev', 'disr', 'via', 'length', 'at', 'status', 'side'):
                        cnt[0] += 1; o[k] = v + ' ' + ' '.join(P(path + '.' + k))
                    else: poison(v, path + '.' + k)
            elif isinstance(o, list):
                for i, v in enumerate(o): poison(v, path + f'[{i}]')
        poison(base, 'x')
        # hostile ids, keys, play-state keys and enum values must be dropped or replaced, never rendered
        base['modules'][0]['items'][0]['id'] = '"><img src=x onerror=__pwn("id")>'
        base['objectives'][0]['id'] = '<svg onload=__pwn("oid")>'
        base['play']['"><img src=x onerror=__pwn("playkey")>'] = 'fails'
        base['play']['k:mfa_phish'] = '<img src=x onerror=__pwn("playval")>'
        base['modules'][0]['items'][0]['delivery'] = '<img src=x onerror=__pwn("deliv")>'
        base['type'] = '<img src=x onerror=__pwn("type")>'; base['__proto__'] = {'polluted': 1}
        base['trees']['list'][0]['key'] = '"><img src=x onerror=__pwn("tkey")>'
        base['modules'][1]['items'][1]['tree']['nodeId'] = '<img src=x onerror=__pwn("nid")>'
        print('poisoned strings', cnt[0])
        await pg.evaluate("(d) => { sessionStorage.setItem('tt-seeded', '1'); localStorage.setItem('tabletop.v1', JSON.stringify(d)); }", base)
        await pg.reload(); await pg.wait_for_timeout(400)
        for s in ['setup', 'scenario', 'timeline', 'decisions', 'rto', 'evaluation', 'outputs']:
            await pg.evaluate(f"__tabletop.setStep('{s}')"); await pg.wait_for_timeout(60)
        for a in ['table', 'present']:
            await pg.evaluate(f"__tabletop.setArea('{a}')"); await pg.wait_for_timeout(60)
        await pg.evaluate("__tabletop.setEditing(false)")
        for a in ['plan', 'table', 'present']:
            await pg.evaluate(f"__tabletop.setArea('{a}')"); await pg.wait_for_timeout(60)
        await pg.evaluate("__tabletop.setEditing(true)")
        # previews of every output
        for k in ['guide', 'handout', 'deck', 'evaluator', 'aar', 'msel']:
            await pg.click(f'[data-act="out-sel"][data-a="{k}"]'); await pg.wait_for_timeout(60)
        await pg.screenshot(path=out('tabletop_hostile.png'))
        await pg.evaluate("() => document.querySelectorAll('#tlsvg .tlm').forEach(e => e.dispatchEvent(new MouseEvent('click', {bubbles:true})))")
        # data-p paths cannot reach outside the exercise, and only strings are written
        bad = await pg.evaluate("""() => { const tries = ['__proto__.x', 'constructor.prototype.x', 'modules.0.items', 'objectives.length', 'title.length', 'bowtie.threats.0.label.x'];
            const el = document.createElement('input'); el.type = 'text'; document.getElementById('work').appendChild(el);
            for (const t of tries) { el.dataset.p = t; el.value = 'pwn'; el.dispatchEvent(new Event('input', {bubbles:true})); el.dispatchEvent(new Event('change', {bubbles:true})); }
            return [({}).x, ({}).polluted, Array.isArray(__tabletop.X.modules[0].items), typeof __tabletop.X.objectives]; }""")
        print('path writes', bad); assert bad == [None, None, True, 'object'], bad
        san = await pg.evaluate("""() => { const X = __tabletop.X; return [X.type, X.modules[0].items[0].delivery, Object.keys(X.play).every(k => /^[kil]:/.test(k)), Object.values(X.play).every(v => ['holds','degraded','fails'].includes(v)),
            X.trees.list.every(t => !t.key || /^[a-z0-9_]+$/i.test(t.key)), /^[A-Za-z0-9_-]+$/.test(X.modules[0].items[0].id)]; }""")
        print('sanitized', san); assert san[0] == 'cyber' and san[1] == 'verbal' and all(san[2:]), san
        # exports: player outputs never carry facilitator-only text; hostile text stays text
        files = {}
        for k, ext in [('guide', 'docx'), ('handout', 'docx'), ('evaluator', 'docx'), ('aar', 'docx'), ('deck', 'pptx'), ('msel', 'xlsx')]:
            async with pg.expect_download() as d: await pg.evaluate(f"__tabletop.doAct('export', '{k}')")
            dl = await d.value; path = out(f'tabletop_hostile_{k}.{ext}'); await dl.save_as(path); files[k] = texts(path)
        for k in ['handout', 'deck']:
            leak = [s for s in SECRET if s in files[k]]; print(k, 'facilitator-only text', leak); assert not leak
        assert SECRET[0] in files['guide'] and SECRET[1] in files['guide']
        for k, t in files.items():
            assert '<script>' not in t and '<img src=x' not in t, k
            if k == 'msel': assert '<f>' not in t and 't="inlineStr"' in t
        print('exports escaped', sorted(files))
        # a hostile exercise file opened through File > Open
        path = out('tabletop_hostile.tabletop.json'); open(path, 'w').write(json.dumps(base))
        await pg.evaluate("() => document.getElementById('bNew').click()"); await pg.set_input_files('#file', path); await pg.wait_for_timeout(300)
        for s in ['setup', 'decisions', 'rto']: await pg.evaluate(f"__tabletop.setStep('{s}')")
        # junk files are refused without changing the exercise
        for junk in ['[1,2,3]', '"text"', 'null', '{"modules":"x","targets":{"a":1}}', 'not json']:
            open(path, 'w').write(junk); await pg.set_input_files('#file', path); await pg.wait_for_timeout(120)
        st = await pg.evaluate("() => [typeof __tabletop.X.title, Array.isArray(__tabletop.X.modules)]"); print('junk files', st); assert st == ['string', True]
        # hostile linked bowtie and tree files
        hb = {'format':'bowtie-studio', 'title':P('bt')[0], 'hazard':{'label':P('hz')[1]}, 'topEvent':{'label':P('te')[0]},
              'threats':[{'id':P('tid')[0], 'key':'x y', 'label':P('tl')[0], 'barriers':[{'id':'b1', 'key':P('bk')[1], 'label':P('bl')[2], 'status':P('st')[0]}]}], 'consequences':'nope'}
        ht = {'format':'decision-trees', 'title':P('dt')[0], 'actions':[{'id':'a1', 'key':P('ak')[0], 'name':P('an')[0], 'time':P('tm')[0], 'reversible':'no', 'disruption':P('ds')[0]}],
              'trees':[{'id':'t1', 'key':P('tk')[0], 'name':P('tn')[3], 'node':{'id':P('nid')[0], 'type':P('nt')[0], 'label':P('nl')[0], 'children':[{'id':'n2', 'type':'action', 'actionId':'a1', 'children':[]}]}}]}
        await pg.evaluate("([a, b]) => { __tabletop.linkBowtie(a, 'file', true); __tabletop.linkTrees(b, 'file'); }", [hb, ht])
        for s in ['scenario', 'decisions']: await pg.evaluate(f"__tabletop.setStep('{s}')"); await pg.wait_for_timeout(60)
        await pg.evaluate("__tabletop.setArea('present')"); await pg.wait_for_timeout(60)
        # Content Security Policy: no network
        await pg.evaluate("__tabletop.setArea('plan')")
        await pg.evaluate("() => { try { fetch('https://example.com/x').catch(() => {}); } catch(e) {} const i = new Image(); i.src = 'https://example.com/i.png'; document.body.appendChild(i); }")
        await pg.wait_for_timeout(300)
        hits = await pg.evaluate("window.__hits")
        refused = [m for m in msgs if 'Content Security Policy' in m]
        print('network requests completed', reqs, 'refused by CSP', len(refused)); assert not reqs and len(refused) >= 2
        print('HITS', hits, len(hits))
        print('errors', errs)
        await b.close()
asyncio.run(main())
