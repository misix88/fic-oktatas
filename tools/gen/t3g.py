import io, math
from PIL import Image
from playwright.sync_api import sync_playwright
def dem(x,y):
    im=Image.new('RGB',(256,256)); px=im.load()
    for j in range(256):
        for i in range(256):
            gx=x*256+i; gy=y*256+j; h=1800*(0.5+0.5*math.sin(gx/45))*(0.5+0.5*math.sin(gy/60)); v=h+32768; px[i,j]=(int(v//256),int(v)%256,int((v-int(v))*256))
    b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
def sat(x,y):
    im=Image.new('RGB',(256,256),((x*37)%255,(y*61)%255,120)); b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1600,'height':900}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e)+(e.stack or '')[:400])); pg.on('console',lambda c: m.append(c.text) if (c.type=='error' and 'TUNNEL' not in c.text) else None)
    def h(route,fn):
        u=route.request.url.split('/'); 
        try: y=int(u[-1].split('.')[0]); x=int(u[-2])
        except: y=int(u[-2]); x=int(u[-1])
        route.fulfill(status=200,body=fn(x,y),headers={'content-type':'image/png','access-control-allow-origin':'*'})
    pg.route('**/elevation-tiles-prod/**',lambda r:h(r,dem))
    pg.route('**/arcgisonline.com/**',lambda r:h(r,sat))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.click('#z3d'); pg.wait_for_timeout(5000)
    pg.select_option('#v3tx','esri'); pg.wait_for_timeout(4000)
    pg.select_option('#v3mg','m'); pg.click('#v3s'); pg.wait_for_timeout(500)
    pg.mouse.move(900,430)
    for i in range(10): pg.mouse.wheel(0,-300); pg.wait_for_timeout(100)
    pg.wait_for_timeout(800); pg.screenshot(path='/home/claude/work/s3e.png')
    # toggle a sidebar layer -> rebuild
    pg.evaluate("document.querySelector('[data-l=\"water\"]') && document.querySelector('[data-l=\"water\"]').click()")
    pg.wait_for_timeout(3500); print(pg.inner_text('#v3st'), pg.input_value('#v3mg'), pg.input_value('#v3tx'))
    pg.screenshot(path='/home/claude/work/s3f.png'); print(m); b.close()
