from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.click('#z3d'); pg.wait_for_timeout(3000)
    pg.click('text=Oldalnézet'); pg.wait_for_timeout(1500)
    pg.screenshot(path='v3_side.png')
    pg.click('text=Felülnézet'); pg.wait_for_timeout(1500)
    pg.screenshot(path='v3_top.png'); b.close()
