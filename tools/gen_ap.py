import os as _os
HERE=_os.path.dirname(_os.path.abspath(__file__)); ROOT=_os.path.abspath(_os.path.join(HERE,'..'))

import json,re
D=_os.path.join(ROOT,'public')+'/'
ap=json.load(open(D+'airports.json')); rw=json.load(open(D+'runways.json')); ar=json.load(open(D+'ad_reg.json')); af=json.load(open(D+'ad_freq.json'))
app=json.load(open(D+'app_data.json'))
AD2=['LHBP','LHDC','LHNY','LHPP','LHPR','LHSM','LHUD','LHBC']
MIL=['LHKE','LHPA','LHSN','LHTA']
MILF={'LHKE':[['TWR','135.750',''],['APP','120.250','']],'LHPA':[['TWR','129.500',''],['APP','131.250','']],'LHSN':[['TWR','130.250',''],['APP','127.750','']]}
CC={'LH':'Magyarország','LO':'Ausztria','LK':'Csehország','LZ':'Szlovákia','LD':'Horvátország','LJ':'Szlovénia','LR':'Románia','LY':'Szerbia','LQ':'Bosznia-Hercegovina','UK':'Ukrajna'}
def nf(s):
  m=re.search(r'(\d{3})[.,](\d{1,3})',s or ''); return m.group(1)+'.'+m.group(2).ljust(3,'0') if m else ''
byi={}
for a in ap: byi[a['i']]={'i':a['i'],'n':a['n'],'s':a['t'],'x':a['x'],'y':a['y']}
for a in ar:
  if a['i']:
    e=byi.setdefault(a['i'],{'i':a['i'],'n':a['n'],'x':a['x'],'y':a['y'],'s':'S'})
    e.update({'hn':a['n'],'k':a['k'],'op':a['op'],'ad':a['ad'],'tel':a['tel'],'web':a['web'],'el':a['el'],'t':a['t']})
    if a.get('x'): e['x'],e['y']=a['x'],a['y']
    if a.get('rw'): e['rwt']=a['rw']
    e['fq0']=a['fq']
  
for a in af:
  e=byi.setdefault(a['i'],{'i':a['i'],'n':a['n'],'x':a['x'],'y':a['y'],'s':'S'})
  e['fq']=[[ (z.get('s') or ''), z['v'], z.get('u') or '', 1 if z.get('r') else 0] for z in a['f']]; e['upd']=a.get('u','')
out=[]
for i,e in byi.items():
  cc=i[:2]; c=CC.get(cc,'Egyéb')
  if cc=='LH':
    cat='big' if i in AD2 else 'mil' if i in MIL else 'small'
  else: cat='for'
  r=rw.get(i); rws=[]
  if r:
    e['el']=e.get('el') or r.get('e')
    for z in r['r']: rws.append([z[0]+'/'+z[1], z[2], z[3], z[4], z[5], z[7] if len(z)>7 else None]+([1] if len(z)>10 and z[10] and z[7] else []))
  fq=e.get('fq') or []
  if not fq and i in MILF: fq=[[a,b,c2,0] for a,b,c2 in MILF[i]]
  if not fq and e.get('fq0'):
    for t in e['fq0']:
      m=nf(t); lab=re.sub(r'[\d.,/ ]+$','',t).strip() if m else t
      if m: fq.append([lab,m,'',0])
  out.append({'i':i,'n':e.get('hn') if cat!='for' and e.get('hn') else e['n'],'en':e['n'],'c':cat,'cc':c,'s':e.get('s'),'x':e['x'],'y':e['y'],'el':e.get('el'),'k':e.get('k') or '', 'op':e.get('op') or '','ad':e.get('ad') or '','tel':e.get('tel') or [],'web':e.get('web') or [],'t':e.get('t') or '','fq':fq,'rw':rws,'upd':e.get('upd','')})
# ICAO nélküli magyar helyek
for a in ar:
  if a['i']: continue
  cat='heli' if 'Mentő' in a['k'] or 'Feltöltő' in a['k'] else 'small'
  out.append({'i':'','n':a['n'],'en':a['n'],'c':cat,'cc':'Magyarország','s':'','x':a.get('x'),'y':a.get('y'),'el':a.get('el'),'k':a['k'],'op':a['op'],'ad':a['ad'],'tel':a['tel'],'web':a['web'],'t':a['t'],'fq':[],'rw':[[ '/'.join(z[0].split('-')) ,*[int(p) if p.isdigit() else p for p in re.split(r'x|m',z[1])[:2]],z[2],None,None] for z in a.get('rw',[])] if a.get('rw') else [],'upd':''})
order={'big':0,'mil':1,'small':2,'heli':3,'for':4}
out.sort(key=lambda a:(order[a['c']],a['cc'] if a['c']=='for' else '',a['i'] or 'Z'+a['n']))
json.dump(out,open(D+'repterek.json','w'),ensure_ascii=False,separators=(',',':'))
import collections; print(collections.Counter(a['c'] for a in out), len(out))
print([a['i'] for a in out if a['c']=='big'])
print(next(a for a in out if a['i']=='LHBP'))
print(next(a for a in out if a['c']=='heli'))
