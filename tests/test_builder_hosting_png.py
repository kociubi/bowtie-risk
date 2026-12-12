import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import APP_URL, CHROME, out
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME)
        pg = await b.new_page(viewport={'width':1600,'height':1000}, accept_downloads=True)
        errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: m.type=='error' and errs.append(m.text))
        await pg.goto(APP_URL); await pg.wait_for_timeout(400)
        await pg.evaluate("localStorage.clear()"); await pg.reload(); await pg.wait_for_timeout(300)
        print('raw keys:', await pg.evaluate("TEMPLATES.flatMap(t=>{const d=buildFromSpec(Object.assign({},t));const out=[];for(const r of [...d.threats,...d.consequences]){if(/^[a-z0-9_]+$/.test(r.label))out.push(t.id+':'+r.label);for(const b of r.barriers){if(/^[a-z0-9_]+$/.test(b.label))out.push(t.id+':'+b.label)}}return out})"))
        print('any _key leaked:', await pg.evaluate("TEMPLATES.some(t=>JSON.stringify(buildFromSpec(Object.assign({},t))).includes('_key'))"))
        # open HES template -> builder
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_hes]'); await pg.wait_for_timeout(300)
        await pg.select_option('[data-host=hes]','vendor_aws'); await pg.select_option('[data-host=mdms]','vendor_azure')
        await pg.select_option('#wAddSys','edp'); await pg.wait_for_timeout(100)
        await pg.screenshot(path=out('b1.png'))
        await pg.click('#wGo'); await pg.wait_for_timeout(400)
        d = await pg.evaluate("JSON.stringify({t:__bowtie.data.threats.map(t=>t.label+' ['+t.barriers.map(b=>b.label+' /'+b.owner).join('; ')+']'),c:__bowtie.data.consequences.map(c=>c.label+' ['+c.barriers.map(b=>b.label+' /'+b.owner).join('; ')+']')},null,1)")
        print(d)
        await pg.click('#bFit'); await pg.wait_for_timeout(200)
        async with pg.expect_download() as dd: await pg.click('#bPng')
        dl = await dd.value; await dl.save_as(out('hes-outage-vendor-aws-example.png'))
        # same template on-prem
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_hes]'); await pg.wait_for_timeout(200)
        print('defaults remembered:', await pg.evaluate("document.querySelector('[data-host=hes]').value"))
        await pg.select_option('[data-host=hes]','onprem'); await pg.click('#wGo'); await pg.wait_for_timeout(300)
        print(await pg.evaluate("__bowtie.data.threats.map(t=>t.label).join(' | ')"))
        # backhaul with private LTE
        await pg.click('#bFile'); await pg.click('#bTemplates'); await pg.click('[data-tpl=ami_backhaul]'); await pg.wait_for_timeout(200)
        await pg.select_option('[data-host=backhaul]','private_lte'); await pg.click('#wGo'); await pg.wait_for_timeout(300)
        print('backhaul privLTE:', await pg.evaluate("__bowtie.data.threats.map(t=>t.label).join(' | ')"))
        # custom builder cyber
        await pg.click('#bFile'); await pg.click('#bBuilder'); await pg.select_option('#wDom','cyber'); await pg.select_option('#wScen','ransomware')
        await pg.click('#wGo'); await pg.wait_for_timeout(300)
        print('cyber ok', await pg.evaluate("__bowtie.data.threats.length"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
