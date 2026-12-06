from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/repterek.html');pg.wait_for_timeout(1500)
    for k in ['LHUD','LHER','LHBP','LHHM','LHPA']:
        pg.evaluate("k=>{var x=byK(k)||L.find(function(z){return z.i===k});open(key(x))}",k)
        pg.wait_for_timeout(300)
        print(k,pg.inner_text('#chs')[:160].replace('\n',' | '),'||',pg.inner_text('#rw')[:160].replace('\n',' '))
        if k=='LHBP': pg.screenshot(path='/tmp/s210.png')
        pg.evaluate("document.getElementById('dlg').close()")
    print('errs',errs);b.close()
