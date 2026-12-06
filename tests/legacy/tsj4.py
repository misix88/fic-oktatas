from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('sec')");pg.wait_for_timeout(800)
    pg.fill('#sxP','ABULI');pg.fill('#sxA','50');pg.wait_for_timeout(500)
    print(pg.evaluate("document.getElementById('sxJ').onclick.toString().slice(0,200)"))
    pg.click('#sxJ');pg.wait_for_timeout(500)
    pg.screenshot(path='/tmp/sj4.png',clip={'x':300,'y':0,'width':1100,'height':800})
    b.close()
