from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    m=[]
    pg=b.new_page(viewport={'width':1500,'height':950}); pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    pg.screenshot(path='/home/claude/work/d_classic.png')
    for t in ['th-modern','th-dark','th-chart','th-hc']:
        pg.click('#themes .th[data-t="%s"]'%t); pg.wait_for_timeout(500); pg.screenshot(path='/home/claude/work/d_%s.png'%t)
    pg.click('#tabs button[data-i="2"]'); pg.wait_for_timeout(200); print(pg.evaluate("document.querySelectorAll('#ctl details.sec').length"))
    pg.click('#tabs button[data-i="0"]')
    pg.fill('#q','OKORA'); pg.wait_for_timeout(500); print(pg.evaluate("document.getElementById('qres').children.length"))
    pg.click('#zrt'); pg.wait_for_timeout(300)
    mb=b.new_page(viewport={'width':400,'height':800},has_touch=True); mb.on('pageerror',lambda e:m.append(str(e))); mb.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    mb.goto('http://localhost:8765/index.html'); mb.wait_for_timeout(3000); mb.screenshot(path='/home/claude/work/d_mob1.png')
    mb.click('#fab'); mb.wait_for_timeout(500); mb.screenshot(path='/home/claude/work/d_mob2.png')
    print(m); b.close()
