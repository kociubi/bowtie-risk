import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME, SAMPLE
import asyncio
from playwright.async_api import async_playwright
# Turning end-to-end on in a fresh browser (nothing saved yet) must visibly turn it on from every page: the bowtie on
# screen becomes the first scenario, the purple bar shows, a toast says what changed, and the other pages follow it.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        for start in (APP_URL, DTREE_URL, TABLETOP_URL):
            ctx = await b.new_context(viewport={'width':1400, 'height':850}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(start); await pg.wait_for_timeout(300)
            assert await pg.evaluate("() => localStorage.getItem('bowtie-studio.v1')") is None
            await pg.click('#bWsMode'); await pg.wait_for_timeout(100)
            await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(1200)
            st = await pg.evaluate("() => [location.pathname.split('/').pop(), RS.isOn(), RS.list().length, document.getElementById('wsbar').hidden, document.getElementById('bWsMode').textContent.trim(), (document.getElementById('toast') || {}).textContent || '']")
            print(start.split('/')[-1], st)
            assert st[0] == 'index.html' and st[1] and st[2] == 1 and not st[3] and st[4] != 'Standalone', st
            assert 'End-to-end is on' in st[5], st
            top = await pg.evaluate("() => D.topEvent.label")
            await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
            t = await pg.evaluate("() => [RS.isOn(), document.getElementById('wsbar').hidden, D.trees.length, D.btLink && D.btLink.topEvent]")
            assert t[0] and not t[1] and t[2] >= 1, t
            await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
            x = await pg.evaluate("() => [RS.isOn(), __tabletop.X.bowtie.topEvent]")
            assert x[0] and x[1] == top, (x, top)
            assert not errs, errs
            await ctx.close()
        await b.close()
    print('PASS e2e fresh start')
asyncio.run(main())
