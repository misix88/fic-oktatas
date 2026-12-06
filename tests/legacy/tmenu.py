from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    print([x.inner_text().split('\n')[0] for x in pg.query_selector_all('#tabs button')])
    for n in ['ap','freq','lj']:
        pg.evaluate("n=>window.__showTabN(n)",n);pg.wait_for_timeout(1800)
        fr=pg.query_selector('.tabpane.on iframe');print(n,fr.get_attribute('src'),pg.evaluate("document.body.classList.contains('widep')"))
    pg.screenshot(path='/tmp/sm.png')
    pg.evaluate("window.__showTabN('map')");pg.wait_for_timeout(500)
    print('wide off',not pg.evaluate("document.body.classList.contains('widep')"))
    print('errs',errs);b.close()
