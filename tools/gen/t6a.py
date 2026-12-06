from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000); pg.click('#zrt')
    pg.fill('#rttx','VFR N0100A030 LHSM DCT GYR/N0120F065 DCT LHPR'); pg.click('#rtgo'); pg.wait_for_timeout(800)
    for k in ['std','c172','da62','h135','b38m','b748','jas39','l39ng']:
        pg.select_option('#rtac',k); pg.wait_for_timeout(400)
        print(k, pg.evaluate("(function(){var l=[].slice.call(document.querySelectorAll('li')).map(function(x){return x.textContent}).filter(function(t){return /emelked|süllyed/.test(t)});return l.join(' | ')})()"))
    print(m); b.close()
