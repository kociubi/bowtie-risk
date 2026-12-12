import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio, re, zipfile
from playwright.async_api import async_playwright
# Page numbers: every presentation page shows "Page n of N", the printed PDF has exactly N sheets (no overflow
# sheets, even with a long barrier register), and every PowerPoint slide shows "n / N".
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1600, 'height':1000}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_backhaul]'); await pg.wait_for_timeout(200)
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        # make the barrier register long enough to need several pages
        await pg.evaluate("""() => { const d = __bowtie.data, t = d.threats[0]; for (let i = 0; i < 60; i++) t.barriers.push(Object.assign(JSON.parse(JSON.stringify(t.barriers[0])), {id:'xb' + i, label:'Extra barrier ' + i, escalations:[]})); __bowtie.render && __bowtie.render(); }""")
        await pg.click('#modeSeg [data-mode=present]'); await pg.wait_for_timeout(500)
        nums = await pg.evaluate("[...document.querySelectorAll('.ppage')].map(p => (p.querySelector('.pnum span:last-child') || {}).textContent)")
        n = len(nums)
        print('pages', n, nums[:2], nums[-1:])
        assert nums == [f'Page {i + 1} of {n}' for i in range(n)], nums
        regs = await pg.evaluate("[...document.querySelectorAll('.ppage')].filter(p => p.querySelector('.preg')).length")
        print('register pages', regs); assert regs >= 2
        await pg.emulate_media(media='print')
        await pg.pdf(path=out('page-numbers.pdf'), prefer_css_page_size=True, print_background=True)
        raw = open(out('page-numbers.pdf'), 'rb').read()
        sheets = len(re.findall(rb'/MediaBox', raw))
        print('pdf sheets', sheets); assert sheets == n, (sheets, n)
        await pg.emulate_media(media='screen')
        async with pg.expect_download() as d: await pg.click('#pPpt')
        dl = await d.value; path = out('page-numbers.pptx'); await dl.save_as(path)
        z = zipfile.ZipFile(path)
        slides = sorted((x for x in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$', x)), key=lambda x: int(re.findall(r'\d+', x)[0]))
        ok = all(f'>{i + 1} / {len(slides)}<' in z.read(s).decode() for i, s in enumerate(slides))
        print('slides', len(slides), 'numbered', ok); assert ok
        print('errors', errs); assert not errs
        await b.close()
asyncio.run(main())
