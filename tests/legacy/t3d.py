from playwright.sync_api import sync_playwright
import sys
sizes=[(1366,768),(1920,1080),(1280,720),(800,900),(390,780)]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for w,h in sizes:
        ctx=b.new_context(viewport={'width':w,'height':h},has_touch=(w<500),is_mobile=(w<500))
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
        pg.evaluate("document.getElementById('z3d').click()");pg.wait_for_timeout(2500)
        print(w,h,'cls',pg.evaluate("document.getElementById('v3')&&document.getElementById('v3').className"),'errs',errs[:2])
        pg.screenshot(path=f'/tmp/s3d_{w}.png')
        ctx.close()
    b.close()
