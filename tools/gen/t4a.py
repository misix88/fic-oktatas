from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.on('console',lambda c: m.append(c.text) if c.type=='error' else 0)
    data=open('/home/claude/work/gen/dem_mock.png','rb').read()
    pg.route('**/elevation-tiles-prod/**',lambda r:r.fulfill(status=200,body=data,content_type='image/png',headers={'access-control-allow-origin':'*'}))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.click('#zrt'); pg.mouse.click(800,430); pg.mouse.click(900,440); pg.wait_for_timeout(2500)
    print(pg.evaluate("RT.data? [RT.data.s.tot, RT.data.runs.length, RT.data.st]:null"), m[:5])
    pg.screenshot(path='/home/claude/work/sr1.png'); b.close()
