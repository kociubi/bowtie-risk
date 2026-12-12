import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio, json, sys
from playwright.async_api import async_playwright
P = lambda tag: [f'"><img src=x onerror=window.__pwn("{tag}")>', f"'><svg onload=window.__pwn('{tag}')>", f'</textarea><img src=x onerror=window.__pwn("{tag}")>', f'[x](javascript:window.__pwn("{tag}"))', f'<script>window.__pwn("{tag}")</script>']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page()
        await pg.add_init_script("window.__hits=[]; window.__pwn=(t)=>window.__hits.push(t);")
        await pg.goto(APP_URL)
        base = await pg.evaluate("() => JSON.parse(JSON.stringify(buildFromSpec(TEMPLATES.find(t=>t.id==='ami_backhaul'))))")
        # poison every string, every key position incl ids and settings
        cnt=[0]
        def poison(o, path):
            if isinstance(o, dict):
                for k,v in list(o.items()):
                    if isinstance(v, str):
                        cnt[0]+=1; o[k] = v + ' ' + ' '.join(P(path+'.'+k))
                    else: poison(v, path+'.'+k)
            elif isinstance(o, list):
                for i,v in enumerate(o): poison(v, path+f'[{i}]')
        poison(base, 'd')
        # settings: add poisoned values for every key too
        print('poisoned strings', cnt[0])
        await pg.evaluate("(d) => localStorage.setItem('bowtie-studio.v1', JSON.stringify(d))", base)
        await pg.reload(); await pg.wait_for_timeout(500)
        steps = [
          "() => __bowtie.select(D.threats[0].id)",
          "() => __bowtie.select(D.threats[0].barriers[0].id)",
          "() => __bowtie.select(D.consequences[0].id)",
          "() => __bowtie.select(D.threats[0].barriers[0].escalations[0]?.id || D.threats[0].id)",
          "() => __bowtie.select(null)",
          "() => __bowtie.setMode('view')",
          "() => __bowtie.select(D.threats[0].barriers[0].id)",
          "() => __bowtie.select(D.consequences[0].barriers[0].id)",
          "() => __bowtie.select(null)",
          "() => __bowtie.openPresentation()",
          "() => document.querySelector('#pBack')?.click()",
          "() => { D.settings.showDesc = true; D.settings.showRef = true; D.settings.showCodes = true; __bowtie.setMode('table'); }",
          "() => document.querySelector('[data-tside=R]')?.click()",
          "() => document.querySelector('[data-tside=L]')?.click()",
          "() => __bowtie.setMode('edit')",
          "() => document.querySelector('[data-act=filldesc]')?.click()",
        ]
        for s in steps:
            try: await pg.evaluate(s)
            except Exception as e: print('step err', s[:40], str(e)[:80])
            await pg.wait_for_timeout(250)
        # templates & builder modals
        for sel in ['#bTemplates','#bBuilder']:
            el = await pg.query_selector(sel)
            if el: await pg.click('#bFile'); await el.click(); await pg.wait_for_timeout(300); await pg.keyboard.press('Escape')
        # SVG export string
        svg = await pg.evaluate("() => typeof exportSVGString==='function' ? exportSVGString() : ''")
        hits = await pg.evaluate("() => window.__hits")
        print('HITS', sorted(set(h for h in hits if not h.endswith('.id'))), len(hits))
        print('svg export has raw <img/onerror:', ('<img' in svg), ('onerror' in svg and '<img src=x onerror' in svg))
        await b.close()
asyncio.run(main())
