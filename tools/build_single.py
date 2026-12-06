import os as _os
HERE=_os.path.dirname(_os.path.abspath(__file__)); ROOT=_os.path.abspath(_os.path.join(HERE,'..'))

import json,base64,re
A=_os.path.join(ROOT,'public')+'/'
h=open(A+'index.html',encoding='utf-8').read()
keys={'app':'app_data.json','edits':'edits.json','geo':'geo_extra.json','ap':'airports.json','rail':'railways.json','towns':'towns.json','nav':'navaids.json','wp':'waypoints.json','pp':'pipelines.json','hs':'hu_special.json','vill':'villages.json','w2':'water2.json','rw':'runways.json','pw':'powerlines.json'}
inl={k:json.load(open(A+v,encoding='utf-8')) for k,v in keys.items()}
for k,v in keys.items():
    h,n=re.subn(r"fetch\('%s'\)"%re.escape(v),"Promise.resolve({ok:true,json:function(){return window.__INL.%s}})"%k,h); print(v,n)
png='data:image/png;base64,'+base64.b64encode(open(A+'terrain.png','rb').read()).decode()
h=h.replace("'terrain.png'","'%s'"%png).replace('"terrain.png"','"%s"'%png)
h=h.replace('<script>','<script>window.__INL='+json.dumps(inl,ensure_ascii=False)+';</script>\n<script>',1)
open(_os.path.join(ROOT,'build','FIC_terkep_egyfajlos.html'),'w',encoding='utf-8').write(h)
