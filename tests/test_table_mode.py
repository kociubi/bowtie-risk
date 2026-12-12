import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        await pg.click('#modeSeg [data-mode=table]'); await pg.wait_for_timeout(300)
        info = await pg.evaluate("() => [document.querySelectorAll('#tbl tbody tr').length, [...document.querySelectorAll('#tbl thead tr:nth-child(2) th')].map(t=>t.textContent).join('|')]")
        print(info)
        await pg.screenshot(path=out('tbl1.png'))
        # edit a threat label
        t = await pg.query_selector('#tbl td.g-threat.c-label textarea'); await t.click(); await t.fill('Edited threat name'); await t.press('Enter')
        print('label', await pg.evaluate("() => D.threats[0].label"))
        # change likelihood
        tid = await pg.evaluate("() => D.threats[0].id")
        await pg.select_option(f'#tbl select[data-tid="{tid}"][data-tk="likelihood"]', 'rare'); await pg.wait_for_timeout(100)
        print('like', await pg.evaluate("() => D.threats[0].likelihood"))
        # add barrier via button
        n0 = await pg.evaluate("() => D.threats[0].barriers.length")
        await pg.click(f'#tbl [data-tact=add-barrier][data-tid="{tid}"]'); await pg.wait_for_timeout(200)
        print('barriers', n0, '->', await pg.evaluate("() => D.threats[0].barriers.length"), 'focused', await pg.evaluate("() => document.activeElement.dataset.tid === D.threats[0].barriers.at(-1).id"))
        await pg.keyboard.type('Typed barrier'); await pg.keyboard.press('Enter')
        print('new barrier label', await pg.evaluate("() => D.threats[0].barriers.at(-1).label"))
        # undo
        await pg.click('body'); await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(200)
        print('after undo', await pg.evaluate("() => D.threats[0].barriers.at(-1).label"))
        # delete
        bid = await pg.evaluate("() => D.threats[0].barriers[0].id")
        await pg.click(f'#tbl [data-tact=del][data-tid="{bid}"]'); await pg.wait_for_timeout(200)
        print('deleted', await pg.evaluate(f"() => !findNode('{bid}')"))
        # settings toggle -> columns
        await pg.evaluate("() => { D.settings.showRef = true; D.settings.showCodes = true; D.settings.showDesc = true; render(); }"); await pg.wait_for_timeout(200)
        print(await pg.evaluate("() => [...document.querySelectorAll('#tbl thead tr:nth-child(2) th')].map(t=>t.textContent).join('|')"))
        await pg.click('#tbl [data-tside=R]'); await pg.wait_for_timeout(200)
        print('R', await pg.evaluate("() => [document.querySelectorAll('#tbl tbody tr').length, [...document.querySelectorAll('#tbl thead tr:first-child th')].map(t=>t.textContent).join('|')]"))
        await pg.screenshot(path=out('tbl2.png'))
        await pg.uncheck('#tEsc'); await pg.wait_for_timeout(200)
        print('noesc', await pg.evaluate("() => [...document.querySelectorAll('#tbl thead tr:first-child th')].map(t=>t.textContent).join('|')"))
        await pg.click('#tbl [data-tact=add-row]'); await pg.wait_for_timeout(200)
        print('cons', await pg.evaluate("() => D.consequences.at(-1).label"))
        await pg.click('#modeSeg [data-mode=diagram]'); await pg.wait_for_timeout(300)
        print('stage visible', await pg.evaluate("() => getComputedStyle(document.querySelector('#stage')).display"))
        await pg.reload(); await pg.wait_for_timeout(300)
        print('errors', errs)
        await b.close()
asyncio.run(main())
