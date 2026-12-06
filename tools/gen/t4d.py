from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000); pg.click('#zrt')
    pg.evaluate("RT.pts=[[17.159,46.686],[17.80,47.60],[19.2,47.4]].map(p=>({x:p[0]*0.6794,y:p[1]})); RT.cr=6000; __rt.compute()"); pg.wait_for_timeout(800)
    pg.click('#z3d'); pg.wait_for_timeout(5000)
    pg.click('#v3b')
    pg.wait_for_timeout(2500); pg.screenshot(path='/home/claude/work/s3d_rt.png'); print(m); b.close()
