import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        r = await pg.evaluate("""() => {
          const out = {};
          const cnt = d => { let tot=0, empty=0, emp=[]; const f = (it)=>{tot++; if(!it.desc||it.desc.length<20){empty++; emp.push(it.label)}};
            f(d.hazard||{desc:'x'}); f(d.topEvent);
            for (const t of d.threats){f(t); for(const b of t.barriers){f(b); b.escalations.forEach(f)}}
            for (const c of d.consequences){f(c); for(const b of c.barriers){f(b); b.escalations.forEach(f)}}
            return [tot, empty, emp.slice(0,6)]; };
          for (const t of TEMPLATES) out[t.id] = cnt(buildFromSpec(t));
          out.__initial = cnt(D);
          return out; }""")
        for k,v in r.items(): print(k, v)
        print('errors', errs)
        await b.close()
asyncio.run(main())
