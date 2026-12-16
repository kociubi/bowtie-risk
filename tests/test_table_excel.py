import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, DTREE_URL, CHROME, out, SAMPLE
import asyncio, zipfile, xml.dom.minidom, subprocess, shutil
from playwright.async_api import async_playwright
import openpyxl
# Table mode "Export to Excel" on both pages: a valid .xlsx (every part parses, opens in openpyxl), both bowtie sides as
# sheets with merged parent cells and the hazard / top event above, the decision tree action library as one sheet,
# and hostile text kept as plain text (never a formula).
HOSTILE = '=HYPERLINK("http://x","y") <script>alert(1)</script> & "q" \x01 \ud83d end'
def check(path):
    z = zipfile.ZipFile(path); assert z.testzip() is None
    for n in z.namelist(): xml.dom.minidom.parseString(z.read(n))
    wb = openpyxl.load_workbook(path)
    cells = [c for ws in wb for row in ws.iter_rows() for c in row if c.value is not None]
    assert all(c.data_type != 'f' for c in cells), 'formula found'
    return wb, '\n'.join(str(c.value) for c in cells)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        ctx = await b.new_context(accept_downloads=True, viewport={'width':1600, 'height':1000}); await ctx.add_init_script(SAMPLE); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(APP_URL); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_backhaul]'); await pg.wait_for_timeout(200)
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        await pg.evaluate("""(h) => { const d = __bowtie.data; d.threats[0].label = h; d.threats[0].barriers[0].owner = h; d.settings.showDesc = true; d.threats[0].barriers[0].desc = h; }""", HOSTILE)
        await pg.click('#modeSeg [data-mode=table]'); await pg.wait_for_timeout(300)
        async with pg.expect_download() as d: await pg.click('#tXlsx')
        dl = await d.value; path = out('bowtie-table.xlsx'); await dl.save_as(path)
        print('file', dl.suggested_filename)
        wb, text = check(path)
        names = wb.sheetnames; ws = wb[names[0]]
        print('sheets', names, 'rows', ws.max_row, 'cols', ws.max_column, 'merges', len(ws.merged_cells.ranges))
        assert names == ['Threats & preventive', 'Consequences & mitigating']
        assert ws['A2'].value == 'Hazard' and ws['A3'].value == 'Top event' and ws.freeze_panes
        assert len(ws.merged_cells.ranges) > 5 and wb[names[1]].max_row > 6
        hostile_ok = '=HYPERLINK("http://x","y") <script>alert(1)</script> & "q"' in text and '\x01' not in text
        print('hostile kept as text', hostile_ok); assert hostile_ok
        # every barrier label of side L is in the sheet
        labels = await pg.evaluate("__bowtie.data.threats.flatMap(t => t.barriers.map(b => b.label))")
        assert all(l in text for l in labels)
        h6 = [c.value for c in ws[6]]
        print('header row 6', h6[:3], 'Long description' in h6)
        assert h6[0] == 'Threat description' and 'Preventive barrier description' in h6 and 'Long description' not in h6
        # with long descriptions: the description column appears even with the Show setting off
        await pg.evaluate("() => { __bowtie.data.settings.showDesc = false; }")
        await pg.check('#tXlDesc')
        async with pg.expect_download() as d: await pg.click('#tXlsx')
        dl = await d.value; path = out('bowtie-table-desc.xlsx'); await dl.save_as(path)
        wb, text = check(path); h6 = [c.value for c in wb[wb.sheetnames[0]][6]]
        print('with descriptions', h6.count('Long description')); assert h6.count('Long description') >= 2
        desc0 = await pg.evaluate("__bowtie.data.threats[1].desc")
        assert desc0 and desc0[:40] in text
        await pg.screenshot(path=out('table-excel-button.png'))
        # decision tree page
        await pg.goto(DTREE_URL); await pg.wait_for_timeout(400)
        await pg.click('#modeSeg [data-mode=table]'); await pg.wait_for_timeout(300)
        n = await pg.evaluate("document.querySelectorAll('#tbl tbody tr').length")
        async with pg.expect_download() as d: await pg.click('#tXlsx')
        dl = await d.value; path2 = out('decision-tree-actions.xlsx'); await dl.save_as(path2)
        wb2, text2 = check(path2); ws2 = wb2.active
        head = [c.value for c in ws2[5]]
        print('dtree file', dl.suggested_filename, 'rows', ws2.max_row, 'table rows', n, 'header', head)
        assert ws2.max_row == 5 + n and head[0] == 'Action description' and head[-1] == 'Used'
        await pg.check('#tXlDesc')
        async with pg.expect_download() as d: await pg.click('#tXlsx')
        dl = await d.value; path3 = out('decision-tree-actions-desc.xlsx'); await dl.save_as(path3)
        wb3, text3 = check(path3); head3 = [c.value for c in wb3.active[5]]
        d0 = await pg.evaluate("() => __dtree.data ? __dtree.data.actions.find(a => a.desc).desc : ''")
        print('dtree with descriptions', head3[-1], bool(d0))
        assert head3[-1] == 'Long description' and (not d0 or d0[:40] in text3)
        if shutil.which('soffice'):
            r = subprocess.run(['soffice', '--headless', '--convert-to', 'csv', '--outdir', out(''), path], capture_output=True, text=True, timeout=120)
            print('libreoffice opens it', os.path.exists(out('bowtie-table.csv')))
        print('errors', errs)
        await b.close()
asyncio.run(main())
