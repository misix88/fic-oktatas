import sys
from playwright.sync_api import sync_playwright
flt=sys.argv[1]; out=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.add_init_script("window.__v3filter=function(i){return /%s/.test(i.name)}"%flt)
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.click('#z3d'); pg.wait_for_timeout(3000)
    pg.evaluate("document.getElementById('v3l').click(); document.getElementById('v3p').click()")
    pg.click('text=Oldalnézet'); pg.wait_for_timeout(500)
    for _ in range(int(__import__("os").environ.get("W","25"))): pg.mouse.move(850,380); pg.mouse.wheel(0,-300); pg.wait_for_timeout(120)
    pg.wait_for_timeout(1500); pg.screenshot(path=out); b.close()
