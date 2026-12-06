from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); m=[]
    pg=b.new_page(viewport={'width':1500,'height':950}); pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("var i=document.querySelector('[data-l=pipe]'); i.checked=true; i.dispatchEvent(new Event('change',{bubbles:true}));var g=document.querySelector('[data-g=infra]'); if(g&&!g.checked){g.checked=true;g.dispatchEvent(new Event('change',{bubbles:true}))}"); pg.wait_for_timeout(800)
    pg.click('#tabs button[data-i="0"]'); 
    pg.evaluate("[].slice.call(document.querySelectorAll('[data-l=countries],[data-l=as_ALL]')).forEach(function(i){})")
    pg.screenshot(path='/home/claude/work/pipe.png'); print(pg.evaluate("document.querySelectorAll('#map path[stroke-dasharray]').length"), m); b.close()
