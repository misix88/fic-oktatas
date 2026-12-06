exec(open('t3g.py').read().split("with sync_playwright")[0])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1600,'height':900}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.on('console',lambda c: m.append(c.text[:300]) if (c.type=='error' and 'TUNNEL' not in c.text) else None)
    def h(route,fn):
        u=route.request.url.split('/'); y=int(u[-1].split('.')[0]); x=int(u[-2]); route.fulfill(status=200,body=fn(x,y),headers={'content-type':'image/png','access-control-allow-origin':'*'})
    pg.route('**/elevation-tiles-prod/**',lambda r:h(r,dem))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.click('#z3d'); pg.wait_for_timeout(6000)
    pg.click('#v3b'); pg.wait_for_timeout(1500)
    pg.keyboard.down('w'); pg.wait_for_timeout(1500); pg.keyboard.up('w'); pg.wait_for_timeout(600)
    pg.screenshot(path='/home/claude/work/s3h.png'); print(pg.inner_text('#v3st'), m); b.close()
