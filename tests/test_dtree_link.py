import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import DTREE_URL, APP_URL, CHROME, out, SAMPLE
import asyncio, json, tempfile
from playwright.async_api import async_playwright
# Bowtie page <-> decision trees: stable bowtie keys, linking a bowtie, barrier links on actions, tree roots,
# and the "Open in Decision trees" round trip (both pages share this browser's storage).
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1600, 'height':950}); await ctx.add_init_script(SAMPLE); errs = []
        bt = await ctx.new_page(); bt.on('pageerror', lambda e: errs.append('bowtie: ' + str(e)))
        await bt.goto(APP_URL); await bt.wait_for_timeout(500); await bt.evaluate("persist()")
        # every library barrier, threat and consequence in the default template carries its stable key
        k = await bt.evaluate("""() => { const all = []; for (const r of [...D.threats, ...D.consequences]) { all.push(r); for (const x of r.barriers) all.push(x); }
            return [all.length, all.filter(x => x.key).length, JSON.parse(JSON.stringify(D)).threats[0].barriers[0].key]; }""")
        print('bowtie keys', k); assert k[0] == k[1] and k[2], k
        # an older file without keys gets them back from the labels; a bad key is dropped
        inf = await bt.evaluate("""() => { const d = JSON.parse(JSON.stringify(D)); for (const r of [...d.threats, ...d.consequences]) { delete r.key; for (const x of r.barriers) delete x.key; }
            d.threats[0].barriers[1].key = '<b>'; d.threats[0].barriers.push({id:'cx', label:'My own barrier'});
            const n = normalize(d); return [n.threats[0].key, n.threats[0].barriers[0].key, n.threats[0].barriers[1].key, n.threats[0].barriers.at(-1).key, n.consequences[0].key]; }""")
        print('key inference', inf); assert inf[0] and inf[1] and inf[2] and inf[3] is None and inf[4] == 'systems_encrypted', inf

        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append('dtree: ' + str(e)))
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
        s = await pg.evaluate("""() => { for (const t of __dtree.TEMPLATES.slice(1)) __dtree.addTemplate(D, t); D.cur = D.trees[0].id; persist(); render(); renderPanel();
            return [D.trees.length, D.trees.every(t => t.rootKey), D.actions.filter(a => a.links.length).length, D.actions.length,
                    D.actions.every(a => a.links.every(l => BT.barriers[l.key]))]; }""")
        print('templates linked', s); assert s[0] >= 14 and s[1] and s[2] >= 60 and s[4], s
        # link the bowtie open on the Bowtie page
        await pg.evaluate("() => __dtree.setMode('edit')"); await pg.evaluate("() => __dtree.select(null)")
        await pg.click('[data-act="bt-store"]'); await pg.wait_for_timeout(150)
        ln = await pg.evaluate("() => [D.btLink.title, D.btLink.threats.length, D.btLink.consequences.length, D.btLink.consequences.some(c => c.key === 'systems_encrypted')]")
        print('linked bowtie', ln); assert ln[1] and ln[2] and ln[3], ln
        # the tree's consequence is picked from the linked bowtie
        rp = await pg.evaluate("() => [...document.querySelector('[data-rootpick]').options].filter(o => o.selected).map(o => o.value)")
        print('root picker', rp); assert rp and rp[0].startswith('s:'), rp
        await pg.screenshot(path=out('dtree_link_tree.png'))
        # pick another root from the library
        await pg.select_option('[data-rootpick]', 'k:data_exfil'); await pg.wait_for_timeout(100)
        print('root picked', await pg.evaluate("() => [tree().rootKey, tree().root]"))
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100)
        print('root undo', await pg.evaluate("() => tree().rootKey")); assert await pg.evaluate("() => tree().rootKey") == 'systems_encrypted'
        # add and remove a barrier link on an action
        nid = await pg.evaluate("() => { let id = null; walkNodes(tree().node, n => { if (!id && n.type === 'action' && actionById(n.actionId).key === 'edr_iso') id = n.id; }); return id; }")
        await pg.evaluate(f"() => __dtree.select('{nid}')"); await pg.wait_for_timeout(100)
        before = await pg.evaluate(f"() => actionById(findNode('{nid}').node.actionId).links.length")
        await pg.click('[data-lpopen]'); await pg.wait_for_timeout(100)
        sc = await pg.evaluate("() => [...document.querySelectorAll('[data-lpscope]')].map(b => [b.dataset.lpscope, b.classList.contains('on')])")
        print('picker scopes', sc); assert sc[0] == ['tree', True] and [x[0] for x in sc] == ['tree', 'bowtie', 'lib']
        n_tree = await pg.evaluate("() => document.querySelectorAll('.lpitem').length")
        await pg.click('[data-lpscope="lib"]'); await pg.wait_for_timeout(100)
        n_lib = await pg.evaluate("() => document.querySelectorAll('.lpitem').length")
        await pg.select_option('#lpCat', 'ami'); await pg.wait_for_timeout(100)
        cats = await pg.evaluate("() => [...new Set([...document.querySelectorAll('.lpitem')].map(b => libCat(b.dataset.lpkey)))]")
        await pg.fill('#lpQ', 'zzqqxx'); await pg.wait_for_timeout(100)
        none = await pg.evaluate("() => document.querySelectorAll('.lpitem').length")
        print('picker counts', n_tree, n_lib, cats, none); assert 0 < n_tree < n_lib and cats == ['ami'] and none == 0
        await pg.fill('#lpQ', ''); await pg.click('[data-lpscope="tree"]'); await pg.wait_for_timeout(100)
        await pg.click('.lpitem:not([disabled])'); await pg.wait_for_timeout(100)
        mid = await pg.evaluate(f"() => actionById(findNode('{nid}').node.actionId).links.map(l => [l.key, !!l.id, l.label])")
        await pg.screenshot(path=out('dtree_link_action.png'))
        await pg.click('[data-unlinkbar="1"]'); await pg.wait_for_timeout(100)
        after = await pg.evaluate(f"() => actionById(findNode('{nid}').node.actionId).links.length")
        print('action links', before, mid, after); assert len(mid) == before + 1 and mid[-1][1] and after == before
        # filter by barrier in View mode
        await pg.evaluate("() => { __dtree.setMode('view'); FLT.bar.add('edr_contain'); render(); renderPanel(); }")
        print('filter', await pg.evaluate("() => document.querySelector('.fltsum').textContent")); await pg.evaluate("() => { fltClear(); render(); }")
        # table shows linked barriers read-only
        await pg.evaluate("() => __dtree.setMode('table')")
        print('table column', await pg.evaluate("() => [document.querySelectorAll('#tbl td.c-links').length === D.actions.length, !document.querySelector('#tbl [data-tk=links]')]"))
        # the links survive save and reopen
        rt = await pg.evaluate("() => { const n = normalize(JSON.parse(JSON.stringify(D))); return [!!n.btLink, n.trees.every((t, i) => t.rootKey === D.trees[i].rootKey), n.actions.every((a, i) => a.links.length === D.actions[i].links.length)]; }")
        print('round trip', rt); assert all(rt), rt
        # a non-bowtie file is refused
        f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump({'format':'decision-trees', 'trees':[]}, f); f.close()
        await pg.evaluate("() => __dtree.setMode('edit')")
        await pg.set_input_files('#btFile', f.name); await pg.wait_for_timeout(200)
        print('refuse non-bowtie', await pg.evaluate("() => document.querySelector('#toast').textContent"))

        # The Bowtie page shows the response actions linked to a barrier and the trees that start from a consequence
        await bt.reload(); await bt.wait_for_timeout(500)
        bid = await bt.evaluate("() => { for (const r of [...D.threats, ...D.consequences]) for (const x of r.barriers) if (x.key === 'edr_contain') return x.id; }")
        await bt.evaluate(f"() => __bowtie.select('{bid}')"); await bt.wait_for_timeout(150)
        rows = await bt.evaluate("() => [...document.querySelectorAll('#panel .dtrow b')].map(e => e.textContent)")
        print('bowtie barrier panel', rows); assert any('EDR' in r for r in rows), rows
        await bt.screenshot(path=out('bowtie_dtree_section.png'))
        cid = await bt.evaluate("() => D.consequences.find(c => c.key === 'systems_encrypted').id")
        await bt.evaluate(f"() => __bowtie.select('{cid}')"); await bt.wait_for_timeout(150)
        crow = await bt.evaluate("() => [...document.querySelectorAll('#panel .dtrow b')].map(e => e.textContent)")
        print('bowtie consequence panel', crow); assert 'Ransomware: encryption in progress' in crow, crow
        # Open in Decision trees: the page opens in View mode, filtered to that barrier
        await bt.evaluate(f"() => __bowtie.select('{bid}')"); await bt.wait_for_timeout(150)
        await bt.click('a.dtopen'); await bt.wait_for_timeout(600)
        st = await bt.evaluate("() => [location.hash, mode, [...FLT.bar], tree().name, document.querySelector('.fltsum') && document.querySelector('.fltsum').textContent]")
        print('open from bowtie', st); assert st[0] == '#barrier=edr_contain' and st[1] == 'view' and st[2] == ['edr_contain'], st
        await bt.screenshot(path=out('dtree_from_bowtie.png'))
        await bt.goto(DTREE_URL + '#root=u_meters_bricked'); await bt.wait_for_timeout(500)
        print('open root', await bt.evaluate("() => tree().name"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
