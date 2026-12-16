import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out, SAMPLE
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}); await pg.add_init_script(SAMPLE)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        for i,expr in enumerate(["D.consequences[0].id","D.threats[0].id","D.threats[0].barriers[0].id","D.threats[0].barriers[3].escalations[0].id"]):
            await pg.evaluate(f"() => __bowtie.select({expr})")
            rows = await pg.evaluate("() => [...document.querySelectorAll('#panel .actions.addrow, #panel .actions.editrow')].map(r => [r.className, [...r.children].map(b=>b.textContent), new Set([...r.children].map(b=>Math.round(b.getBoundingClientRect().top))).size, r.scrollWidth <= r.clientWidth + 1])")
            print(expr, rows)
            el = await pg.query_selector('#panel .actions.addrow')
            await el.scroll_into_view_if_needed()
            if i == 0:
                box = await el.bounding_box(); await pg.screenshot(path=out('btn.png'), clip={'x':box['x']-10,'y':box['y']-10,'width':340,'height':110})
        n = await pg.evaluate("() => D.consequences.length"); await pg.evaluate("() => __bowtie.select(D.consequences[0].id)")
        await pg.click('#panel [data-act=add-sibling]'); print('add sibling', n, '->', await pg.evaluate("() => D.consequences.length"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
