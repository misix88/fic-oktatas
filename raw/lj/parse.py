import pdfplumber,json,re
f='/mnt/user-data/uploads/67674bf9-2026.11.26_.pdf'
B=[('reg',60,125),('type',125,198),('ser',198,262),('yr',262,330),('own',330,700),('op',700,895),('date',895,970),('arcE',970,1050),('arcS',1050,1200)]
def col(x):
    for n,a,b in B:
        if a<=x<b:return n
out=[]
with pdfplumber.open(f) as pdf:
  for pi,p in enumerate(pdf.pages):
    ws=p.extract_words()
    hdr=max([w['top'] for w in ws if w['text'] in('Issue','Registry')] or [0])
    ws=[w for w in ws if w['top']>hdr+3]
    anc=sorted(set(round(w['top']) for w in ws if col(w['x0'])=='reg' and w['text'].startswith('HA')))
    # reg words like 'HA-' + 'GZQ'
    A=[]
    for t in anc:
        txt=' '.join(w['text'] for w in sorted([w for w in ws if col(w['x0'])=='reg' and abs(w['top']-t)<2],key=lambda w:w['x0']))
        A.append((t,txt.replace(' ','')))
    mids=[(A[i][0]+A[i+1][0])/2 for i in range(len(A)-1)]
    G=[[] for _ in A]
    for w in ws:
        i=sum(1 for m in mids if w['top']>m)
        G[i].append(w)
    for (t,r),g in zip(A,G):
        d={}
        for n,_,_ in B:
            d[n]=' '.join(w['text'] for w in sorted([w for w in g if col(w['x0'])==n],key=lambda w:(round(w['top']/3),w['x0'])))
        d['reg']=r;d['pg']=pi+1
        out.append(d)
def split(s):
    s=re.sub(r'\s+',' ',s).strip()
    m=re.search(r'(H-\s?)?\b\d{4}\b[ ,]',s)
    if m and m.start()>0: return s[:m.start()].strip(' ,;'),s[m.start():].strip()
    return s,''
R=[]
for d in out:
    on,oa=split(d['own']);pn,pa=split(d['op'])
    R.append(dict(r=d['reg'],t=re.sub(r'\s+',' ',d['type']),s=d['ser'],y=d['yr'],on=on,oa=oa,pn=pn,pa=pa,d=d['date'],e=d['arcE'],a=d['arcS'],p=d['pg']))
json.dump(R,open('lj_raw.json','w'),ensure_ascii=False)
print(len(R))
import collections
print(collections.Counter(len(x['r']) for x in R))
for x in R[:6]+R[300:304]:print(x)
bad=[x for x in R if not re.match(r'HA-[A-Z0-9]{3}$',x['r'])];print(len(bad),bad[:5])
