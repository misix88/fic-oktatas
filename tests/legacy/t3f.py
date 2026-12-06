from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    ctx=b.new_context(viewport={'width':390,'height':780},has_touch=True,is_mobile=True);pg=ctx.new_page()
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('z3d').click()");pg.wait_for_timeout(2000)
    pg.evaluate("document.getElementById('v3tg').click()");pg.wait_for_timeout(500)
    print(pg.evaluate("document.getElementById('v3').className"));pg.screenshot(path='/tmp/s3d_m_open.png');b.close()
