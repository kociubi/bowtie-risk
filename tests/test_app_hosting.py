import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}, device_scale_factor=1.5)
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        await pg.evaluate("""() => { const t = Object.assign({}, TEMPLATES.find(t=>t.id==='ami_hes')); 
            localStorage.setItem('bowtie-studio.hosting', JSON.stringify({hes:'vendor_aws', mdms:'corp_azure'})); D = buildFromSpec(t); render(); __bowtie.select(null); fit(); }""")
        print('hosting', await pg.evaluate("() => JSON.stringify(D.hosting)"))
        print('strip gone', not await pg.evaluate("() => document.querySelector('#vp').textContent.includes('Systems & hosting assumed')"))
        print('key text', await pg.evaluate("() => [...document.querySelectorAll('#vp text')].map(t=>t.textContent).filter(t=>/Head End System|hosted|dashed/.test(t))"))
        print('dashed chips', await pg.evaluate("() => document.querySelectorAll('#vp rect[stroke-dasharray=\"2.4 1.6\"]').length"))
        await pg.screenshot(path=out('h1.png'))
        # change hosting in panel
        await pg.click('details[data-sec=myapps] > summary')
        await pg.select_option('select[data-host=hes]', 'onprem'); await pg.wait_for_timeout(150)
        print('after change', await pg.evaluate("() => [D.hosting.hes, document.querySelectorAll('#vp rect[stroke-dasharray=\"2.4 1.6\"]').length]"))
        await pg.select_option('select[data-host=hes]', 'vendor_aws'); await pg.wait_for_timeout(150)
        # filter
        await pg.evaluate("() => { __bowtie.setMode('view'); __bowtie.select(null); }")
        await pg.click('details.filters summary')
        await pg.click('[data-flt=host][data-v=vendor_aws]'); await pg.wait_for_timeout(300)
        print('host filter', await pg.inner_text('.fltsum'))
        await pg.screenshot(path=out('h2.png'))
        # zoom on a chip
        await pg.evaluate("() => { __bowtie.setMode('edit'); fltClear(); render(); }")
        print('errors', errs)
        await b.close()
asyncio.run(main())
