import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio, re, zipfile, posixpath, xml.dom.minidom
from playwright.async_api import async_playwright
# PowerPoint export from Present mode: a valid .pptx package (every XML part parses, every relationship
# target exists), 16:9 landscape slides, diagrams as pictures, cards and register as editable text,
# and hostile text in the diagram that stays plain text.
HOSTILE = 'Evil <script>alert(1)</script> & "quotes" ]]> \x01\x08 \ud83d end'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1600, 'height':1000}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_backhaul]'); await pg.wait_for_timeout(200)
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        await pg.evaluate("""(h) => { const d = __bowtie.data; d.threats[0].label = h; d.threats[0].barriers[0].desc = '- ' + h + '\\n\\n**bold** ' + h; d.threats[0].barriers[0].owner = h;
            d.title = 'Backhaul ' + h.slice(0, 20); }""", HOSTILE)
        await pg.click('#modeSeg [data-mode=present]'); await pg.wait_for_timeout(400)
        async with pg.expect_download() as d: await pg.click('#pPpt')
        dl = await d.value; path = out('ami-backhaul-sample.pptx'); await dl.save_as(path)
        print('file', dl.suggested_filename)
        await pg.wait_for_timeout(200)
        print('toast', await pg.evaluate("document.querySelector('#toast').textContent"))
        z = zipfile.ZipFile(path); names = set(z.namelist())
        assert z.testzip() is None
        for n in names:
            if n.endswith('.xml') or n.endswith('.rels'): xml.dom.minidom.parseString(z.read(n))
        missing = []
        for n in names:
            if not n.endswith('.rels'): continue
            base = posixpath.dirname(posixpath.dirname(n))
            for t in re.findall(r'Target="([^"]+)"', z.read(n).decode()):
                if not t.startswith('http') and posixpath.normpath(posixpath.join(base, t)) not in names: missing.append((n, t))
        pres = z.read('ppt/presentation.xml').decode()
        size = re.search(r'<p:sldSz cx="(\d+)" cy="(\d+)"', pres).groups()
        slides = sorted(n for n in names if re.match(r'ppt/slides/slide\d+\.xml$', n))
        pics = sum(z.read(s).decode().count('<p:pic>') for s in slides)
        tables = sum(z.read(s).decode().count('<a:tbl>') for s in slides)
        text = ''.join(z.read(s).decode() for s in slides)
        print('parts parse, missing targets', missing)
        print('slides', len(slides), 'size', size, 'pictures', pics, 'tables', tables, 'media', len([n for n in names if n.startswith('ppt/media/')]))
        print('hostile kept as text', 'Evil &lt;script&gt;alert(1)&lt;/script&gt; &amp; &quot;quotes&quot; ]]&gt;' in text, '<script' not in text, '\x01' not in text)
        assert not missing and size == ('12192000', '6858000') and len(slides) > 5 and pics >= 2 + 10 and tables >= 1
        print('errors', errs)
        await b.close()
asyncio.run(main())
