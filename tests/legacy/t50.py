from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('http://localhost:8790/fic-99b916ca/');pg.wait_for_selector('#map .bx',timeout=20000);pg.wait_for_timeout(1500)
    r=pg.evaluate("""(()=>{var out=[];for(var i=0;i<4000;i++){var t=['unit','freq','country','where','which'][i%5];var q=window.__genQ(t);if(q&&/DEGET/.test(q.t+JSON.stringify(q.exp||'')+JSON.stringify(q.opts||'')))out.push({t:q.t,o:q.opts,a:q.ans,e:q.exp});}return out.slice(0,12)})()""")
    for x in r: print(json.dumps(x,ensure_ascii=False))
    b.close()
