import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
import asyncio
from playwright.async_api import async_playwright
# Both pages: switching View <-> Edit keeps the zoom; the description editor has an Edit / Preview switch (remembered) instead of a live preview below.
EVIL = '<img src=x onerror=__pwn("md")> [x](javascript:__pwn(2))'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(NO_FS_API + "window.__hits = []; window.__pwn = x => window.__hits.push(x);")
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        for url, setm, pick in [(APP_URL, 'setMode', "() => select(D.threats[0].id)"),
                                (DTREE_URL, '__dtree.setMode', "() => { let id = null; walkNodes(tree().node, n => { if (!id && n.type === 'decision') id = n.id; }); __dtree.select(id); }")]:
            await pg.goto(url); await pg.wait_for_timeout(500)
            await pg.evaluate(f"() => {setm}('edit')"); await pg.wait_for_timeout(200)
            # zoom survives View <-> Edit
            await pg.evaluate("() => zoomAt(1.8, 250, 220)"); v0 = await pg.evaluate("() => JSON.stringify(view)")
            await pg.click('#editSeg [data-edit="0"]'); await pg.wait_for_timeout(250)
            await pg.click('#editSeg [data-edit="1"]'); await pg.wait_for_timeout(250)
            v1 = await pg.evaluate("() => JSON.stringify(view)"); print(url.rsplit('/', 1)[-1], 'zoom kept', v0 == v1); assert v0 == v1
            # coming back from Table fits again
            await pg.evaluate(f"() => {setm}('table')"); await pg.wait_for_timeout(200); await pg.evaluate(f"() => {setm}('edit')"); await pg.wait_for_timeout(300)
            assert await pg.evaluate("() => JSON.stringify(view)") != v0
            # description Edit / Preview
            await pg.evaluate(pick); await pg.wait_for_timeout(150)
            st = await pg.evaluate("() => [!!document.querySelector('#panel [data-mdtab=edit].on'), document.querySelector('#panel textarea.mdedit').hidden, document.querySelector('#mdprev').hidden]")
            print('default edit', st); assert st == [True, False, True]
            await pg.fill('#panel textarea.mdedit', '**Bold text** ' + EVIL); await pg.wait_for_timeout(100)
            await pg.click('#panel [data-mdtab=preview]'); await pg.wait_for_timeout(100)
            st = await pg.evaluate("() => [document.querySelector('#panel textarea.mdedit').hidden, document.querySelector('#mdprev').hidden, !!document.querySelector('#mdprev strong'), !!document.querySelector('#mdprev img'), localStorage.getItem('risk-studio.mdTab')]")
            print('preview', st); assert st == [True, False, True, False, 'preview']
            await pg.screenshot(path=out('desc_preview_' + url.rsplit('/', 1)[-1] + '.png'))
            # remembered when another item is selected, and double-click goes back to editing
            await pg.evaluate(f"() => {{ {setm}('view'); {setm}('edit'); }}"); await pg.evaluate(pick); await pg.wait_for_timeout(150)
            assert await pg.evaluate("() => !document.querySelector('#mdprev').hidden")
            await pg.dblclick('#mdprev'); await pg.wait_for_timeout(100)
            st = await pg.evaluate("() => [document.querySelector('#panel textarea.mdedit').hidden, document.activeElement.classList.contains('mdedit'), localStorage.getItem('risk-studio.mdTab')]")
            print('back to edit', st); assert st == [False, True, 'edit']
        hits = await pg.evaluate("() => window.__hits.length"); print('hits', hits, 'errors', errs); assert hits == 0 and not errs
        await b.close()
asyncio.run(main())
