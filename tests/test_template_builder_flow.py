import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_hes]'); await pg.wait_for_timeout(200)
        await pg.select_option('[data-host=hes]','vendor_aws'); await pg.select_option('#wAddSys','edp'); await pg.click('#wGo'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => { const s = exportSVGString().split(\"\\n\")[1]; return s.slice(0,0) + s.split(\"\\n\").length; }")
        print(r)
        await b.close()
asyncio.run(main())
