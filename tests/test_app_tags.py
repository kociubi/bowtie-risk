import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        r = await pg.evaluate("""() => { const out={}; for (const t of TEMPLATES) { const d = buildFromSpec(t); let tot=0, none=0; const f=it=>{tot++; if(!it.apps||!it.apps.length) none++;};
            for (const r of [...d.threats,...d.consequences]) { f(r); for (const b of r.barriers){ f(b); b.escalations.forEach(e=>{f(e); e.barriers.forEach(f)}) } }
            out[t.id]=[tot, none, appsUsed(d).map(a=>APP[a].code).join(' ')]; } return out; }""")
        for k,v in r.items(): print(k, v)
        # list untagged labels in a few
        u = await pg.evaluate("""() => { const s=new Set(); for (const t of TEMPLATES) { const d=buildFromSpec(t); for (const r of [...d.threats,...d.consequences]) { if(!r.apps.length) s.add(r.label); } } return [...s]; }""")
        print('UNTAGGED ROWS', u)
        await pg.evaluate("() => { const t = TEMPLATES.find(t=>t.id==='ami_backhaul'); D = buildFromSpec(t); render(); __bowtie.select(D.threats[0].barriers[0].id); fit && fit(); }")
        await pg.wait_for_timeout(300); await pg.screenshot(path=out('a1.png'))
        await pg.evaluate("() => { D = buildFromSpec(TEMPLATES[0]); render(); __bowtie.select(null); fit(); }")
        await pg.wait_for_timeout(300); await pg.screenshot(path=out('a2.png'))
        # toggle off
        await pg.evaluate("() => { D.settings.showApps=false; render(); }")
        print('chips when off:', await pg.evaluate("() => document.querySelectorAll('#vp title').length"))
        await pg.evaluate("() => { D.settings.showApps=true; render(); __bowtie.setMode('view'); __bowtie.select(D.threats[1].id); }")
        await pg.wait_for_timeout(200); await pg.screenshot(path=out('a3.png'))
        await pg.evaluate("() => __bowtie.openPresentation()"); await pg.wait_for_timeout(400)
        await pg.emulate_media(media='print')
        await pg.pdf(path=out('apps.pdf'), prefer_css_page_size=True, print_background=True)
        print('errors', errs)
        await b.close()
asyncio.run(main())
