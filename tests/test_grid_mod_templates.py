import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
# Grid modernization templates: every referenced library key and system exists, every template builds with default hosting.
import asyncio
from playwright.async_api import async_playwright
CHECK = r"""() => {
    const out = {missing:[], tpl:[]};
    const has = k => LIB.threats[k]||LIB.prev[k]||LIB.mit[k]||LIB.cons[k]||LIB.esc[k];
    for (const t of GM_TEMPLATES) {
      const keys=[...t.threats.flatMap(x=>[x[0],...x[1]]), ...t.cons.flatMap(x=>[x[0],...x[1]]), ...Object.entries(t.esc).flatMap(([k,v])=>[k,...v])];
      for (const k of keys) if (!has(k)) out.missing.push(t.id+':'+k);
      for (const s of Object.keys(t.systems)) if (!SYS[s]) out.missing.push(t.id+':sys:'+s);
    }
    for (const g of ['threats','cons']) for (const [k,v] of Object.entries(GM[g])) for (const r of v[v.length-1]) if (!has(r)) out.missing.push(k+'->'+r);
    for (const s of SYSTEMS) for (const o of s.opts) if (!HOSTING_OPTS[o]) out.missing.push('opt '+o);
    for (const t of GM_TEMPLATES) {
      const spec = TEMPLATES.find(x=>x.id===t.id);
      let d = buildFromSpec(spec); const hosting = Object.fromEntries(Object.keys(spec.systems).map(s=>[s,SYS[s].def]));
      try { d = tailorToHosting(d, spec, hosting) || d; } catch(e){ out.missing.push('tailor '+t.id+' '+e.message); }
      fillDescriptions(d); tagApps(d, spec.id); tagCats(d);
      out.tpl.push({id:t.id, th:d.threats.map(x=>`${x.label} [${x.cat}|${x.likelihood}|${(x.apps||[]).join(',')}]`), co:d.consequences.map(x=>`${x.label} [${x.cat}|${x.severity}|${(x.apps||[]).join(',')}]`)});
    }
    return out;
  }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(500)
        r = await pg.evaluate(CHECK)
        for t in r['tpl']: print(t['id'], len(t['th']), 'threats', len(t['co']), 'consequences')
        print('missing', r['missing'])
        if r['missing']: errs.append('missing keys')
        print('errors', errs); await b.close()
asyncio.run(main())
