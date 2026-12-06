from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
    pg=b.new_page(viewport={'width':1500,'height':900},has_touch=True)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500)
    w=lambda:pg.evaluate("document.querySelector('#map .bx rect').getAttribute('width')")
    fs=lambda:pg.evaluate("document.querySelector('#map .bx text').getAttribute('font-size')")
    print('box',w(),fs())
    pg.evaluate("var e=document.getElementById('boxK');e.value=1.5;e.dispatchEvent(new Event('input'))");print('K1.5',w(),fs())
    pg.evaluate("var e=document.getElementById('boxFs');e.value=1.4;e.dispatchEvent(new Event('input'))");print('Fs1.4',w(),fs())
    vb0=pg.evaluate("document.getElementById('map').getAttribute('viewBox')")
    pg.click('#zside');pg.wait_for_timeout(300);print('ctl display',pg.evaluate("getComputedStyle(document.getElementById('ctl')).display"),pg.evaluate("document.getElementById('map').getBoundingClientRect().width"))
    pg.click('#zside');pg.wait_for_timeout(300);print('ctl back',pg.evaluate("getComputedStyle(document.getElementById('ctl')).display"))
    # pinch via CDP touch
    cdp=pg.context.new_cdp_session(pg)
    r=pg.evaluate("(()=>{var b=document.getElementById('map').getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2]})()")
    cx,cy=r;v=pg.evaluate("document.getElementById('map').getAttribute('viewBox')");print('vb before',v)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx-50,'y':cy,'id':1},{'x':cx+50,'y':cy,'id':2}]})
    for i in range(1,8):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx-50-i*15,'y':cy,'id':1},{'x':cx+50+i*15,'y':cy,'id':2}]});pg.wait_for_timeout(30)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    print('vb after',pg.evaluate("document.getElementById('map').getAttribute('viewBox')"),pg.inner_text('#zinfo'))
    # ADAMA
    pg.click('button[data-i="2"]');pg.wait_for_timeout(300)
    print('ADAMA in WP?',pg.evaluate("fetch('waypoints.json').then(r=>r.json()).then(w=>w.filter(x=>x[0]=='ADAMA').length)"))
    print('errs',errs)
    b.close()
