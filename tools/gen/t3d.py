import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1500,'height':900}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.on('console',lambda c: m.append(c.text) if c.type=='error' else None)
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3500)
    pg.click('#z3d'); pg.wait_for_timeout(2500); pg.evaluate('0')
    pg.screenshot(path='/home/claude/work/s3a.png')
    pg.click('#v3s'); pg.wait_for_timeout(800)
    pg.screenshot(path='/home/claude/work/s3b.png')
    print(m); b.close()
