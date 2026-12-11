import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        await pg.evaluate("() => __bowtie.select(null)")
        st = lambda: pg.evaluate("() => Object.fromEntries([...document.querySelectorAll('details[data-sec]')].map(d=>[d.dataset.sec, d.open]))")
        print('default', await st())
        await pg.screenshot(path=out('s1.png'))
        await pg.click('details[data-sec=show] > summary'); await pg.click('details[data-sec=owners] > summary'); await pg.click('details[data-sec=libthreats] > summary')
        await pg.wait_for_timeout(100)
        # trigger rerender by toggling a setting via select of a node and back
        await pg.evaluate("() => { __bowtie.select(D.threats[0].id); __bowtie.select(null); }")
        print('after rerender', await st())
        await pg.reload(); await pg.evaluate("() => __bowtie.select(null)")
        print('after reload', await st())
        await pg.fill('#libq', 'carrier'); await pg.wait_for_timeout(100)
        print('search', await st(), await pg.evaluate("() => [...document.querySelectorAll('#liblist .subsec .cnt')].map(c=>c.textContent)"))
        n0 = await pg.evaluate("() => D.threats.length")
        await pg.click('#liblist .subsec[data-sec=libthreats] .libitem:visible >> nth=0'); await pg.wait_for_timeout(150)
        print('added threat', n0, '->', await pg.evaluate("() => D.threats.length"))
        await pg.fill('#libq', ''); await pg.wait_for_timeout(100)
        await pg.evaluate("() => __bowtie.select(null)")
        print('after clear', await st())
        await pg.screenshot(path=out('s2.png'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
