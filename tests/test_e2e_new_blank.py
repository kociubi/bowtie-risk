import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME, SAMPLE
import asyncio
from playwright.async_api import async_playwright
# A new blank scenario starts empty everywhere: from File > New on the Bowtie page and from Scenario > New scenario >
# Blank diagram on each page, the bowtie is blank, the trees and the tabletop start empty for it, and nothing about the
# previous (ransomware) scenario shows in the bar or on the other pages. The sample ransomware bowtie adopted in a fresh
# browser is dropped when a real scenario starts, unless it was edited. Replacing a scenario's bowtie renames it.
async def check_blank(pg, how):
    st = await pg.evaluate("() => [RS.list().length, [...document.querySelectorAll('#wsSel option')].map(o => o.textContent).join('|'), RS.active().name, D.topEvent.label, D.threats.length, document.querySelector('#wsbar .wsname, #wsSel') ? document.getElementById('wsSel').selectedOptions[0].textContent : '']")
    print(how, 'bowtie', st)
    assert st[3] == 'Top event' and st[4] == 1 and 'ransom' not in st[2].lower() and 'ransom' not in st[5].lower() and 'ransom' not in st[1].lower(), st
    await pg.goto(DTREE_URL); await pg.wait_for_timeout(500)
    t = await pg.evaluate("() => [D.trees.length, D.trees.map(t => t.name).join(', '), JSON.stringify(D).toLowerCase().includes('ransom')]")
    print(how, 'trees', t); assert t[0] == 1 and t[1] == 'New decision tree' and not t[2], t
    await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(500)
    x = await pg.evaluate("() => { const X = __tabletop.X; return [X.bowtie.topEvent, (X.injects || []).length, JSON.stringify(X).toLowerCase().includes('ransom')]; }")
    print(how, 'tabletop', x); assert x[0] == 'Top event' and x[1] == 0 and not x[2], x
    return st[0]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1400, 'height':850}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.click('#bWsMode'); await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(1200)
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400); await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        # File > New on the Bowtie page: a new blank scenario straight away
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        assert await pg.text_content('#bNew') == 'New blank scenario'
        await pg.click('#bFile'); await pg.click('#bNew'); await pg.wait_for_timeout(500)
        assert await pg.evaluate("() => document.getElementById('modal').hidden")
        n = await check_blank(pg, 'File>New'); assert n == 1, n  # the untouched sample scenario is gone
        # Scenario > New scenario > Blank diagram, started from each page
        for i, url in enumerate((APP_URL, DTREE_URL, TABLETOP_URL)):
            await pg.goto(url); await pg.wait_for_timeout(400)
            await pg.click('#wsMore'); await pg.click('#wsbar [data-ws="new"]'); await pg.wait_for_timeout(600)
            await pg.click('[data-tpl="__blank"]'); await pg.wait_for_timeout(500)
            n = await check_blank(pg, 'Scenario>New from ' + url.split('/')[-1]); assert n == 2 + i, n
        # An edited sample scenario is the person's work: it stays when a new scenario starts
        ctx2 = await b.new_context(viewport={'width':1400, 'height':850}); await ctx2.add_init_script(SAMPLE); await ctx2.add_init_script(NO_FS_API); p2 = await ctx2.new_page()
        await p2.goto(APP_URL); await p2.wait_for_timeout(300)
        await p2.click('#bWsMode'); await p2.click('#mFoot [data-wsb="2"]'); await p2.wait_for_timeout(1200)
        await p2.evaluate("() => mutate(() => { D.title = 'My ransomware review'; })")
        await p2.click('#bFile'); await p2.click('#bNew'); await p2.wait_for_timeout(400)
        names = await p2.evaluate("() => RS.list().map(w => w.name)"); print('kept edited', names)
        assert names == ['Untitled bowtie', 'Ransomware attack on corporate IT'], names
        # Replace a scenario's bowtie with a template: the scenario takes the new bowtie's name
        await p2.evaluate("() => RS.switchTo(RS.list()[1].id)"); await p2.wait_for_timeout(800)
        await p2.evaluate("() => { D.title = RS.active().name; loadDiagram(buildFromSpec(Object.assign({}, TEMPLATES.find(t => t.id === 'bec'))), 'bec'); }"); await p2.wait_for_timeout(200)
        await p2.click('#e2eReplace'); await p2.wait_for_timeout(300)
        nm = await p2.evaluate("() => RS.active().name"); print('renamed', nm); assert 'ransom' not in nm.lower(), nm
        assert not errs, errs
        await b.close()
    print('PASS e2e new blank scenario')
asyncio.run(main())
