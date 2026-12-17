import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, APP_URL, DTREE_URL, CHROME, out, SAMPLE
import asyncio
from playwright.async_api import async_playwright
# File menu on both pages: New / templates / builder / Open / Save live in a dropdown under File. It opens and closes
# Without the save dialog (NO_FS_API) Save As reads "Download a copy…".
# (button, Escape, outside click, after picking an item), arrow keys move through it, View hides the editing items,
# and the toolbar no longer overflows at 1280px.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1280, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        for url, items in [(APP_URL, ['New blank diagram', 'New from template…', 'Guided builder…', 'Open…', 'Download a copy…Ctrl+Shift+S', 'Save as template…', 'Draft with AI…', 'Clear data from this browser…']),
                           (DTREE_URL, ['New blank file', 'New from starter tree…', 'Open…', 'Download a copy…Ctrl+Shift+S', 'Save tree as template…', 'Draft a tree with AI…', 'Clear data from this browser…'])]:
            await pg.goto(url); await pg.wait_for_timeout(300)
            await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
            shown = lambda: pg.evaluate("!document.querySelector('#fileMenu .fpop').hidden")
            visible = lambda: pg.evaluate("[...document.querySelectorAll('#fileMenu .fpop button')].filter(b => b.offsetParent).map(b => b.textContent.trim())")
            assert not await shown()
            await pg.click('#bFile'); assert await shown()
            v = await visible(); print(url.rsplit('/', 1)[-1], 'items', v); assert v == items
            await pg.screenshot(path=out('file-menu-' + url.rsplit('/', 1)[-1].replace('.html', '') + '.png'), clip={'x':0, 'y':0, 'width':900, 'height':260})
            await pg.keyboard.press('ArrowDown'); focused = await pg.evaluate("document.activeElement.textContent.trim()"); assert focused == items[1], focused
            await pg.keyboard.press('Escape'); assert not await shown()
            await pg.click('#bFile'); await pg.mouse.click(700, 600); assert not await shown()
            await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(200)
            assert not await shown() and await pg.evaluate("!document.getElementById('modal').hidden"); await pg.keyboard.press('Escape')
            async with pg.expect_download() as d: await pg.click('#bFileName')
            print('saved', (await d.value).suggested_filename)
            await pg.click('#editSeg [data-edit="0"]'); await pg.wait_for_timeout(200)
            await pg.click('#bFile'); v = await visible(); print('view items', v); assert v == ['Open…', 'Download a copy…Ctrl+Shift+S', 'Clear data from this browser…']
            await pg.keyboard.press('Escape')
            await pg.click('#editSeg [data-edit="1"]'); await pg.wait_for_timeout(200)
            over = await pg.evaluate("document.querySelector('header').scrollWidth - document.querySelector('header').clientWidth")
            print('header overflow at 1280px', over); assert over <= 0
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
