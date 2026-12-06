from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('sec')");pg.wait_for_timeout(800)
    pg.fill('#sxP','ABULI');pg.fill('#sxA','50');pg.wait_for_timeout(500)
    pg.click('#sxJ');pg.wait_for_timeout(900)
    print(pg.evaluate('JSON.stringify(window.__curView())'));pg.screenshot(path='/tmp/sj5.png')
    b.close()
