import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
import asyncio
from playwright.async_api import async_playwright
# Experimental global search (🔍 / Ctrl+K / '/') on both pages: grouped results, chips, jumping, highlight, hostile text.
EVIL = '<img src=x onerror=__pwn("gs")>'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API + "window.__hits = []; window.__pwn = x => window.__hits.push(x);")
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        # ---- bowtie
        await pg.goto(APP_URL); await pg.wait_for_timeout(500)
        await pg.keyboard.press('Control+k'); await pg.keyboard.type('backup'); await pg.wait_for_timeout(150)
        secs = await pg.evaluate("() => [...document.querySelectorAll('.gssec')].map(s => s.firstChild.textContent.trim())")
        print('bowtie sections', secs); assert secs == ['In this diagram', 'Library', 'Templates'] or secs[:2] == ['In this diagram', 'Library'], secs
        assert await pg.evaluate("() => document.querySelectorAll('.gsitem mark').length > 0")
        await pg.click('.gschips [data-gschip="barrier"]'); await pg.wait_for_timeout(100)
        kinds = await pg.evaluate("() => [...document.querySelectorAll('.gskind')].map(k => k.firstChild.textContent.trim())")
        print('barrier chip', kinds); assert set(kinds) == {'Barriers'}
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => [document.querySelector('#gsearch').hidden, findNode(sel)?.kind, /backup/i.test(findNode(sel)?.item.label + findNode(sel)?.item.desc)]")
        print('picked', r); assert r == [True, 'barrier', True]
        # table mode jumps to the row
        await pg.evaluate("() => setMode('table')"); await pg.wait_for_timeout(200)
        await pg.keyboard.press('/'); await pg.keyboard.type('tested restores'); await pg.wait_for_timeout(100); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => [mode, findNode(sel)?.item.label, !!document.querySelector('#tbl td.tsel')]")
        print('table jump', r); assert r[0] == 'table' and 'restores' in r[1].lower() and r[2]
        await pg.evaluate("() => setMode('edit')"); await pg.wait_for_timeout(200)
        # highlight in diagram
        await pg.click('#bSearch'); await pg.fill('#gsQ', 'mfa'); await pg.wait_for_timeout(100); await pg.click('[data-gsact=hl]'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("() => [GSHL.size, document.querySelectorAll('#vp g.node[opacity]').length > 0, !document.querySelector('#gsBar').hidden]")
        print('highlight', r); assert r[0] > 0 and r[1] and r[2]
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        assert await pg.evaluate("() => GSHL === null && document.querySelector('#gsBar').hidden")
        # library pick adds a threat
        n0 = await pg.evaluate("() => D.threats.length")
        await pg.keyboard.press('Control+k'); await pg.fill('#gsQ', 'credential stuffing'); await pg.wait_for_timeout(100)
        await pg.click('.gschips [data-gschip="threat"]'); await pg.evaluate("() => [...document.querySelectorAll('.gsitem')].find(i => i.querySelector('.gsgo')?.textContent === 'Add')?.click()"); await pg.wait_for_timeout(300)
        n1 = await pg.evaluate("() => D.threats.length"); print('library add', n0, n1); assert n1 == n0 + 1
        # hostile text is shown as text
        await pg.evaluate(f"() => {{ mutate(() => {{ D.threats[0].label = {EVIL!r} + ' zzevil'; D.threats[0].desc = 'zzevil ' + {EVIL!r}; }}); }}")
        await pg.keyboard.press('Control+k'); await pg.fill('#gsQ', 'zzevil img onerror'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("() => [window.__hits.length, !!document.querySelector('#gsRes img'), document.querySelectorAll('.gsitem').length]")
        print('bowtie hostile', r); assert r[0] == 0 and not r[1] and r[2] >= 1
        await pg.keyboard.press('Escape')
        # ---- decision trees
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(500)
        await pg.keyboard.press('/'); await pg.keyboard.type('isolat'); await pg.wait_for_timeout(150)
        secs = await pg.evaluate("() => [...document.querySelectorAll('.gssec')].map(s => s.firstChild.textContent.trim())")
        print('dtree sections', secs); assert secs[0] == 'In this file' and 'Starter trees' in secs
        await pg.click('.gschips [data-gschip="action"]'); await pg.wait_for_timeout(100); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => { const f = findNode(sel); return [!!f, f && f.node.type, f && /isolat/i.test(actionById(f.node.actionId)?.name + actionById(f.node.actionId)?.desc)]; }")
        print('dtree action', r); assert r == [True, 'action', True]
        # a step in another tree switches the tree
        other = await pg.evaluate("() => { if (D.trees.length < 2) mutate(() => { __dtree.addTemplate(D, __dtree.TEMPLATES.find(x => x.id === 'ami_firmware')); }); const t = D.trees.find(t => t.id !== D.cur); let id = null; walkNodes(t.node, n => { if (!id && n.type === 'decision') id = n.id; }); mutate(() => { findNode(id, t).node.label = 'zzquestion ' + " + repr(EVIL) + "; }); return [t.id, id]; }")
        await pg.keyboard.press('Control+k'); await pg.fill('#gsQ', 'zzquestion'); await pg.wait_for_timeout(150)
        r0 = await pg.evaluate("() => [window.__hits.length, !!document.querySelector('#gsRes img')]")
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => [D.cur, sel]"); print('dtree other tree', r, r0); assert r == other and r0 == [0, False]
        # a starter action is added to the file
        a0 = await pg.evaluate("() => D.actions.length")
        await pg.keyboard.press('Control+k'); await pg.fill('#gsQ', 'de-energize'); await pg.wait_for_timeout(150)
        await pg.evaluate("() => [...document.querySelectorAll('.gsitem')].find(i => i.querySelector('.gsgo')?.textContent === 'Add to file')?.click()"); await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => [D.actions.length, mode, !!selAction]"); print('starter add', a0, r); assert r[0] == a0 + 1 and r[1] == 'table' and r[2]
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
