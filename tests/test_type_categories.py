import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        r = await pg.evaluate("""() => { const T={}, C={}; for (const t of TEMPLATES) { const d=buildFromSpec(t); d.threats.forEach(x=>T[x.label]=x.cat); d.consequences.forEach(x=>C[x.label]=x.cat); } return [T,C]; }""")
        for name, m in zip(['THREATS','CONS'], r):
            print('==', name)
            by={}
            for k,v in m.items(): by.setdefault(v,[]).append(k)
            for k,v in by.items(): print(f'[{k}] ({len(v)}):', ' | '.join(v))
        await pg.evaluate("() => { D = buildFromSpec(TEMPLATES.find(t=>t.id==='ami_backhaul')); render(); __bowtie.select(D.threats[0].id); fit(); }")
        await pg.wait_for_timeout(300); await pg.screenshot(path=out('k1.png'))
        await pg.evaluate("() => { D.settings.showCodes=false; render(); }")
        print('errors', errs)
        await b.close()
asyncio.run(main())
