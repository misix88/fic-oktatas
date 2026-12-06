from playwright.sync_api import sync_playwright
mock='''
window.__w=[];
window.claude={use:async(n)=>n==='db'?{doc:(p)=>({set:async(d)=>{window.__w.push(d)},onSnapshot:(next,err)=>{next({exists:false,metadata:{fromCache:false},data:()=>undefined});return()=>{}}})}:null};
'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1700,'height':1000}); msgs=[]
    pg.on('pageerror',lambda e:msgs.append(str(e))); pg.add_init_script(mock)
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500)
    h=pg.locator('rect.hdr[data-i="0"]'); bb=h.bounding_box(); print(bb)
    x,y=bb['x']+bb['width']/2,bb['y']+bb['height']/2
    pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+300,y+300,steps=8); pg.mouse.up(); pg.wait_for_timeout(500)
    print(pg.evaluate('window.__w'), msgs)
    pg.screenshot(path='/tmp/app4.png')
    h2=pg.locator('rect.hdr[data-i="0"]'); b2=h2.bounding_box(); print(b2)
    bb2=h2.bounding_box(); pg.mouse.click(bb2["x"]+20,bb2["y"]+5); pg.mouse.click(bb2["x"]+20,bb2["y"]+5); pg.wait_for_timeout(300); print(pg.locator('rect.hdr[data-i="0"]').bounding_box(), pg.evaluate('window.__w')[-1])
    b.close()
