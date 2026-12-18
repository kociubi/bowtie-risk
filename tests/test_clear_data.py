import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, DTREE_URL, TABLETOP_URL, CHROME, NO_FS_API, SAMPLE
import asyncio
from playwright.async_api import async_playwright
# File ▸ Clear data from this browser…, on all three pages: it confirms first (Cancel keeps everything), lists what goes,
# offers Save first only when there are unsaved changes, removes only Risk Studio's own keys (not other sites' data), and
# reloads to a blank page. Files saved to disk are never touched.
async def settle(pg):
    # the page reloads or navigates a moment after the click (it lets a storage write land first), so let that start, then wait for the load
    await pg.wait_for_timeout(350); await pg.wait_for_load_state('load')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        for url, key in [(APP_URL, 'bowtie-studio.v1'), (DTREE_URL, 'decision-trees.v1'), (TABLETOP_URL, 'tabletop.v1')]:
            ctx = await b.new_context(viewport={'width':1300, 'height':900}); await ctx.add_init_script(NO_FS_API); await ctx.add_init_script(SAMPLE); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(url); await pg.wait_for_timeout(300)
            seed = "localStorage.setItem('%s','{}'); localStorage.setItem('bowtie-studio.owners','[]'); localStorage.setItem('riskstudio.mode','standalone'); localStorage.setItem('tabletop.step','setup'); localStorage.setItem('decision-trees.mode','table'); localStorage.setItem('other-site.keep','1')" % key
            await pg.evaluate(seed)
            name = url.rsplit('/', 1)[-1]
            await pg.click('#bFile'); assert (await pg.inner_text('#bClearData')).startswith('Clear data from this browser')
            # View mode keeps the item (it is not an editing action)
            await pg.click('#bClearData'); await pg.wait_for_timeout(200)
            body = await pg.inner_text('#modal'); print(name, body.replace('\n', ' | ')[:300])
            assert 'Files you saved or downloaded are not touched' in body and 'Save first' not in body
            await pg.click('#mFoot button:has-text("Cancel")'); await pg.wait_for_timeout(100)
            assert await pg.evaluate("localStorage.getItem('bowtie-studio.owners')") == '[]'
            # unsaved changes: Save first is offered and the warning is shown
            await pg.evaluate("FILELINK.changed()")
            await pg.click('#bFile'); await pg.click('#bClearData'); await pg.wait_for_timeout(200)
            body = await pg.inner_text('#modal'); assert 'not saved to a file' in body and 'Save first' in body, body
            await pg.evaluate(seed.split('; ')[0])  # still there
            await pg.click('#mFoot button:has-text("Clear data")'); await settle(pg); await pg.wait_for_timeout(400)
            left = await pg.evaluate("Object.keys(localStorage).filter(k => !k.startsWith('other-site.'))")
            print(name, 'keys left', left)
            assert not any(k.startswith(('bowtie-studio.owners', 'decision-trees.mode', 'tabletop.step', 'riskstudio.mode')) for k in left), left
            assert await pg.evaluate("localStorage.getItem('other-site.keep')") == '1'
            assert errs == [], errs
            await ctx.close()
        await b.close()
asyncio.run(main())
