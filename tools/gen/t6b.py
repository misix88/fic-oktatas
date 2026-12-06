from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("['wpEX','wpAD','wpI','wpN','wpV','wpT'].forEach(function(k){var i=document.querySelector('[data-l='+k+']'); i.checked=true; i.dispatchEvent(new Event('change',{bubbles:true}))})"); pg.wait_for_timeout(800)
    print(pg.evaluate("document.querySelectorAll('g.wp').length"), pg.evaluate("[].slice.call(document.querySelectorAll('[data-l^=wp]')).map(function(x){return x.getAttribute('data-l')})"))
    pg.screenshot(path='/home/claude/work/wp.png')
    pg.click('#zrt'); pg.fill('#rttx','VFR N0100A030 BP865 DCT SM003 DCT DC004'); pg.click('#rtgo'); pg.wait_for_timeout(800)
    print(pg.evaluate("RT.warn"), pg.evaluate("RT.pts.length"))
    print(m); b.close()
