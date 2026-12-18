import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, APP_URL, DTREE_URL, CHROME, out, SAMPLE
import asyncio, json, subprocess, pathlib
from playwright.async_api import async_playwright
# End-to-end mode: standalone stays the default; turning end-to-end on adopts the open bowtie (and its matching trees);
# all three pages show one scenario with the bar; a different bowtie starts a new scenario or replaces this one's;
# the trees and the tabletop follow the scenario's bowtie; switching scenarios; scenario files; back to standalone
# leaves the standalone documents untouched; hosting shapes the exercise; the shared code copies are in step.
ROOT = pathlib.Path(__file__).resolve().parent.parent
async def settle(pg):
    # the page reloads or navigates a moment after the click (it lets a storage write land first), so let that start, then wait for the load
    await pg.wait_for_timeout(350); await pg.wait_for_load_state('load')
async def main():
    r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'sync_shared.py'), '--check'], capture_output=True, text=True)
    print('shared copies', r.stdout.strip()); assert r.returncode == 0, r.stdout
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1600, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # 1. standalone is the default: no bar, gray mode button, old storage keys
        for url in (APP_URL, DTREE_URL, TABLETOP_URL):
            await pg.goto(url); await pg.wait_for_timeout(250)
            s = await pg.evaluate("() => [RS.isOn(), document.getElementById('wsbar').hidden, document.getElementById('bWsMode').textContent.trim(), RS.key('bowtie'), RS.key('trees'), RS.key('tabletop')]")
            assert s == [False, True, 'Standalone', 'bowtie-studio.v1', 'decision-trees.v1', 'tabletop.v1'], s
        print('standalone default ok')
        # standalone documents: the MDMS bowtie + matching trees, and a tabletop about something else
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("""() => { const d = buildFromSpec(TEMPLATES.find(t => t.id === 'ami_mdms_disconnect')); localStorage.setItem('bowtie-studio.v1', JSON.stringify(d)); }"""); await pg.wait_for_timeout(250)  # Chromium on file:// can drop a localStorage write made right before navigating
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("""() => { const d = {title:'My trees', settings:defaultSettings(), actions:[], trees:[], cur:''}; __dtree.addTemplate(d, __dtree.TEMPLATES.find(t => t.id === 'mdms_contain'));
            d.btLink = bowtieSnapshot(JSON.parse(localStorage.getItem('bowtie-studio.v1'))); localStorage.setItem('decision-trees.v1', JSON.stringify(d)); }"""); await pg.wait_for_timeout(250)
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("""() => { const x = __tabletop.X; x.title = 'Old standalone exercise'; x.bowtie.topEvent = 'Something else entirely'; localStorage.setItem('tabletop.v1', JSON.stringify(x)); }"""); await pg.wait_for_timeout(250)
        legacy = await pg.evaluate("() => ['bowtie-studio.v1', 'decision-trees.v1', 'tabletop.v1'].map(k => localStorage.getItem(k))")
        # 2. turn end-to-end on from the tabletop page: the mode dialog, then adoption
        await pg.click('#bWsMode'); await pg.wait_for_timeout(100)
        assert 'End-to-end or standalone?' in await pg.text_content('#mTitle')
        await pg.click('#mFoot [data-wsb="2"]'); await settle(pg); await pg.wait_for_timeout(400)
        st = await pg.evaluate("""() => { const w = RS.active(), X = __tabletop.X; return [RS.isOn(), w.name, X.title, X.bowtie.topEvent, !!X.trees, document.getElementById('wsbar').hidden, document.querySelector('#wsbar .wsstep.on').textContent,
            !!localStorage.getItem('riskstudio.ws.' + w.id + '.trees')]; }""")
        print('adopted', st)
        assert st[0] and st[1] == 'MDMS compromise leads to bulk remote disconnects' and st[2] != 'Old standalone exercise' and st[3].startswith('Unauthorized remote disconnect') and st[4] and not st[5] and 'Tabletop' in st[6] and st[7], st
        # the adopted trees were the standalone ones (they link the same bowtie); the tabletop was rebuilt because it was about something else
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        t = await pg.evaluate("() => [D.title, D.trees.map(t => t.key), D.btLink.title, !!document.querySelector('#panel .wsnote, aside .wsnote'), document.querySelectorAll('[data-act=\"bt-store\"]').length]")
        print('trees', t); assert t[0] == 'My trees' and t[1] == ['mdms_contain'] and t[2].startswith('MDMS') and t[4] == 0, t
        # 3. bowtie page: a different template asks; "Start a new scenario" makes a second one with the set's trees and exercise
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const t = TEMPLATES.find(t => t.id === 'ransomware'); loadDiagram(buildFromSpec(Object.assign({}, t)), t.id); }"); await pg.wait_for_timeout(100)
        assert 'Start a new scenario?' in await pg.text_content('#mTitle')
        await pg.click('#e2eNew'); await pg.wait_for_timeout(700)
        sc = await pg.evaluate("() => [RS.list().length, RS.active().seed, D.title, document.querySelector('#wsSel').selectedOptions[0].textContent]")
        print('new scenario', sc); assert sc == [2, 'ransomware', 'Ransomware attack on corporate IT', 'Ransomware attack on corporate IT'], sc
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        t2 = await pg.evaluate("() => [D.trees.map(t => t.key), D.btLink.title]"); print('set trees', t2); assert t2 == [['ransomware', 'priv'], 'Ransomware attack on corporate IT'], t2
        # a tree change on the trees page reaches the tabletop
        await pg.evaluate("() => { mutate(() => { D.trees[0].name = 'Renamed ransomware tree'; }); }")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        x = await pg.evaluate("() => { const X = __tabletop.X; return [X.title, X.trees.list.map(t => t.name), X.objectives.length, X.modules.length, X.rto.stages.length]; }")
        print('set exercise', x); assert x[0] == 'Ransomware in corporate IT' and 'Renamed ransomware tree' in x[1] and x[2] >= 6 and x[3] == 3 and x[4] >= 3, x
        # the tabletop's link buttons are replaced by the scenario note
        await pg.evaluate("__tabletop.setStep('scenario')")
        assert await pg.locator('[data-act="bt-store"]').count() == 0 and await pg.locator('.wsnote').count() >= 1
        # 4. replace: the same scenario, a new bowtie; the tabletop follows on its next load
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { const t = TEMPLATES.find(t => t.id === 'bec'); loadDiagram(buildFromSpec(Object.assign({}, t)), t.id); }"); await pg.wait_for_timeout(100)
        await pg.click('#e2eReplace'); await pg.wait_for_timeout(200)
        assert await pg.evaluate("() => [RS.list().length, D.title]") == [2, 'Business email compromise & payment fraud']
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        lab = await pg.evaluate("() => __tabletop.X.bowtie.label"); print('tabletop follows', lab); assert lab.startswith('Business email'), lab
        # undo the replacement on the bowtie page puts the ransomware bowtie back in this scenario
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        # 5. switching scenarios: all pages follow
        first = await pg.evaluate("() => RS.list().find(w => w.seed !== 'ransomware').id")
        await pg.select_option('#wsSel', first); await settle(pg); await pg.wait_for_timeout(300)
        assert (await pg.evaluate("() => D.title")).startswith('MDMS'), 'switch'
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
        assert (await pg.evaluate("() => __tabletop.X.bowtie.label")).startswith('MDMS')
        # 6. scenario file: save, then open it on the trees page as a new scenario
        await pg.click('#wsMore'); await pg.wait_for_timeout(80)
        async with pg.expect_download() as dl:
            await pg.click('[data-ws="save"]')
        d = await dl.value; path = out('e2e.scenario.json'); await d.save_as(path)
        bundle = json.load(open(path)); print('scenario file', d.suggested_filename, sorted(bundle)); assert bundle['format'] == 'risk-studio-scenario' and bundle['bowtie'] and bundle['trees'] and bundle['tabletop']
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(200)
        bundle['name'] = 'Imported copy'
        await pg.evaluate("t => openText(t, 'x.scenario.json')", json.dumps(bundle)); await settle(pg); await pg.wait_for_timeout(300)
        imp = await pg.evaluate("() => [RS.list().length, RS.active().name, D.btLink.title]"); print('imported', imp); assert imp[0] == 3 and imp[1] == 'Imported copy', imp
        # damaged scenario files are refused and change nothing
        bad = await pg.evaluate("""() => [RS.importBundle({format:'risk-studio-scenario', bowtie:{threats:'x'}}), RS.importBundle({format:'risk-studio-scenario'}), RS.importBundle({format:'risk-studio-scenario', bowtie:{threats:[], consequences:[]}, trees:[1]}), RS.list().length]""")
        print('bad files', bad); assert all(isinstance(m, str) and m for m in bad[:3]) and bad[3] == 3, bad
        # 7. delete the imported scenario
        await pg.click('#wsMore'); await pg.click('[data-ws="delete"]'); await pg.wait_for_timeout(80)
        await pg.click('#mFoot [data-wsb="2"]'); await settle(pg); await pg.wait_for_timeout(300)
        assert await pg.evaluate("() => RS.list().length") == 2
        # 8. back to standalone: the standalone documents are exactly as they were
        await pg.click('#wsMore'); await pg.click('[data-ws="off"]'); await settle(pg); await pg.wait_for_timeout(300)
        now = await pg.evaluate("() => ['bowtie-studio.v1', 'decision-trees.v1', 'tabletop.v1'].map(k => localStorage.getItem(k))")
        assert await pg.evaluate("() => [RS.isOn(), document.getElementById('wsbar').hidden]") == [False, True]
        assert now == legacy, ['standalone documents changed', [i for i in range(3) if now[i] != legacy[i]], [(len(now[i] or ''), len(legacy[i] or '')) for i in range(3)]]
        print('standalone documents untouched')
        # 9. hosting shapes the exercise: a vendor-hosted head-end adds the vendor inject, decision and gate
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("""() => { localStorage.setItem('riskstudio.mode', 'e2e'); const t = TEMPLATES.find(t => t.id === 'ami_hes');
            const d = buildFromSpec(Object.assign({}, t, {hosting:{hes:'vendor_aws', mdms:'corp_azure', oms:'onprem_ot'}})); RS.create('Vendor-hosted HES', {bowtie:d}, 'ami_hes'); }""")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        hv = await pg.evaluate("""() => { const X = __tabletop.X, its = X.modules.flatMap(m => m.items); return [X.bowtie.hosting.hes, its.some(i => /confirms an incident on its side/.test(i.title || '')), its.some(i => /cut the connection to the vendor/.test(i.question || '')),
            X.rto.stages.some(s => s.gate.name === 'Vendor attestation'), X.roles.some(r => r.name === 'Vendor and contract manager'), /vendor's AWS cloud/.test(X.scope.apps)]; }""")
        print('vendor hosting', hv); assert hv == ['vendor_aws', True, True, True, True, True], hv
        # and on premises it does not
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("""() => { const t = TEMPLATES.find(t => t.id === 'ami_hes'); const d = buildFromSpec(Object.assign({}, t, {hosting:{hes:'onprem', mdms:'onprem', oms:'onprem_ot'}})); RS.create('On-prem HES', {bowtie:d}, 'ami_hes'); }""")
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        ho = await pg.evaluate("""() => { const X = __tabletop.X, its = X.modules.flatMap(m => m.items); return [its.some(i => /confirms an incident on its side/.test(i.title || '')), X.rto.stages.some(s => s.gate.name === 'Vendor attestation'), its.some(i => /Shared infrastructure on premises/.test(i.title || ''))]; }""")
        print('on-prem hosting', ho); assert ho == [False, False, True], ho
        # 10. a bowtie with no set gets a draft built from it, with trees chosen by root key
        await pg.goto(APP_URL); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { const t = TEMPLATES.find(t => t.id === 'pii'); RS.create('Customer data', {bowtie:buildFromSpec(Object.assign({}, t))}, 'pii'); }")
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(300)
        dt = await pg.evaluate("() => D.trees.map(t => t.key)"); print('trees by root key', dt); assert 'pii' in dt, dt
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        dr = await pg.evaluate("""() => { const X = __tabletop.X; const its = X.modules.flatMap(m => m.items); return [X.title, its.filter(i => i.kind === 'inject').length, its.filter(i => i.kind === 'decision' && i.tree.key).length, X.path.threats.length, X.rto.stages.length]; }""")
        print('draft', dr); assert dr[1] >= 4 and dr[2] >= 1 and dr[3] >= 1 and dr[4] >= 3, dr
        # 11. #start=<set> on the Bowtie page starts a set (utility templates go through the builder)
        await pg.goto(APP_URL + '#start=gm_dr'); await pg.wait_for_timeout(400)
        assert 'Guided builder' in await pg.text_content('#mTitle')
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        s = await pg.evaluate("() => [RS.active().seed, RS.active().name]"); print('start link', s); assert s[0] == 'gm_dr', s
        # the bar on a narrow window, for a look
        await pg.set_viewport_size({'width':1280, 'height':800}); await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        await pg.screenshot(path=out('e2e_bar.png'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
