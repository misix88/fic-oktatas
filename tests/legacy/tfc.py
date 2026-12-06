from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/frekvenciak.html');pg.wait_for_timeout(1500)
    print(pg.evaluate("document.querySelectorAll('a').length"),len(pg.inner_text('body')));b.close()
