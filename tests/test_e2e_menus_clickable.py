import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME
import asyncio
from playwright.async_api import async_playwright
# With the end-to-end scenario bar showing, every File menu item drops down over the bar and can be clicked,
# and the Scenario menu in the bar drops down over the page below it.
TOP = """sel => [...document.querySelectorAll(sel)].filter(el => el.offsetParent).map(el => { const r = el.getBoundingClientRect();
  const hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return [el.textContent.trim().slice(0, 24), !!hit && (el === hit || el.contains(hit))]; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1400, 'height':850}); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page()
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.click('#bWsMode'); await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(1200)
        for url in (APP_URL, DTREE_URL, TABLETOP_URL):
            await pg.goto(url); await pg.wait_for_timeout(500)
            assert await pg.evaluate("() => RS.isOn() && !document.getElementById('wsbar').hidden")
            await pg.click('#bFile'); await pg.wait_for_timeout(150)
            items = await pg.evaluate(TOP, '#fileMenu .fpop button, #fileMenu .fpop label')
            print(url.split('/')[-1], 'File', items)
            assert items and all(ok for _, ok in items), items
            await pg.keyboard.press('Escape'); await pg.mouse.click(700, 600); await pg.wait_for_timeout(100)
            await pg.click('#wsMore'); await pg.wait_for_timeout(150)
            items = await pg.evaluate(TOP, '#wsbar .wspop [data-ws]')
            print(url.split('/')[-1], 'Scenario', items)
            assert items and all(ok for _, ok in items), items
            await pg.mouse.click(700, 600); await pg.wait_for_timeout(100)
        # clicking File > New actually works under the bar
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        await pg.click('#bFile'); await pg.click('#fileMenu .fpop button >> nth=0', timeout=2000)
        await b.close()
    print('PASS e2e menus clickable')
asyncio.run(main())
