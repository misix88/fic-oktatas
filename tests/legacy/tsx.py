from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/');pg.wait_for_timeout(2500)
    pg.get_by_text('Szektor',exact=False).first.click();pg.wait_for_timeout(500)
    vb=lambda:pg.evaluate("document.getElementById('map').getAttribute('viewBox')")
    print('before',vb())
    pg.locator('#sxJ0').click();pg.wait_for_timeout(300);print('no point msg:',pg.inner_text('#sxJm'))
    pg.fill('#sxP','ABULI');pg.locator('#sxJ0').click();pg.wait_for_timeout(600)
    print('after',vb(),'pick ring',pg.evaluate("document.querySelectorAll('#map circle[stroke=\"#e67e22\"]').length"));pg.screenshot(path='/tmp/sx.png');print(errs);b.close()
