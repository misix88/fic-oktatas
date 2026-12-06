from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.click('#tabs button:nth-child(3)'); pg.wait_for_timeout(1500)
    def run(tx):
        pg.fill('#rttx',tx); pg.click('#rtgo'); pg.wait_for_timeout(1800)
    run('VFR N0100A035 LHUD DCT LHDC')
    print(pg.evaluate("[document.getElementById('rtad').value, document.getElementById('rtas').value]"))
    print(pg.evaluate("RT.callDir ? RT.callDir(String).replace(/<[^>]+>/g,'') : 'none'"))
    pg.fill('#rtas','LHPR'); pg.press('#rtas','Tab'); pg.wait_for_timeout(1500)
    print(pg.evaluate("[document.getElementById('rtad').value, document.getElementById('rtas').value, RT.pts.length]"))
    run('IFR N0120A050 LHPR DCT LHBP')
    print(pg.evaluate("RT.callDir(String).replace(/<[^>]+>/g,'')"), errs); b.close()
