import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, APP_URL, DTREE_URL, TABLETOP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
# Every page opens blank when nothing is saved. New, a template / starter and Open replace the document on screen; when
# it has changes that are not saved to a file they ask first: Cancel, Save first or Replace. "Changed" survives a reload.
# On the Decision trees page a starter tree starts a new file (no leftover blank tree) unless "Add to the open file" is ticked.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1400, 'height':900}); await ctx.add_init_script(NO_FS_API)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        modal = lambda: pg.evaluate("() => document.getElementById('modal').hidden ? '' : document.getElementById('mTitle').textContent")

        # ----- blank on first open
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        bt = await pg.evaluate("() => [D.title, D.topEvent.label, D.threats.length, D.consequences.length]"); print('bowtie opens', bt)
        assert bt == ['Untitled bowtie', 'Top event', 1, 1], bt
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        tr = await pg.evaluate("() => [D.trees.length, D.trees[0].name, D.actions.length, D.trees[0].node.children.length]"); print('trees open', tr)
        assert tr == [1, 'New decision tree', 0, 0], tr
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        x = await pg.evaluate("() => [__tabletop.X.title, __tabletop.X.bowtie, __tabletop.X.trees]"); print('tabletop opens', x)
        assert x == ['New tabletop exercise', None, None], x

        # ----- bowtie: a template replaces an unchanged diagram straight away
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=bec]'); await pg.wait_for_timeout(200)
        assert await modal() == '' and 'email' in (await pg.evaluate("D.title")).lower()
        # edited: asks; Cancel keeps it
        await pg.evaluate("() => mutate(() => { D.title = 'My BEC review'; })")
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ransomware]'); await pg.wait_for_timeout(200)
        m = await modal(); print('bowtie asks', m); assert m == 'Replace the open bowtie?', m
        await pg.screenshot(path=out('replace-guard-bowtie.png'))
        await pg.click('#mFoot [data-wsb="0"]'); await pg.wait_for_timeout(100)
        assert await pg.evaluate("D.title") == 'My BEC review'
        # the "changed" mark survives a reload; New asks too; Save first downloads, then replaces
        await pg.reload(); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bNew'); await pg.wait_for_timeout(150)
        assert await modal() == 'Replace the open bowtie?'
        async with pg.expect_download() as d: await pg.click('#mFoot [data-wsb="1"]')
        print('saved first', (await d.value).suggested_filename); await pg.wait_for_timeout(200)
        assert await pg.evaluate("D.title") == 'Untitled bowtie'
        # Replace: no download, Undo brings it back
        await pg.evaluate("() => mutate(() => { D.title = 'Scratch'; })")
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=bec]'); await pg.wait_for_timeout(150)
        await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(150)
        assert 'email' in (await pg.evaluate("D.title")).lower()
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100); assert await pg.evaluate("D.title") == 'Scratch'
        # Open… asks before the file picker
        await pg.click('#bFile'); await pg.click('#bOpen'); await pg.wait_for_timeout(100)
        assert await modal() == 'Replace the open bowtie?'; await pg.click('#mFoot [data-wsb="0"]')

        # ----- decision trees: a starter tree replaces the blank file (no leftover blank tree)
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(200)
        await pg.screenshot(path=out('starter-trees-dialog.png'))
        await pg.click('[data-tpl=ransomware]'); await pg.wait_for_timeout(200)
        t = await pg.evaluate("() => [D.trees.length, D.trees[0].key, D.actions.length > 0]"); print('starter on blank', t); assert t == [1, 'ransomware', True], t
        assert await modal() == ''
        # New blank then a starter (Ben's report): one file with just the starter, not both
        await pg.click('#bFile'); await pg.click('#bNew'); await pg.wait_for_timeout(150); assert await modal() == ''
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=bec]'); await pg.wait_for_timeout(200)
        t = await pg.evaluate("() => D.trees.map(t => t.key)"); print('new then starter', t); assert t == ['bec'], t
        # edited: a starter asks first; Replace starts a new file with just that tree
        await pg.evaluate("() => mutate(() => { tree().name = 'My BEC tree'; })")
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ransomware]'); await pg.wait_for_timeout(200)
        m = await modal(); print('trees ask', m); assert m == 'Replace the open decision trees file?', m
        await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(200)
        t = await pg.evaluate("() => D.trees.map(t => t.key)"); assert t == ['ransomware'], t
        # "Add the tree to the open file" keeps the open file and adds one more tree, without asking
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.check('#tplAdd'); await pg.click('[data-tpl=bec]'); await pg.wait_for_timeout(200)
        t = await pg.evaluate("() => D.trees.map(t => t.key)"); print('added', t); assert t == ['ransomware', 'bec'], t
        assert await modal() == ''

        # ----- tabletop: a starter asks when the exercise has unsaved changes
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-act=starter][data-a=mdms]'); await pg.wait_for_timeout(200)
        assert await modal() == '' and await pg.evaluate("__tabletop.X.title") == 'MDMS compromise: unauthorized remote disconnects'
        await pg.evaluate("__tabletop.setStep('setup')"); await pg.fill('[data-p="title"]', 'My exercise'); await pg.press('[data-p="title"]', 'Tab'); await pg.wait_for_timeout(100)
        await pg.click('#bFile'); await pg.click('#bNew'); await pg.wait_for_timeout(150)
        m = await modal(); print('tabletop asks', m); assert m == 'Replace the open exercise?', m
        await pg.click('#mFoot [data-wsb="0"]'); assert await pg.evaluate("__tabletop.X.title") == 'My exercise'
        print('errors', errs); assert not errs
        await b.close()
    print('PASS blank start and replace guard')
asyncio.run(main())
