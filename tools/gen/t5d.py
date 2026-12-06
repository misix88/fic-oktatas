from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000); pg.click('#zrt')
    pg.fill('#rttx','VFR N0100A030 LHSM DCT GYR/N0120F065 IFR DCT BUDOP/N0120A020 VFR DCT LHBP'); pg.click('#rtgo'); pg.wait_for_timeout(800)
    print(pg.evaluate("RT.warn"), pg.evaluate("document.querySelector('#rttx').value"))
    pg.click('#z3d'); pg.wait_for_timeout(5000)
    pg.click('#v3b'); pg.wait_for_timeout(1500); pg.get_by_text('Felülnézet').click(); pg.wait_for_timeout(2500); pg.mouse.move(830,430)
    [ (pg.mouse.wheel(0,-300), pg.wait_for_timeout(120)) for _ in range(6) ]
    pg.wait_for_timeout(1500); pg.screenshot(path='/home/claude/work/s3d_pl.png'); print(m); b.close()
