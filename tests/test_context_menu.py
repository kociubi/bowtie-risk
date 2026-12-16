import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
import asyncio
from playwright.async_api import async_playwright
# Right-click menu on both pages: opens only in Diagram Edit, sets attributes through submenus, runs add/move/duplicate/delete,
# keyboard (Shift+F10, arrows, Escape), long press on touch, closes on outside click, hostile owner names stay text, Undo works.
EVIL = '<img src=x onerror=__pwn("ctx")>'
async def rclick(pg, id):
    bb = await (await pg.query_selector(f'[data-id="{id}"]')).bounding_box()
    await pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2, button='right'); await pg.wait_for_timeout(150)
async def labels(pg, sel='#ctxmenu'):
    return await pg.evaluate(f"() => [...document.querySelectorAll('{sel} button .lb')].map(b => b.textContent)")
async def pick(pg, top, sub=None):
    await pg.evaluate(f"() => [...document.querySelectorAll('#ctxmenu button')].find(b => b.querySelector('.lb').textContent === {top!r}).click()"); await pg.wait_for_timeout(120)
    if sub: await pg.evaluate(f"() => [...document.querySelectorAll('.ctxsub button')].find(b => b.querySelector('.lb').textContent === {sub!r}).click()"); await pg.wait_for_timeout(200)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API + "window.__hits = []; window.__pwn = x => window.__hits.push(x);")
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        # ---- bowtie
        await pg.goto(APP_URL); await pg.wait_for_timeout(500)
        await pg.evaluate(f"() => {{ setMode('view'); addOwner({EVIL!r}); }}"); await pg.wait_for_timeout(300)
        bid = await pg.evaluate("() => D.threats[0].barriers[0].id")
        await rclick(pg, bid); assert await pg.evaluate("() => document.querySelector('#ctxmenu').hidden"), 'no menu in View'
        await pg.evaluate("() => setMode('edit')"); await pg.wait_for_timeout(300)
        await rclick(pg, bid); l = await labels(pg); print('barrier menu', l)
        assert l[:4] == ['Implementation status', 'Effectiveness', 'Barrier type', 'Owner'] and 'Delete' in l and 'Move left' in l
        assert await pg.evaluate(f"() => sel === {bid!r}")
        await pick(pg, 'Implementation status', 'In progress'); await pg.wait_for_timeout(100)
        await rclick(pg, bid); await pick(pg, 'Effectiveness', 'Weak')
        await rclick(pg, bid); await pick(pg, 'Owner'); sub = await labels(pg, '.ctxsub'); assert EVIL in sub
        await pick(pg, 'Owner', EVIL)
        r = await pg.evaluate("() => { const x = D.threats[0].barriers[0]; return [x.status, x.eff, x.owner]; }"); print('set', r); assert r == ['in_progress', 'weak', EVIL]
        await rclick(pg, bid); await pg.evaluate("() => [...document.querySelectorAll('#ctxmenu button')].find(b => b.textContent.startsWith('Implementation')).dispatchEvent(new MouseEvent('mouseover', {bubbles:true}))"); await pg.wait_for_timeout(100)
        chk = await pg.evaluate("() => [...document.querySelectorAll('.ctxsub button')].filter(b => b.querySelector('.ck').textContent).map(b => b.querySelector('.lb').textContent)"); print('checked', chk); assert chk == ['In progress']
        await pg.mouse.click(30, 880); await pg.wait_for_timeout(100); assert await pg.evaluate("() => document.querySelector('#ctxmenu').hidden"), 'outside click closes'
        tid = await pg.evaluate("() => D.threats[0].id"); n0 = await pg.evaluate("() => D.threats[0].barriers.length")
        await rclick(pg, tid); await pick(pg, '+ Preventive barrier'); assert await pg.evaluate("() => D.threats[0].barriers.length") == n0 + 1
        await rclick(pg, tid); await pick(pg, 'Likelihood', 'Rare'); assert await pg.evaluate("() => D.threats[0].likelihood") == 'rare'
        t1 = await pg.evaluate("() => D.threats[1].id"); nt = await pg.evaluate("() => D.threats.length")
        await rclick(pg, t1); await pick(pg, 'Delete'); assert await pg.evaluate("() => D.threats.length") == nt - 1
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(200); assert await pg.evaluate("() => D.threats.length") == nt
        # keyboard: Shift+F10 on the selected box, arrows into a submenu, Enter sets, Escape closes
        await pg.evaluate(f"() => select({bid!r})"); await pg.wait_for_timeout(150)
        await pg.keyboard.press('Shift+F10'); await pg.wait_for_timeout(100); assert not await pg.evaluate("() => document.querySelector('#ctxmenu').hidden")
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(100)
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [D.threats[0].barriers[0].eff, document.querySelector('#ctxmenu').hidden, sel]"); print('keyboard', r); assert r[0] == 'adequate' and r[1] and r[2] == bid
        await pg.keyboard.press('Shift+F10'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        assert await pg.evaluate(f"() => document.querySelector('#ctxmenu').hidden && sel === {bid!r}"), 'Escape closes the menu only'
        await pg.screenshot(path=out('context_menu_bowtie.png'))
        # ---- decision trees
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(500); await pg.evaluate("() => __dtree.setMode('edit')"); await pg.wait_for_timeout(300)
        nid = await pg.evaluate("() => { let id = null; walkNodes(tree().node, (n, p) => { if (!id && n.type === 'action' && p) id = n.id; }); return id; }")
        await rclick(pg, nid); l = await labels(pg); print('dtree menu', l); assert l[:3] == ['Disruption', 'Approval level', 'Phase'] and '+ If not possible…' in l
        await pick(pg, 'Disruption', '5 Severe'); await rclick(pg, nid); await pick(pg, 'Approval level', 'Executive')
        r = await pg.evaluate(f"() => {{ const a = actionById(findNode({nid!r}).node.actionId); return [a.disruption, a.approval]; }}"); print('dtree set', r); assert r == ['5', 'exec']
        c0 = await pg.evaluate(f"() => findNode({nid!r}).node.children.length")
        await rclick(pg, nid); await pick(pg, '+ Outcome'); assert await pg.evaluate(f"() => findNode({nid!r}).node.children.length") == c0 + 1
        # long press on touch opens it too
        await pg.evaluate(f"() => {{ __dtree.select(null); const el = stage.querySelector('[data-id=\"{nid}\"]'), r = el.getBoundingClientRect(); el.dispatchEvent(new PointerEvent('pointerdown', {{bubbles:true, pointerType:'touch', clientX:r.left + 10, clientY:r.top + 10}})); }}")
        await pg.wait_for_timeout(700)
        r = await pg.evaluate(f"() => [!document.querySelector('#ctxmenu').hidden, sel === {nid!r}]"); print('long press', r); assert r == [True, True]
        await pg.keyboard.press('Escape')
        hits = await pg.evaluate("() => window.__hits.length"); print('hits', hits, 'errors', errs); assert hits == 0 and not errs
        await b.close()
asyncio.run(main())
