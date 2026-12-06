from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8790/fic-99b916ca/#kviz');pg.wait_for_selector('.qzp',timeout=20000);pg.wait_for_timeout(500)
    pg.screenshot(path='/tmp/q1.png')
    pg.click('.qzk[data-t="as"]');pg.wait_for_timeout(300)
    print(pg.inner_text('.qzp')[:200].replace('\n',' | '))
    print('ERRS',errs);pg.click('.qzo >> nth=0');pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/q2.png')
    pg.click('#qmap');pg.wait_for_timeout(800);pg.screenshot(path='/tmp/q3.png')
    pg.click('#qnx');pg.wait_for_timeout(300)
    # map topic
    pg.click('#qx');pg.wait_for_timeout(300)
    pg.evaluate("window.__showTabN('edu')");
    print('errs',errs);b.close()
