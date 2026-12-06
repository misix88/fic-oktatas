from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':1500,'height':900}); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/'); pg.wait_for_timeout(4000)
    print(pg.evaluate("[...document.querySelectorAll('.tabs button, [role=tab], #tabs *')].map(e=>e.textContent.trim()).filter(x=>x&&x.length<14).slice(0,8)"))
    pg.click('#z3d'); pg.wait_for_timeout(3000)
    pg.evaluate("document.getElementById('v3ed').value=3; document.getElementById('v3ed').dispatchEvent(new Event('input'))"); pg.wait_for_timeout(1200)
    pg.screenshot(path='s6.png'); print(errs); b.close()
