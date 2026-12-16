import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, APP_URL, DTREE_URL, TABLETOP_URL, CHROME, SAMPLE, out
import asyncio, json
from playwright.async_api import async_playwright
# Tabletop -> Decision trees: a decision point's "Open tree" and the Decision trees card's "Open in Decision trees" land
# on the exercise's tree, at the decision point's starting step. Standalone: the trees go along with the link (starter
# tree ids, or the whole linked file) and the Decision trees page asks before it replaces a file with unsaved changes;
# a file that already has the tree just shows it. End-to-end: a plain link. Re-linking different trees asks first.
# Bowtie -> Decision trees: a threat or consequence with no tree offers the starter tree that starts from it.
# A hostile handed-over trees file is cleaned like any opened file.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API)
        await ctx.add_init_script("window.__hits=[]; window.__pwn=t=>window.__hits.push(t);")
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        modal = lambda: pg.evaluate("() => document.getElementById('modal').hidden ? '' : document.getElementById('mTitle').textContent")
        shown = lambda: pg.evaluate("() => { const f = findNode(sel); return [location.pathname.split('/').pop(), tree().key, f ? f.node.label : null, D.trees.map(t => t.key)]; }")

        # the starter MDMS exercise; its decision points use the MDMS trees, which are not open on the Decision trees page
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(150)
        btns = await pg.evaluate("() => [document.querySelectorAll('#work [data-act=\"tree-open\"][data-a]').length, !!document.querySelector('#work .card2 [data-act=\"tree-open\"]:not([data-a])')]")
        print('open buttons', btns); assert btns[0] >= 3 and btns[1], btns
        await pg.screenshot(path=out('tabletop-open-tree.png'))
        want = await pg.evaluate("""() => { const it = __tabletop.X.modules.flatMap(m => m.items).find(i => i.kind === 'decision' && i.tree.key && i.tree.nodeId);
            const t = __tabletop.X.trees.list.find(t => t.key === it.tree.key); return [it.tree.key, t.nodes.find(n => n.id === it.tree.nodeId).label]; }""")
        print('decision point wants', want)
        first = pg.locator('#work [data-act="tree-open"][data-a]').first
        # the Decision trees page has its own (sample) file, unchanged: the exercise's trees replace it without a question
        await first.click(); await pg.wait_for_url('**/decision-tree.html*'); await pg.wait_for_timeout(400)
        s = await shown(); print('landed on', s)
        assert s[0] == 'decision-tree.html' and s[1] == want[0] and s[2] == want[1] and 'mdms_contain' in s[3], (s, want)
        assert await modal() == '' and await pg.evaluate("location.hash") == '' and await pg.evaluate("localStorage.getItem('tabletop.handoff.trees')") is None
        await pg.screenshot(path=out('dtree-from-tabletop.png'))
        # the file now has the tree: another Open tree just shows it, even with unsaved changes
        await pg.evaluate("() => { setMode('edit'); mutate(() => { tree().name = 'Edited here'; }); }")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300); await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(100)
        await pg.locator('#work [data-act="tree-open"][data-a]').nth(2).click(); await pg.wait_for_url('**/decision-tree.html*'); await pg.wait_for_timeout(400)
        assert await modal() == '' and await pg.evaluate("D.trees.some(t => t.name === 'Edited here')")
        # a different file with unsaved changes: asks Cancel / Save first / Replace
        await pg.evaluate("() => { mutate(() => { D = templateFile('bec'); }); }")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300); await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(100)
        await first.click(); await pg.wait_for_url('**/decision-tree.html*'); await pg.wait_for_timeout(400)
        m = await modal(); print('trees page asks', m); assert m == 'Replace the open decision trees file?', m
        await pg.click('#mFoot [data-wsb="0"]'); await pg.wait_for_timeout(100)
        assert await pg.evaluate("D.trees.map(t => t.key)") == ['bec']
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300); await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(100)
        await pg.click('#work .card2 [data-act="tree-open"]:not([data-a])'); await pg.wait_for_url('**/decision-tree.html*'); await pg.wait_for_timeout(400)
        await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(300)
        s = await shown(); print('replaced ->', s); assert 'mdms_contain' in s[3] and 'bec' not in s[3], s
        await pg.evaluate('undo()'); await pg.wait_for_timeout(100); assert await pg.evaluate("D.trees.map(t => t.key)") == ['bec']  # Undo (View mode has no Ctrl+Z)

        # re-linking different trees in the planner asks first; a linked file keeps a copy that opens again as it was
        await pg.evaluate("() => persist()")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300); await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(100)
        await pg.click('[data-act="dt-store"]'); await pg.wait_for_timeout(100)
        m = await modal(); print('planner asks', m); assert m == "Replace the exercise's decision trees?", m
        await pg.click('#rtCancel'); assert 'mdms_contain' in await pg.evaluate("__tabletop.X.trees.list.map(t => t.key)")
        await pg.click('[data-act="dt-store"]'); await pg.click('#rtGo'); await pg.wait_for_timeout(100)
        k = await pg.evaluate("() => [__tabletop.X.trees.list.map(t => t.key), !!__tabletop.X.trees.file]"); print('relinked', k); assert k == [['bec'], True], k
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { mutate(() => { D = templateFile('ransomware'); }); }")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300); await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(100)
        await pg.click('#work .card2 [data-act="tree-open"]:not([data-a])'); await pg.wait_for_url('**/decision-tree.html*'); await pg.wait_for_timeout(400)
        await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(300)
        assert await pg.evaluate("D.trees.map(t => t.key)") == ['bec']

        # a hostile handed-over file is cleaned by normalize() like any opened file
        bad = {'file': {'title': '<img src=x onerror=__pwn("title")>', 'actions': [{'id': 'a1', 'name': '<svg onload=__pwn("act")>', 'links': [{'label': '<img src=x onerror=__pwn("l")>'}]}],
                        'trees': [{'id': 't1', 'key': 'evil', 'name': '"><img src=x onerror=__pwn("tree")>', 'node': {'id': 'n1', 'type': 'trigger', 'label': '<script>__pwn("s")</script>',
                                   'children': [{'id': 'n2', 'type': 'action', 'actionId': 'a1', 'children': []}]}}], 'cur': '__proto__'}}
        await pg.evaluate("h => { localStorage.setItem('tabletop.handoff.trees', JSON.stringify(h)); }", bad)
        await pg.goto(DTREE_URL + '#open=tabletop&tree=evil&node=n2&n=1'); await pg.wait_for_timeout(400)
        if await modal(): await pg.click('#mFoot [data-wsb="2"]'); await pg.wait_for_timeout(300)
        h = await pg.evaluate("() => [window.__hits, D.trees.map(t => t.key), tree().name, findNode(sel) && findNode(sel).node.id]"); print('hostile', h)
        assert h[0] == [] and h[1] == ['evil'] and h[3] == 'n2', h
        # a bad handoff (not an object) is ignored
        await pg.evaluate("() => localStorage.setItem('tabletop.handoff.trees', '[1,2]')")
        await pg.goto(DTREE_URL + '#open=tabletop&tree=nothere'); await pg.wait_for_timeout(300)
        assert await pg.evaluate("D.trees.map(t => t.key)") == ['evil']

        # bowtie -> trees: a consequence with no tree in the open file offers the starter tree for it
        await pg.evaluate("() => { mutate(() => { D = templateFile('bec'); }); }")
        await pg.goto(DTREE_URL + '#root=systems_encrypted'); await pg.wait_for_timeout(300)
        m = await modal(); print('offer', m); assert m == 'No tree for this bowtie item yet', m
        await pg.click('#osAdd'); await pg.wait_for_timeout(200)
        s = await pg.evaluate("() => [D.trees.map(t => t.key), tree().rootKey]"); print('added starter', s); assert s == [['bec', 'ransomware'], 'systems_encrypted'], s

        # end-to-end: Open tree is a plain link; the scenario's trees are already there
        await pg.goto(APP_URL + '#start=ami_mdms_disconnect'); await pg.wait_for_timeout(500)
        assert 'Guided builder' in await modal(); await pg.click('#wGo'); await pg.wait_for_timeout(500)
        assert await pg.evaluate("RS.isOn()")
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400); await pg.evaluate("__tabletop.setStep('decisions')"); await pg.wait_for_timeout(100)
        want = await pg.evaluate("""() => { const it = __tabletop.X.modules.flatMap(m => m.items).find(i => i.kind === 'decision' && i.tree.key && i.tree.nodeId);
            const t = __tabletop.X.trees.list.find(t => t.key === it.tree.key); return [it.tree.key, t.nodes.find(n => n.id === it.tree.nodeId).label]; }""")
        await pg.locator('#work [data-act="tree-open"][data-a]').first.click(); await pg.wait_for_url('**/decision-tree.html*'); await pg.wait_for_timeout(400)
        s = await shown(); print('e2e landed on', s, want); assert s[1] == want[0] and s[2] == want[1] and await modal() == '', (s, want)
        print('HITS', await pg.evaluate("window.__hits"), 0)
        print('errors', errs); assert not errs
        await b.close()
    print('PASS tabletop open tree')
asyncio.run(main())
