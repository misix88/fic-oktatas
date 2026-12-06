from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/');pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('smartBox').click()")
    m=pg.locator('#map').bounding_box()
    for i in range(6): pg.mouse.move(m['x']+m['width']*.5,m['y']+m['height']*.5);pg.mouse.wheel(0,-300);pg.wait_for_timeout(120)
    pg.wait_for_timeout(600)
    cnt="document.querySelectorAll('#map line[id^=ld]').length"
    print('smart only',pg.evaluate(cnt),'pin disabled?',pg.evaluate("document.getElementById('pinBox').disabled"));pg.screenshot(path='/tmp/p0.png')
    pg.evaluate("document.getElementById('pinBox').click()");pg.wait_for_timeout(800)
    print('pinned',pg.evaluate(cnt));pg.screenshot(path='/tmp/p1.png')
    pg.mouse.move(m['x']+300,m['y']+300);pg.mouse.down();pg.mouse.move(m['x']+420,m['y']+360,steps=5);pg.mouse.up();pg.wait_for_timeout(600)
    print('after pan',pg.evaluate(cnt),'errs',errs);b.close()
