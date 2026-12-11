import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio, json
from playwright.async_api import async_playwright
INIT = """window.__hits=[]; window.__pwn=t=>window.__hits.push(t);
try { localStorage.setItem('bowtie-studio.mode', '<img src=x onerror=__pwn(1)>');
 localStorage.setItem('bowtie-studio.table', JSON.stringify({side:'<img src=x onerror=__pwn(2)>', esc:'"><img src=x onerror=__pwn(3)>'}));
 localStorage.setItem('bowtie-studio.sections', '{bad'); } catch(x) {}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); pg = await b.new_page(); e=[]
        pg.on('pageerror', lambda x: e.append(str(x)))
        await pg.add_init_script(INIT)
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        print('boot', await pg.evaluate("() => [window.__hits, mode, TBL.side]"))
        await pg.evaluate("() => __bowtie.setMode('table')"); await pg.wait_for_timeout(300)
        await pg.keyboard.press('?'); await pg.wait_for_timeout(200)
        print('table+help', await pg.evaluate("() => [window.__hits, document.querySelector('#mTitle').textContent, document.querySelectorAll('#tbl tbody tr').length]"), e)
        await b.close()
asyncio.run(main())
