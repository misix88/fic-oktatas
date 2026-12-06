from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1500,'height':900})
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    pg.evaluate("document.querySelectorAll('label').forEach(l=>{if(/Ideiglenesen fenntartott/.test(l.textContent)){l.querySelector('input').click()}})")
    pg.wait_for_timeout(1500); pg.screenshot(path='s5.png'); print(errs); b.close()
