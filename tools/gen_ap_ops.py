# -*- coding: utf-8 -*-
import json,sys,os
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,'src'))
import ap_ops as o
P=os.environ.get('REPTEREK') or os.path.join(HERE,'..','public','repterek.json')
L=json.load(open(P,encoding='utf-8'))
slug=lambda a:(a.get('vm') or '').rstrip('/').split('/')[-1]
LT={'thr':'küszöbfény','edge':'pályaszegély-fény','end':'pályavég-fény','swy':'kifutó (stopway) fény'}
AD13={'LHBC':'GA','LHBP':'S-NS-GA','LHDC':'S-NS-GA','LHPR':'GA','LHNY':'NS-GA','LHPP':'GA','LHSM':'S-NS-GA','LHUD':'GA'}
KN={'S':'menetrend szerinti','NS':'nem menetrend szerinti','GA':'általános repülés','M':'katonai','O':'egyéb'}
# TIZ-es repülőterek (AIP ENR 2.1/2.2) – a Repterek oldal „TIZ-ek” szűrőjéhez
TIZ={'LHBC':'BÉKÉSCSABA TIZ','LHDC':'DEBRECEN TIZ 1–3','LHNY':'NYÍREGYHÁZA TIZ 1–2','LHPP':'PÉCS-POGÁNY TIZ','LHPR':'PÉR TIZ','LHSM':'SÁRMELLÉK TIZ 1–2','LHUD':'SZEGED TIZ 1–2'}
n=0
for a in L:
    a.pop('ops',None)
    k=a.get('i') if a.get('i') in o.BIG else None
    if k:
        b=o.BIG[k]
        a['ops']=dict(tr=b['tr'],nv=b['nv'],nt=b['nt'],hrs=b['hrs'],cu=b['cu'],fire=b['fire'],fuel=b['fuel'],hg=b['hg'],lt=b['lt'],nav=b['nav'],src='eAIP AD 1.3 és AD 2 (AIRAC 2026-11-26)',st='Nemzetközi–nemzeti (INTL-NTL), AD 1.3: IFR-VFR',kind=', '.join(KN[z] for z in AD13[k].split('-')))
        if k=='LHUD': a['ops']['tr']='IFR/VFR';a['ops']['arr']='VFR';a['ops']['trn']='Érkező forgalom csak VFR: műszeres megközelítési eljárás még nincs kidolgozva (az AD 2.24-ben nincs műszeres megközelítési térkép, csak ADC, AOC, VAC; az AD 2.19 szerint NDB/DME van). A TIZ-en átrepülő forgalom lehet IFR. Az AD 2.2 7. pontja is csak „VFR”-t ír.'
        if k in TIZ:
            a['ops']['tiz']=TIZ[k]
            if a['ops']['nv']!='y':
                a['ops']['nv']='y'; a['ops']['nt']='TIZ-es repülőtér – NVFR-repülőtérként szerepel (FIC-oktatói besorolás). Az üzemidőt és a feltételeket lásd AIP AD 2.'
                if 'NVFR' not in a['ops']['tr']: a['ops']['tr']+='/NVFR'
        n+=1;continue
    for key in (a.get('i'),slug(a)):
        if key in o.SM:
            t=o.SM[key]
            a['ops']=dict(st='Egyéb repülőtér (AIP AD 1.3, 2. pont): érkezés előtt előzetes egyeztetés az üzemeltetővel; Schengen-országból érkező légijármű nemzeti (NTL) reptérre előzetes egyeztetéssel szállhat le',tr=t[0],nv='y' if 'NVFR' in t[0] else 'n',hrs=t[1],fire=t[2],fuel=t[3],lt=[', '.join(LT[x] for x in t[4].split(',') if x in LT)] if t[4] else [],bk='van' if t[5] else 'nincs közzétéve',rf=t[6],src='VFR Manual (HungaroControl)');n+=1;break
        if key in o.SM_DAY:
            t=o.SM_DAY[key]
            a['ops']=dict(st='Egyéb repülőtér (AIP AD 1.3, 2. pont): érkezés előtt előzetes egyeztetés az üzemeltetővel; Schengen-országból érkező légijármű nemzeti (NTL) reptérre előzetes egyeztetéssel szállhat le',tr='VFR (nappali)',nv='n',hrs=t[0],fire=t[1],fuel=t[2],lt=[],src='VFR Manual (HungaroControl)');n+=1;break
for a in L:
    if a.get('i')=='LHUD' and a.get('ops'):
        a['ops']['bk']='van (tartalék generátor)'
        a['ops']['ex']='Az üzemeltető pilot-info oldala szerint: AFIS „Szeged Info” 122.810, AFTN LHUDZTZX; aszfalt 16R/34L 1185×30 m, fű 16L/34R 1177×50 m; előtér 6000 m² (gyeprácsos); üzemanyag AVGAS 100LL, JET-A1, MOGAS 95; 420 m bevezető fénysor, küszöb-/végfény, szegélyfény, PAPI; rádiónavigáció NDB, DME (ILS nincs); tűzoltó kat. ICAO 5; helyi meteorológiai tájékoztatás és METAR-lekérdezés. Eltérések az AIP-hez képest: vám/határrendészet az üzemeltető szerint előzetes kérésre 72 órával (AIP AD 2.3: PPR 24 óra); a fűpálya mérete az AIP-ben 1157×90 m. Mérvadó a hatályos AIP.'
        a['ops']['pi']='https://www.airportszeged.hu/pilot-info'
json.dump(L,open(P,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('ops:',n)
