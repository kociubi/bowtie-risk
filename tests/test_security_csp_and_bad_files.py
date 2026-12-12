import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page()
        msgs=[]; pg.on('console', lambda m: msgs.append(m.text)); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        for bid in ['#bPng','#bSvg','#bSave']:
            if bid == '#bSave': await pg.click('#bFile')
            async with pg.expect_download() as d: await pg.click(bid)
            dl = await d.value; print(bid, dl.suggested_filename)
        # open a file with __proto__ and bad theme
        import json, tempfile
        f = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False)
        json.dump({"title":"x","settings":{"theme":"__proto__","__proto__":{"polluted":1}},"hosting":{"__proto__":"x","hes":"vendor_aws"},"threats":[{"id":"__proto__","label":"t","barriers":[{"eff":"constructor","status":"toString"}]}],"consequences":[{"label":"c","severity":"__proto__"}]}, f); f.close()
        await pg.set_input_files('input[type=file]', f.name); await pg.wait_for_timeout(500)
        print(await pg.evaluate("() => [D.title, D.settings.theme, JSON.stringify(D.hosting), D.threats[0].id, D.threats[0].barriers[0].eff, D.threats[0].barriers[0].status, ({}).polluted]"))
        print('csp msgs', [m for m in msgs if 'Content Security' in m or 'Refused' in m]); print('errors', errs)
        await b.close()
asyncio.run(main())
