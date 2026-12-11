import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        print(await pg.evaluate("() => LIB_PRESETS.map(p=>p[2]+': '+p[1]).filter(x=>!x.startsWith('cyber'))"))
        print(await pg.evaluate("() => { const c={}; for (const k of [...Object.keys(LIB.threats),...Object.keys(LIB.prev),...Object.keys(LIB.mit),...Object.keys(LIB.cons),...Object.keys(LIB.esc)]) { const d=domainOf(k); c[d]=(c[d]||0)+1;} return c; }"))
        print(await pg.evaluate("() => Object.keys(LIB.threats).filter(k=>domainOf(k)==='util_other')"))
        await pg.evaluate("() => openBuilder()"); await pg.wait_for_timeout(300)
        for v in ['ami','gridmod','util_other','cyber','all']:
            await pg.select_option('#wDom', v); await pg.wait_for_timeout(150)
            print(v, await pg.evaluate("() => [document.querySelector('#wDom').closest('div').querySelector('label').textContent, [...document.querySelectorAll('#wScen option')].map(o=>o.textContent).join(' | '), document.querySelectorAll('#wThreats input').length]"))
        await pg.screenshot(path=out('b21.png'))
        await pg.evaluate("() => openBuilder('grid_scada')"); await pg.wait_for_timeout(200)
        print('tpl dom', await pg.evaluate("() => document.querySelector('#wDom').value"))
        await pg.evaluate("() => closeModal()")
        print('libdom', await pg.evaluate("() => [...document.querySelectorAll('#libDom option')].map(o=>o.value+'='+o.textContent)"))
        await pg.select_option('#libDom', 'gridmod'); await pg.wait_for_timeout(200)
        print('lib gridmod threats', await pg.evaluate("() => document.querySelectorAll('.lib [data-lib]').length"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
