from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/frekvenciak.html');pg.wait_for_timeout(1500)
    print(pg.inner_text('body')[:900]);print('errs',errs)
    pg.screenshot(path='/tmp/sf.png');b.close()
