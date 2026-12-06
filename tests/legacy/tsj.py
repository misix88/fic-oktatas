from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('sec')");pg.wait_for_timeout(800)
    pg.fill('#sxP','ABULI');pg.fill('#sxA','50');pg.select_option('#sxU','FL');pg.wait_for_timeout(500)
    pg.click('#sxJ');pg.wait_for_timeout(800)
    print('tab map on:',pg.evaluate("document.querySelector('.tabpane.on').getAttribute('data-i')"),'hl:',pg.evaluate("typeof X!=='undefined'?JSON.stringify(X.hl):'noX'"))
    pg.screenshot(path='/tmp/sj.png');print(errs);b.close()
