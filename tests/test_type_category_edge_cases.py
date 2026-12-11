import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}, device_scale_factor=2)
        await pg.goto(APP_URL)
        await pg.evaluate("() => { D = buildFromSpec(TEMPLATES.find(t=>t.id==='ami_backhaul')); render(); __bowtie.select(null); __bowtie.togglePanel(true); }")
        await pg.wait_for_timeout(300)
        await pg.evaluate("() => { view.k = 1.4; applyView(); }")
        await pg.evaluate("(id) => { const r=document.querySelector(`[data-id='${id}']`).getBoundingClientRect(); view.x += 200 - r.left; view.y += 150 - r.top; applyView(); }", await pg.evaluate("() => D.threats[1].id"))
        await pg.wait_for_timeout(200); await pg.screenshot(path=out('k2.png'), clip={'x':150,'y':100,'width':500,'height':330})
        cid = await pg.evaluate("() => D.consequences[1].id")
        await pg.evaluate("(id) => { const r=document.querySelector(`[data-id='${id}']`).getBoundingClientRect(); view.x += 200 - r.left; view.y += 150 - r.top; applyView(); }", cid)
        await pg.wait_for_timeout(200); await pg.screenshot(path=out('k3.png'), clip={'x':150,'y':100,'width':500,'height':330})
        await pg.evaluate("() => { fit(); }"); await pg.wait_for_timeout(200)
        await b.close()
asyncio.run(main())
