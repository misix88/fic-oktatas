from playwright.sync_api import sync_playwright
import datetime
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={'width':1400,'height':900});errs=[];reqs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:reqs.append(r.url.split('/')[-1]))
    pg.goto('http://localhost:8791/');pg.wait_for_timeout(3000)
    print('ftr:',pg.inner_text('#ftr'));print('src:',pg.inner_text('#ft span'))
    print('rail/vill loaded at start:',[r for r in reqs if r in('railways.json','villages.json')],'notes:',pg.evaluate("[...document.querySelectorAll('.ldnote')].map(n=>n.id)"))
    # turn on rail layer via state
    lab=pg.locator('#ctl label',has_text='Vasút').first
    print('rail label found',lab.count())
    pg.evaluate("(()=>{var i=document.querySelector('input[data-l=rail]');i.checked=true;i.dispatchEvent(new Event('change',{bubbles:true}));})()");pg.wait_for_timeout(1500)
    print('after rail on:',[r for r in reqs if r in('railways.json','villages.json')])
    # failure
    p2=b.new_page();p2.route('**/navaids.json',lambda r:r.fulfill(status=404,body='x'));p2.goto('http://localhost:8791/');p2.wait_for_timeout(2500)
    print('fail note:',p2.evaluate("(document.getElementById('ldErr')||{}).innerText"))
    # stale
    p3=b.new_page()
    try:
        p3.clock.install(time=datetime.datetime(2027,1,22,9,0));
    except Exception as e: print('clock err',e)
    p3.goto('http://localhost:8791/');p3.wait_for_timeout(2500)
    print('stale ftr:',p3.inner_text('#ftr'));print('stale note:',p3.evaluate("(document.getElementById('dsNote')||{}).innerText"))
    pg.screenshot(path='/tmp/ld.png');print('errs',errs);b.close()
