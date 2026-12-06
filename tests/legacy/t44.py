from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500)
    pg.evaluate("document.getElementById('z3d').click()");pg.wait_for_selector('#v3g',timeout=20000);pg.wait_for_timeout(2500)
    print('classes',pg.evaluate("document.getElementById('v3').className"))
    pg.screenshot(path='/tmp/m1.png')
    cdp=ctx.new_cdp_session(pg)
    def snap():return pg.evaluate("(()=>{var s=window.__v3s;return s?JSON.stringify(s):''})()")
    # expose state?
    print('hook',pg.evaluate("typeof window.__v3snap"), pg.evaluate("window.V3 ? 'V3' : 'noV3'"))
    # one finger drag
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':200,'y':300,'id':1}]})
    for i in range(1,10): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':200+i*10,'y':300+i*4,'id':1}]});pg.wait_for_timeout(20)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    pg.wait_for_timeout(300);pg.screenshot(path='/tmp/m2.png')
    # panel toggle
    pg.click('#v3tg');pg.wait_for_timeout(300);pg.screenshot(path='/tmp/m3.png')
    pg.click('#v3fr');pg.wait_for_timeout(300)
    print('mode after fr',pg.evaluate("document.getElementById('v3m').value"),pg.evaluate("document.getElementById('v3').className"))
    # joystick push forward
    r=pg.evaluate("(()=>{var b=document.getElementById('v3jb').getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2]})()")
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':r[0],'y':r[1],'id':5}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':r[0],'y':r[1]-50,'id':5}]})
    pg.wait_for_timeout(1500);pg.screenshot(path='/tmp/m4.png')
    print('readout',pg.inner_text('#v3h')[:120].replace('\n',' | '))
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    print('errs',errs);b.close()
