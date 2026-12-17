import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, DTREE_URL, TABLETOP_URL, CHROME, NO_FS_API
import asyncio
from playwright.async_api import async_playwright
# A new browser tab opens every page blank, even when an earlier session left a draft in browser storage (a fresh download,
# or a copy in another folder, shares that storage on file:// pages). The draft moves to riskstudio.last.<page> and
# File ▸ Restore last session brings it back. Reloading a tab, or moving between pages in it, keeps the work.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1300, 'height':900}); await ctx.add_init_script(NO_FS_API)
        old = await ctx.new_page(); await old.goto(APP_URL); await old.wait_for_timeout(300)
        await old.evaluate("""() => { localStorage.setItem('bowtie-studio.v1', JSON.stringify(Object.assign(JSON.parse(JSON.stringify(D)), {title:'Old draft'})));
            localStorage.setItem('decision-trees.v1', '{"title":"Old trees","trees":[],"actions":[]}'); }""")
        await old.close()
        for url, last, key, title in [(APP_URL, 'bowtie', 'bowtie-studio.v1', 'Old draft'), (DTREE_URL, 'trees', 'decision-trees.v1', 'Old trees')]:
            pg = await ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(url); await pg.wait_for_timeout(400)
            name = url.rsplit('/', 1)[-1]
            stored = await pg.evaluate("[localStorage.getItem('%s'), !!localStorage.getItem('riskstudio.last.%s')]" % (key, last))
            print(name, 'new tab: draft key', (stored[0] or '')[:40], 'stashed', stored[1])
            assert stored[1] and 'Old' not in (stored[0] or ''), stored
            await pg.reload(); await pg.wait_for_timeout(300)   # reload keeps the tab's own work (blank here)
            await pg.click('#bFile'); assert await pg.is_visible('#bRestoreLast')
            await pg.click('#bRestoreLast'); await pg.wait_for_function("() => !localStorage.getItem('riskstudio.last.%s')" % last); await pg.wait_for_timeout(500)
            after = await pg.evaluate("[localStorage.getItem('%s') || '', localStorage.getItem('riskstudio.last.%s')]" % (key, last))
            print(name, 'restored', after[0][:40]); assert title in after[0] and after[1] is None, after
            await pg.click('#bFile'); assert not await pg.is_visible('#bRestoreLast')
            assert errs == [], errs
            await pg.close()
        # tabletop: nothing was stashed for it, so no Restore item
        pg = await ctx.new_page(); await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        await pg.click('#bFile'); assert not await pg.is_visible('#bRestoreLast')
        await b.close()
asyncio.run(main())
