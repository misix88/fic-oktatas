from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); m=[]
    pg=b.new_page(viewport={'width':1400,'height':900}); pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('file:///home/claude/work/FIC_terkep_egyfajlos.html'); pg.wait_for_timeout(5000)
    pg.click('#tabs button[data-i="4"]'); pg.click('.edGo[data-id="h1"]'); pg.wait_for_timeout(1000)
    print(pg.evaluate("window.RT.callSeqX"), pg.evaluate("document.querySelectorAll('#eduHost .edC').length"))
    print('ERR',m); b.close()
