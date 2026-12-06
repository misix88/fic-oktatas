from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('dialog',lambda d:d.accept())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    n=lambda: pg.evaluate("document.querySelectorAll('#map [data-p]').length")
    print('before',n()); pg.click('#pE2'); pg.wait_for_timeout(800); print('empty',n(), pg.evaluate("document.querySelectorAll('#cntry input:checked').length"))
    pg.evaluate("document.getElementById('pG').click()"); pg.wait_for_timeout(800); print('factory',n())
    print(errs); b.close()
