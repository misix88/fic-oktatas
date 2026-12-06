import json,re,html
d=json.load(open('app_data.json')); ad=json.load(open('ad_freq.json'))
H=html.escape
HUN={'Austria':'Ausztria','Slovakia':'Szlovákia','Ukraine':'Ukrajna','Romania':'Románia','Serbia':'Szerbia','Croatia':'Horvátország','Slovenia':'Szlovénia'}
def grp(n):
  if re.match(r'^(BRATISLAVA|KOŠICE|ŠTEFÁNIK|RUTOL)',n): return 'SK'
  if re.match(r'^(TMA LOW|LOWW|GRAZ)',n): return 'AT'
  if re.match(r'^(ARAD|NAPOC|ORADEA|SATU|TIMI)',n): return 'RO'
  if re.match(r'^(BATAJNICA|BEOGRAD|VRŠAC)',n): return 'RS'
  if re.match(r'^(MURA|MARIBOR)',n): return 'SI'
  if re.match(r'^(OSIJEK|LDTR|ZAGREB)',n): return 'HR'
  return 'HU'
def tbl(head,rows,cls=''):
  h='<table class="%s"><thead><tr>%s</tr></thead><tbody>'%(cls,''.join('<th>%s</th>'%H(x) for x in head))
  for r in rows: h+='<tr>'+''.join('<td>%s</td>'%c for c in r)+'</tr>'
  return h+'</tbody></table>'
F=lambda s:'<b class="fq">%s</b>'%H(s)
sec=[]
# 1 FIC
fic=[('BUDAPEST INFORMATION WEST','125,500','W'),('BUDAPEST INFORMATION NORTH','119,350','N'),('BUDAPEST INFORMATION NORTH-EAST','134,855 CH','NE'),('BUDAPEST INFORMATION EAST','133,000','E')]
sec.append(('fic','Budapest FIR – repüléstájékoztató szolgálat (FIC)','<p class="note">A térkép adata szerinti beosztás. <b>Ellenőrizendő:</b> az AIP ENR 2.1 táblázatának gépi kivonatában az EAST és NORTH sorok frekvenciái fordítva szerepeltek (EAST 119.350 / NORTH 133.000) – a táblázat sorcsoportos szerkezete miatt ez értelmezési hiba is lehet. Hivatalos beosztás: AIP ENR 2.1 (HungaroControl AIS).</p>'+tbl(['Hívójel','Frekvencia (MHz)','Szektor'],[[H(a),F(b),c] for a,b,c in fic])))
# 2 HU civil TMA/CTR + info
hu=[]; seen=set()
for a in d['as']:
  fq=a.get('freq')
  if fq and grp(a['name'])=='HU' and fq not in seen: seen.add(fq); hu.append((fq,a['name']))
civ=[x for x in hu if not re.search(r'KECSKEMET|PAPA|SZOLNOK',x[0])]
mil=[x for x in hu if re.search(r'KECSKEMET|PAPA|SZOLNOK',x[0])]
def split(fq):
  m=re.match(r'^(.*?)\s+([\d,]+(?:\s*/\s*[\d,]+)*)$',fq)
  return (m.group(1),m.group(2)) if m else (fq,'—')
def rowsfrom(lst):
  g={}
  for fq,n in lst: u,f=split(fq); g.setdefault((u,f),[]).append(n)
  return [[H(u),F(f) if f!='—' else '—',H(', '.join(ns[:4])+(' …' if len(ns)>4 else ''))] for (u,f),ns in g.items()]
sec.append(('hu','Magyar polgári egységek a térkép légtérfeliratai szerint (Budapest TMA/CTR, TIZ-ek)','<p class="note">A TIZ-ekhez tartozó AFIS-egységeknél a feliraton nincs frekvencia – azokat a repülőtér-lista (lent) adja.</p>'+tbl(['Egység','Frekvencia (MHz)','Légterek'],rowsfrom(civ))))
sec.append(('mil','Magyar katonai egységek (MTMA / MCTR)','<p class="note">A térképen szereplő feliratok szerint. Katonai műveleti adat: MILAIP (HM KET).</p>'+tbl(['Egység','Frekvencia (MHz)','Légterek'],rowsfrom(mil))))
# 3 neighbours by country (boxes)
by={}
for p in d['pts']:
  for r in p['rows']:
    u=(r[1] or '').strip(); f=(r[2] or '').strip()
    if u and f and f not in('—','NOTAM'): by.setdefault(p['nb'],{}).setdefault(u,set()).add(f)
nbh=''
for nb in ['Austria','Slovakia','Romania','Serbia','Croatia','Slovenia']:
  v=by.get(nb,{}); 
  nbh+='<h3>%s</h3>'%H(HUN[nb])+tbl(['Egység','Frekvencia (MHz)'],[[H(u),F(' ; '.join(sorted(fs)))] for u,fs in sorted(v.items())])
nbh+='<p class="note">Ukrajna (L\'VIV FIR): polgári forgalom elől lezárva 2022.02.24 óta (NOTAM).</p>'
sec.append(('nb','Szomszédos egységek – a FIR határpontok dobozai szerint',nbh))
# 3b neighbour airspace
nbs={}
for a in d['as']:
  fq=a.get('freq'); g=grp(a['name'])
  if fq and g!='HU': u,f=split(fq); nbs.setdefault(g,{}).setdefault((u,f),[]).append(a['name'])
nm={'AT':'Ausztria','SK':'Szlovákia','RO':'Románia','RS':'Szerbia','SI':'Szlovénia','HR':'Horvátország'}
h=''
for g in ['AT','SK','RO','RS','SI','HR']:
  if g in nbs: h+='<h3>%s</h3>'%nm[g]+tbl(['Egység','Frekvencia (MHz)','Légterek'],[[H(u),F(f) if f!='—' else '—',H(', '.join(ns[:4])+(' …' if len(ns)>4 else ''))] for (u,f),ns in nbs[g].items()])
sec.append(('nbas','Szomszédos TMA / CTR egységek – a légtérfeliratok szerint',h))
# 4 aerodromes
AD2=['LHBP','LHDC','LHNY','LHPP','LHPR','LHSM','LHUD','LHBC']
CS={'LHDC':'Debrecen Info (AFIS)','LHPR':'Per Information','LHSM':'Balaton Info','LHUD':'Szeged Information','LHPP':'Pogany Information','LHBC':'Bekescsaba Info','LHNY':'Nyiregyhaza Info'}
def fr(a): return ' ; '.join(F((z['s']+' ' if z.get('s') else '')+z['v']+' '+z['u']+(' (tartalék)' if z.get('r') and not z.get('s') else '')) for z in a['f'])
rows=[[H(a['i']),H(a['n']),H(CS.get(a['i'],'')),fr(a),H(a['rw'])] for a in ad if a['i'] in AD2]
sec.append(('ad2','AIP AD 2 repülőterek (ellenőrzött / AFIS)','<p class="note">Forrás: AIP Hungary AD 2.18 (eAIP, hatályos 2026-11-26-tól). Az AFIS-egységek hívójele a térképen szereplő; LHBP: TWR 118.715, APP 122.980, GND 121.905, DEL 134.540, ATIS 132.380 / 117.300 (BUD VOR); tartalék csatornák a táblázatban.</p>'+tbl(['ICAO','Név','Hívójel (térkép)','Frekvencia','Pálya'],rows)))
vfr=sorted([a for a in ad if a['f'] and a['i'] not in AD2],key=lambda a:(a['i'] or 'Z'+a['n']))
rows=[[H(a['i'] or '—'),H(a['n']),fr(a),H(a['rw']),H(a['u'])] for a in vfr]
sec.append(('vfr','VFR repülőterek – megadott frekvenciával','<p class="note"><b>129.910 CH:</b> LHPR (Győr-Pér) és LHBY (Bőny) is ezt adja meg; <b>129.185 CH:</b> LHSA (Szentkirályszabadja) és LHHK (Hajmáskér). Közös frekvencián figyelj a másik reptérre. A „CH” a 8,33 kHz-es csatornaazonosító.</p>'+tbl(['ICAO','Név','Frekvencia','Pálya','Frissítve'],rows,'srch')))
byf=sorted([(z['v'],a) for a in ad if a['f'] for z in a['f'] if not z.get('r')],key=lambda t:t[0])
rows=[[F(v),H((a['i'] or '—')+' – '+a['n'])] for v,a in byf]
sec.append(('byf','Repülőterek frekvencia szerint rendezve','<p class="note">Gyors kereséshez: melyik reptér használja az adott frekvenciát.</p>'+tbl(['Frekvencia (MHz)','Repülőtér'],rows,'srch')))
nil=sorted([a for a in ad if not a['f']],key=lambda a:a['i'])
sec.append(('nil','Repülőterek közzétett frekvencia nélkül (NIL)','<p class="note">A listában „NIL”. AIP AD 1.1: privát repülőterekkel felszállás előtt kapcsolatot kell felvenni az érkezés egyeztetéséhez.</p><p>'+', '.join(H(a['i']+' '+a['n'].replace(' Airport','')) for a in nil)+'; ICAO-kód nélkül: Dunabogdány, Balatonlelle, Zalacsány, Rétság, Öskü, Soltvadkert, Cserszegtomaj-Hévíz, Sülysáp, Csikéria.</p>'))
toc=''.join('<a href="#%s">%s</a>'%(i,H(t)) for i,t,_ in sec)
body=''.join('<section id="%s"><h2>%s</h2>%s</section>'%(i,H(t),c) for i,t,c in sec)
page='''<!DOCTYPE html><html lang="hu"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FIC – Frekvenciák</title>
<style>body{margin:0;font:15px/1.45 -apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#1b2631;background:#eef2f6}header{background:#1f4e79;color:#fff;padding:14px 18px}header h1{margin:0;font-size:21px}header p{margin:4px 0 0;font-size:13px;opacity:.9}
nav{position:sticky;top:0;background:#fff;border-bottom:1px solid #cfd8e3;padding:8px 12px;display:flex;flex-wrap:wrap;gap:6px;z-index:5}nav a{font-size:13px;padding:5px 9px;border:1px solid #cfd8e3;border-radius:14px;text-decoration:none;color:#1f4e79;background:#f7fafd}
main{max-width:980px;margin:0 auto;padding:10px 14px 50px}section{background:#fff;border:1px solid #cfd8e3;border-radius:10px;padding:6px 14px 14px;margin:14px 0}h2{font-size:18px;margin:10px 0 6px;color:#1f4e79}h3{font-size:15px;margin:14px 0 4px}
table{border-collapse:collapse;width:100%;font-size:14px;margin:6px 0}th,td{border:1px solid #d5dde6;padding:5px 8px;text-align:left;vertical-align:top}th{background:#eaf1f8}tbody tr:nth-child(even){background:#f8fafc}.fq{font-variant-numeric:tabular-nums;color:#0b4a6a;white-space:nowrap}.note{font-size:13px;color:#566573;background:#f6f8fa;border-left:3px solid #9bb4cc;padding:6px 10px;margin:6px 0}
#flt{width:100%;box-sizing:border-box;font-size:16px;padding:9px;margin:8px 0 0;border:1px solid #b6c3d1;border-radius:8px}footer{font-size:12px;color:#566573;padding:0 4px}@media print{nav,#flt{display:none}section{break-inside:avoid;border:0}body{background:#fff}}</style></head><body>
<header><h1>📻 Frekvenciák – Budapest FIR és hazai repülőterek</h1><p>Oktatási segédlet, műveleti használatra nem alkalmas. Légtér- és egységadatok: a FIC térkép adatbázisa; repülőterek: HungaroControl AIS VFR-kézikönyv lista (legfrissebb tétel: 2026.11.26.). Az AIP (ENR 2.1, AD 2.18) az irányadó.</p><input id="flt" type="search" placeholder="Keresés: ICAO, név, frekvencia, egység…"></header>
<nav>'''+toc+'''<a href="./">← Térkép</a></nav><main>'''+body+'''<footer><p>Összeállítva: 2026-11-28. A frekvenciák változhatnak – használat előtt ellenőrizd az érvényes AIRAC-ciklust.</p></footer></main>
<script>(function(){var i=document.getElementById('flt');i.addEventListener('input',function(){var q=i.value.trim().toLowerCase();document.querySelectorAll('tbody tr').forEach(function(r){r.style.display=!q||r.textContent.toLowerCase().indexOf(q)>=0?'':'none';});document.querySelectorAll('section').forEach(function(s){var any=[].some.call(s.querySelectorAll('tbody tr'),function(r){return r.style.display!=='none'});s.style.display=(!q||any||!s.querySelector('tbody tr'))?'':'none';});});})();</script></body></html>'''
open('frekvenciak.html','w',encoding='utf-8').write(page)
print(len(page))
