import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import NO_FS_API, TABLETOP_URL, CHROME, ROOT, out, SAMPLE
import asyncio, json, subprocess
from playwright.async_api import async_playwright
# Tabletop planner AI: offline "Draft an exercise with AI" (copy and paste) and the AI edition's Ask Claude with a fake
# Claude runtime. Prompts carry the bowtie path and tree actions; answers are mapped by role, target, tree and track
# names and checked like an opened file; hostile and broken answers change nothing harmful; Undo works.
EVIL = '<img src=x onerror=__pwn("ai")>'
FAKE = """window.__prompts = []; window.__reply = '{}';
const caps = {sample: async (input, opts) => { window.__prompts.push(input); const t = window.__reply; if (opts && opts.onText) opts.onText({text:t, delta:t}); return {text:t, truncated:false}; },
  downloads:{save: async r => ({status:'saved'})}};
window.claude = {use: n => new Promise(r => setTimeout(() => r(caps[n] || null), 50))};"""
def answer(tag=''):
    return {"title": "Carrier outage " + tag, "type": "continuity", "length": "half", "purpose": "Test " + tag, "narrative": "Hot afternoon " + tag, "groundTruth": "SECRET-TRUTH " + tag,
        "objectives": [{"text": "Detect " + tag, "csf": "DE", "criteria": "c"}, {"text": "Recover", "csf": "XX", "criteria": ""}],
        "roles": [{"group": "Metering", "name": "Metering lead " + tag, "kind": "player"}, {"group": "IT", "name": "CISO", "kind": "boss"}],
        "targets": [{"name": "Reads", "rto": "4h", "mtd": "24h"}],
        "modules": [{"name": "Detection", "start": "T+0:00", "questions": ["Who calls whom? " + tag], "items": [
            {"kind": "inject", "at": "T+0:10", "title": "Collectors silent " + tag, "text": "t", "delivery": "nope", "audience": ["Metering lead " + tag, "Nobody"], "expected": "SECRET-EXPECTED", "objectives": [1, 9]},
            {"kind": "decision", "at": "T+0:30", "question": "Fail over?", "authority": "CISO", "tree": "mdms_contain", "factors": [{"target": "Reads", "which": "rto"}, {"target": "Ghost", "which": "rto"}],
             "options": [{"text": "Rotate", "actionKey": "rotate_integ", "leadsTo": "Track bad"}, {"text": "Wait", "actionKey": "no_such", "leadsTo": "Track ok"}]},
            {"kind": "branch", "at": "T+0:40", "title": "Fork", "when": {"type": "decision", "decision": "fail over?"},
             "tracks": [{"name": "Track bad", "items": [{"kind": "inject", "at": "T+0:50", "title": "Worse"}]}, {"name": "Track ok", "then": "end", "items": []}]}]}],
        "rto": {"stages": [{"name": "Restore", "steps": [{"text": "Reboot", "owner": "CISO"}], "gate": {"name": "G", "criteria": "ok", "approver": "CISO", "target": "Reads"}}],
                "ladders": [{"fn": "Remote disconnect", "rungs": [{"text": "Single", "wait": "7d"}]}]}}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        ctx = await b.new_context(viewport={'width':1400, 'height':950}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API + "window.__hits = []; window.__pwn = x => window.__hits.push(x);")
        pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(400)
        # ---- offline: prompt
        await pg.click('#bFile'); await pg.click('#bAI'); await pg.wait_for_timeout(150)
        await pg.fill('#aiDesc', 'Half day, cellular carrier outage'); await pg.click('#aiMake'); await pg.wait_for_timeout(100)
        pr = await pg.evaluate("document.querySelector('#aiPrompt').value")
        for s in ['cellular carrier outage', 'Top event: Unauthorized remote disconnect', '(in this exercise it fails)', 'tree "mdms_contain"', 'rotate_integ', '"kind":"branch"', 'T+0:20']: assert s in pr, s
        print('prompt', len(pr), 'chars')
        async def build(reply):
            await pg.fill('#aiReply', reply); await pg.click('#aiBuild'); await pg.wait_for_timeout(300)
            return await pg.evaluate("() => [document.querySelector('#modal').hidden, !document.querySelector('#aiErr').hidden ? document.querySelector('#aiErr').textContent : '']")
        before = await pg.evaluate("JSON.stringify(__tabletop.X)")
        for bad, want in [('no json here', 'no JSON'), ('{"modules": [oops]}', 'not valid JSON'), ('{"title":"x","modules":[]}', 'no modules')]:
            r = await build(bad); print('bad reply', r); assert r[0] is False and want in r[1], r
        assert await pg.evaluate("JSON.stringify(__tabletop.X)") == before
        r = await build('Here you go:\n```json\n' + json.dumps(answer(EVIL)) + '\n```'); print('build', r); assert r[0] is True, r
        st = await pg.evaluate("""() => { const X = __tabletop.X, m = X.modules[0], [i, d, br] = m.items; return {title:X.title, type:X.type, keepBowtie:!!X.bowtie && X.bowtie.template, keepTrees:X.trees.list.length,
            aud:i.audience.length, deliv:i.delivery, objs:i.objectives.length, auth:!!d.authority, tree:d.tree.key, node:!!d.tree.nodeId, factors:d.factors.length, optNode:d.options.map(o => !!o.nodeId),
            goTo:d.options.map(o => !!o.goTo), brDec:br.when.decision === d.id, tracks:br.tracks.map(t => t.items.length), csf:X.objectives.map(o => o.csf), kinds:X.roles.map(r => r.kind),
            gate:!!X.rto.stages[0].gate.approver && !!X.rto.stages[0].gate.target, owner:!!X.rto.stages[0].steps[0].owner, agenda:X.agenda.length}; }""")
        print('built', st)
        assert st['keepBowtie'] == 'ami_mdms_disconnect' and st['keepTrees'] == 3 and st['type'] == 'continuity' and st['deliv'] == 'verbal'
        assert st['aud'] == 1 and st['objs'] == 1 and st['auth'] and st['tree'] == 'mdms_contain' and st['node'] and st['factors'] == 1
        assert st['optNode'] == [True, False] and st['goTo'] == [True, True] and st['brDec'] and st['tracks'] == [1, 0]
        assert st['csf'] == ['DE', ''] and 'facilitator' in st['kinds'] and 'evaluator' in st['kinds'] and st['gate'] and st['owner'] and st['agenda'] > 3
        for s in ['setup', 'scenario', 'timeline', 'decisions', 'rto', 'outputs']: await pg.evaluate(f"__tabletop.setStep('{s}')")
        await pg.evaluate("__tabletop.setArea('present')"); await pg.evaluate("__tabletop.setArea('table')"); await pg.evaluate("__tabletop.setArea('plan')")
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100)
        assert (await pg.evaluate("__tabletop.X.title")).startswith('MDMS'); print('undo ok')
        # "change" mode sends the current plan; a round trip keeps the plan
        await pg.click('#bFile'); await pg.click('#bAI'); await pg.wait_for_timeout(150); await pg.check('#aiChange'); await pg.click('#aiMake'); await pg.wait_for_timeout(100)
        pr = await pg.evaluate("document.querySelector('#aiPrompt').value"); assert 'CURRENT EXERCISE' in pr and 'Three customers call' in pr
        same = await pg.evaluate("() => JSON.stringify(__tabletop.aiSimple(__tabletop.X))")
        r = await build(same); assert r[0] is True
        rt = await pg.evaluate("() => JSON.stringify(__tabletop.aiSimple(__tabletop.X))"); print('round trip identical', rt == same); assert rt == same
        await pg.keyboard.press('Control+z')
        await pg.screenshot(path=out('tabletop_ai.png'))
        print('offline HITS', await pg.evaluate("window.__hits"))
        assert await pg.evaluate("window.__hits") == []
        # ---- AI edition
        subprocess.run([sys.executable, str(ROOT / 'ai-edition' / 'build.py')], check=True, capture_output=True)
        src = (ROOT / 'tabletop.html').read_text(encoding='utf-8'); dist = (ROOT / 'ai-edition' / 'dist' / 'tabletop.html').read_text(encoding='utf-8')
        assert 'Content-Security-Policy' in src and 'claude.use' not in src and 'bAsk' not in src and 'Content-Security-Policy' not in dist
        pg2 = await ctx.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e))); await pg2.add_init_script(FAKE)
        await pg2.goto((ROOT / 'ai-edition' / 'dist' / 'tabletop.html').as_uri()); await pg2.wait_for_timeout(400)
        await pg2.click('#editSeg button[data-edit="1"]'); assert await pg2.is_visible('#bAsk')
        async def ask(mode, reply):
            await pg2.evaluate('r => { window.__reply = r; }', reply)
            if not await pg2.evaluate("document.getElementById('modal').hidden"): await pg2.click('#aiCancel')
            await pg2.click('#bAsk'); await pg2.wait_for_selector('#aiText'); await pg2.check(f'input[name=aiMode][value={mode}]')
            await pg2.fill('#aiText', 'Cellular outage exercise'); await pg2.click('#aiGo'); await pg2.wait_for_timeout(400)
            return await pg2.evaluate("() => [document.getElementById('modal').hidden, document.getElementById('aiStatus') ? document.getElementById('aiStatus').textContent : '']")
        r = await ask('new', 'not json'); print('AI bad', r); assert r[0] is False
        r = await ask('new', json.dumps(answer(EVIL))); print('AI new', r); assert r[0] is True
        n = await pg2.evaluate("() => [__tabletop.X.title, __tabletop.X.modules[0].items.length, __prompts.at(-1).length, __prompts.at(-1).includes('LINKED DECISION TREES')]"); print('AI applied', n)
        assert n[0].startswith('Carrier outage') and n[1] == 3 and n[2] < 200000 and n[3]
        r = await ask('extend', json.dumps(answer('v2'))); assert r[0] is True and 'CURRENT EXERCISE' in await pg2.evaluate("__prompts.at(-1)")
        await pg2.keyboard.press('Control+z'); await pg2.wait_for_timeout(100)
        await pg2.keyboard.press('?'); await pg2.wait_for_timeout(100); assert await pg2.is_visible('[data-help="claude"]'); await pg2.click('[data-help="claude"]'); await pg2.keyboard.press('Escape')
        print('AI edition HITS', await pg2.evaluate("window.__hits || []"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
