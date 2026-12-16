import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *
import asyncio, json
from playwright.async_api import async_playwright
# Experimental "Draft with AI" (copy and paste): prompt, reply parsing, building, and hostile replies on both pages.
EVIL = '<img src=x onerror=__pwn("ai")>'
async def open_ai(pg, desc):
    await pg.click('#bFile'); await pg.click('#bAI'); await pg.wait_for_timeout(150)
    await pg.fill('#aiDesc', desc); await pg.click('#aiMake'); await pg.wait_for_timeout(100)
    return await pg.evaluate("() => document.querySelector('#aiPrompt').value")
async def build(pg, reply):
    await pg.fill('#aiReply', reply); await pg.click('#aiBuild'); await pg.wait_for_timeout(400)
    return await pg.evaluate("() => [document.querySelector('#modal').hidden, document.querySelector('#aiErr') && !document.querySelector('#aiErr').hidden ? document.querySelector('#aiErr').textContent : '']")
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        ctx = await b.new_context(viewport={'width':1400, 'height':950}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API + "window.__hits = []; window.__pwn = x => window.__hits.push(x);")
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        # ---- bowtie: new diagram
        await pg.goto(APP_URL); await pg.wait_for_timeout(500)
        pr = await open_ai(pg, 'Cellular backhaul outage for AMI collectors')
        for s in ['Cellular backhaul outage', '"format":"bowtie-studio"', 'almost_certain', 'third_party', 'Software / automation']: assert s in pr, s
        r = await build(pg, 'I cannot help with that.'); print('no json', r); assert r[0] is False and 'no JSON' in r[1]
        r = await build(pg, '```json\n{"threats": [ oops ]}\n```'); print('bad json', r); assert r[0] is False and 'not valid JSON' in r[1]
        r = await build(pg, json.dumps({"format":"decision-trees", "trees":[]})); print('wrong format', r); assert r[0] is False and 'not a bowtie' in r[1]
        title0 = await pg.evaluate("() => D.title")
        reply = {"title":"T " + EVIL, "hazard":{"label":EVIL}, "topEvent":{"label":"Top"}, "__proto__":{"polluted":1},
                 "threats":[{"id":'"><svg onload=__pwn(1)>', "label":"Th " + EVIL, "likelihood":"bogus", "cat":"people", "barriers":[{"label":"B " + EVIL, "eff":"effective", "type":"Hardware", "desc":"[x](javascript:__pwn(2))", "escalations":[{"label":"E", "barriers":[{"label":"EB"}]}]}] * 3}] * 60,
                 "consequences":[{"label":"C", "severity":"high", "barriers":[{"label":"M"}] * 50}]}
        r = await build(pg, 'Sure!\n```json\n' + json.dumps(reply) + '\n```\nHope it helps')
        info = await pg.evaluate("() => [D.title, D.threats.length, D.threats[0].likelihood, D.consequences[0].barriers.length, D.threats[0].barriers[0].escalations.length, ({}).polluted === undefined, /^[A-Za-z0-9]/.test(D.threats[0].id)]")
        print('built', r, info); assert r[0] is True and info[1] == 40 and info[2] == '' and info[3] == 30 and info[4] == 1 and info[5] and info[6]
        await pg.evaluate("() => { setMode('view'); select(D.threats[0].barriers[0].id); }"); await pg.wait_for_timeout(200)
        await pg.evaluate("() => { setMode('table'); }"); await pg.wait_for_timeout(200)
        hits = await pg.evaluate("() => window.__hits.length"); print('hostile hits', hits); assert hits == 0
        await pg.evaluate("() => setMode('edit')"); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(300)
        assert await pg.evaluate("() => D.title") == title0
        # ---- bowtie: improve keeps settings and ratings
        await pg.evaluate("() => { mutate(() => { D.settings.theme = 'dark'; D.threats[0].barriers[0].eff = 'weak'; }); }")
        await pg.click('#bFile'); await pg.click('#bAI'); await pg.wait_for_timeout(150)
        await pg.check('input[name=aiMode][value=improve]'); await pg.fill('#aiDesc', 'Tighten it up'); await pg.click('#aiMake'); await pg.wait_for_timeout(100)
        pr = await pg.evaluate("() => document.querySelector('#aiPrompt').value"); assert 'improve an existing bowtie' in pr and '"eff":"weak"' in pr
        cur = await pg.evaluate("() => ({title:D.title, hazard:{label:D.hazard.label}, topEvent:{label:D.topEvent.label}, threats:D.threats.slice(0, 2).map(aiTrimRow), consequences:D.consequences.map(aiTrimRow)})")
        r = await build(pg, json.dumps(cur)); info = await pg.evaluate("() => [D.settings.theme, D.threats.length, D.threats[0].barriers[0].eff]")
        print('improve', r, info); assert r[0] and info == ['dark', 2, 'weak']
        # ---- decision trees
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(500)
        n0 = await pg.evaluate("() => [D.trees.length, D.actions.length]")
        pr = await open_ai(pg, 'Tamper alarms after a firmware push')
        for s in ['Tamper alarms after a firmware push', 'fw_halt:', 'investigate | notify', 'exec_reg']: assert s in pr, s
        r = await build(pg, json.dumps({"name":"x"})); print('no node', r); assert r[0] is False and 'no "node"' in r[1]
        deep = {"type":"outcome", "label":"deep"}
        for i in range(60): deep = {"type":"decision", "label":"d", "children":[deep]}
        tree = {"name":"N " + EVIL, "root":"Systems encrypted, operations disrupted", "node":{"type":"trigger", "label":EVIL, "children":[
            {"type":"action", "actionKey":"fw_halt", "children":[{"type":"decision", "label":"Q " + EVIL, "children":[
                {"type":"action", "answer":"Yes " + EVIL, "action":{"name":"A " + EVIL, "phase":"nonsense", "disruption":"9", "desc":"[x](javascript:__pwn(3))"}, "children":[{"type":"outcome", "label":"O"}]},
                {"type":"action", "answer":"No", "actionKey":"__proto__", "action":{"name":"A " + EVIL}}, deep]}]}]}}
        r = await build(pg, '```\n' + json.dumps(tree) + '\n```')
        info = await pg.evaluate("() => { const t = tree(); let n = 0; walkNodes(t.node, () => n++); const a = D.actions.find(x => x.name.startsWith('A <img')); return [D.trees.length, t.rootKey, n < 60, a && a.phase, a && a.disruption, D.actions.filter(x => x.key === 'fw_halt').length]; }")
        print('dtree built', r, n0, info); assert r[0] and info[0] == n0[0] + 1 and info[1] == 'systems_encrypted' and info[2] and info[3] == 'contain' and info[4] == '' and info[5] == 1
        for m in ['view', 'table', 'edit']:
            await pg.evaluate(f"() => __dtree.setMode('{m}')"); await pg.wait_for_timeout(150)
        await pg.evaluate("() => { let ids = []; walkNodes(tree().node, n => ids.push(n.id)); ids.slice(0, 8).forEach(id => __dtree.select(id)); }"); await pg.wait_for_timeout(150)
        hits = await pg.evaluate("() => window.__hits.length"); print('dtree hostile hits', hits); assert hits == 0
        await pg.keyboard.press('Escape'); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(300)
        assert await pg.evaluate("() => D.trees.length") == n0[0]
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
