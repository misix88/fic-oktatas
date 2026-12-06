from playwright.sync_api import sync_playwright
import json,datetime,time
W={"checked":int(time.time()*1000),"base":"2026-11-26","published":["2027-01-21"],"effective":[],"latest":"2027-01-21",
 "pages":{"LH-ENR-4.4.1":{"add":16,"rem":8,"ex":[]},"LH-ENR-5.6":{"add":2,"rem":1,"ex":[]}},
 "pts":[{"n":"BABOX","ours":False,"old":"465345N0194059E (D)","neu":"465345N0194059E (D) (I)","coord":False},{"n":"SOPRO","ours":True,"old":"473516N0164809E (EX)","neu":"473516N0164809E (EX) Only below 9500 FT AMSL","coord":False}]}
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    a=b.new_page(viewport={'width':1400,'height':900});a.on('pageerror',lambda e:errs.append(str(e)))
    a.goto('http://localhost:8791/');a.wait_for_timeout(2500);print('no worker ftr:',a.inner_text('#ftr'))
    a.click('#ftr');a.wait_for_timeout(300);print('no worker info:',a.inner_text('#dsInfo')[:160].replace('\n',' | '))
    m=b.new_page(viewport={'width':1400,'height':900});m.on('pageerror',lambda e:errs.append(str(e)))
    m.route('**/api/airac',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps(W)))
    m.goto('http://localhost:8791/');m.wait_for_timeout(2500);print('worker ftr:',m.inner_text('#ftr'))
    m.click('#ftr');m.wait_for_timeout(300);print('info:',m.inner_text('#dsInfo').replace('\n',' | ')[:700]);m.screenshot(path='/tmp/air.png')
    s=b.new_page();s.clock.install(time=datetime.datetime(2027,1,22,9,0));s.route('**/api/airac',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps(W)))
    s.goto('http://localhost:8791/');s.wait_for_timeout(2500);print('stale ftr:',s.inner_text('#ftr'));print('stale note:',s.inner_text('#dsNote')[:200])
    print('errs',errs);b.close()
