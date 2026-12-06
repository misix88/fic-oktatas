from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.click('#z3d'); pg.wait_for_timeout(2500)
    r=pg.evaluate("window.__v3items.filter(i=>/MTMA|BUDAPEST TMA|TIZ|BÉK/.test(i.name)).map(i=>i.name+' '+i.lo+'-'+i.hi+' n='+i.p.length).join('\\n')")
    print(r); b.close()
