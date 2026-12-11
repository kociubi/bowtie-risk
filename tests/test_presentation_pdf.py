import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000})
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        # build backhaul scenario via builder
        await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_backhaul]'); await pg.wait_for_timeout(200)
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        # set some statuses
        await pg.evaluate("""() => { const d=__bowtie.data; const st=['implemented','in_progress','planned','not_implemented']; let i=0; for (const r of [...d.threats,...d.consequences]) for (const b of r.barriers) b.status = st[(i++)%5] || ''; }""")
        # edit panel with markdown
        await pg.evaluate("__bowtie.select(__bowtie.data.threats[0].barriers[0].id)")
        await pg.screenshot(path=out('m1.png'))
        # view mode
        await pg.click('#modeSeg [data-mode=view]'); await pg.wait_for_timeout(200)
        await pg.evaluate("__bowtie.select(__bowtie.data.threats[0].id)")
        await pg.screenshot(path=out('m2.png'))
        await pg.click('#bPanel'); await pg.wait_for_timeout(200); await pg.click('#bFit')
        await pg.screenshot(path=out('m3.png'))
        await pg.click('#bPanel')
        # presentation
        await pg.click('#modeSeg [data-mode=present]'); await pg.wait_for_timeout(500)
        print('pages', await pg.evaluate("document.querySelectorAll('.ppage').length"))
        await pg.screenshot(path=out('m4.png'))
        await pg.evaluate("document.querySelectorAll('.ppage')[3].scrollIntoView()")
        await pg.screenshot(path=out('m5.png'))
        await pg.emulate_media(media='print')
        await pg.pdf(path=out('ami-backhaul-presentation-sample.pdf'), prefer_css_page_size=True, print_background=True)
        # every page is US Letter landscape (792 x 612 pt)
        import re as _re
        raw = open(out('ami-backhaul-presentation-sample.pdf'), 'rb').read()
        boxes = [tuple(round(float(v)) for v in m) for m in _re.findall(rb'/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)\s*\]', raw)]
        npages = await pg.evaluate("document.querySelectorAll('.ppage').length")
        print('pdf pages', len(boxes), 'screen pages', npages, 'sizes', sorted(set(boxes)))
        assert boxes and all(b == (792, 612) for b in boxes), boxes
        # only the barrier register (a long table) and a page holding one very long card may run onto a second sheet
        over = await pg.evaluate("[...document.querySelectorAll('.ppage')].filter(p => p.scrollHeight > 8.5 * 96 + 2 && !p.querySelector('.preg') && p.querySelectorAll('.pcard').length > 1).length")
        print('overflowing card pages', over); assert over == 0 and len(boxes) >= npages
        await pg.emulate_media(media='screen')
        await pg.keyboard.press('Escape')
        print('present hidden', await pg.evaluate("document.getElementById('present').hidden"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
