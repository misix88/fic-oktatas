from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); m=[]
    pg=b.new_page(viewport={'width':1500,'height':950}); pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.click('#tabs button[data-i="3"]'); pg.wait_for_timeout(300); pg.click('#rtStart'); pg.wait_for_timeout(800)
    print(pg.evaluate("RT_on=document.body.classList.contains('rtopen')"))
    pg.fill('#rttx','VFR N0100A030 LHSM DCT GYR/N0120F065 IFR DCT LHPR'); pg.click('#rtgo'); pg.wait_for_timeout(1200)
    pg.screenshot(path='/home/claude/work/rt_tab.png')
    pg.click('#rtx'); pg.wait_for_timeout(500); print(pg.evaluate("document.body.classList.contains('rtopen')"), pg.evaluate("document.querySelector('#tabs button.on').textContent"))
    pg.click('#zrt'); pg.wait_for_timeout(500); print(pg.evaluate("document.body.classList.contains('rtopen')"))
    print(m); b.close()
