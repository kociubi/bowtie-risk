import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, DTREE_URL, APP_URL, CHROME, out, SAMPLE
import asyncio, json, tempfile, xml.dom.minidom
from playwright.async_api import async_playwright
# Decision tree page: templates, editing, undo, filters, table mode, walk-through with fallbacks, save/open, exports.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1600, 'height':950}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
        print('boot', await pg.evaluate("() => [D.trees.length, D.trees[0].name, D.actions.length, document.querySelectorAll('#vp .node').length]"))
        # every template builds; shared actions are reused, not duplicated
        n = await pg.evaluate("""() => { for (const t of __dtree.TEMPLATES.slice(1)) __dtree.addTemplate(D, t); render(); renderPanel();
            const keys = D.actions.map(a => a.key); return [D.trees.length, D.actions.length, new Set(keys).size === keys.length,
            D.trees.every(t => { let ok = true; walkNodes(t.node, n => { if (n.type === 'action' && !actionById(n.actionId)) ok = false; }); return ok; })]; }""")
        print('templates', n); assert n[0] == await pg.evaluate("__dtree.TEMPLATES.length") and n[2] and n[3], n
        for i in range(4):
            await pg.evaluate(f"() => {{ D.cur = D.trees[{i}].id; render(); fit(); }}"); await pg.wait_for_timeout(150)
            await pg.screenshot(path=out(f'dtree_tpl{i}.png'))
        await pg.evaluate("() => { D.cur = D.trees[0].id; render(); }")
        # editing: add decision with Yes/No, fallback, delete, undo
        root = await pg.evaluate("() => D.trees[0].node.id")
        await pg.evaluate(f"() => __dtree.select('{root}')")
        await pg.click('[data-act=add-decision]'); await pg.wait_for_timeout(100)
        await pg.click('[data-act=add-answer-yn]'); await pg.wait_for_timeout(100)
        await pg.click('[data-act=add-fallback]'); await pg.wait_for_timeout(100)
        # the decision is inserted right after the trigger; the steps that followed become its first answer(s)
        st = await pg.evaluate("() => { const r = D.trees[0].node, k = r.children[0]; return [r.children.length, k.type, k.children.slice(-2).map(c => c.answer), k.children.at(-2).children[0].via, k.children.length > 2]; }")
        print('edit', st); assert st == [1, 'decision', ['Yes', 'No'], 'fallback', True], st
        await pg.keyboard.press('Escape')
        # deleting the decision removes its answers too
        cnt = await pg.evaluate("() => D.trees[0].node.children.length")
        await pg.evaluate("() => __dtree.select(D.trees[0].node.children.at(-1).id)"); await pg.keyboard.press('Delete'); await pg.wait_for_timeout(100)
        after = await pg.evaluate("() => D.trees[0].node.children.length")
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100)
        undone = await pg.evaluate("() => D.trees[0].node.children.length")
        print('delete/undo', cnt, after, undone); assert after == cnt - 1 and undone == cnt
        # undo the fallback, the Yes/No answers and the inserted decision: the tree is back to how it started
        for _ in range(3): await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(80)
        assert await pg.evaluate("() => D.trees[0].node.children[0].type") == 'action'
        # inline edit of an action renames the shared library action
        aid = await pg.evaluate("() => D.trees[0].node.children[0].id")
        await pg.dblclick(f'#vp [data-id="{aid}"]'); await pg.keyboard.press('Control+a'); await pg.keyboard.type('Renamed brief'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(100)
        print('inline', await pg.evaluate("() => actionById(D.trees[0].node.children[0].actionId).name"))
        # attribute edit in the panel shows on every tree using the action
        await pg.click('[data-disr="5"]'); await pg.wait_for_timeout(100)
        print('disruption', await pg.evaluate("() => actionById(D.trees[0].node.children[0].actionId).disruption"))
        await pg.keyboard.press('Control+z'); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100)
        # View mode filters
        await pg.evaluate("() => __dtree.setMode('view')"); await pg.wait_for_timeout(200)
        await pg.click('.filters summary'); await pg.click('[data-flt=rev][data-v=instant]'); await pg.click('[data-flt=time][data-v=m15]'); await pg.wait_for_timeout(200)
        print('filter', await pg.evaluate("() => [document.querySelector('.fltsum').textContent, document.querySelectorAll('#vp .node[opacity]').length > 0]"))
        await pg.screenshot(path=out('dtree_view.png'))
        await pg.click('[data-fltclear]'); await pg.wait_for_timeout(100)
        # Table mode: edit a name and a rating
        await pg.evaluate("() => __dtree.setMode('table')"); await pg.wait_for_timeout(200)
        rows = await pg.evaluate("() => document.querySelectorAll('#tbl tbody tr').length")
        first = await pg.evaluate("() => document.querySelector('#tbl tbody tr').dataset.row")
        await pg.click(f'#tbl textarea[data-tid="{first}"][data-tk="name"]'); await pg.keyboard.press('End'); await pg.keyboard.type(' X')
        await pg.select_option(f'#tbl select[data-tid="{first}"][data-tk="approval"]', 'exec'); await pg.wait_for_timeout(300)
        print('table', rows, await pg.evaluate(f"() => [actionById('{first}').name.endsWith(' X'), actionById('{first}').approval, document.querySelector('#panel h2').textContent]"))
        await pg.click('[data-tadd]'); await pg.wait_for_timeout(100)
        print('table add', await pg.evaluate("() => document.querySelectorAll('#tbl tbody tr').length"))
        await pg.screenshot(path=out('dtree_table.png'))
        await pg.evaluate("() => __dtree.setMode('edit')")
        # Walk-through: on the ransomware tree, Yes -> switch offline -> not possible -> unplug -> done must carry on to the image step
        await pg.evaluate("() => { D.cur = D.trees[0].id; __dtree.setMode('present'); }"); await pg.wait_for_timeout(100)
        async def click(text):
            await pg.locator('#walk .wchoices button', has_text=text).first.click(); await pg.wait_for_timeout(80)
        await click('Start'); await click('Done'); await click('Yes'); await click('Not possible'); await click('Done')
        title = await pg.evaluate("() => document.querySelector('#walk .wtitle').textContent")
        print('walk after fallback', title); assert title.startswith('Capture memory'), title
        await pg.fill('#wNote', 'Imaged 3 hosts'); await click('Done')
        await pg.click('#wBack'); await pg.wait_for_timeout(80)
        log = await pg.evaluate("() => W.log.map(l => l.step + ' -> ' + l.choice)")
        print('log', len(log), log[-1])
        async with pg.expect_download() as d: await pg.click('#wExport')
        print('log export', (await d.value).suggested_filename)
        await pg.screenshot(path=out('dtree_walk.png'))
        await pg.keyboard.press('Escape')
        # save, then open the saved file again
        async with pg.expect_download() as d: await pg.click('#bFileName')
        dl = await d.value; path = await dl.path(); saved = json.load(open(path))
        print('save', dl.suggested_filename, saved['format'], len(saved['trees']))
        await pg.evaluate("() => document.querySelector('#bNew').click()"); await pg.wait_for_timeout(100)
        await pg.set_input_files('#file', path); await pg.wait_for_timeout(300)
        print('reopen', await pg.evaluate("() => [D.trees.length, D.actions.length]"))
        # a bowtie file is refused with a clear message
        f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump({'format':'bowtie-studio', 'threats':[]}, f); f.close()
        await pg.set_input_files('#file', f.name); await pg.wait_for_timeout(200)
        print('bowtie file', await pg.evaluate("() => [document.querySelector('#toast').textContent, D.trees.length]"))
        # exports
        svg = await pg.evaluate("() => __dtree.exportSVGString()"); xml.dom.minidom.parseString(svg.split('\n', 1)[1]); print('svg ok', len(svg))
        for bid in ['#bPng', '#bSvg']:
            async with pg.expect_download() as d: await pg.click(bid)
            print(bid, (await d.value).suggested_filename)
        # help in every mode, and links between the two pages
        for m in ['edit', 'view', 'table']:
            await pg.evaluate(f"() => __dtree.setMode('{m}')"); await pg.keyboard.press('?'); await pg.wait_for_timeout(80)
            print('help', m, await pg.evaluate("() => document.querySelector('#mTitle').textContent")); await pg.keyboard.press('Escape')
        await pg.evaluate("() => __dtree.setMode('edit')")
        await pg.click('#toolSeg a[href="index.html"]'); await pg.wait_for_timeout(400)
        print('switch to bowtie', pg.url.endswith('index.html'), await pg.evaluate("() => [document.title, document.querySelector('#toolSeg a.on').textContent]"))
        await pg.click('#toolSeg a[href="decision-tree.html"]'); await pg.wait_for_timeout(400)
        print('switch to trees', pg.url.endswith('decision-tree.html'), await pg.evaluate("() => [document.title, document.querySelector('#toolSeg a.on').textContent, D.trees.length]"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
