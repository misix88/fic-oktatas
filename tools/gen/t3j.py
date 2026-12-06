from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1600,'height':900}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e)))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('[data-l=\"pwr\"]').click()"); pg.wait_for_timeout(1500)
    pg.screenshot(path='/home/claude/work/s2p.png')
    pg.click('#z3d'); pg.wait_for_timeout(4000); pg.click('#v3t'); pg.wait_for_timeout(1000)
    pg.screenshot(path='/home/claude/work/s3p.png'); print(m); b.close()
