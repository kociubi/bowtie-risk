import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import DTREE_URL, CHROME, out, SAMPLE
import asyncio
from playwright.async_api import async_playwright
# Decision tree Table: the tree picker stays in the toolbar, the table shows the actions used by that tree by default,
# "Whole library" shows every action, the choice is remembered, and + Action switches to the whole library.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(viewport={'width':1500, 'height':900}); await pg.add_init_script(SAMPLE); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        # two trees with different actions
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300); await pg.check('#tplAdd')
        await pg.click('[data-tpl]:not([data-tpl="' + await pg.evaluate("__dtree.TEMPLATES[0].id") + '"])'); await pg.wait_for_timeout(300)
        await pg.click('#modeSeg [data-mode=table]'); await pg.wait_for_timeout(200)
        assert await pg.is_visible('#treeSel')
        rows = lambda: pg.evaluate("document.querySelectorAll('#tbl tbody tr[data-row]').length")
        used = lambda: pg.evaluate("(() => { const ids = new Set(); walkNodes(tree().node, n => { if (n.actionId) ids.add(n.actionId); }); return ids.size; })()")
        r1, u1, total = await rows(), await used(), await pg.evaluate("D.actions.length")
        print('tree rows', r1, 'used', u1, 'library', total); assert r1 == u1 and total > r1
        # pick the other tree in the toolbar
        other = await pg.evaluate("D.trees.find(t => t.id !== D.cur).id")
        await pg.select_option('#treeSel', other); await pg.wait_for_timeout(200)
        r2, u2 = await rows(), await used(); print('other tree rows', r2, 'used', u2); assert r2 == u2
        assert (await pg.evaluate("document.querySelector('#tScope button.on').textContent")).startswith('Actions in')
        await pg.click('[data-tscope=all]'); await pg.wait_for_timeout(200)
        assert await rows() == total
        await pg.reload(); await pg.wait_for_timeout(300); assert await rows() == total   # remembered
        await pg.click('[data-tscope=tree]'); await pg.wait_for_timeout(200)
        await pg.screenshot(path=out('dtree-table-scope.png'))
        await pg.click('[data-tadd]'); await pg.wait_for_timeout(200)
        print('after add', await rows(), await pg.evaluate("document.querySelector('#tScope button.on').dataset.tscope"))
        assert await rows() == total + 1 and await pg.evaluate("document.querySelector('#tScope button.on').dataset.tscope") == 'all'
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
