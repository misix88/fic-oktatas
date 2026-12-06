from playwright.sync_api import sync_playwright
mock='''
window.__store={}; window.__w=[];
window.claude={use:async(n)=>n==='db'?{doc:(p)=>({set:async(d)=>{window.__w.push(d);window.__store[p]=d},onSnapshot:(next,err)=>{next({exists:false,metadata:{fromCache:false},data:()=>undefined});return()=>{}}})}:null};
'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1700,'height':1000}); msgs=[]
    pg.on('pageerror',lambda e:msgs.append(str(e)))
    pg.add_init_script(mock)
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500)
    pg.locator('rect.cell[data-p="KUVEX"][data-r="1"][data-c="2"]').click(force=True)
    pg.fill('#ed','134.999'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    print(pg.evaluate('window.__w'), pg.inner_text('#sync'), msgs)
    pg.screenshot(path='/tmp/app3.png')
    b.close()
