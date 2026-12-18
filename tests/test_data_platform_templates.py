import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
# Enterprise data platform templates: every library key and system exists, every template builds (default and vendor hosting),
# the category shows up in the builder and library, and the README catalog is current.
import asyncio, subprocess, pathlib
from playwright.async_api import async_playwright
CHECK = r"""() => {
  const o = {missing:[], tpl:[], notes:[]};
  const has = k => LIB.threats[k]||LIB.prev[k]||LIB.mit[k]||LIB.cons[k]||LIB.esc[k];
  if (!DP_TEMPLATES.length) o.missing.push('no templates');
  for (const t of DP_TEMPLATES) {
    for (const k of [...t.threats.flatMap(x=>[x[0],...x[1]]), ...t.cons.flatMap(x=>[x[0],...x[1]]), ...Object.entries(t.esc).flatMap(([k,v])=>[k,...v])]) if (!has(k)) o.missing.push(t.id+':'+k);
    for (const s of Object.keys(t.systems)) if (!SYS[s]) o.missing.push(t.id+':sys:'+s);
    for (const h of ['corp_azure','vendor_aws','onprem']) {
      const spec = TEMPLATES.find(x=>x.id===t.id);
      const d = buildFromSpec(Object.assign({}, spec, {hosting:{edp:h}}));
      if (d.threats.length < 4 || d.consequences.length < 3) o.missing.push(t.id+' thin for '+h);
      const own = new Set([...Object.values(DP.threats), ...Object.values(DP.cons)].map(v=>v[0]));  // hosting-added rows may be uncategorized
      if ([...d.threats, ...d.consequences].some(x=>own.has(x.label) && !x.cat)) o.missing.push(t.id+' uncategorized');
    }
    o.tpl.push(t.id);
  }
  for (const g of ['threats','cons']) for (const [k,v] of Object.entries(DP[g])) for (const r of v[v.length-1]) if (!has(r)) o.missing.push(k+'->'+r);
  for (const g of Object.keys(DP)) for (const k of Object.keys(DP[g])) if (domainOf(k) !== 'dataplat') o.missing.push('domain '+k);
  o.doms = Object.values(DOMAINS);
  return o;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(viewport={'width':1600,'height':1000}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(500)
        r = await pg.evaluate(CHECK); print(r['tpl'], 'missing', r['missing'])
        assert not r['missing'] and 'Enterprise Data Platform' in r['doms'], r
        await pg.evaluate("() => openBuilder('dp_ransomware')"); await pg.wait_for_timeout(300)
        assert await pg.evaluate("() => document.querySelector('#wDom').value") == 'dataplat'
        print('builder scenarios', await pg.evaluate("() => [...document.querySelectorAll('#wScen option')].map(o=>o.textContent).length"))
        await pg.evaluate("() => closeModal()")
        await pg.select_option('#libDom', 'dataplat'); await pg.wait_for_timeout(200)
        n = await pg.evaluate("() => document.querySelectorAll('.lib [data-lib]').length"); print('library items', n); assert n > 20
        print('errors', errs); assert not errs; await b.close()
    # README catalog matches the app
    root = pathlib.Path(__file__).resolve().parent.parent
    readme = (root/'README.md').read_text()
    gen = subprocess.run([sys.executable, str(root/'tools'/'gen_catalog.py')], capture_output=True, text=True, check=True).stdout.strip()
    assert gen in readme, 'README catalog is stale: run python tools/gen_catalog.py --write'; print('README catalog current')
asyncio.run(main())
