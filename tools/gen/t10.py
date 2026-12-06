import json
from playwright.sync_api import sync_playwright
R=[('s1','VFR N0100A035 LHUD DCT LHDC','c172'),('s2','VFR N0100A025 LRAR DCT LHUD','c172'),('s3','VFR N0110A045 LHPR DCT LHSM','da62'),
   ('s4','VFR N0110A045 LHPP DCT LHNY','c172'),('s5','VFR N0100A030 LDOS DCT LHPP','c172'),('s6','VFR N0100A035 LOWW DCT SOPRO DCT LHPR','c172'),
   ('s7','VFR N0100A040 LZKZ DCT LHNY','c172'),('s8','VFR N0100A030 LRSM DCT LHDC','c172'),('s9','VFR N0100A030 LHNY DCT LONLA','c172'),
   ('s10','VFR N0120A045 LHBP DCT LHDC','da62'),('s11','VFR N0100A030 LHSM DCT DIMLO','c172'),('s12','VFR N0090A025 LHKV DCT LHPP','c172'),
   ('s13','IFR N0120A050 LHPR DCT LHBP','da62'),('s14','VFR N0100A040 LHUD DCT DEGET DCT LRAR','c172'),('s15','VFR N0100A030 LHDC DCT LROD','c172'),
   ('s16','VFR N0100A035 LHTL DCT LHUD','c172'),('s17','VFR N0100A035 LYSU DCT LHUD','c172'),('s18','VFR N0100A040 LHBS DCT LHSM','c172'),('s19','VFR N0110A040 LHPR DCT LHKE DCT LHUD','c172')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); m=[]
    pg=b.new_page(viewport={'width':1500,'height':950}); pg.on('pageerror',lambda e:m.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort())
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3500)
    print('tabs',pg.evaluate("[].map.call(document.querySelectorAll('#tabs button'),function(b){return b.textContent})"))
    for sid,tx,ac in R:
        pg.evaluate("([t,a])=>window.__edu.rtLoad(t,a)",[tx,ac]); pg.wait_for_timeout(500)
        r=pg.evaluate("({w:window.RT.warn, c:window.RT.callSeqX, n:window.RT.pts.length, ev:[].map.call(window.RT.box.querySelectorAll('li'),function(l){return l.textContent.slice(0,140)}).filter(function(t){return /BFIC|szektor|ukrán|egymás/.test(t)})})")
        print(sid,tx,'|',r['n'],r['w'],'\n   SEQ:',r['c']); 
        for e in r['ev'][:8]: print('     -',e)
    pg.screenshot(path='/home/claude/work/t10.png')
    print('ERR',m); b.close()
