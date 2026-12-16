import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, CHROME, out, SAMPLE
import asyncio, json, zipfile, xml.dom.minidom
from playwright.async_api import async_playwright
import docx, pptx, openpyxl
# Tabletop planner: the baseline starter, all seven steps, editing and undo, save and reopen, every output builds and opens.
STEPS = ['setup', 'scenario', 'timeline', 'decisions', 'rto', 'evaluation', 'outputs']

def zip_ok(path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith('.xml') or n.endswith('.rels'): xml.dom.minidom.parseString(z.read(n))
        return len(z.namelist())

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1500, 'height':950}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        # first visit opens the baseline starter
        st = await pg.evaluate("""() => { const X = __tabletop.X; const items = []; for (const m of X.modules) for (const it of m.items) { items.push(it); if (it.kind === 'branch') for (const t of it.tracks) items.push(...t.items); }
          return {title:X.title, mods:X.modules.length, inj:items.filter(i => i.kind === 'inject').length, dec:items.filter(i => i.kind === 'decision').length, br:items.filter(i => i.kind === 'branch').map(b => b.when.type),
            trees:X.trees.list.map(t => t.key), bt:X.bowtie.threats.length, stages:X.rto.stages.length, rungs:X.rto.ladders[0].rungs.length,
            linked:items.filter(i => i.kind === 'decision' && i.tree.key).length, optNodes:items.filter(i => i.kind === 'decision').flatMap(i => i.options).filter(o => o.nodeId).length, goTo:items.flatMap(i => i.options || []).filter(o => o.goTo).length}; }""")
        print('starter', st)
        assert st['mods'] == 3 and st['inj'] >= 8 and st['dec'] == 5 and sorted(st['br']) == ['decision', 'time'], st
        assert st['trees'] == ['ami_disconnect', 'mdms_contain', 'mdms_reconnect'] and st['stages'] == 4 and st['rungs'] == 3, st
        assert st['linked'] == 3 and st['optNodes'] >= 9 and st['goTo'] == 4, st
        # every step and area renders
        for s in STEPS:
            await pg.evaluate(f"__tabletop.setStep('{s}')"); await pg.wait_for_timeout(80)
            await pg.screenshot(path=out(f'tabletop_{s}.png'))
        print('steps', await pg.evaluate("() => [...document.querySelectorAll('#panel .stepl')].length"))
        for a in ['table', 'present']:
            await pg.evaluate(f"__tabletop.setArea('{a}')"); await pg.wait_for_timeout(80); await pg.screenshot(path=out(f'tabletop_{a}.png'))
        await pg.evaluate("__tabletop.setArea('plan')"); await pg.evaluate("__tabletop.setStep('setup')")
        # editing: type in the title, add and remove an objective, undo
        await pg.fill('[data-p="title"]', 'Renamed exercise'); await pg.press('[data-p="title"]', 'Tab'); await pg.wait_for_timeout(80)
        n0 = await pg.evaluate("__tabletop.X.objectives.length")
        await pg.click('[data-act="add-obj"]'); await pg.wait_for_timeout(80)
        n1 = await pg.evaluate("__tabletop.X.objectives.length")
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(80)
        n2 = await pg.evaluate("__tabletop.X.objectives.length")
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(80)
        t2 = await pg.evaluate("__tabletop.X.title")
        print('edit/undo', n0, n1, n2, t2); assert n1 == n0 + 1 and n2 == n0 and t2.startswith('MDMS'), (n0, n1, n2, t2)
        # timeline: add a module and an inject, then delete the module
        await pg.evaluate("__tabletop.setStep('timeline')")
        await pg.click('[data-act="add-module"]'); await pg.wait_for_timeout(80)
        await pg.click('[data-act="add-inject"][data-a="3"]'); await pg.wait_for_timeout(80)
        mi = await pg.evaluate("[__tabletop.X.modules.length, __tabletop.X.modules[3].items.length]")
        await pg.click('[data-act="del-module"][data-a="3"]'); await pg.wait_for_timeout(80)
        print('module', mi, await pg.evaluate("__tabletop.X.modules.length")); assert mi == [4, 1]
        # a timeline marker jumps to its item
        await pg.click('#tlsvg .tlm >> nth=0'); await pg.wait_for_timeout(80)
        # View mode makes everything read-only
        await pg.evaluate("__tabletop.setEditing(false)")
        ro = await pg.evaluate("() => [document.querySelectorAll('#work input:not([disabled]), #work textarea:not([disabled]), #work select:not([disabled])').length, document.querySelectorAll('#work .xb').length]")
        print('view mode editable fields', ro); assert ro == [0, 0], ro
        await pg.evaluate("__tabletop.setEditing(true)")
        # save (download fallback) and reopen
        async with pg.expect_download() as d: await pg.click('#bFileName')
        dl = await d.value; path = out('tabletop_saved.tabletop.json'); await dl.save_as(path)
        saved = json.load(open(path)); print('saved', dl.suggested_filename, saved['format'], len(saved['modules']))
        assert saved['format'] == 'tabletop' and dl.suggested_filename.endswith('.tabletop.json')
        await pg.evaluate("() => document.getElementById('bNew').click()"); await pg.wait_for_timeout(80)
        assert await pg.evaluate("__tabletop.X.title") == 'New tabletop exercise'
        await pg.set_input_files('#file', path); await pg.wait_for_timeout(300)
        same = await pg.evaluate(f"() => JSON.stringify(__tabletop.X) === JSON.stringify(__tabletop.normalize({json.dumps(saved)}))")
        print('reopen same', same, await pg.evaluate("__tabletop.X.title")); assert same
        # reload keeps the work (autosave in the browser)
        await pg.reload(); await pg.wait_for_timeout(300)
        assert await pg.evaluate("__tabletop.X.modules[1].items.length") == len(saved['modules'][1]['items'])
        # every output: Word, PowerPoint, Excel
        await pg.evaluate("__tabletop.setArea('present')")
        for k, ext in [('guide', 'docx'), ('handout', 'docx'), ('evaluator', 'docx'), ('aar', 'docx'), ('deck', 'pptx'), ('msel', 'xlsx')]:
            async with pg.expect_download() as d: await pg.click(f'[data-act="export"][data-a="{k}"]')
            dl = await d.value; path = out(f'tabletop_{k}.{ext}'); await dl.save_as(path); parts = zip_ok(path)
            if ext == 'docx':
                doc = docx.Document(path); text = '\n'.join(p.text for p in doc.paragraphs) + '\n'.join(c.text for t in doc.tables for r in t.rows for c in r.cells)
                print(k, parts, 'parts', len(doc.paragraphs), 'paragraphs', len(doc.tables), 'tables')
                assert 'MDMS compromise' in text
                if k == 'guide': assert 'second compromised account' in text and 'Containment confirmed' in text
                if k == 'aar': assert 'Improvement plan' in text or 'IMPROVEMENT PLAN' in text.upper()
            elif ext == 'pptx':
                deck = pptx.Presentation(path); n = len(deck.slides)
                exp = await pg.evaluate("__tabletop.deckSlides().length")
                inj = await pg.evaluate("() => __tabletop.deckSlides().filter(s => s.kind === 'inject').length")
                print('deck', n, 'slides', inj, 'inject slides', deck.slide_width, deck.slide_height)
                assert n == exp and inj >= 9 and deck.slide_width * 9 == deck.slide_height * 16
            else:
                wb = openpyxl.load_workbook(path); ws = wb.active; rows = list(ws.iter_rows(values_only=True))
                print('msel rows', len(rows), rows[1][:4] if len(rows) > 1 else None); assert len(rows) >= 14
                assert not any(isinstance(c, str) and c.startswith('=') for r in rows for c in r)
        # toolbar export buttons
        async with pg.expect_download() as d: await pg.click('#bPptx')
        print('toolbar deck', (await d.value).suggested_filename)
        # help in each area
        for a in ['plan', 'table', 'present']:
            await pg.evaluate(f"__tabletop.setArea('{a}')"); await pg.keyboard.press('?'); await pg.wait_for_timeout(60)
            assert await pg.is_visible('#modal'); await pg.keyboard.press('Escape')
        # page switch on all three pages
        for url in [TABLETOP_URL, TABLETOP_URL.replace('tabletop.html', 'index.html'), TABLETOP_URL.replace('tabletop.html', 'decision-tree.html')]:
            await pg.goto(url); await pg.wait_for_timeout(200)
            links = await pg.evaluate("() => [...document.querySelectorAll('#toolSeg a')].map(a => a.getAttribute('href'))")
            print('switch', url.rsplit('/', 1)[1], links); assert links == ['index.html', 'decision-tree.html', 'tabletop.html'], links
        print('errors', errs)
        await b.close()
asyncio.run(main())
