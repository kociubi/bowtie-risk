import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        await pg.evaluate("() => { __bowtie.setMode('view'); __bowtie.select(null); }")
        await pg.click('details.filters summary')
        print('disabled initially', await pg.evaluate("() => document.querySelector('.fltclear').disabled"))
        await pg.click('[data-flt=like] >> nth=0'); await pg.fill('#fltQ', 'mfa'); await pg.wait_for_timeout(600)
        print('active', await pg.inner_text('.fltsum'), await pg.evaluate("() => document.querySelector('.fltclear').disabled"))
        box = await (await pg.query_selector('details.filters')).bounding_box()
        await pg.screenshot(path=out('fc.png'), clip={'x':box['x']-5,'y':box['y']-5,'width':box['width']+10,'height':140})
        await pg.click('.fltclear'); await pg.wait_for_timeout(200)
        print('after clear', await pg.evaluate("() => [fltActive(), document.querySelector('#fltQ').value, !!document.querySelector('.fltsum'), document.querySelectorAll('#vp g.node').length]"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
