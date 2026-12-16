import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, DTREE_URL, CHROME, out, SAMPLE
import asyncio, json
from playwright.async_api import async_playwright
# Custom templates next to the built-in ones. A fake templates folder stands in for showDirectoryPicker (headless tests
# cannot drive the real picker). Checks: connect a folder, its .json templates are listed (other files and wrong formats
# ignored), Save as template writes a file there (no name clash), using a template loads it, hostile names stay text,
# and without folder support templates are imported into and removed from browser storage.
FAKE = """
window.__dir = {};
const fileH = name => ({ kind:'file', name, getFile: async () => new File([window.__dir[name]], name),
  createWritable: async () => { let b = ''; return { write: async d => { b += d; }, close: async () => { window.__dir[name] = b; } }; } });
const dirH = { kind:'directory', name:'templates', queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  entries: async function* () { for (const n of Object.keys(window.__dir)) yield [n, fileH(n)]; },
  getFileHandle: async (n, o) => { if (!(n in window.__dir)) { if (!(o && o.create)) throw new DOMException('nf', 'NotFoundError'); window.__dir[n] = ''; } return fileH(n); } };
window.showDirectoryPicker = async () => dirH;
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(FAKE); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        hits = []; pg.on('dialog', lambda d: (hits.append(d.message), asyncio.ensure_future(d.dismiss())))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        # a folder with one template, one plain saved diagram, a decision-tree file and junk
        await pg.evaluate("""() => { const d = JSON.parse(JSON.stringify(__bowtie.data));
            window.__dir['ready.bowtie-template.json'] = JSON.stringify(Object.assign({format:'bowtie-studio', version:1, template:{name:'<img src=x onerror=alert(1)>Ready made', category:'Team', description:'From the folder'}}, d, {title:'From folder'}));
            window.__dir['plain.bowtie.json'] = JSON.stringify(Object.assign({format:'bowtie-studio', version:1}, d, {title:'Plain saved'}));
            window.__dir['trees.dtree.json'] = JSON.stringify({format:'decision-trees', trees:[]});
            window.__dir['notes.txt'] = 'x'; window.__dir['bad.json'] = '{not json'; }""")
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        assert await pg.is_visible('[data-cact=connect]')
        await pg.click('[data-cact=connect]'); await pg.wait_for_timeout(400)
        names = await pg.evaluate("[...document.querySelectorAll('.card.ctpl b')].map(b => b.textContent)")
        print('listed', names); assert sorted(names) == sorted(['<img src=x onerror=alert(1)>Ready made', 'Plain saved'])
        assert await pg.evaluate("document.querySelectorAll('#mBody img').length") == 0
        assert await pg.is_visible('.cat >> text=Ransomware') or await pg.evaluate("document.querySelectorAll('[data-tpl]').length") > 10   # built-ins still there
        await pg.screenshot(path=out('custom-templates.png'))
        await pg.click('.card.ctpl:has-text("Plain saved")'); await pg.wait_for_timeout(300)
        print('loaded', await pg.evaluate("__bowtie.data.title")); assert await pg.evaluate("__bowtie.data.title") == 'Plain saved'
        # save as template twice: two files, no clash
        for i in range(2):
            await pg.click('#bFile'); await pg.click('#bSaveTpl'); await pg.wait_for_timeout(150)
            await pg.fill('#stName', 'My AMI template'); await pg.fill('#stCat', 'Electric Utility - AMI'); await pg.fill('#stDesc', 'Saved from a test')
            await pg.click('#stSave'); await pg.wait_for_timeout(300)
        files = await pg.evaluate("Object.keys(window.__dir)")
        print('folder files', files)
        assert 'my-ami-template.bowtie-template.json' in files and 'my-ami-template-2.bowtie-template.json' in files
        saved = json.loads(await pg.evaluate("window.__dir['my-ami-template.bowtie-template.json']"))
        assert saved['format'] == 'bowtie-studio' and saved['template']['category'] == 'Electric Utility - AMI' and saved['threats']
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        n = await pg.evaluate("document.querySelectorAll('.card.ctpl').length"); print('after save', n); assert n == 4
        await pg.keyboard.press('Escape')
        print('errors', errs, 'dialogs', hits); assert not errs and not hits
        await ctx.close()
        # no folder support: import into browser storage, use, remove
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script("window.showDirectoryPicker = undefined;"); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'custom-templates', 'example-ami-backhaul.bowtie-template.json')
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        assert not await pg.is_visible('[data-cact=connect]')
        await pg.set_input_files('#tplFile', tpl); await pg.wait_for_timeout(400)
        names = await pg.evaluate("[...document.querySelectorAll('.card.ctpl b')].map(b => b.textContent)"); print('imported', names); assert len(names) == 1
        await pg.click('.card.ctpl [data-cdel]'); await pg.wait_for_timeout(300)
        assert await pg.evaluate("document.querySelectorAll('.card.ctpl').length") == 0
        # save as template without a folder: kept in the browser
        await pg.keyboard.press('Escape'); await pg.click('#bFile'); await pg.click('#bSaveTpl'); await pg.fill('#stName', 'Browser one'); await pg.click('#stSave'); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        names = await pg.evaluate("[...document.querySelectorAll('.card.ctpl b')].map(b => b.textContent)"); print('browser saved', names); assert names == ['Browser one']
        print('errors', errs); assert not errs
        await ctx.close()
        # decision tree page: save the tree shown as a template, then add it to another file; actions are merged by key
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(FAKE); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300); await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        n_nodes = await pg.evaluate("(() => { let n = 0; walkNodes(tree().node, () => n++); return n; })()")
        await pg.click('#bFile'); await pg.click('#bSaveTpl'); await pg.fill('#stName', 'Team ransomware'); await pg.click('#stSave'); await pg.wait_for_timeout(400)
        files = await pg.evaluate("Object.keys(window.__dir)"); print('dtree folder', files); assert files == ['team-ransomware.dtree-template.json']
        saved = json.loads(await pg.evaluate("window.__dir['team-ransomware.dtree-template.json']"))
        assert saved['format'] == 'decision-trees' and len(saved['trees']) == 1 and saved['actions']
        # new blank file, then the custom template: a file with nothing in it is replaced, so the tree arrives with its actions
        # and no blank tree is left behind
        await pg.click('#bFile'); await pg.click('#bNew'); await pg.wait_for_timeout(200)
        if await pg.is_visible('#modal'): await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(200)  # the sample was edited by Save as template? replace it
        before = await pg.evaluate("[D.trees.length, D.actions.length]")
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        await pg.click('.card.ctpl:has-text("Team ransomware")'); await pg.wait_for_timeout(300)
        after = await pg.evaluate("[D.trees.length, D.actions.length, tree().name, (() => { let n = 0, ok = true; walkNodes(tree().node, x => { n++; if (x.actionId && !D.actions.some(a => a.id === x.actionId)) ok = false; }); return [n, ok]; })()]")
        print('dtree before', before, 'after', after)
        assert before == [1, 0] and after[0] == 1 and after[1] == len(saved['actions']) and after[3] == [n_nodes, True]
        # adding it again to the open file ("Add the tree to the open file") reuses the library actions (same keys)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        await pg.check('#tplAdd'); await pg.click('.card.ctpl:has-text("Team ransomware")'); await pg.wait_for_timeout(300)
        again = await pg.evaluate("[D.trees.length, D.actions.length]"); print('again', again)
        keyed = sum(1 for a in saved['actions'] if a.get('key'))
        assert again[0] == after[0] + 1 and again[1] == after[1] + (len(saved['actions']) - keyed)
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
