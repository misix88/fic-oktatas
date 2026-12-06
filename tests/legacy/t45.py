from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500)
    pg.screenshot(path='/tmp/p1.png')
    pg.click('#fab');pg.wait_for_timeout(500);pg.screenshot(path='/tmp/p2.png')
    pg.click('#bd',position={'x':380,'y':400});pg.wait_for_timeout(400)
    pg.evaluate("document.getElementById('z3d').click()");pg.wait_for_selector('#v3g');pg.wait_for_timeout(2500)
    cdp=ctx.new_cdp_session(pg)
    def pos():return pg.inner_text('#v3h').split('\n')[2]
    print('before',pos())
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':150,'y':400,'id':1},{'x':250,'y':400,'id':2}]})
    for i in range(1,10): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':150-i*8,'y':400,'id':1},{'x':250+i*8,'y':400,'id':2}]});pg.wait_for_timeout(20)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});pg.wait_for_timeout(400)
    print('after pinch-out',pos())
    print(errs);b.close()
    # tablet
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':820,'height':1180},device_scale_factor=1,has_touch=True,is_mobile=True);pg=ctx.new_page()
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500);pg.screenshot(path='/tmp/p3.png');b.close()
