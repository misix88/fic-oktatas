import os as _os
HERE=_os.path.dirname(_os.path.abspath(__file__)); ROOT=_os.path.abspath(_os.path.join(HERE,'..'))

import json,re,html,collections
D=_os.path.join(ROOT,'public')+'/'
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
import json as _j
sec_nb=None
def aslist(ns):
  ns=sorted(set(ns)); return ', '.join(ns[:5])+(' …' if len(ns)>5 else '')
# ---- szomszédos egységek (országonként)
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
NB={}
for c,units in nb.items():
  rows=[]
  for u,e in sorted(units.items()):
    pts=[w[6:] for w in e['w'] if w.startswith('pont: ')]; ars=[w[8:] for w in e['w'] if w.startswith('légtér: ')]
    w=[]
    if pts: w.append('pontok: '+', '.join(sorted(pts)))
    if ars: w.append('légterek: '+aslist(ars))
    rows.append({'u':u,'f':sorted(e['f']),'w':w})
  NB[c]={'n':HUN[c],'flag':FLAG[c],'rows':rows}
# ---- repterek (egységes forrás: repterek.json)
R=json.load(open(D+'repterek.json'))
def ap(a):
  return {'i':a.get('i') or '','n':a['n'],'t':a.get('t') or '','fq':[[z[0],z[1],z[2],z[3]] for z in (a.get('fq') or [])]}
APS={c:[ap(a) for a in sorted(R,key=lambda a:(a.get('i') or 'Z',a['n'])) if a['c']==c] for c in ('big','mil','small')}
# katonai MTMA/MCTR egységek (AIP ENR 2.1)
MIL=[{'u':'KECSKEMET APP (MTMA)','f':['120.250'],'x':'UHF 277.850 – előzetes koordinációval'},{'u':'KECSKEMET TWR (MCTR)','f':['135.750'],'x':'UHF 379.750'},{'u':'PAPA APP (MTMA)','f':['131.250'],'x':'UHF 278.600'},{'u':'PAPA TWR (MCTR)','f':['129.500'],'x':'UHF 388.225'},{'u':'SZOLNOK APP (MTMA)','f':['127.750'],'x':'UHF 343.150'},{'u':'SZOLNOK TWR (MCTR)','f':['130.250'],'x':'UHF 267.500'}]
FIC=[['NORTH','119.350',''],['WEST','125.500',''],['EAST','133.000',''],['NORTH-EAST','134.855','CH']]
ACCP=['118.465','120.380','120.465','120.785','120.985','122.265','123.665','126.935','127.105','127.210','127.860','128.105','129.860','130.580','132.790','133.205','133.535','134.365','135.115','135.205','135.555','136.215','136.380']
ACCS={'127.105','130.580'}  # standby
SECT=[['WEST 0','LHCCW0','9500 ft – FL305','alsó (LOW)'],['EAST 0','LHCCE0','9500 ft – FL305','alsó (LOW)'],['SOUTH 0','LHCCS0','9500 ft – FL305','alsó (LOW)'],['NORTH 0','LHCCN0','9500 ft – FL305','alsó (LOW)']]
DATA={'aps':APS,'mil':MIL,'fic':FIC,'accp':ACCP,'accs':sorted(ACCS),'sect':SECT,'nb':NB,'ver':'2026-11-30'}
CSS='''
:root{--bg:#0f1720;--c:#17212d;--c2:#1f2c3a;--t:#e6edf3;--m:#8fa1b3;--a:#4aa3ff;--ok:#3fb950;--w:#e3b341;--bad:#f85149}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--t);font:14px system-ui,sans-serif}
header{position:sticky;top:0;z-index:5;background:var(--bg);padding:10px 12px;border-bottom:1px solid #263545}
h1{font-size:16px;margin:0 0 8px}h1 small{color:var(--m);font-weight:400}h1 a{color:var(--a);font-size:13px;font-weight:400;margin-left:10px;text-decoration:none}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
input,button{background:var(--c);color:var(--t);border:1px solid #2c3d50;border-radius:8px;padding:8px 10px;font:inherit}
#q{flex:1;min-width:200px}button{cursor:pointer}button:hover{border-color:var(--a)}button.on{background:var(--a);color:#001;border-color:var(--a)}
#cnt{color:var(--m);margin:8px 12px}main{padding:0 12px 40px;max-width:1100px;margin:0 auto}
section{margin:14px 0}section>h2{font-size:15px;margin:0 0 6px;color:var(--a)}section>h2 small{color:var(--m);font-weight:400}
.note{color:var(--m);font-size:13px;border-left:3px solid #2c3d50;padding:4px 10px;margin:6px 0}
table{width:100%;border-collapse:collapse;background:var(--c);border-radius:8px;overflow:hidden}th,td{padding:7px 10px;text-align:left;border-bottom:1px solid #1d2a38;vertical-align:top}
th{background:#13202c;color:var(--m);font-weight:600;white-space:nowrap}tr:hover td{background:var(--c2)}
.fq{display:inline-block;background:#12304d;color:#9fd0ff;border-radius:6px;padding:2px 7px;margin:1px 5px 2px 0;font-variant-numeric:tabular-nums;white-space:nowrap}
.fq i{font-style:normal;color:#7fa6c8;font-size:12px;margin-right:4px}.fq small{color:#6f8aa3;margin-left:3px}.fq.s{background:#3b3010;color:var(--w)}
.res{color:var(--m);font-size:12px;margin-top:2px}.nil{color:#5f7184}.sh{font-size:11px;background:#3b3010;color:var(--w);border-radius:9px;padding:1px 6px;margin-left:4px}
.ic{font-weight:700;color:var(--a);white-space:nowrap}.ic a{color:inherit;text-decoration:none;border-bottom:1px dotted #4aa3ff}.w{color:var(--m);font-size:12px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;margin:6px 0}.card{background:var(--c);border:1px solid #2c3d50;border-radius:10px;padding:10px}.cs{color:var(--m);font-size:11px}.sc{font-size:16px;font-weight:700;margin:2px 0 4px}
@media(max-width:700px){th:nth-child(n+4),td:nth-child(n+4){display:none}}
@media print{header{position:static}button{display:none}}
'''
JS=r'''
var D=DATA,Q=document.getElementById('q'),cur='',SEC=[];
function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function pill(f,l,u,s){return '<span class="fq'+(s?' s':'')+'">'+(l?'<i>'+E(l)+'</i>':'')+E(f)+(u?'<small>'+E(u)+'</small>':'')+'</span>'}
var SH={};['big','small'].forEach(function(c){D.aps[c].forEach(function(a){a.fq.forEach(function(z){if(!z[3]){(SH[z[1]]=SH[z[1]]||[]).push(a.i||a.n)}})})});
function apRows(L){return L.map(function(a){var m=a.fq.filter(function(z){return !z[3]}),r=a.fq.filter(function(z){return z[3]});
 var h=m.length?m.map(function(z){var sh=SH[z[1]]&&SH[z[1]].length>1?'<span class="sh" title="közös: '+E(SH[z[1]].join(', '))+'">közös</span>':'';return pill(z[1],z[0],z[2])+sh}).join(''):'<span class="nil">nincs közzétett frekvencia (NIL)</span>';
 if(r.length)h+='<div class="res">tartalék: '+r.map(function(z){return E((z[0]||'').replace(' tartalék',''))+' '+E(z[1])}).join(' · ')+'</div>';
 return '<tr><td class="ic">'+(a.i?'<a href="repterek#'+E(a.i)+'" title="Adatlap">'+E(a.i)+'</a>':'—')+'</td><td>'+E(a.n)+(a.t?'<div class="w">'+E(a.t)+'</div>':'')+'</td><td>'+h+'</td></tr>'}).join('')}
function tb(h,rows){return '<table><thead><tr>'+h.map(function(x){return'<th>'+x+'</th>'}).join('')+'</tr></thead><tbody>'+rows+'</tbody></table>'}
function sec(id,t,sub,body){SEC.push({id:id,h:'<section id="s-'+id+'"><h2>'+t+(sub?' <small>'+sub+'</small>':'')+'</h2>'+body+'</section>',t:t})}
sec('big','Magyar nagy repterek','AIP AD 2.18 – ellenőrzött / AFIS',tb(['ICAO','Név','Frekvenciák'],apRows(D.aps.big)));
sec('mil','Katonai repterek','MILAIP / AIP ENR 2.1 – MTMA / MCTR',tb(['ICAO','Név','VHF','UHF / megjegyzés'],D.aps.mil.map(function(a){var nm={LHKE:'KECSKEMET',LHPA:'PAPA',LHSN:'SZOLNOK'}[a.i],us=nm?D.mil.filter(function(u){return u.u.indexOf(nm)===0}):[];return'<tr><td class="ic">'+E(a.i)+'</td><td>'+E(a.n)+'</td><td>'+(us.length?us.map(function(u){return'<span class="fql"><i>'+E(u.u.indexOf('APP')>0?'APP':'TWR')+'</i>'+u.f.map(function(f){return pill(f)}).join('')+'</span> '}).join(''):'<span class="res">nincs közzétett frekvencia (NIL)</span>')+'</td><td class="w">'+(us.length?us.map(function(u){return E(u.u.indexOf('APP')>0?'APP':'TWR')+': '+E(u.x)}).join('<br>'):'')+'</td></tr>'}).join('')));
sec('small','Magyar kis repterek','HungaroControl VFR Manual',tb(['ICAO','Név','Frekvenciák'],apRows(D.aps.small)));
sec('acc','Budapest FIC és ACC','AIP ENR 2.1 / ENR 2.2 (AIRAC 2026-11-26)','<div class="cards">'+D.fic.map(function(f){return'<div class="card"><div class="cs">BUDAPEST INFORMATION</div><div class="sc">'+E(f[0])+'</div>'+pill(f[1],'',f[2])+'</div>'}).join('')+'</div>'
 +'<h2 style="margin-top:12px;font-size:13px;color:var(--m)">ACC szektorok – alsó (LOW) rétegek</h2>'+tb(['Szektor','Kód','Szint','Rétegtípus'],D.sect.map(function(s){return'<tr><td class="ic">'+E(s[0])+'</td><td>'+E(s[1])+'</td><td>'+E(s[2])+'</td><td>'+E(s[3])+'</td></tr>'}).join(''))
 +'<h2 style="margin-top:12px;font-size:13px;color:var(--m)">BUDAPEST CONTROL / RADAR – közzétett frekvenciakészlet</h2><div>'+D.accp.map(function(f){return pill(f,'','CH',D.accs.indexOf(f)>=0)}).join('')+pill('234.250','','UHF')+pill('264.650','','UHF')+pill('290.650','','UHF')+'</div>'
 +'<p class="note">Sárga: tartalék (standby). Az AIP (ENR 2.1) a BUDAPEST ACC-hez egy közös frekvenciakészletet közöl; <b>szektoronkénti (WEST 0 / EAST 0 stb.) hozzárendelés nincs benne</b> – az az ATM-rendszer aktuális konfigurációja. A „0” szektorok 9500 ft–FL305 (korábban LOW néven futottak), a fölöttük levő elemi szektorok: 1–9 (FL305–FL660). UHF: 8,33-mentes állami légijárművek, VHF-hiba esetén.</p>');
Object.keys(D.nb).forEach(function(c){var n=D.nb[c];sec('c-'+c,n.flag+' '+n.n,'szomszédos egységek',tb(['Egység','Frekvencia','Hol használatos'],n.rows.map(function(r){return'<tr><td class="ic">'+E(r.u)+'</td><td>'+r.f.map(function(f){return pill(f)}).join('')+'</td><td class="w">'+r.w.map(E).join('<br>')+'</td></tr>'}).join(''))+(c==='Slovakia'||0?'':''))});
var CH=[['','Mind']].concat(SEC.map(function(s){return[s.id,s.t.replace(/ és .*/,'').replace('Magyar ','').replace(/^🇦🇹 |^🇸🇰 |^🇷🇴 |^🇷🇸 |^🇭🇷 |^🇸🇮 /,'')]}));
var chs=document.getElementById('ch');chs.innerHTML=CH.map(function(c){return'<button data-s="'+E(c[0])+'">'+E(c[1])+'</button>'}).join('');
document.getElementById('app').innerHTML=SEC.map(function(s){return s.h}).join('')+'<p class="note">Ukrajna (L\'VIV FIR): a polgári légiforgalom elől lezárva 2022.02.24 óta (NOTAM). Oktatási segédlet, műveleti használatra nem alkalmas – az AIP az irányadó.</p>';
function ap(){var q=Q.value.trim().toLowerCase().split(/\s+/).filter(Boolean),n=0,tot=0;
 document.querySelectorAll('main section').forEach(function(s){var on=!cur||s.id==='s-'+cur,v=0;
  s.querySelectorAll('tbody tr').forEach(function(r){var t=r.textContent.toLowerCase(),ok=q.every(function(w){return t.indexOf(w)>=0});r.style.display=ok?'':'none';if(ok)v++});
  s.querySelectorAll('.cards .card').forEach(function(r){var t=r.textContent.toLowerCase(),ok=q.every(function(w){return t.indexOf(w)>=0});r.style.display=ok?'':'none';if(ok)v++});
  var show=on&&(v>0||!q.length);s.style.display=show?'':'none';if(on)n+=v});
 document.getElementById('cnt').textContent=n+' találat';
 chs.querySelectorAll('button').forEach(function(b){b.classList.toggle('on',b.dataset.s===cur)})}
chs.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;cur=b.dataset.s;ap()});
Q.addEventListener('input',ap);ap();
if(top!==self){var bk=document.getElementById('bk');if(bk)bk.style.display='none'}
'''
page='<!DOCTYPE html><html lang="hu"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FIC – Frekvenciák</title><style>'+CSS+'</style><link rel="stylesheet" href="fic-sub.css"><script src="fic-sub.js" defer></script><script>(function(){var d=document.documentElement;function ap(t){d.classList.toggle("lt",t!=="th-dark");d.classList.toggle("hc",t==="th-hc")}var t="";try{t=localStorage.getItem("ficTheme")||""}catch(e){}ap(t);addEventListener("storage",function(e){if(e.key==="ficTheme")ap(e.newValue||"")})})();</script></head><body><header><h1>📻 Frekvenciák <small>Budapest FIR és hazai repülőterek · '+DATA['ver']+'</small><a id="bk" href="./">← Térkép</a></h1><div class="row"><input id="q" type="search" placeholder="Keresés: ICAO, név, frekvencia, egység… (több szó = mind)" autofocus><span class="row" id="ch" style="gap:6px"></span></div></header><div id="cnt"></div><main id="app"></main><script>var DATA='+json.dumps(DATA,ensure_ascii=False)+';'+JS+'</script><script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a"),h=a&&a.getAttribute("href")||"";if(h.indexOf("repterek#")===0&&window.top!==window){e.preventDefault();parent.postMessage({fic:"ap",i:h.split("#")[1]},"*")}});if(window.top!==window){var st=document.createElement("style");st.textContent=".bkl,#bk{display:none!important}";document.head.appendChild(st)}</script></body></html>'
open(D+'frekvenciak.html','w',encoding='utf-8').write(page);print(len(page))
