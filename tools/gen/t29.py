from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('dialog',lambda d:d.accept())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    c=lambda: pg.evaluate("[document.querySelectorAll('[data-l]').length, document.querySelectorAll('[data-l]:checked').length, document.querySelectorAll('#cntry input:checked').length, document.querySelectorAll('#cntry input').length]")
    print('start',c())
    pg.evaluate("document.getElementById('pM').click()"); pg.wait_for_timeout(1500); print('all',c(), errs)
    pg.evaluate("document.getElementById('pG').click()"); pg.wait_for_timeout(500); print('factory',c()); b.close()
