from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500);b.close()
