import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, DTREE_URL, CHROME, out
import asyncio, json
from playwright.async_api import async_playwright
# Save, Save As, the file icon and auto-save, on both pages, with the File System Access API replaced by a fake
# (headless tests cannot drive the real file pickers). Checks: Save with no file asks where (Save As); Save then writes
# to the same file; Save As picks a new one; Open links the opened file; the icon shows the name and an unsaved dot;
# auto-save writes only when on, linked and changed; New unlinks; without the API Save downloads and auto-save is off.
FAKE = """
window.__files = {}; window.__picks = [];
const mk = name => ({ name, kind:'file',
  queryPermission: async () => 'granted', requestPermission: async () => 'granted',
  getFile: async () => new File([window.__files[name] || ''], name),
  createWritable: async () => { let buf = ''; return { write: async d => { buf += d; }, close: async () => { window.__files[name] = buf; } }; } });
window.showSaveFilePicker = async o => { const n = window.__nextName || o.suggestedName; window.__picks.push(['save', n]); return mk(n); };
window.showOpenFilePicker = async () => { window.__picks.push(['open', window.__openName]); return [mk(window.__openName)]; };
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        for url, key, ext in [(APP_URL, 'bowtie-studio', '.bowtie.json'), (DTREE_URL, 'decision-trees', '.dtree.json')]:
            ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(FAKE); pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(url); await pg.wait_for_timeout(300)
            await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
            page = url.rsplit('/', 1)[-1]
            st = lambda: pg.evaluate("FILELINK.state")
            icon = lambda: pg.evaluate("({cls: document.getElementById('bFileName').className, title: document.getElementById('bFileName').title})")
            i0 = await icon(); assert 'linked' not in i0['cls'] and 'Not saved' in i0['title'] and 'Ctrl+S' in i0['title']
            # Save with no file: asks where, then writes
            await pg.click('#bFileName'); await pg.wait_for_timeout(200)
            s = await st(); picks = await pg.evaluate("window.__picks"); name = s['name']
            print(page, 'first save', s, picks)
            assert s['linked'] and not s['dirty'] and name.endswith(ext) and picks == [['save', name]]
            saved = json.loads(await pg.evaluate("n => window.__files[n]", name)); assert saved.get('format')
            i1 = await icon(); assert 'linked' in i1['cls'] and 'dirty' not in i1['cls'] and name in i1['title'] and 'Saved' in i1['title']
            # change something: unsaved dot; Ctrl+S writes to the same file without asking
            await pg.evaluate("() => { D.title = 'Changed title'; persist(); }")
            assert 'dirty' in (await icon())['cls']
            await pg.keyboard.press('Control+s'); await pg.wait_for_timeout(200)
            assert len(await pg.evaluate("window.__picks")) == 1 and json.loads(await pg.evaluate("n => window.__files[n]", name))['title'] == 'Changed title'
            assert 'dirty' not in (await icon())['cls']
            # Save As: a new file becomes the linked one
            await pg.evaluate("window.__nextName = 'copy" + ext + "'")
            await pg.click('#bFile'); await pg.click('#bSaveAs'); await pg.wait_for_timeout(200)
            s = await st(); print('save as', s); assert s['name'] == 'copy' + ext
            # auto-save: off by default; on: writes only when changed
            assert not (await st())['auto']
            await pg.evaluate("() => { D.title = 'Auto 1'; persist(); }")
            assert await pg.evaluate("FILELINK.tick()") is False
            await pg.click('#bFile'); await pg.check('#fAuto'); await pg.keyboard.press('Escape')
            assert (await st())['auto'] and await pg.evaluate("localStorage.getItem('" + key + ".autosave')") == '1'
            assert await pg.evaluate("FILELINK.tick()") is True
            assert json.loads(await pg.evaluate("window.__files['copy" + ext + "']"))['title'] == 'Auto 1'
            assert await pg.evaluate("FILELINK.tick()") is False   # nothing changed since
            assert 'Auto-save on' in (await icon())['title']
            # Open links the opened file
            await pg.evaluate("() => { window.__files['other" + ext + "'] = window.__files['copy" + ext + "'].replace('Auto 1', 'Other file'); window.__openName = 'other" + ext + "'; }")
            await pg.click('#bFile'); await pg.click('#bOpen'); await pg.wait_for_timeout(300)
            s = await st(); print('open', s); assert s['name'] == 'other' + ext and s['linked'] and not s['dirty']
            assert await pg.evaluate("D.title") == 'Other file'
            # New: unlinked, so Save cannot overwrite the old file
            await pg.click('#bFile'); await pg.click('#bNew'); await pg.wait_for_timeout(200)
            s = await st(); print('after new', s); assert not s['linked'] and not s['name']
            await pg.screenshot(path=out('save-' + page.replace('.html', '') + '.png'), clip={'x':0, 'y':0, 'width':900, 'height':60})
            print('errors', errs); assert not errs
            await ctx.close()
        # without the API: Save downloads, auto-save is disabled, upload-opened files show their name
        ctx = await b.new_context(accept_downloads=True); await ctx.add_init_script("window.showSaveFilePicker = undefined; window.showOpenFilePicker = undefined;"); pg = await ctx.new_page()
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.click('#bFile')
        assert await pg.evaluate("document.getElementById('fAuto').disabled")
        await pg.keyboard.press('Escape')
        async with pg.expect_download() as d: await pg.click('#bFileName')
        print('fallback download', (await d.value).suggested_filename, await pg.evaluate("FILELINK.state"))
        await ctx.close(); await b.close()
asyncio.run(main())
