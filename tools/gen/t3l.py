from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e)))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.evaluate("document.querySelector('#layers').scrollIntoView()")
    pg.screenshot(path='/home/claude/work/sg1.png')
    pg.evaluate("document.querySelector('[data-g=\"places\"]').click()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('[data-l=\"towns\"]').click()"); pg.wait_for_timeout(1200)
    print(pg.evaluate("[document.querySelector('[data-g=places]').checked, document.querySelector('[data-l=towns]').checked, typeof st!=='undefined'?1:0]"), m)
    pg.screenshot(path='/home/claude/work/sg2.png'); b.close()
