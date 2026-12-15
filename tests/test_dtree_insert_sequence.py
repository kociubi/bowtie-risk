import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Decision tree editing: "+ Next action" / "+ Decision" insert right after the selected box (the following steps move along),
# "+ Parallel action" adds a branch, "+ Answer -> decision", move left/right swaps steps in a sequence, delete keeps what follows.
import asyncio
from playwright.async_api import async_playwright
from _common import *

SHAPE = """() => { const s = n => ({t:n.type, v:n.via, a:n.answer, l:n.type === 'action' ? (actionById(n.actionId) || {}).name : n.label, c:n.children.map(s)}); return s(tree().node); }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(viewport={'width':1400, 'height':900})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
        await pg.evaluate("() => { const t = blankTree(); D.trees.push(t); D.cur = t.id; render(); }")
        async def name(label):
            await pg.keyboard.press('Control+a'); await pg.keyboard.type(label); await pg.keyboard.press('Tab'); await pg.wait_for_timeout(60)
        async def sel_label(label):
            await pg.evaluate("""l => { let id = null; walkNodes(tree().node, n => { const x = n.type === 'action' ? (actionById(n.actionId) || {}).name : n.label; if (x === l) id = n.id; }); __dtree.select(id); }""", label)
            await pg.wait_for_timeout(60)
        async def act(a):
            await pg.click(f'#panel [data-act="{a}"]'); await pg.wait_for_timeout(80)
        root = await pg.evaluate("() => tree().node.id")
        await pg.evaluate(f"() => __dtree.select('{root}')")
        await act('add-action'); await pg.evaluate("() => { actionById(findNode(sel).node.actionId).name = 'A'; }")
        await act('add-action'); await pg.evaluate("() => { actionById(findNode(sel).node.actionId).name = 'C'; }")
        # insert B between A and C
        await sel_label('A'); await act('add-action'); await pg.evaluate("() => { actionById(findNode(sel).node.actionId).name = 'B'; }")
        st = await pg.evaluate(SHAPE)
        chain = [st['c'][0]['l'], st['c'][0]['c'][0]['l'], st['c'][0]['c'][0]['c'][0]['l']]
        print('insert', chain); assert chain == ['A', 'B', 'C'] and len(st['c']) == 1 and len(st['c'][0]['c']) == 1, st
        # fallback on A stays with A when B is inserted / moved
        await sel_label('A'); await act('add-fallback'); await pg.evaluate("() => { actionById(findNode(sel).node.actionId).name = 'A-fb'; }")
        # move B left: B -> A -> C, A keeps its fallback
        await sel_label('B'); await act('left')
        st = await pg.evaluate(SHAPE)
        b1 = st['c'][0]; a1 = b1['c'][0]
        print('left', b1['l'], [c['l'] for c in b1['c']], a1['l'], [c['l'] + ':' + c['v'] for c in a1['c']])
        assert b1['l'] == 'B' and [c['l'] for c in b1['c']] == ['A'] and sorted(c['l'] for c in a1['c']) == ['A-fb', 'C'], st
        assert await pg.evaluate("() => (actionById(findNode(sel).node.actionId) || {}).name") == 'B'
        # move B right again: A -> B -> C
        await act('right')
        st = await pg.evaluate(SHAPE)
        assert st['c'][0]['l'] == 'A' and st['c'][0]['c'][0]['l'] == 'B' and st['c'][0]['c'][0]['c'][0]['l'] == 'C', st
        # parallel action from B is a new branch next to C
        await sel_label('B'); await act('add-parallel'); await pg.evaluate("() => { actionById(findNode(sel).node.actionId).name = 'P'; }")
        bnode = (await pg.evaluate(SHAPE))['c'][0]['c'][0]
        print('parallel', [(c['l'], c['v']) for c in bnode['c']]); assert [(c['l'], c['v']) for c in bnode['c']] == [('C', 'then'), ('P', 'parallel')]
        # a decision inserted after A: the old next step becomes its first answer
        await sel_label('A'); await act('add-decision')
        dnode = (await pg.evaluate(SHAPE))['c'][0]['c'][0]
        print('decision', dnode['t'], [(c['l'], c['v'], c['a']) for c in dnode['c']]); assert dnode['t'] == 'decision' and dnode['c'][0]['l'] == 'B' and dnode['c'][0]['v'] == 'answer' and dnode['c'][0]['a'] == 'Yes'
        # answer -> decision
        await act('add-answer-decision')
        dnode = (await pg.evaluate(SHAPE))['c'][0]['c'][0]
        assert dnode['c'][-1]['t'] == 'decision' and dnode['c'][-1]['v'] == 'answer', dnode
        # deleting B (answer "Yes") keeps C, which takes over the answer
        await sel_label('B')
        await act('del')
        dnode = (await pg.evaluate(SHAPE))['c'][0]['c'][0]
        print('delete', [(c['l'], c['v'], c['a']) for c in dnode['c']]); assert dnode['c'][0]['l'] == 'C' and dnode['c'][0]['v'] == 'answer' and dnode['c'][0]['a'] == 'Yes', dnode
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100)
        assert (await pg.evaluate(SHAPE))['c'][0]['c'][0]['c'][0]['l'] == 'B'
        # right-click menu offers the new items
        await sel_label('A')
        ids = await pg.evaluate("() => findNode(sel).node.id")
        await pg.click(f'#vp [data-id="{ids}"]', button='right'); await pg.wait_for_timeout(100)
        items = await pg.evaluate("() => [...document.querySelectorAll('#ctxmenu button')].map(x => x.textContent.trim())")
        print('menu', items); assert any('Parallel action' in i for i in items)
        await pg.keyboard.press('Escape')
        await pg.screenshot(path=out('dtree_insert_sequence.png'))
        print('errors', errs); assert not errs
        print('PASS dtree insert in sequence')
        await b.close()
asyncio.run(main())
