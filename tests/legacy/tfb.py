from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('freq')");pg.wait_for_timeout(2500)
    fr=[f for f in pg.frames if 'frekvenciak' in f.url][0]
    print(fr.evaluate("[...document.querySelectorAll('a')].slice(0,8).map(a=>a.getAttribute('href'))"))
    b.close()
