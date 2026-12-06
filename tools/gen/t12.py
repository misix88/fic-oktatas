from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); m=[]
    pg=b.new_page(viewport={'width':1500,'height':950}); pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3500)
    pg.evaluate("localStorage.clear()")
    pg.screenshot(path='/home/claude/work/map_bfis.png')
    pg.click('#tabs button[data-i="4"]'); pg.click('.edGo[data-id="h4"]'); pg.wait_for_timeout(800)
    right=pg.evaluate("window.RT.callSeq"); cand=pg.evaluate("window.__edu.EDU.cand")
    for r in right: pg.click('.edC[data-i="%d"]'%cand.index(r))
    pg.click('#edChk'); pg.wait_for_timeout(400); print(pg.evaluate("window.__edu.EDU.res"))
    pg.click('#tabs button[data-i="3"]'); pg.wait_for_timeout(300)
    pg.click('#rtstep'); pg.click('#rtplay'); pg.wait_for_timeout(8000)
    print('hold',pg.evaluate("window.__edu.AN.hold>1e8"), pg.evaluate("document.querySelector('#anmsg').textContent.slice(0,120)"))
    pg.click('#anN'); pg.wait_for_timeout(3000); print(pg.evaluate("document.querySelector('#anmsg').textContent.slice(0,160)"))
    pg.screenshot(path='/home/claude/work/an_step.png')
    pg.click('#anN'); pg.wait_for_timeout(4000); print(pg.evaluate("document.querySelector('#anmsg').textContent.slice(0,160)"))
    pg.click('#anx'); pg.wait_for_timeout(300)
    pg.click('#rtx'); pg.wait_for_timeout(300)
    # themes quick + mobile
    for t in ['th-dark','th-chart']:
        pg.click('#themes .th[data-t="%s"]'%t); pg.wait_for_timeout(300)
    pg.click('#tabs button[data-i="4"]'); pg.wait_for_timeout(300); pg.screenshot(path='/home/claude/work/edu_chart.png')
    print('ERR',m); b.close()
