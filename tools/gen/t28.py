from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    print(pg.evaluate("(()=>{const t=document.querySelector('#traList');const l=document.querySelector('input[data-l=spT]').closest('label');return [!!t, t&&t.previousElementSibling===l, t&&t.open]})()"))
    pg.evaluate("document.querySelector('input[data-l=spT]').click()"); pg.wait_for_timeout(500)
    n=lambda: pg.evaluate("document.querySelectorAll('#map path[fill=\"#00897b\"]').length")
    a=n(); pg.evaluate("document.querySelector('[data-tr=LHTRA13]').click()"); pg.wait_for_timeout(500); print(a,n(), errs); b.close()
