import asyncio, base64, glob, os, sys, json
from playwright.async_api import async_playwright

URL = "file:///home/claude/home43/index.html"
IMG = {}
for f in glob.glob('/tmp/fig/img/*.jpg'):
    IMG['img/' + os.path.basename(f)] = 'data:image/jpeg;base64,' + base64.b64encode(open(f, 'rb').read()).decode()

SER = r"""
(imgMap) => {
  // bake the current animation state into inline styles, then freeze
  for (const a of document.getAnimations()) {
    const t = a.effect && a.effect.target; if (!t || !t.style) continue;
    const cs = getComputedStyle(t);
    t.style.setProperty('opacity', cs.opacity, 'important');
    if (cs.transform && cs.transform !== 'none') t.style.setProperty('transform', cs.transform, 'important');
    if (cs.width && t.classList.contains('sxil')) t.style.setProperty('width', cs.width, 'important');
  }
  document.querySelectorAll('input,textarea,select').forEach(el => {
    if (el.type === 'checkbox' || el.type === 'radio') { el.checked ? el.setAttribute('checked', '') : el.removeAttribute('checked'); }
    else if (el.tagName === 'TEXTAREA') el.textContent = el.value;
    else if (el.tagName === 'SELECT') [...el.options].forEach(o => o.selected ? o.setAttribute('selected', '') : o.removeAttribute('selected'));
    else el.setAttribute('value', el.value);
  });
  const live = [...document.querySelectorAll('canvas')].map(c => {
    const r = c.getBoundingClientRect(); let u = null;
    if (r.width > 2 && r.height > 2) { try { u = c.toDataURL('image/png'); } catch (e) {} }
    return { u, w: r.width, h: r.height };
  });
  const clone = document.documentElement.cloneNode(true);
  [...clone.querySelectorAll('canvas')].forEach((c, i) => {
    const L = live[i]; if (!L || !L.u) { c.remove(); return; }
    const im = document.createElement('img'); im.src = L.u; im.className = c.className;
    im.setAttribute('style', (c.getAttribute('style') || '') + `;width:${L.w}px;height:${L.h}px`);
    c.replaceWith(im);
  });
  clone.querySelectorAll('script,noscript,link[rel=preconnect]').forEach(e => e.remove());
  clone.querySelectorAll('.view:not(.on)').forEach(e => e.remove());
  clone.querySelectorAll('img').forEach(im => { const s = im.getAttribute('src'); if (imgMap[s]) im.setAttribute('src', imgMap[s]); });
  const st = document.createElement('style');
  st.textContent = '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}';
  clone.querySelector('head').appendChild(st);
  return '<!DOCTYPE html>' + clone.outerHTML;
}
"""

async def new(p, h=1000):
    b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
    pg = await b.new_page(viewport={"width": 1440, "height": h})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(1500); await pg.mouse.move(1430, 5)
    return b, pg, errs

async def save(pg, name, full=True):
    await pg.mouse.move(1430, 995)
    await pg.wait_for_timeout(200)
    html = await pg.evaluate(SER, IMG)
    open(f'/tmp/fig/html/{name}.html', 'w').write(html)
    await pg.screenshot(path=f'/tmp/fig/png/{name}.png', full_page=full)
    print(name, round(len(html) / 1e6, 2), 'MB')

async def run(p, name, steps, full=True, h=1000):
    b, pg, errs = await new(p, h)
    await steps(pg)
    await save(pg, name, full)
    if errs: print('  errors:', errs)
    await b.close()

E = lambda js: (lambda pg: pg.evaluate(js))

async def main():
    only = sys.argv[1:]
    async def home(pg): pass
    async def cmdk(pg):
        await pg.keyboard.press('Control+k'); await pg.wait_for_timeout(700)
    async def s_empty(pg):
        await pg.click('.nv[data-v="search"]'); await pg.wait_for_timeout(700)
    async def s_res(pg):
        await pg.click('.nv[data-v="search"]'); await pg.wait_for_timeout(400)
        await pg.fill('#sxq', 'calm skincare creators in mumbai'); await pg.press('#sxq', 'Enter'); await pg.wait_for_timeout(1800)
    async def s_panel(pg):
        await s_res(pg); await pg.click('#sxFB'); await pg.wait_for_timeout(600)
    async def s_loader(pg):
        await pg.evaluate('(()=>{__proto.goSearch("Calm skincare creators in Mumbai")})()'); await pg.wait_for_timeout(1300)
        await pg.evaluate('document.getAnimations().forEach(a=>a.pause())')
    async def profile(pg):
        await pg.evaluate('__proto.openCreator("kavya")'); await pg.wait_for_timeout(900)
    async def comp(pg):
        await pg.click('[data-c] >> nth=0'); await pg.wait_for_timeout(900)
    async def camps(pg):
        await pg.click('.nv[data-v="campaigns"]'); await pg.wait_for_timeout(700)
    def wz(n):
        async def f(pg):
            await pg.click('.nv[data-v="campaigns"]'); await pg.wait_for_timeout(500)
            await pg.click('#clNew'); await pg.wait_for_timeout(900)
            if n >= 1:
                await pg.click('#cwSample'); await pg.wait_for_timeout(2700)
            for _ in range(max(0, n - 1)):
                await pg.click('#cwNext'); await pg.wait_for_timeout(600)
            if n == 7: await pg.wait_for_timeout(500)
        return f
    def tab(t):
        async def f(pg):
            await pg.evaluate('__proto.openCamp("diwali","sug")'); await pg.wait_for_timeout(800)
            if t != 'sug':
                await pg.evaluate("[...__proto.CAMPS[0].sl.values()].slice(0,3).forEach(x=>x.state='keep')")
                await pg.click(f'.cstg [data-t="{t}"]') if await pg.is_visible(f'.cstg [data-t="{t}"]') else await pg.evaluate(f'__proto.openCamp("diwali","{t}")')
                await pg.wait_for_timeout(700)
            if t == 'final':
                await pg.evaluate('__proto.openCamp("diwali","short")'); await pg.wait_for_timeout(400)
                await pg.click('#cFin'); await pg.wait_for_timeout(700)
        return f
    S = [
        ('01 Home', home, True), ('02 Home - Ask palette', cmdk, False),
        ('03 Search - start', s_empty, True), ('04 Search - suggestion loader', s_loader, False),
        ('05 Search - results', s_res, True), ('06 Search - all filters', s_panel, True),
        ('07 Creator profile', profile, False), ('08 Brand campaign drawer', comp, False),
        ('09 Campaigns', camps, True),
        ('10 New campaign - start', wz(0), False), ('11 New campaign - Basics', wz(1), False),
        ('12 New campaign - Creator mix', wz(2), False), ('13 New campaign - Who they are', wz(3), False),
        ('14 New campaign - Deliverables', wz(4), False), ('15 New campaign - Budget and dates', wz(5), False),
        ('16 New campaign - Review', wz(6), False), ('17 New campaign - Matching', wz(7), False),
        ('18 Campaign - Suggestions', tab('sug'), True), ('19 Campaign - Shortlist', tab('short'), True),
        ('20 Campaign - Final shortlist', tab('final'), True), ('21 Campaign - Brief', tab('brief'), True),
    ]
    async with async_playwright() as p:
        for name, fn, full in S:
            if only and not any(name.startswith(o) for o in only): continue
            try: await run(p, name, fn, full)
            except Exception as e: print(name, 'FAILED', e)

asyncio.run(main())
