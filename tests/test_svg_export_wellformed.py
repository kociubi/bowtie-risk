import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page()
        msgs=[]; pg.on('console', lambda m: msgs.append(m.text)); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        await pg.evaluate("() => { localStorage.setItem('bowtie-studio.hosting', JSON.stringify({hes:'vendor_aws'})); D = buildFromSpec(TEMPLATES.find(t=>t.id==='ami_hes')); render(); }")
        r = await pg.evaluate("() => { const s = exportSVGString(); const doc = new DOMParser().parseFromString(s, 'image/svg+xml'); const e = doc.querySelector('parsererror'); const L = s.split(String.fromCharCode(10))[7]; return e ? L.slice(122300, 122420) : 'ok ' + s.length; }")
        print(r); print(msgs[-5:], errs)
        await b.close()
asyncio.run(main())
