import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
# Every application or server system offers the same hosting list in the same order; only network, field-tool
# and hardware entries differ. Every template builds with every hosting choice for every system.
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        r = await pg.evaluate("""() => {
          const special = new Set(['nan', 'backhaul', 'field_tools', 'meter', 'griddev']), lists = new Set(), bad = [];
          for (const a of APPS) if (!special.has(a.id)) lists.add(JSON.stringify(appHostOpts(a.id)));
          let built = 0;
          for (const t of TEMPLATES.filter(t => t.systems)) for (const sys of Object.keys(t.systems)) for (const o of SYS[sys].opts) {
            const host = Object.fromEntries(Object.keys(t.systems).map(s => [s, SYS[s].def])); host[sys] = o;
            try { buildFromSpec(Object.assign({}, t, {hosting: host})); built++; } catch (e) { bad.push(t.id + ' ' + sys + ' ' + o + ': ' + e.message); }
          }
          return {lists: [...lists], built, bad};
        }""")
        print('distinct app hosting lists', r['lists']); print('built', r['built'], 'failures', r['bad'])
        if len(r['lists']) != 1: errs.append('hosting lists differ between apps')
        if r['bad']: errs.append('template build failures')
        print('errors', errs); await b.close()
asyncio.run(main())
