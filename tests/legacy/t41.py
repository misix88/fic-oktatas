from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1500,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500)
    pg.evaluate("window.__showTabN('route')");pg.wait_for_timeout(500)
    pg.fill('#rttx','VFR N0100A035 LHPR DCT ADAMA DCT LHBP');pg.click('#rtgo');pg.wait_for_timeout(1200)
    print(pg.evaluate("(RT.pts||RT.wp||[]).length"), pg.inner_text('#rtHost')[:400].replace('\n',' | '))
    pg.screenshot(path='/tmp/s41.png');print(errs);b.close()
