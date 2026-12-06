from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.add_init_script("window.__v3filter=function(i){return /BUDAPEST (TMA|CTR)/.test(i.name)}")
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.click('#z3d'); pg.wait_for_timeout(3000)
    pg.evaluate("document.getElementById('v3l').click(); document.getElementById('v3p').click()")
    pg.click('text=Repülés Budapest fölött'); pg.wait_for_timeout(2500)
    pg.wait_for_timeout(1500); pg.screenshot(path='s7.png'); b.close()
