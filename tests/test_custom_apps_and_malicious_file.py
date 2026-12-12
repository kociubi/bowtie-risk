import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, APP_URL, CHROME, out
import asyncio, json, tempfile
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1600,'height':1000}, accept_downloads=True); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script("window.__hits=[]; window.__pwn=(t)=>window.__hits.push(t);")
        await pg.goto(APP_URL)
        await pg.evaluate("() => __bowtie.select(D.threats[0].id)")
        await pg.click('details.addapp summary')
        await pg.fill('#appCode', 'GEO'); await pg.fill('#appName', 'Geospatial Test App')
        await pg.click('[data-act=add-app]'); await pg.wait_for_timeout(200)
        print('tagged', await pg.evaluate("() => D.threats[0].apps"))
        await pg.screenshot(path=out('c1.png'))
        await pg.reload(); await pg.wait_for_timeout(300)
        print('after reload', await pg.evaluate("() => [D.threats[0].apps, D.customApps, APP.x_geo && APP.x_geo.name]"))
        async with pg.expect_download() as d: await pg.click('#bFile'); await pg.click('#bSave')
        path = await (await d.value).path(); saved = json.load(open(path)); print('saved customApps', saved.get('customApps'))
        # fresh context opens saved file
        ctx2 = await b.new_context(); pg2 = await ctx2.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)))
        await pg2.add_init_script("window.__hits=[]; window.__pwn=(t)=>window.__hits.push(t);")
        await pg2.goto(APP_URL)
        await pg2.set_input_files('input[type=file]', path); await pg2.wait_for_timeout(300)
        print('fresh open', await pg2.evaluate("() => [D.threats[0].apps, !!APP.x_geo, document.querySelector('#vp').innerHTML.includes('Geospatial Test App')]"))
        # malicious custom apps
        evil = dict(saved); evil['customApps'] = [{"id":"x_e\"><img src=x onerror=__pwn(1)>","code":"<svg onload=__pwn(2)>","name":"\"><img src=x onerror=__pwn(3)>","c":"red\" onmouseover=\"__pwn(4)"},{"id":"hes","code":"HES","name":"pwn","c":"#000000"},{"id":"__proto__","code":"P"}]
        evil['threats'][0]['apps'] = ['x_e_img_src_x_onerror_pwn_1', 'x_svgonload', 'x_svg_onload_pwn_2', 'hes', '__proto__', 'x_p']
        f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False); json.dump(evil, f); f.close()
        await pg2.set_input_files('input[type=file]', f.name); await pg2.wait_for_timeout(300)
        await pg2.evaluate("() => { __bowtie.select(D.threats[0].id); __bowtie.select(null); __bowtie.setMode('view'); __bowtie.select(D.threats[0].id); __bowtie.openPresentation(); }"); await pg2.wait_for_timeout(300)
        print('evil result', await pg2.evaluate("() => [D.threats[0].apps, APP.hes.name, customApps().map(a=>[a.id,a.code,a.name,a.c]), window.__hits, ({}).code]"))
        # delete custom app
        await pg.evaluate("() => __bowtie.select(null)")
        await pg.click('details[data-sec=myapps] > summary'); await pg.click('[data-delapp=x_geo]'); await pg.wait_for_timeout(200)
        print('after delete', await pg.evaluate("() => [D.threats[0].apps, !!APP.x_geo, localStorage.getItem('bowtie-studio.apps')]"))
        await pg.screenshot(path=out('c2.png'))
        print('errors', errs)
        await b.close()
asyncio.run(main())
