import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, CHROME, out, SAMPLE
import asyncio, json
from playwright.async_api import async_playwright
# Tabletop planner <-> Bowtie page: "Open in Bowtie" asks before replacing a different bowtie (Cancel, Save first,
# Replace), does nothing when the same scenario is already open; the planner asks before linking a bowtie about a
# different top event; a hostile handed-over file is cleaned by the Bowtie page.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API)
        await ctx.add_init_script("window.__hits=[]; window.__pwn=t=>window.__hits.push(t);")
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        first = await pg.evaluate("__bowtie.data.topEvent.label"); print('Bowtie page opens on', first)
        # an unchanged bowtie (just opened, or the sample) is replaced without a question: nothing would be lost
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(250)
        await pg.evaluate("__tabletop.setStep('scenario')"); await pg.click('[data-act="bt-open"]')
        await pg.wait_for_url('**/index.html*'); await pg.wait_for_timeout(350)
        q = await pg.evaluate("() => [document.getElementById('modal').hidden, __bowtie.data.topEvent.label]"); print('unchanged bowtie ->', q)
        assert q[0] and q[1].startswith('Unauthorized remote disconnect'), q
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(500); assert await pg.evaluate("__bowtie.data.topEvent.label") == first
        # from here on the open bowtie has changes that are not saved to a file (the Undo above is a change)
        top = lambda: pg.evaluate("__bowtie.data.topEvent.label")
        async def open_from_planner():
            await pg.wait_for_timeout(500)  # let the 'unsaved' mark reach storage before leaving (Chromium on file:// can drop a write made as the page navigates)
            await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(250)
            await pg.evaluate("__tabletop.setStep('scenario')"); await pg.click('[data-act="bt-open"]')
            await pg.wait_for_url('**/index.html*'); await pg.wait_for_timeout(350)
        # Cancel keeps the open bowtie
        await open_from_planner()
        assert await pg.is_visible('#modal') and 'Replace the open bowtie' in await pg.inner_text('#mTitle')
        await pg.screenshot(path=out('tabletop_handoff_ask.png'))
        await pg.click('#hoCancel'); await pg.wait_for_timeout(100)
        t = await top(); print('cancel ->', t); assert t == first
        assert await pg.evaluate("location.hash") == '' and await pg.evaluate("localStorage.getItem('tabletop.handoff')") is None
        # Save first downloads the open bowtie, then replaces it
        await open_from_planner()
        async with pg.expect_download() as d: await pg.click('#hoSave')
        dl = await d.value; await pg.wait_for_timeout(200); print('saved first', dl.suggested_filename)
        t = await top(); print('save first ->', t); assert t == 'Unauthorized remote disconnect commands sent from the MDMS', t
        # Undo brings the old one back
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100); assert await top() == first
        # Replace
        await open_from_planner(); await pg.click('#hoGo'); await pg.wait_for_timeout(150)
        assert (await top()).startswith('Unauthorized remote disconnect')
        assert await pg.evaluate("__bowtie.data.threats.some(t => t.key === 'u_mdms_account')")
        # same scenario already open: no question, nothing replaced
        await pg.evaluate("() => { __bowtie.data.title = 'Edited MDMS bowtie'; }")
        await pg.evaluate("() => localStorage.setItem('bowtie-studio.v1', JSON.stringify(__bowtie.data))")
        await open_from_planner()
        same = await pg.evaluate("() => [document.getElementById('modal').hidden, __bowtie.data.title, document.getElementById('toast').textContent]")
        print('same scenario', same); assert same[0] and same[1] == 'Edited MDMS bowtie' and 'already open' in same[2]
        # planner: linking a bowtie about a different top event asks first
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("() => localStorage.setItem('bowtie-studio.v1', JSON.stringify(buildFromSpec(TEMPLATES[0])))")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(250); await pg.evaluate("__tabletop.setStep('scenario')")
        await pg.click('[data-act="bt-store"]'); await pg.wait_for_timeout(100)
        assert await pg.is_visible('#modal') and 'Replace the exercise bowtie' in await pg.inner_text('#mTitle')
        await pg.click('#rbCancel'); await pg.wait_for_timeout(100)
        assert await pg.evaluate("__tabletop.X.bowtie.template") == 'ami_mdms_disconnect'
        await pg.click('[data-act="bt-store"]'); await pg.click('#rbGo'); await pg.wait_for_timeout(100)
        lk = await pg.evaluate("() => [__tabletop.X.bowtie.label, __tabletop.X.bowtie.template, !!__tabletop.X.bowtie.file]"); print('relinked', lk)
        assert lk[1] == '' and lk[2]
        # the linked file round-trips into the Bowtie page (same scenario as what is open there now: no question)
        await pg.click('[data-act="bt-open"]'); await pg.wait_for_url('**/index.html*'); await pg.wait_for_timeout(300)
        assert await pg.evaluate("document.getElementById('modal').hidden")
        # a hostile handed-over file is cleaned like any opened file
        bad = {'file': {'title': '"><img src=x onerror=__pwn("t")>', 'hazard': {'label': '<svg onload=__pwn("h")>'}, 'topEvent': {'label': 'Other <img src=x onerror=__pwn("top")>'},
               'threats': [{'id': '"><img src=x onerror=__pwn("id")>', 'label': '<script>__pwn("s")</script>', 'barriers': [{'label': '<img src=x onerror=__pwn("b")>'}]}], 'consequences': 7}}
        for h in [bad, {'template': 'no_such_template'}, [1, 2], 'x']:
            await pg.evaluate("(h) => localStorage.setItem('tabletop.handoff', JSON.stringify(h))", h)
            await pg.goto(APP_URL + '#open=tabletop'); await pg.wait_for_timeout(300)
            if not await pg.evaluate("document.getElementById('modal').hidden"): await pg.click('#hoGo'); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { setMode('edit'); render(); renderPanel(); }"); await pg.wait_for_timeout(100)
        hits = await pg.evaluate("window.__hits"); print('HITS', hits, len(hits))
        print('errors', errs)
        await b.close()
asyncio.run(main())
