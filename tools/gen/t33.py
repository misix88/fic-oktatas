from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    for tx,ac in [('VFR N0100A035 LHUD DCT LHDC','c172'),('IFR N0120A050 LHPR DCT LHBP','c172')]:
        pg.evaluate("(a)=>{rtSet(true); rtLoad(a[0],a[1]);}",[tx,ac]); pg.wait_for_timeout(1500)
        print(pg.evaluate("RT.callDir ? RT.callDir(String).replace(/<[^>]+>/g,'') : 'none'"))
    print(errs); b.close()
