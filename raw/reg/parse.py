import pdfplumber, json, re
f='/mnt/user-data/uploads/b73c171e-Rep_l_terek_nyilv_ntart_sa_2026.08.pdf'
COLS=[('no',0,70),('name',70,193),('icao',193,247),('cat',247,350),('town',350,436),('n',436,505),('e',505,583),('op',583,715),('addr',715,895),('tel',895,998),('rwy',998,1075),('size',1075,1142),('surf',1142,1195),('elev',1195,1270),('freq',1270,1352),('web',1352,2000)]
def col(x):
    for n,a,b in COLS:
        if a<=x<b: return n
rows=[];sections=[];GS=''
with pdfplumber.open(f) as pdf:
    for pi,p in enumerate(pdf.pages):
        ws=p.extract_words(use_text_flow=False,keep_blank_chars=False)
        # section headings
        for w in ws:
            pass
        lines={}
        for w in ws: lines.setdefault(round(w['top']/3),[]).append(w)
        heads=[]
        for k,l in sorted(lines.items()):
            t=' '.join(x['text'] for x in sorted(l,key=lambda x:x['x0']))
            m=re.search(r'\((\d+) db\)',t)
            if m and 'ICAO' not in t: heads.append((l[0]['top'],re.sub(r'\s*\(\d+ db\)','',t).strip(),int(m.group(1))))
        nos=[w for w in ws if w['x0']<70 and re.fullmatch(r'\d+',w['text']) and w['top']>(90 if pi==0 else 30)]
        nos.sort(key=lambda w:w['top'])
        # remove those that are within header area? keep
        for i,nw in enumerate(nos):
            top=nw['top']; prev=nos[i-1]['top'] if i else None; nxt=nos[i+1]['top'] if i+1<len(nos) else None
            lo=(prev+top)/2 if prev is not None else top-12; hi=(top+nxt)/2 if nxt is not None else top+30
            # if section heading between prev and this, bound lo at heading+header
            sec=GS
            for ht,hn,hc in heads:
                if ht<top: sec=hn
            # section break: heading between prev and top -> lo = heading y + 45 (table header)
            for ht,hn,hc in heads:
                if prev is not None and prev<ht<top: lo=ht+40
                if nxt is not None and top<ht<nxt: hi=ht-2
            r={'sec':sec,'page':pi,'top':top}
            cells={}
            for w in ws:
                if lo<=w['top']<hi:
                    c=col(w['x0']); cells.setdefault(c,[]).append(w)
            for c,l in cells.items():
                l.sort(key=lambda w:(round(w['top']/4),w['x0']))
                r[c]=[ ' '.join(x['text'] for x in sorted(g,key=lambda x:x['x0'])) for g in [[w for w in l if abs(w['top']-t)<3] for t in sorted({round(w['top']) for w in l})] ] if False else None
                # group lines
                ys=[];lines2=[]
                for w in l:
                    if ys and abs(w['top']-ys[-1])<3: lines2[-1].append(w)
                    else: ys.append(w['top']); lines2.append([w])
                r[c]=[' '.join(x['text'] for x in sorted(g,key=lambda x:x['x0'])) for g in lines2]; r[c+'_t']=[round(y,1) for y in ys]
            rows.append(r)
        if heads: GS=heads[-1][1]
json.dump(rows,open('raw.json','w'),ensure_ascii=False,indent=0)
import collections
print(len(rows),collections.Counter(r['sec'] for r in rows))
for r in rows[:2]+rows[20:22]: print(json.dumps(r,ensure_ascii=False))
