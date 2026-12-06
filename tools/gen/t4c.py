from playwright.sync_api import sync_playwright
import sys
def run(pts,cr,extra=''):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
        pg.on('pageerror',lambda e:m.append(str(e)))
        pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
        pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000); pg.evaluate("['spP','spR','spB','spD'].forEach(k=>{var c=document.querySelector('[data-l=\"'+k+'\"]'); if(c&&!c.checked){c.checked=true;c.dispatchEvent(new Event('change',{bubbles:true}));}})"); pg.click('#zrt')
        pg.evaluate("RT.pts=%s.map(p=>({x:p[0]*0.6794,y:p[1]})); RT.cr=%d; %s; __rt.compute()"%(pts,cr,extra))
        pg.wait_for_timeout(1500)
        t=pg.evaluate("RT.box.innerText")
        for k in ['⛔','⚠','ℹ','Koordináció']:
            i=t.find(k)
            if i>=0: print(t[max(0,i-5):i+700]); print('-----'); break
        t2=pg.evaluate("RT.box.querySelectorAll('div').length")
        print(m); b.close()
run([[18.4,46.3],[19.3,46.9]],2500)
run([[20.2,47.5],[20.8,47.6]],900,"document.getElementById('spdOn').click()")
