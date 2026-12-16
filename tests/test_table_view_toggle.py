import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, DTREE_URL, CHROME, out, SAMPLE
import asyncio
from playwright.async_api import async_playwright
# Diagram | Table | Present with a View / Edit switch. Table in View is read-only (no inputs, selects or row buttons);
# clicking a row shows the formatted description in the panel; the switch carries across Diagram and Table and is remembered.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600, 'height':1000}); await pg.add_init_script(SAMPLE); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        on = lambda: pg.evaluate("[...document.querySelectorAll('#modeSeg button.on, #editSeg button.on')].map(b => b.textContent)")
        print('start', await on()); assert await on() == ['Diagram', 'Edit']
        await pg.click('#modeSeg [data-mode=table]'); await pg.wait_for_timeout(200)
        edit_inputs = await pg.evaluate("document.querySelectorAll('#tbl tbody textarea, #tbl tbody select, #tbl tbody button').length")
        await pg.click('#editSeg [data-edit="0"]'); await pg.wait_for_timeout(200)
        print('table view', await on())
        ro = await pg.evaluate("document.querySelectorAll('#tbl tbody textarea, #tbl tbody select, #tbl tbody input, #tbl [data-tact]').length")
        hidden = await pg.evaluate("[...document.querySelectorAll('.edit-only')].every(e => !e.offsetParent)")
        print('inputs in edit', edit_inputs, 'in view', ro, 'edit-only hidden', hidden)
        assert edit_inputs > 20 and ro == 0 and hidden
        assert await pg.evaluate("document.querySelectorAll('#tbl .tro-label').length") > 5
        # click a barrier cell: the panel shows the formatted description, no text box
        await pg.click('#tbl tbody tr:nth-child(1) td.g-barrier.c-eff'); await pg.wait_for_timeout(200)
        pan = await pg.evaluate("({md: !!document.querySelector('#panel .md'), boxes: document.querySelectorAll('#panel textarea, #panel select').length, title: (document.querySelector('#panel .vtitle') || {}).textContent})")
        print('panel', pan); assert pan['md'] and pan['boxes'] == 0 and pan['title']
        # keyboard Delete does nothing in view
        n0 = await pg.evaluate("__bowtie.data.threats[0].barriers.length")
        await pg.keyboard.press('Delete'); await pg.wait_for_timeout(100)
        assert await pg.evaluate("__bowtie.data.threats[0].barriers.length") == n0
        # hazard click selects it
        await pg.click('#tbl [data-tsel=hazard]'); await pg.wait_for_timeout(150)
        assert await pg.evaluate("document.querySelector('#panel .vtitle').textContent") == await pg.evaluate("__bowtie.data.hazard.label")
        await pg.screenshot(path=out('table-view.png'))
        # switching to Diagram keeps View; reload keeps the choice
        await pg.click('#modeSeg [data-mode=diagram]'); await pg.wait_for_timeout(200)
        print('diagram', await on()); assert await on() == ['Diagram', 'View']
        await pg.click('#modeSeg [data-mode=table]'); await pg.reload(); await pg.wait_for_timeout(300)
        print('after reload', await on()); assert await on() == ['Table', 'View']
        await pg.click('#editSeg [data-edit="1"]'); await pg.wait_for_timeout(200)
        assert await pg.evaluate("document.querySelectorAll('#tbl tbody textarea').length") > 5
        # hostile text stays text in the read-only table and panel
        hits = []; pg.on('dialog', lambda d: (hits.append(d.message), asyncio.ensure_future(d.dismiss())))
        H = '<img src=x onerror=alert(1)><script>alert(2)</script>'
        await pg.evaluate("(h) => { const d = __bowtie.data, t = d.threats[0], b = t.barriers[0]; for (const k of ['label', 'desc', 'owner', 'ref', 'type']) { t[k] = h; b[k] = h; } d.hazard.label = h; d.settings.showDesc = true; d.settings.showRef = true; __bowtie.setMode('tview'); __bowtie.select(b.id); }", H)
        await pg.wait_for_timeout(300)
        bad = await pg.evaluate("document.querySelectorAll('#tbl img, #tbl script, #panel img, #panel script').length")
        print('hostile in table view: injected elements', bad, 'dialogs', hits); assert bad == 0 and not hits
        vis = lambda: pg.evaluate("['#bSvg', '#bPng'].map(s => !!document.querySelector(s).offsetParent)")
        print('svg/png in table', await vis()); assert await vis() == [False, False]
        await pg.click('#modeSeg [data-mode=diagram]'); await pg.wait_for_timeout(200)
        print('svg/png in diagram', await vis()); assert await vis() == [True, True]
        assert await pg.evaluate("getComputedStyle(document.querySelector('#bSvg')).backgroundColor") == 'rgb(22, 163, 74)'
        # decision tree page: same bar; Table in View is read-only with a read-only panel
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
        await pg.evaluate("localStorage.removeItem('decision-trees.mode')"); await pg.reload(); await pg.wait_for_timeout(400)
        print('dtree start', await on()); assert await on() == ['Diagram', 'Edit']
        await pg.click('#modeSeg [data-mode=table]'); await pg.click('#editSeg [data-edit="0"]'); await pg.wait_for_timeout(200)
        ro = await pg.evaluate("document.querySelectorAll('#tbl tbody textarea, #tbl tbody select, #tbl [data-tdel], #tbl [data-tadd]').length")
        await pg.click('#tbl tbody tr:nth-child(1) td.c-phase'); await pg.wait_for_timeout(200)
        pan = await pg.evaluate("({boxes: document.querySelectorAll('#panel textarea, #panel select, #panel input').length, title: (document.querySelector('#panel .vtitle') || {}).textContent})")
        print('dtree table view inputs', ro, 'panel', pan, 'svg/png', await vis())
        assert ro == 0 and pan['boxes'] == 0 and pan['title'] and await vis() == [False, False]
        await pg.click('#modeSeg [data-mode=diagram]'); await pg.wait_for_timeout(200)
        print('dtree diagram', await on()); assert await on() == ['Diagram', 'View']
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
