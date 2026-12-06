from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.click('#z3d'); pg.wait_for_timeout(3000)
    pg.click('text=Oldalnézet'); pg.wait_for_timeout(800)
    pg.screenshot(path='s1.png')
    for _ in range(4): pg.mouse.move(750,380); pg.mouse.wheel(0,-400); pg.wait_for_timeout(300)
    pg.wait_for_timeout(1500); pg.screenshot(path='s2.png'); b.close()
