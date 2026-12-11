import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        await pg.evaluate("() => openBuilder('gm_derms')"); await pg.wait_for_timeout(400)
        txt = await pg.evaluate("() => document.querySelector('.modal, #modal, dialog') ? (document.querySelector('.modal, #modal, dialog').innerText.slice(0,900)) : 'no modal'")
        print(txt)
        await pg.screenshot(path=out('gm_builder.png'))
        # build from spec directly and render
        await pg.evaluate("""() => { const spec = TEMPLATES.find(t=>t.id==='gm_derms'); let d = buildFromSpec(spec); d = tailorToHosting(d, spec, Object.fromEntries(Object.keys(spec.systems).map(s=>[s,SYS[s].def]))) || d; fillDescriptions(d); tagApps(d, spec.id); tagCats(d); for (const t of d.threats) if(!t.likelihood) t.likelihood='possible'; loadDiagram(d); }""")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=out('gm_derms.png'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
