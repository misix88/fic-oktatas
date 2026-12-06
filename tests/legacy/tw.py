from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/api/wx*',lambda r:r.fulfill(json={'metar':{'LHBP':{'raw':'METAR LHBP 301630Z 29008KT 9999 SCT040 06/02 Q1020','t':1764520200,'cat':'VFR','wdir':290,'wspd':8,'visib':6,'temp':6,'dewp':2,'altim':1020}},'taf':{'LHBP':{'raw':'TAF LHBP 301100Z 3012/3112 30008KT 9999 SCT040','issue':1764500000}},'err':[],'src':'teszt'}))
    pg.goto('http://localhost:8791/repterek.html');pg.wait_for_timeout(1500)
    pg.evaluate("var x=L.find(function(z){return z.i==='LHBP'});open(key(x))");pg.wait_for_timeout(500)
    print(pg.inner_text('#wx')[:400]);pg.screenshot(path='/tmp/sw.png')
    pg.evaluate("document.getElementById('dlg').close()")
    pg.unroute('**/api/wx*')
    pg.evaluate("var x=L.find(function(z){return z.i==='LHDC'});open(key(x))");pg.wait_for_timeout(500)
    print(pg.inner_text('#wx')[:200]);print('errs',errs);b.close()
