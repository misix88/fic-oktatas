from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':1000})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/');pg.wait_for_timeout(3000)
    pg.evaluate("window.__rtAuto()");pg.wait_for_timeout(500)
    tx=pg.locator('#rttx')
    for ac in ['std','c172','b38m']:
        pg.locator('#rtac').select_option(ac)
        tx.fill('N0100A030 LHBP DCT GYR DCT LHSM');pg.locator('#rtgo').click();pg.wait_for_timeout(500)
        print(ac, pg.evaluate("[...document.querySelectorAll('#rtsvg text')].map(t=>t.textContent).filter(t=>/IFR|VFR/.test(t)).join(' | ')"))
        print('  ',pg.evaluate("[...document.querySelectorAll('#rtsvg ~ * li, li')].map(l=>l.textContent).filter(t=>/emelked|süllyed/.test(t)).join(' || ')")[:500])
    pg.screenshot(path='/tmp/pr.png');print(errs);b.close()
