from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    pg=b.new_page(viewport={'width':1400,'height':900});pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/');pg.wait_for_timeout(2500)
    vis=lambda:pg.evaluate("getComputedStyle(document.getElementById('ctl')).display")
    print('desktop before',vis());pg.locator('#ctlX').click();pg.wait_for_timeout(400);print('after X',vis())
    pg.locator('#zside').click();pg.wait_for_timeout(400);print('after reopen',vis());pg.screenshot(path='/tmp/x1.png',clip={'x':0,'y':0,'width':320,'height':200})
    m=b.new_page(viewport={'width':420,'height':800});m.on('pageerror',lambda e:errs.append(str(e)))
    m.goto('http://localhost:8791/');m.wait_for_timeout(2500);m.locator('#fab').click();m.wait_for_timeout(500)
    tr=lambda:m.evaluate("getComputedStyle(document.getElementById('ctl')).transform")
    print('mobile open',tr());m.locator('#ctlX').click();m.wait_for_timeout(500);print('mobile after X',tr(),m.evaluate("document.body.classList.contains('menu')"));print(errs);b.close()
