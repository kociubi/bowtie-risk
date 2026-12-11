import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        await pg.evaluate("() => { __bowtie.select(null); }")
        await pg.click('details[data-sec=myapps] > summary')
        await pg.click('details[data-sec=myapps] details.addapp summary')
        await pg.fill('#appCode', 'GIS'); await pg.fill('#appName', 'Geographic Information System'); await pg.click('[data-act=add-app]'); await pg.wait_for_timeout(200)
        print('rows', await pg.evaluate("() => document.querySelectorAll('details[data-sec=myapps] .myapp').length"), 'custom x', await pg.evaluate("() => document.querySelectorAll('details[data-sec=myapps] [data-delapp]').length"))
        await pg.evaluate("() => document.querySelector('details[data-sec=myapps]').scrollIntoView()")
        await pg.screenshot(path=out('ap1.png'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
