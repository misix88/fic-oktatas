from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.fill('#q','ABULI');pg.wait_for_timeout(500);pg.keyboard.press('Enter');pg.wait_for_timeout(800)
    pg.screenshot(path='/tmp/sj3.png')
    print(pg.evaluate("document.getElementById('sxJ')&&1"))
    b.close()
