import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out, SAMPLE
# View mode: the Filter section stays open or closed as the user left it while clicking from box to box.
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(viewport={'width':1500,'height':900}); await pg.add_init_script(SAMPLE); e=[]
        pg.on('pageerror', lambda x: e.append(str(x)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { render.fltOpen = undefined; __bowtie.setMode('view'); }"); await pg.wait_for_timeout(200)
        ids = await pg.evaluate("() => [D.threats[0].id, D.threats[1].id, D.consequences[0].id]")
        st = lambda: pg.evaluate("() => document.querySelector('#panel details.filters').open")
        r=[await st()]
        await pg.click('#panel details.filters > summary'); await pg.wait_for_timeout(150); r.append(await st())
        await pg.click(f'[data-id="{ids[0]}"]'); await pg.wait_for_timeout(200); r.append(await st())
        await pg.click(f'[data-id="{ids[1]}"]'); await pg.wait_for_timeout(200); r.append(await st())
        await pg.click('#panel details.filters > summary'); await pg.wait_for_timeout(150); r.append(await st())
        await pg.click(f'[data-id="{ids[2]}"]'); await pg.wait_for_timeout(200); r.append(await st())
        await pg.click('#panel details.filters > summary'); await pg.wait_for_timeout(150)
        await pg.click('#panel [data-flt=like]'); await pg.wait_for_timeout(200); r.append(await st())
        await pg.click('#panel details.filters > summary'); await pg.wait_for_timeout(150); r.append(await st())
        await pg.click(f'[data-id="{ids[2]}"]'); await pg.wait_for_timeout(200); r.append(await st())
        print('open states', r)
        if r != [False, True, True, True, False, False, True, False, False]: e.append('filter panel did not keep its open or closed state')
        print('errors', e); await b.close()
asyncio.run(main())
