import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        print('likelihoods', await pg.evaluate("() => { const out={}; for (const t of TEMPLATES) { const d=buildFromSpec(t); out[t.id]=d.threats.map(x=>x.likelihood||'-').join(','); } return out; }"))
        await pg.evaluate("() => { D = buildFromSpec(TEMPLATES.find(t=>t.id==='ami_backhaul')); render(); __bowtie.setMode('view'); __bowtie.select(null); }")
        await pg.wait_for_timeout(200)
        await pg.click('details.filters summary')
        await pg.click('[data-flt=like][data-v=likely]'); await pg.wait_for_timeout(300)
        print('like filter', await pg.inner_text('.fltsum'))
        await pg.click('[data-flt=apps][data-v=hes]'); await pg.wait_for_timeout(300)
        print('+apps', await pg.inner_text('.fltsum'))
        await pg.screenshot(path=out('f1.png'))
        await pg.click('[data-fltclear]'); await pg.wait_for_timeout(200)
        await pg.click('details.filters summary') if not await pg.evaluate("() => document.querySelector('details.filters').open") else None
        await pg.click('[data-flt=status][data-v=not_implemented]'); await pg.wait_for_timeout(300)
        print('status', await pg.inner_text('.fltsum'))
        await pg.fill('#fltQ', 'carrier'); await pg.wait_for_timeout(600)
        print('q', await pg.inner_text('.fltsum'))
        await pg.screenshot(path=out('f2.png'))
        # select a box under filter, then switch to edit -> full
        await pg.evaluate("() => __bowtie.select(D.threats[0].id)")
        print('panel has filter after select', await pg.evaluate("() => !!document.querySelector('details.filters')"))
        await pg.evaluate("() => __bowtie.setMode('edit')")
        print('edit shows all', await pg.evaluate("() => document.querySelectorAll('#vp g.node').length"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
