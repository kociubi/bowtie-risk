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
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_backhaul]'); await pg.wait_for_timeout(200)
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        # set some statuses
        await pg.evaluate("""() => { const d=__bowtie.data; const st=['implemented','in_progress','planned','not_implemented']; let i=0; for (const r of [...d.threats,...d.consequences]) for (const b of r.barriers) b.status = st[(i++)%5] || ''; }""")
        # edit panel with markdown
        await pg.evaluate("__bowtie.select(__bowtie.data.threats[0].barriers[0].id)")
        await pg.screenshot(path=out('m1.png'))
        # view mode
        await pg.click('#editSeg [data-edit=\"0\"]'); await pg.wait_for_timeout(200)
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
        # the saved PDF keeps a landscape cover and portrait detail pages (US Letter, in points)
        import re as _re
        raw = open(out('ami-backhaul-presentation-sample.pdf'), 'rb').read()
        boxes = [tuple(round(float(v)) for v in m) for m in _re.findall(rb'/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)\s*\]', raw)]
        print('pdf page sizes', boxes[:3], len(boxes))
        assert boxes and boxes[0] == (792, 612) and all(b == (612, 792) for b in boxes[1:]), boxes
        await pg.emulate_media(media='screen')
        await pg.keyboard.press('Escape')
        print('present hidden', await pg.evaluate("document.getElementById('present').hidden"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
