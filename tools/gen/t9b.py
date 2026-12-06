from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1500,'height':950}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.click('#tabs button[data-i="4"]'); pg.click('#rtStart'); pg.wait_for_timeout(1000)
    print(pg.evaluate("[document.getElementById('stagewrap').clientWidth, document.getElementById('ctl').offsetWidth, document.getElementById('sheet').style.transform, document.getElementById('stagewrap').scrollWidth]"))
    pg.evaluate("window.__fit()"); pg.wait_for_timeout(300)
    print(pg.evaluate("[document.getElementById('stagewrap').clientWidth, document.getElementById('sheet').style.transform]")); b.close()
