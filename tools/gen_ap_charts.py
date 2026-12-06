# Futtatás gen_ap.py UTÁN: chartok + pályaszélesség-javítás (HungaroControl eAIP + VFR Manual, 2026-11-30 állapot)
import os as _os
HERE=_os.path.dirname(_os.path.abspath(__file__)); ROOT=_os.path.abspath(_os.path.join(HERE,'..'))

import json,unicodedata,re
P=_os.path.join(ROOT,'public','repterek.json')
L=json.load(open(P))
V=json.load(open(_os.path.join(HERE,'src','vfr_manual.json')))
AIRAC='2026-11-26'
def fold(s): return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
EA={
'LHBC':'ADC AOCA_17L35R SID_17L SID_35R STAR_17L35R NDB_17L NDB_35R RNP_17L RNP_35R VAC',
'LHBP':'ADC TAXI_ARR TAXI_DEP PDC_1 PDC_2 PDC_3 PDC_4 AOCA_13L31R AOCA_13R31L PATC_13L31R PATC_13R31L SID_13L SID_13R SID_31L SID_31R STAR_13L13R STAR_31L31R TMA HLDG ATCSMAC ILS_OR_LOC_13L ILS_OR_LOC_13R ILS_OR_LOC_31L ILS_OR_LOC_31R RNP_13L RNP_13R RNP_31L RNP_Y_31R RNP_Z_31R VOR_13L VOR_31R VAC BIRD',
'LHDC':'ADC AOCA_04R22L SID_04R SID_22L STAR_04R22L ILS_OR_LOC_04R NDB_22L RNP_04R RNP_22L VAC',
'LHNY':'ADC AOCA_18R36L SID_18R SID_36L STAR_18R36L RNP_Y_18R RNP_Z_18R RNP_Y_36L RNP_Z_36L VAC',
'LHPP':'ADC AOCA_1533 ILS_OR_LOC_33 NDB_15 RNP_15 RNP_33 VAC',
'LHPR':'ADC AOCA_1129 SID_11 SID_29 ILS_OR_LOC_29 RNP_11 RNP_29 VOR_11 VOR_29 VAC',
'LHSM':'ADC AOCA_1634 SID_16 SID_34 STAR_1634 ILS_OR_LOC_16 NDB_16 NDB_34 RNP_16 RNP_34 VAC',
'LHUD':'ADC AOCA_16R34L VAC'}
TY={'ADC':'Repülőtértérkép (ADC)','VAC':'Vizuális megközelítés (VAC)','TAXI':'Gurulóutak','PDC':'Állóhely/előtér (PDC)','AOCA':'Akadálytérkép (AOCA)','PATC':'Precíziós megközelítési terep (PATC)','SID':'SID – indulás','STAR':'STAR – érkezés','ILS':'ILS/LOC','RNP':'RNP (RNAV)','VOR':'VOR','NDB':'NDB','TMA':'TMA','HLDG':'Várakozási pontok','ATCSMAC':'ATC felügyeleti minimum','BIRD':'Madárveszély'}
def lab(st):
    t=st.split('_')[0]; rest=st[len(t):].strip('_').replace('_',' ')
    if st.startswith('ILS_OR_LOC'): t='ILS'; rest=st[len('ILS_OR_LOC'):].strip('_').replace('_',' ')
    return TY.get(t,t)+(' '+rest if rest else '') if t not in('ADC','VAC','TMA','HLDG','ATCSMAC','BIRD') else TY[t]
byi={a['i']:a for a in L if a.get('i')}
for ic,s in EA.items():
    a=byi.get(ic)
    if not a: print('hiányzik',ic);continue
    a['ch']=[[lab(st),f'https://ais-en.hungarocontrol.hu/aip/{AIRAC}/{AIRAC}-AIRAC/graphics/eAIP/LH_AD_2_{ic}_{st}_en.pdf'] for st in s.split()]
    a['chs']=f'HungaroControl eAIP, AIRAC {AIRAC}'
# VFR Manual
def find(slug,name):
    if re.fullmatch(r'LH[A-Z]{2}',slug): return byi.get(slug)
    n=fold(name)
    for a in L:
        if a['c']=='small' and not a.get('i') and fold(a['n']).startswith(n): return a
miss=[];fixed=[]
for slug,(name,rws,pdf) in V.items():
    a=find(slug,name)
    if not a: miss.append(slug);continue
    a['ch']=[['VFR Manual – ADC + VAC (PDF)','https://storage.hungarocontrol.hu/media/'+pdf]]
    a['chs']='HungaroControl VFR Manual'
    a['vm']='https://ais-en.hungarocontrol.hu/vfrmanual/'+slug
    SURF={'Grass':'fű','Asphalt':'aszfalt','Concrete':'beton'}
    if a['i']=='LHER' and not any(len(r)>5 and r[5] for r in a.get('rw') or []):
        a['rw']=[['15/33',700,20,'fű',None,None]];fixed.append(a['i']);continue
    if a['i'] in('LHSK',) and not any(len(r)>5 and r[5] for r in a.get('rw') or []):
        a['rw']=[['15L/33R',1250,50,'fű',None,None],['15R/33L',600,18,'aszfalt',None,None]];fixed.append(a['i']);continue
    if not a.get('rw'):
        ss=[];seen=set()
        for x in rws:
            if x[2].isdigit() and x[1].isdigit(): ss.append([x[0],int(x[1]),int(x[2]),SURF.get(x[3],x[3]),None,None])
        # pályapárok összevonása: 04+22 -> 04/22
        m=[];used=set()
        for i,r in enumerate(ss):
            if i in used: continue
            for j in range(i+1,len(ss)):
                if j not in used and ss[j][1:3]==r[1:3] and abs(int(re.sub(r'\D','',ss[j][0]))-int(re.sub(r'\D','',r[0])))==18:
                    r=[r[0]+'/'+ss[j][0]]+r[1:];used.add(j);break
            m.append(r)
        a['rw']=m;fixed.append(a['i'] or a['n'])
    for r in a.get('rw') or []:
        if r[2]: continue
        parts=r[0].split('/')
        m=[x for x in rws if x[0] in parts and x[2].isdigit()]
        if m:
            r[2]=int(m[0][2]); 
            if m[0][1].isdigit(): r[1]=int(m[0][1])
            fixed.append(a['i'])
# Szeged: eAIP AD 2.12 szerint
u=byi['LHUD']
for r in u['rw']:
    if r[0]=='16R/34L': r[1],r[2]=1186,30
    if r[0]=='16L/34R': r[1],r[2]=1157,90
u['rw']=[r for r in u['rw'] if r[0]!='18/36']
fixed.append('LHUD')
for a in L:
    for r in a.get('rw') or []:
        if r[3]=='gre': r[3]='fű'
json.dump(L,open(P,'w'),ensure_ascii=False,separators=(',',':'))
print('nincs találat:',miss);print('szélesség javítva:',sorted(set(fixed)))
n=sum(1 for a in L if a.get('ch'));print('chartos reptér:',n)
for a in L:
    rw=a.get('rw') or []
    if any(not r[2] for r in rw): print('még hiányzik:',a['c'],a['i'],a['n'])
