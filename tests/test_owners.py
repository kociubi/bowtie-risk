import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out, SAMPLE
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(viewport={'width':1600,'height':1000}); await ctx.add_init_script(SAMPLE); pg = await ctx.new_page()
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL)
        # old file setting migration
        print('migrate', await pg.evaluate("() => { const s = safeSettings({showMeta:false}); return [s.showType, s.showOwner]; }"))
        bid = await pg.evaluate("() => { const b = D.threats[0].barriers[0]; __bowtie.select(b.id); return b.id; }")
        print('owner options', await pg.evaluate("() => document.querySelectorAll('select[data-bind=owner] option').length"))
        await pg.select_option('select[data-bind=owner]', 'Identity team'); await pg.wait_for_timeout(100)
        print('owner set', await pg.evaluate("() => D.threats[0].barriers[0].owner"))
        await pg.click('details.addapp summary >> text=+ New owner')
        await pg.fill('#ownerNew', 'Messaging team'); await pg.press('#ownerNew', 'Enter'); await pg.wait_for_timeout(150)
        print('new owner', await pg.evaluate("() => [D.threats[0].barriers[0].owner, ownersList().includes('Messaging team')]"))
        await pg.evaluate("() => __bowtie.select(D.threats[0].barriers[1].id)")
        await pg.select_option('select[data-bind=owner]', 'Messaging team')
        # toggles
        await pg.evaluate("() => __bowtie.select(null)")
        await pg.uncheck('input[data-bind=showOwner]'); await pg.wait_for_timeout(100)
        t1 = await pg.evaluate("() => document.querySelector('#vp').textContent.includes('Messaging team')")
        await pg.check('input[data-bind=showOwner]'); await pg.uncheck('input[data-bind=showType]'); await pg.wait_for_timeout(100)
        t2 = await pg.evaluate("() => [document.querySelector('#vp').textContent.includes('Messaging team'), document.querySelector('#vp').textContent.includes('Software / automation')]")
        print('owner hidden->', not t1, 'owner shown, type hidden->', t2)
        await pg.check('input[data-bind=showType]')
        # rename in diagram panel
        await pg.click('details[data-sec=owners] > summary')
        await pg.fill('input.ownerren[data-owner="Messaging team"]', 'Email team'); await pg.press('input.ownerren[data-owner="Messaging team"]', 'Enter'); await pg.wait_for_timeout(150)
        print('renamed', await pg.evaluate("() => [D.threats[0].barriers[0].owner, D.threats[0].barriers[1].owner, ownersList().includes('Messaging team')]"))
        await pg.screenshot(path=out('o1.png'))
        await pg.click('[data-delowner="Email team"]'); await pg.wait_for_timeout(100)
        print('deleted', await pg.evaluate("() => [D.threats[0].barriers[0].owner, ownersList().includes('Email team')]"))
        await pg.reload(); print('persist list', await pg.evaluate("() => ownersList().length"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
