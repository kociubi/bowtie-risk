import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out, SAMPLE
import asyncio, json
from playwright.async_api import async_playwright
CNT = """d => { let tot=0, empty=0, emp=[]; const f = (it)=>{tot++; if(!it.desc||it.desc.length<20){empty++; emp.push(it.label)}};
            f(d.hazard); f(d.topEvent);
            const sb = b => { f(b); (b.escalations||[]).forEach(e=>{f(e); (e.barriers||[]).forEach(f)}) };
            for (const t of d.threats){f(t); t.barriers.forEach(sb)}
            for (const c of d.consequences){f(c); c.barriers.forEach(sb)}
            return [tot, empty, emp.slice(0,6)]; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(); await ctx.add_init_script(SAMPLE); pg = await ctx.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        r = await pg.evaluate("() => { const cnt = "+CNT+"; const out={}; for (const t of TEMPLATES) out[t.id]=cnt(buildFromSpec(t)); return out; }")
        for k,v in r.items(): print(k, v)
        # stale storage: strip all descs
        await pg.evaluate("""() => { const d = JSON.parse(JSON.stringify(D)); const z = o => { if (o && typeof o==='object') { if ('desc' in o) o.desc=''; Object.values(o).forEach(z); } }; z(d); localStorage.setItem('bowtie-studio.v1', JSON.stringify(d)); }""")
        await pg.reload()
        print('stale reload', await pg.evaluate("() => ("+CNT+")(D)"))
        await pg.evaluate("() => { __bowtie.setMode('view'); }")
        await pg.evaluate("() => { __bowtie.select(D.threats[0].barriers[0].id) }")
        await pg.screenshot(path=out('d1.png'))
        print(await pg.evaluate("() => D.threats[0].barriers[0].desc.slice(0,300)"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
