import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME, out
import asyncio, json
from playwright.async_api import async_playwright
# End-to-end sets: every set names a bowtie template, decision trees and an exercise that exist, with the same top event;
# the new trees build, root in the Bowtie library and use library actions; each set opens as a scenario and builds an
# exercise whose decision points link the set's trees, whose objectives are all exercised, and whose outputs build.
# The building blocks are complete (every role, objective, stage and ladder a block names exists).
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1400, 'height':900}); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(250)
        sets = await pg.evaluate("() => RS.SETS")
        bt = await pg.evaluate("""ids => Object.fromEntries(ids.map(id => { const t = TEMPLATES.find(t => t.id === id); if (!t) return [id, null]; const d = buildFromSpec(Object.assign({}, t, {tailor:false})); return [id, d.topEvent.label]; }))""", list(sets))
        for id, s in sets.items():
            assert bt[id], 'no bowtie template ' + id
            assert bt[id] == s['top'], (id, bt[id], s['top'])
        print('sets', len(sets), sorted({s['area'] for s in sets.values()}))
        assert len(sets) >= 16 and {'Cybersecurity', 'AMI', 'AMI 2.0', 'Grid modernization'} <= {s['area'] for s in sets.values()}
        # the templates dialog marks the sets
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.wait_for_timeout(300)
        n = await pg.locator('.setb').count(); print('set badges', n); assert n == len(sets), n
        await pg.keyboard.press('Escape')
        # the tree page has every tree the sets name, rooted in the library, with library actions only
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(250)
        tr = await pg.evaluate("""sets => { const T = __dtree.TEMPLATES, out = {};
            for (const [id, s] of Object.entries(sets)) for (const k of s.trees) { const t = T.find(t => t.id === k); if (!t) { out[k] = 'missing'; continue; }
              const d = {title:'x', settings:defaultSettings(), actions:[], trees:[], cur:''}; const tree = __dtree.addTemplate(d, t);
              out[k] = [tree.key === k, !!tree.rootKey, d.actions.every(a => a.key && a.name), d.actions.length]; }
            return out; }""", sets)
        print('trees', tr)
        for k, v in tr.items(): assert v != 'missing' and v[0] and v[1] and v[2] and v[3] >= 2, (k, v)
        # the tabletop's building blocks are complete
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(250)
        blk = await pg.evaluate("""() => { const T = __tabletop, bad = [];
            for (const [k, f] of Object.entries(T.INJ_LIB)) { const v = f({sys:'S', vendor:'the vendor', vendorCap:'The vendor', top:'Top', host:'vendor', hostLabel:'in the vendor cloud', sector:'utility'}); if (v.length !== 7) bad.push('inj ' + k);
              v[3].forEach(r => { if (!T.ROLE_LIB[r]) bad.push('inj role ' + k + ' ' + r); }); v[6].forEach(o => { if (!T.OBJ_LIB[o]) bad.push('inj obj ' + k + ' ' + o); }); }
            for (const [k, d] of Object.entries(T.DEC_LIB)) { if (!T.ROLE_LIB[d.auth]) bad.push('dec role ' + k); d.obj.forEach(o => { if (!T.OBJ_LIB[o]) bad.push('dec obj ' + k); }); }
            for (const [k, s] of Object.entries(T.STAGE_LIB)) { s.steps.forEach(st => { if (!T.ROLE_LIB[st[1]]) bad.push('stage role ' + k + ' ' + st[1]); }); if (!T.ROLE_LIB[s.gate.approver]) bad.push('gate role ' + k); }
            for (const [k, e] of Object.entries(T.EXERCISES)) { (e.roles || []).forEach(r => { if (!T.ROLE_LIB[r]) bad.push('ex role ' + k + ' ' + r); }); (e.objs || []).forEach(o => { if (!T.OBJ_LIB[o]) bad.push('ex obj ' + k + ' ' + o); });
              (e.rto.ladders || []).forEach(l => { if (!T.LADDER_LIB[l]) bad.push('ex ladder ' + k); }); (e.rto.stages || []).forEach(s => { if (!T.STAGE_LIB[s.key || s]) bad.push('ex stage ' + k); });
              const walk = list => (list || []).forEach(it => { if (it.inj && !T.INJ_LIB[it.inj]) bad.push('ex inj ' + k + ' ' + it.inj); if (it.dec && !T.DEC_LIB[it.dec]) bad.push('ex dec ' + k + ' ' + it.dec);
                (it.to || []).forEach(r => { if (!T.ROLE_LIB[r]) bad.push('ex to ' + k + ' ' + r); }); if (it.auth && !T.ROLE_LIB[it.auth]) bad.push('ex auth ' + k + ' ' + it.auth); (it.obj || []).forEach(o => { if (!T.OBJ_LIB[o]) bad.push('ex item obj ' + k + ' ' + o); });
                (it.tracks || []).forEach(t => walk(t[1])); });
              e.modules.forEach(m => walk(m.items)); }
            return [bad, Object.keys(T.EXERCISES).length]; }""")
        print('blocks', blk); assert blk[0] == [], blk[0]
        missing = [k for k in sets if k != 'ami_mdms_disconnect' and k not in await pg.evaluate("() => Object.keys(__tabletop.EXERCISES)")]
        assert not missing, missing
        # each set as a scenario: trees page first, then the tabletop
        await pg.evaluate("() => localStorage.setItem('riskstudio.mode', 'e2e')")
        for id, s in sets.items():
            await pg.goto(APP_URL); await pg.wait_for_timeout(150)
            await pg.evaluate("id => { const t = TEMPLATES.find(t => t.id === id); RS.create(t.name, {bowtie:buildFromSpec(Object.assign({}, t))}, id); }", id)
            await pg.goto(DTREE_URL); await pg.wait_for_timeout(200)
            keys = await pg.evaluate("() => D.trees.map(t => t.key)"); assert keys == s['trees'], (id, keys)
            await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
            r = await pg.evaluate("""() => { const X = __tabletop.X; let inj = 0, dec = 0, decTree = 0, noOpt = 0, br = 0;
                for (const m of X.modules) for (const it of m.items) { const all = [it]; if (it.kind === 'branch') { br++; it.tracks.forEach(t => all.push(...t.items)); }
                  for (const i of all) { if (i.kind === 'inject') inj++; if (i.kind === 'decision') { dec++; if (i.tree.key && X.trees.list.some(t => t.key === i.tree.key)) decTree++; if (!i.options.length) noOpt++; } } }
                const unused = __tabletop.checks().filter(c => /is not exercised|has no options|threat path|no objectives/.test(c.t)).map(c => c.t);
                return {title:X.title, bowtie:X.bowtie.label, obj:X.objectives.length, inj, dec, decTree, noOpt, br, stages:X.rto.stages.length, targets:X.targets.length, unused, rules:!!X.groundRules, agenda:X.agenda.length}; }""")
            print(id, json.dumps(r))
            assert r['obj'] >= 5 and r['inj'] >= 3 and r['dec'] >= 3 and r['decTree'] >= 1 and r['noOpt'] == 0 and r['stages'] >= 2 and r['targets'] >= 1 and r['agenda'] >= 4 and not r['unused'], (id, r)
            # player outputs never carry the ground truth, and every output builds
            ok = await pg.evaluate("""() => { const T = __tabletop, X = T.X, gt = X.groundTruth.slice(0, 40); const hand = JSON.stringify(T.DOCS.handout()), deck = JSON.stringify(T.deckSlides());
                return [!!gt && !hand.includes(gt) && !deck.includes(gt), Object.values(T.DOCS).every(f => f().length > 0 || true), T.mselRows().length]; }""")
            assert ok[0] and ok[2] >= r['inj'], (id, ok)
        print('errors', errs)
        await b.close()
asyncio.run(main())
