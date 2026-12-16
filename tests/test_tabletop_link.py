import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME, out, SAMPLE
import asyncio, json
from playwright.async_api import async_playwright
# Tabletop planner links: a bowtie and decision trees picked up from the other pages by stable key, snapshots,
# re-linking a newer copy keeps decision points connected, wrong file types are refused, recovery target timing.
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1400, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # The Bowtie page: open the baseline template so it sits in that page's browser storage
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        bt = await pg.evaluate("""() => { const d = buildFromSpec(TEMPLATES.find(t => t.id === 'ami_mdms_disconnect')); localStorage.setItem('bowtie-studio.v1', JSON.stringify(d)); return [d.title, d.threats.map(t => t.key)]; }""")
        print('bowtie', bt); assert 'u_mdms_account' in bt[1]
        # Decision trees: a fresh build of the three trees has new random node ids
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        dk = await pg.evaluate("""() => { const d = {title:'Fresh trees', settings:defaultSettings(), actions:[], trees:[], cur:''};
            for (const id of ['ami_disconnect', 'mdms_contain', 'mdms_reconnect']) __dtree.addTemplate(d, __dtree.TEMPLATES.find(t => t.id === id));
            localStorage.setItem('decision-trees.v1', JSON.stringify(d)); return d.trees.map(t => t.key); }""")
        print('trees', dk); assert dk == ['ami_disconnect', 'mdms_contain', 'mdms_reconnect']
        # stable tree keys: blank trees get a key, duplicates are made unique on load
        keys = await pg.evaluate("""() => { const raw = JSON.parse(localStorage.getItem('decision-trees.v1')); raw.trees.push(JSON.parse(JSON.stringify(raw.trees[0]))); raw.trees[1].key = '';
            const d = normalize(raw); return d.trees.map(t => t.key); }""")
        print('tree keys after normalize', keys); assert len(set(keys)) == len(keys) and all(keys), keys
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        before = await pg.evaluate("""() => { const X = __tabletop.X, r = []; for (const m of X.modules) for (const it of m.items) if (it.kind === 'decision') r.push([it.id, it.tree.key, it.tree.nodeId, it.options.map(o => o.nodeId)]); return r; }""")
        # link the bowtie open on the Bowtie page: the play states and threat path are kept by key
        await pg.evaluate("__tabletop.setStep('scenario')"); await pg.click('[data-act="bt-store"]'); await pg.wait_for_timeout(150)
        s = await pg.evaluate("() => [__tabletop.X.bowtie.label, __tabletop.X.path.threats, Object.keys(__tabletop.X.play).length, document.querySelectorAll('[data-play]').length]")
        print('bowtie linked', s); assert s[1] == ['k:u_mdms_account'] and s[2] == 6 and s[3] > 10, s
        # link the trees open in Decision trees: new node ids, links remapped by node label and action key
        await pg.evaluate("__tabletop.setStep('decisions')"); await pg.click('[data-act="dt-store"]'); await pg.wait_for_timeout(150)
        after = await pg.evaluate("""() => { const X = __tabletop.X, r = []; const T = k => X.trees.list.find(t => t.key === k), has = (t, id) => !!t && t.nodes.some(n => n.id === id);
            for (const m of X.modules) for (const it of m.items) if (it.kind === 'decision') r.push([it.id, it.tree.key, it.tree.nodeId && has(T(it.tree.key), it.tree.nodeId), it.options.map(o => !o.nodeId || has(T(it.tree.key), o.nodeId))]); return [X.trees.label, r]; }""")
        print('trees relinked', after[0])
        for (bid, bkey, bnode, bopts), (aid, akey, anode, aopts) in zip(before, after[1]):
            assert bid == aid and bkey == akey and (anode or not bnode) and all(aopts) and len(aopts) == len(bopts), (bid, anode, aopts)
        changed = await pg.evaluate("() => __tabletop.X.trees.list[0].nodes[0].id") != (await pg.evaluate("() => __tabletop.STARTERS[0].data.trees.list[0].nodes[0].id"))
        kept = await pg.evaluate("() => { let n = 0; for (const m of __tabletop.X.modules) for (const it of m.items) if (it.kind === 'decision') n += it.options.filter(o => o.nodeId).length; return n; }")
        print('node ids changed', changed, 'options still linked', kept); assert changed and kept >= 9
        # option to tree action: the excerpt and time warning use the linked action ratings
        warn = await pg.evaluate("() => __tabletop.checks().filter(c => /may pass/.test(c.t)).length"); print('time warnings', warn); assert warn >= 1
        # options from tree on a new decision point
        await pg.evaluate("__tabletop.setStep('timeline')"); await pg.click('[data-act="add-decision"][data-a="0"]'); await pg.wait_for_timeout(100)
        nd = await pg.evaluate("""() => { const X = __tabletop.X, it = X.modules[0].items.find(i => i.kind === 'decision' && !i.question); it.tree.key = 'mdms_contain'; __tabletop.doAct('opts-from-tree', 'modules.0.items.' + X.modules[0].items.indexOf(it)); return X.modules[0].items.find(i => i.id === it.id).options.map(o => [o.text, !!o.nodeId]); }""")
        print('options from tree', nd); assert len(nd) >= 2 and any(x[1] for x in nd), nd
        # wrong file types are refused in each place
        await pg.evaluate("__tabletop.setStep('scenario')")
        bad = await pg.evaluate("""() => { const before = JSON.stringify(__tabletop.X.bowtie); __tabletop.linkBowtie({format:'decision-trees', trees:[]}, 'x'); const a = JSON.stringify(__tabletop.X.bowtie) === before;
            const tb = JSON.stringify(__tabletop.X.trees); __tabletop.linkTrees({format:'bowtie-studio', threats:[]}, 'x'); const b = JSON.stringify(__tabletop.X.trees) === tb;
            __tabletop.linkTrees({trees:'nope'}, 'x'); __tabletop.linkBowtie([1, 2], 'x'); return [a, b, JSON.stringify(__tabletop.X.trees) === tb]; }""")
        print('wrong types refused', bad); assert bad == [True, True, True]
        # recovery targets: time left at a decision point, and the time branch names its target
        tl = await pg.evaluate("""() => { const X = __tabletop.X; const its = X.modules.flatMap(m => m.items); const d = its.find(i => i.kind === 'decision' && i.at === 'T+1:20'), br = its.find(i => i.kind === 'branch' && i.when.type === 'time');
            return [document.createElement('div') && __tabletop.X.targets.find(t => t.id === d.factors[0].target).name, br.when.target === X.targets.find(t => t.name === 'Customer reconnect').id]; }""")
        print('targets', tl); assert tl == ['MDMS service', True]
        await pg.evaluate("__tabletop.setStep('decisions')")
        pills = await pg.evaluate("() => [...document.querySelectorAll('.pill')].map(p => p.textContent).filter(t => /left|passed/.test(t))")
        print('pills', pills[:3]); assert any('MDMS service RTO 8h: 6h 40m left' in t for t in pills), pills
        # a branch option leads to a track
        go = await pg.evaluate("() => __tabletop.X.modules[1].items.find(i => i.kind === 'decision').options.map(o => !!o.goTo)"); print('goTo', go); assert all(go)
        # file opened in the wrong page is refused
        await pg.evaluate("__tabletop.setArea('plan')")
        path = out('tabletop_wrong.json'); open(path, 'w').write(json.dumps({'format':'bowtie-studio', 'threats':[]}))
        t0 = await pg.evaluate("__tabletop.X.title"); await pg.set_input_files('#file', path); await pg.wait_for_timeout(200)
        msg = await pg.evaluate("document.getElementById('toast').textContent"); print('open bowtie file', msg); assert await pg.evaluate("__tabletop.X.title") == t0 and 'bowtie' in msg
        await pg.screenshot(path=out('tabletop_link.png'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
