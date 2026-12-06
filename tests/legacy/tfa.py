from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('freq')");pg.wait_for_timeout(2000)
    fr=[f for f in pg.frames if 'frekvenciak' in f.url][0]
    fr.click("a[href^=\"repterek#\"] >> nth=0");pg.wait_for_timeout(2500)
    print([f.url for f in pg.frames],pg.evaluate("document.querySelector('.tabpane.on').querySelector('iframe').getAttribute('src')"))
    rf=[f for f in pg.frames if 'repterek' in f.url][0]
    print(rf.evaluate("document.getElementById('dlg').open"),rf.inner_text('#dt')[:40])
    pg.evaluate("window.__showTabN('freq')");pg.wait_for_timeout(500)
    fr=[f for f in pg.frames if 'frekvenciak' in f.url][0]
    fr.click("a[href^=\"repterek#\"] >> nth=2");pg.wait_for_timeout(1000)
    print(rf.inner_text('#dt')[:40],errs);b.close()
