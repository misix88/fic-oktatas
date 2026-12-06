from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/repterek.html');pg.wait_for_timeout(1500)
    print('badges',pg.evaluate("document.querySelectorAll('.ob.y').length"))
    for k in ['LHDC','LHBS','LHBA','LHBP','LOWW']:
        pg.evaluate("k=>{var x=L.find(function(z){return z.i===k});if(x)open(key(x))}",k);pg.wait_for_timeout(200)
        print(k,pg.inner_text('#ops')[:260].replace('\n',' | '))
        if k=='LHDC': pg.screenshot(path='/tmp/so.png')
        pg.evaluate("document.getElementById('dlg').close()")
    print('errs',errs);b.close()
