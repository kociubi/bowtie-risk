import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from _common import NO_FS_API, TABLETOP_URL, CHROME, SAMPLE, out
import asyncio
from playwright.async_api import async_playwright
# Tabletop drawings stay readable: in the Path view and the timeline, every label fits inside its box or column (it wraps
# instead of running past the edge), labels do not overlap each other, and the drawing is laid out at the width it is shown
# at, so the text is not shrunk. Checked with long module names, long bowtie labels and narrow and wide windows.
CHECK = """() => {
  const res = {overflow:[], overlap:[], scale:{}};
  const inside = (a, b, slack = 1) => a.x >= b.x - slack && a.y >= b.y - slack && a.x + a.width <= b.x + b.width + slack && a.y + a.height <= b.y + b.height + slack;
  const hit = (a, b) => a.x < b.x + b.width - 1 && b.x < a.x + a.width - 1 && a.y < b.y + b.height - 1 && b.y < a.y + a.height - 1;
  const ps = document.getElementById('pathsvg');
  if (ps) {
    for (const g of ps.querySelectorAll('g')) { const r = g.querySelector('rect'); if (!r) continue; const rb = r.getBBox();
      for (const t of g.querySelectorAll('text')) if (!inside(t.getBBox(), rb)) res.overflow.push('path: ' + t.textContent); }
    const boxes = [...ps.querySelectorAll('g > rect')].map(r => r.getBBox());
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) if (hit(boxes[i], boxes[j])) res.overlap.push('path boxes ' + i + ',' + j);
    res.scale.path = ps.getBoundingClientRect().width / ps.viewBox.baseVal.width;
  }
  const tl = document.getElementById('tlsvg');
  if (tl) {
    const vb = tl.viewBox.baseVal, laneX = Math.min(...[...tl.querySelectorAll('line[stroke="#cfd4de"]')].map(l => +l.getAttribute('x1')));
    const texts = [...tl.querySelectorAll('text')];
    for (const t of texts) { const b = t.getBBox(); if (b.x < -1 || b.x + b.width > vb.width + 1 || b.y + b.height > vb.height + 1) res.overflow.push('timeline: ' + t.textContent); }
    for (const t of tl.querySelectorAll('g > text')) { const b = t.getBBox(); if (b.x + b.width > laneX - 4) res.overflow.push('module name: ' + t.textContent); }
    for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) if (hit(texts[i].getBBox(), texts[j].getBBox())) res.overlap.push('timeline: ' + texts[i].textContent + ' / ' + texts[j].textContent);
    res.scale.timeline = tl.getBoundingClientRect().width / vb.width;
  }
  return res;
}"""
LONG = "() => { const X = __tabletop.X; X.modules[0].name = 'Detection, triage and escalation to the incident commander and the executive team'; X.modules[1].name = 'Bulkdisconnectsandcontainmentwithoutanyspacesatall'; " \
       "X.bowtie.threats[0].label = 'A very long threat label that goes on and on about compromised MDMS administrator and operator accounts and vendor remote access'; " \
       "X.bowtie.threats[0].barriers[0].label = 'An equally long barrier label: phishing-resistant multi-factor authentication for every administrator, operator and vendor account'; " \
       "X.bowtie.topEvent = 'Unauthorized remote disconnect commands sent from the MDMS to thousands of meters through the head-end system'; " \
       "X.targets.push({id:'tx1', name:'Another target with a long name', rto:'4h', rpo:'', mtd:'4h15m'}); }"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**CHROME); errs = []
        for w in (1000, 1400, 1900):
            ctx = await b.new_context(viewport={'width':w, 'height':900}); await ctx.add_init_script(SAMPLE); await ctx.add_init_script(NO_FS_API); pg = await ctx.new_page()
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(TABLETOP_URL); await pg.wait_for_timeout(300)
            await pg.evaluate(LONG)
            for st in ('scenario', 'timeline', 'decisions'):
                await pg.evaluate(f"__tabletop.setStep('{st}')"); await pg.wait_for_timeout(150)
                r = await pg.evaluate(CHECK); print(w, st, r)
                assert not r['overflow'] and not r['overlap'], r
                for k, v in r['scale'].items(): assert w < 1100 or 0.95 <= v <= 1.05, (w, k, v)  # drawn at its real size
                if w == 1400: await pg.locator('#pathsvg, #tlsvg').first.screenshot(path=out(f'tabletop-drawing-{st}.png'))
            # a resize redraws at the new width
            await pg.evaluate("__tabletop.setStep('timeline')"); await pg.set_viewport_size({'width':w + 300, 'height':900}); await pg.wait_for_timeout(400)
            r = await pg.evaluate(CHECK); print(w + 300, 'after resize', r['scale']); assert not r['overflow'] and not r['overlap'] and 0.95 <= r['scale']['timeline'] <= 1.05, r
            await ctx.close()
        print('errors', errs); assert not errs
        await b.close()
    print('PASS tabletop drawings')
asyncio.run(main())
