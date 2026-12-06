from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':844,'height':390},device_scale_factor=2,has_touch=True,is_mobile=True)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500)
    pg.click('#zfs');pg.wait_for_timeout(600);pg.screenshot(path='/tmp/f1.png')
    print(pg.evaluate("JSON.stringify(document.getElementById('map').getBoundingClientRect())"))
    pg.click('#zfs');pg.wait_for_timeout(300);print(pg.evaluate("document.body.className"),errs);b.close()
