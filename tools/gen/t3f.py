import io, math
from PIL import Image
from playwright.sync_api import sync_playwright
def tile(x,y):
    im=Image.new('RGB',(256,256)); px=im.load()
    for j in range(256):
        for i in range(256):
            gx=x*256+i; gy=y*256+j
            h=1500*(0.5+0.5*math.sin(gx/45))*(0.5+0.5*math.sin(gy/60))
            v=h+32768; px[i,j]=(int(v//256),int(v)%256,int((v-int(v))*256))
    b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1500,'height':900}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.on('console',lambda c: m.append(c.text) if c.type=='error' else None)
    def h(route):
        u=route.request.url.split('/'); y=int(u[-1].split('.')[0]); x=int(u[-2])
        route.fulfill(status=200,body=tile(x,y),headers={'content-type':'image/png','access-control-allow-origin':'*'})
    pg.route('**/elevation-tiles-prod/**',h)
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.click('#z3d'); pg.wait_for_timeout(6000)
    print(pg.inner_text('#v3st'))
    pg.click('#v3s'); pg.wait_for_timeout(500)
    pg.mouse.move(700,450)
    for i in range(10): pg.mouse.wheel(0,-300); pg.wait_for_timeout(100)
    pg.wait_for_timeout(800); pg.screenshot(path='/home/claude/work/s3d.png'); print(m); b.close()
