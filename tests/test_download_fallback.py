import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
import asyncio
from playwright.async_api import async_playwright
# Browsers without the save dialog (Firefox, Safari): the menu says "Download a copy…", the first download explains why once per session
# (with Firefox's "Always ask" tip), and browsers with the dialog keep "Save As…".
FF = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0'
PAGES = [APP_URL, DTREE_URL, TABLETOP_URL]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        ctx = await b.new_context(viewport={'width':1400, 'height':900}, user_agent=FF, accept_downloads=True); await ctx.add_init_script(NO_FS_API + " try { sessionStorage.removeItem('risk-studio.dlNote'); } catch (e) {}")
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        for url in PAGES:
            await pg.goto(url); await pg.wait_for_timeout(500)
            await pg.click('#bFile'); await pg.wait_for_timeout(100)
            lab = await pg.evaluate("() => document.querySelector('#bSaveAs').firstChild.textContent")
            print(url.rsplit('/', 1)[-1], 'label', lab); assert lab == 'Download a copy…'
            async with pg.expect_download() as dl: await pg.click('#bSaveAs')
            name = (await dl.value).suggested_filename; await pg.wait_for_timeout(200)
            note = await pg.evaluate("() => document.querySelector('#modal').hidden ? '' : document.querySelector('#mBody').textContent")
            print('download', name, 'note', note[:80]); assert name.endswith('.json') and 'Always ask you where to save files' in note and 'Chrome or Edge' in note
            await pg.click('#dlNoteOk'); await pg.wait_for_timeout(100)
            # only once per session
            async with pg.expect_download() as dl2: await pg.keyboard.press('Control+Shift+S')
            await dl2.value; await pg.wait_for_timeout(200)
            assert await pg.evaluate("() => document.querySelector('#modal').hidden"), 'note shown only once'
            await pg.evaluate("() => sessionStorage.removeItem('risk-studio.dlNote')")
        # Chrome / Edge keep "Save As…"
        ctx2 = await b.new_context(); pg2 = await ctx2.new_page()
        for url in PAGES:
            await pg2.goto(url); await pg2.wait_for_timeout(400)
            assert await pg2.evaluate("() => document.querySelector('#bSaveAs').firstChild.textContent") == 'Save As…'
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
