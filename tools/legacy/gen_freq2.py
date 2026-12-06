import json,re,html,collections
D='cf/fic-terkep/'
d=json.load(open(D+'app_data.json')); ad=json.load(open(D+'ad_freq.json'))
H=html.escape
HUN={'Austria':'Ausztria','Slovakia':'Szlovákia','Romania':'Románia','Serbia':'Szerbia','Croatia':'Horvátország','Slovenia':'Szlovénia'}
FLAG={'Austria':'🇦🇹','Slovakia':'🇸🇰','Romania':'🇷🇴','Serbia':'🇷🇸','Croatia':'🇭🇷','Slovenia':'🇸🇮'}
def grp(n):
  if re.match(r'^(BRATISLAVA|KOŠICE|ŠTEFÁNIK|RUTOL)',n): return 'Slovakia'
  if re.match(r'^(TMA LOW|LOWW|GRAZ)',n): return 'Austria'
  if re.match(r'^(ARAD|NAPOC|ORADEA|SATU|TIMI)',n): return 'Romania'
  if re.match(r'^(BATAJNICA|BEOGRAD|VRŠAC)',n): return 'Serbia'
  if re.match(r'^(MURA|MARIBOR)',n): return 'Slovenia'
  if re.match(r'^(OSIJEK|LDTR|ZAGREB)',n): return 'Croatia'
  return 'HU'
NUM=re.compile(r'(\d{3})[.,](\d{1,3})')
def nums(s): 
  out=[]
  for a,b in NUM.findall(s or ''):
    v=a+'.'+b.ljust(3,'0')
    if v not in out: out.append(v)
  return out
def pills(fs,extra=''):
  return ' '.join('<b class="fq">%s</b>'%H(f) for f in fs)+(' <span class="ch">%s</span>'%H(extra) if extra else '') if fs else '<span class="nil">—</span>'
def split(txt):
  m=NUM.search(txt)
  if not m: return txt.strip(),[],''
  unit=txt[:m.start()].strip(); fs=nums(txt)
  tail=re.sub(r'[\d.,/\s;]+','',txt[m.start():]); rest=re.sub(r'^[\d.,\s/]+','',re.sub(r'(\d{3}[.,]\d+\s*/?\s*)+','',txt[m.start():])).strip(' /')
  return unit,fs,rest
def tbl(head,rows,cls=''):
  h='<table class="%s"><thead><tr>%s</tr></thead><tbody>'%(cls,''.join('<th>%s</th>'%H(x) for x in head))
  for r in rows: h+='<tr>'+''.join('<td>%s</td>'%c for c in r)+'</tr>'
  return h+'</tbody></table>'
sec=[]
# --- 1 FIC
fic=[('WEST','125.500',''),('NORTH','119.350',''),('NORTH-EAST','134.855','CH'),('EAST','133.000','')]
cards=''.join('<div class="card"><div class="cs">BUDAPEST INFORMATION</div><div class="sc">%s</div>%s</div>'%(H(n),pills([f],c)) for n,f,c in fic)
sec.append(('fic','Budapest FIC','<div class="cards">'+cards+'</div><p class="note"><b>Ellenőrizendő:</b> az AIP ENR 2.1 gépi kivonatában az EAST és NORTH sor frekvenciái fordítva szerepeltek (EAST 119.350 / NORTH 133.000) – lehet értelmezési hiba. Irányadó: AIP ENR 2.1.</p>'))
# --- 2 HU units (civil + mil) from airspace labels
hu={}
for a in d['as']:
  if grp(a['name'])!='HU' or not a.get('freq'): continue
  u,fs,rest=split(a['freq']); mil=bool(re.search(r'KECSKEMET|PAPA|SZOLNOK',u))
  k=(u,tuple(fs),mil); hu.setdefault(k,[]).append(a['name'])
def aslist(ns): 
  ns=sorted(set(ns)); return H(', '.join(ns[:5])+(' …' if len(ns)>5 else ''))
rows=[]
for (u,fs,mil),ns in sorted(hu.items(),key=lambda kv:(kv[0][2],kv[0][0])):
  rows.append([H(u),pills(list(fs)),'<span class="tg %s">%s</span>'%('m' if mil else 'c','katonai' if mil else 'polgári'),aslist(ns)])
sec.append(('hu','Magyar egységek (TMA / CTR / TIZ / MTMA / MCTR)','<p class="note">A térkép légtérfeliratai szerint. A TIZ AFIS-egységek frekvenciáját a repülőtér-táblázat adja. Katonai adat: MILAIP (HM KET).</p>'+tbl(['Egység','Frekvencia (MHz)','Típus','Légterek'],rows)))
# --- 3 neighbours merged
nb=collections.OrderedDict((c,{}) for c in HUN)
def add(c,u,fs,where):
  u=re.sub(r'\bTOWER\b','TWR',u)
  if u.startswith('BUDAPEST'): return
  e=nb[c].setdefault(u,{'f':[],'w':[]})
  for f in fs:
    if f not in e['f']: e['f'].append(f)
  if where and where not in e['w']: e['w'].append(where)
for p in d['pts']:
  if p['nb'] not in nb: continue
  for r in p['rows']:
    u=(r[1] or '').strip(); fs=nums(r[2]) if r[2] else []
    if u and fs and not u.upper().startswith('BUDAPEST'): add(p['nb'],u.upper(),fs,'pont: '+p['name'])
for a in d['as']:
  g=grp(a['name'])
  if g=='HU' or g not in nb or not a.get('freq'): continue
  u,fs,rest=split(a['freq'])
  if rest: u=(u+' / '+rest).strip()
  add(g,u.upper(),fs,'légtér: '+a['name'])
for c,units in nb.items():
  rows=[]
  for u,e in sorted(units.items()):
    pts=[w[6:] for w in e['w'] if w.startswith('pont: ')]; ars=[w[8:] for w in e['w'] if w.startswith('légtér: ')]
    w=''
    if pts: w+='<span class="wh">pontok:</span> '+H(', '.join(sorted(pts)))
    if ars: w+=('<br>' if w else '')+'<span class="wh">légterek:</span> '+aslist(ars)
    rows.append([H(u),pills(sorted(e['f'])),w])
  nb[c]=rows
nbh=''.join('<h3 id="c-%s">%s %s</h3>'%(c,FLAG[c],H(HUN[c]))+tbl(['Egység','Frekvencia (MHz)','Hol használatos'],nb[c]) for c in HUN)+'<p class="note">Ukrajna (L\'VIV FIR): polgári forgalom elől lezárva 2022.02.24 óta (NOTAM).</p>'
chips=''.join('<a href="#c-%s">%s %s</a>'%(c,FLAG[c],H(HUN[c])) for c in HUN)
sec.append(('nb','Szomszédos egységek','<div class="chips">'+chips+'</div>'+nbh))
# --- 4 aerodromes one table
AD2=['LHBP','LHDC','LHNY','LHPP','LHPR','LHSM','LHUD','LHBC']
CS={'LHDC':'Debrecen Info','LHPR':'Per Information','LHSM':'Balaton Info','LHUD':'Szeged Information','LHPP':'Pogany Information','LHBC':'Bekescsaba Info','LHNY':'Nyiregyhaza Info'}
def fz(a):
  main=[];res=[]
  for z in a['f']:
    lab=(z.get('s') or '').strip(); item='<span class="fz">%s<b class="fq">%s</b>%s</span>'%(('<i>%s</i> '%H(lab)) if lab else '',H(z['v']),(' <span class="ch">%s</span>'%H(z['u'])) if z.get('u') else '')
    (res if z.get('r') else main).append(item)
  h=' '.join(main)
  if res: h+='<div class="res">tartalék: '+' '.join(res)+'</div>'
  return h
have=[a for a in ad if a['f']]
rows=[]
for a in sorted(have,key=lambda a:(0 if a['i'] in AD2 else 1,a['i'] or 'Z'+a['n'])):
  typ='<span class="tg c">AD 2</span>' if a['i'] in AD2 else '<span class="tg v">VFR</span>'
  rows.append(['<b>%s</b>'%H(a['i'] or '—'),H(a['n'])+(('<br><small>%s</small>'%H(CS[a['i']])) if a['i'] in CS else ''),typ,fz(a),H(a['rw'])])
sec.append(('ad','Repülőterek','<p class="note">AD 2: ellenőrzött / AFIS (AIP AD 2.18, hatályos 2026.11.26-tól); VFR: HungaroControl AIS VFR-kézikönyv lista. <b>129.910:</b> LHPR és LHBY; <b>129.185:</b> LHSA és LHHK közös – figyeld a másik repteret. A „CH” a 8,33 kHz-es csatornaazonosító.</p><div class="chips" id="tf"><a href="#" data-t="">Mind</a><a href="#" data-t="AD 2">AD 2</a><a href="#" data-t="VFR">VFR</a></div>'+tbl(['ICAO','Név','Típus','Frekvencia','Pálya'],rows,'ads')))
# --- 5 by frequency (collapsed)
byf=collections.defaultdict(list)
for a in have:
  for z in a['f']:
    if not z.get('r'): byf[z['v']].append((a['i'] or a['n']))
rows=[[('<b class="fq">%s</b>'%H(v)),H(', '.join(ns)),'<span class="tg w">közös</span>' if len(ns)>1 else ''] for v,ns in sorted(byf.items())]
sec.append(('byf','Frekvencia szerint (repülőterek)','<p class="note">Melyik reptér használja az adott frekvenciát; a közös frekvenciák jelölve.</p>'+tbl(['Frekvencia (MHz)','Repülőtér','']  ,rows),'closed'))
nil=sorted([a for a in ad if not a['f']],key=lambda a:a['i'] or a['n'])
sec.append(('nil','Repülőterek közzétett frekvencia nélkül (NIL)','<p class="note">AIP AD 1.1: privát repülőterekkel felszállás előtt kapcsolatot kell felvenni az érkezés egyeztetéséhez.</p><p>'+', '.join(H((a['i'] or '')+' '+a['n']).strip() for a in nil)+'</p>','closed'))
toc=''.join('<a href="#%s">%s</a>'%(s[0],H(s[1].split(' (')[0])) for s in sec)
body=''.join('<details class="sec" id="%s"%s><summary>%s</summary><div class="sb">%s</div></details>'%(s[0],'' if len(s)>3 else ' open',H(s[1]),s[2]) for s in sec)
CSS='''body{margin:0;font:15px/1.45 -apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#1b2631;background:#eef2f6}header{background:#1f4e79;color:#fff;padding:14px 18px}header h1{margin:0;font-size:21px}header p{margin:4px 0 0;font-size:13px;opacity:.9}
nav{position:sticky;top:0;background:#fff;border-bottom:1px solid #cfd8e3;padding:8px 12px;display:flex;flex-wrap:wrap;gap:6px;z-index:5}nav a,.chips a{font-size:13px;padding:5px 10px;border:1px solid #cfd8e3;border-radius:14px;text-decoration:none;color:#1f4e79;background:#f7fafd}.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}.chips a.on{background:#1f4e79;color:#fff}
main{max-width:1000px;margin:0 auto;padding:10px 14px 50px}details.sec{background:#fff;border:1px solid #cfd8e3;border-radius:10px;margin:12px 0;scroll-margin-top:56px}details.sec>summary{cursor:pointer;font-size:18px;font-weight:700;color:#1f4e79;padding:11px 14px;list-style:none}details.sec>summary::before{content:"▸ ";color:#7a93ad}details.sec[open]>summary::before{content:"▾ "}.sb{padding:0 14px 14px}h3{font-size:15px;margin:16px 0 4px;color:#1b2631}
table{border-collapse:collapse;width:100%;font-size:14px;margin:6px 0}th,td{border:1px solid #d5dde6;padding:5px 8px;text-align:left;vertical-align:top}th{background:#eaf1f8;font-size:13px}tbody tr:nth-child(even){background:#f8fafc}.fq{font-variant-numeric:tabular-nums;color:#0b4a6a;white-space:nowrap;background:#e8f3fa;border-radius:5px;padding:1px 6px;display:inline-block;margin:1px 2px 1px 0}.ch{font-size:11px;color:#6b7b8c}.nil{color:#9aa7b4}.note{font-size:13px;color:#566573;background:#f6f8fa;border-left:3px solid #9bb4cc;padding:6px 10px;margin:6px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:8px 0}.card{border:1px solid #cfd8e3;border-radius:10px;padding:10px 12px;background:#f7fafd}.cs{font-size:11px;color:#6b7b8c;letter-spacing:.04em}.sc{font-size:18px;font-weight:700;margin:2px 0 6px}.card .fq{font-size:20px}
.tg{white-space:nowrap;font-size:11px;padding:1px 7px;border-radius:9px;font-weight:600}.tg.c{background:#dff0e2;color:#1e6b34}.tg.m{background:#f4dede;color:#8a2a2a}.tg.v{background:#e3e8f6;color:#2c4a8a}.tg.w{background:#fdecc8;color:#8a5a00}.wh{color:#6b7b8c;font-size:12px}.fz{display:inline-block;margin-right:8px;white-space:nowrap}.fz i{font-style:normal;font-size:12px;color:#566573}.res{font-size:12px;color:#6b7b8c;margin-top:2px}small{color:#6b7b8c}
#flt{width:100%;box-sizing:border-box;font-size:16px;padding:9px;margin:8px 0 0;border:1px solid #b6c3d1;border-radius:8px}footer{font-size:12px;color:#566573;padding:0 4px}@media print{nav,#flt,.chips{display:none}details.sec{break-inside:avoid;border:0}body{background:#fff}}@media(max-width:600px){th,td{padding:4px 5px;font-size:13px}}'''
JS='''(function(){var i=document.getElementById('flt'),tf='';function ap(){var q=i.value.trim().toLowerCase();document.querySelectorAll('tbody tr').forEach(function(r){var ok=(!q||r.textContent.toLowerCase().indexOf(q)>=0)&&(!tf||!r.closest('table.ads')||r.textContent.indexOf(tf)>=0&&r.querySelector('.tg')&&r.querySelector('.tg').textContent===tf);r.style.display=ok?'':'none';});if(q)document.querySelectorAll('details.sec').forEach(function(d){d.open=true;});}
i.addEventListener('input',ap);document.querySelectorAll('#tf a').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();tf=a.getAttribute('data-t');document.querySelectorAll('#tf a').forEach(function(x){x.classList.toggle('on',x===a);});ap();});});
nav=document.querySelectorAll('nav a[href^="#"]');nav.forEach(function(a){a.addEventListener('click',function(){var d=document.querySelector(a.getAttribute('href'));if(d&&d.tagName==='DETAILS')d.open=true;});});})();'''
page='<!DOCTYPE html><html lang="hu"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FIC – Frekvenciák</title><style>'+CSS+'</style></head><body><header><h1>📻 Frekvenciák – Budapest FIR és hazai repülőterek</h1><p>Oktatási segédlet, műveleti használatra nem alkalmas. Az AIP (ENR 2.1, AD 2.18) az irányadó. Repülőterek: HungaroControl AIS (legfrissebb tétel: 2026.11.26.).</p><input id="flt" type="search" placeholder="Keresés: ICAO, név, frekvencia, egység…"></header><nav>'+toc+'<a href="./">← Térkép</a></nav><main>'+body+'<footer><p>Összeállítva: 2026-11-30. A frekvenciák változhatnak – használat előtt ellenőrizd az érvényes AIRAC-ciklust.</p></footer></main><script>'+JS+'</script></body></html>'
open(D+'frekvenciak.html','w',encoding='utf-8').write(page); print(len(page))
