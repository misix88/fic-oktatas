from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    print(pg.evaluate("document.querySelectorAll('[data-fo]').length"))
    pg.evaluate("document.querySelector('[data-l=bfis]').checked||document.querySelector('[data-l=bfis]').click()"); pg.wait_for_timeout(500)
    n=lambda: pg.evaluate("document.querySelectorAll('#map path[stroke-dasharray][fill-opacity=\".06\"]').length")
    a=n(); pg.evaluate("document.querySelector('[data-fo=\"b:WEST\"]').click()"); pg.wait_for_timeout(500); print(a,n(),errs); b.close()
