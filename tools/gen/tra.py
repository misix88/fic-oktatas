import json,re,math
KX=0.6794413
d=json.load(open('app_data.json'))
hung=max(d['countries']['Hungary'],key=len)
H=[(p[0]/KX,p[1]) for p in hung]   # lon,lat
def dm(s):
    m=re.match(r'(\d{2})(\d{2})(\d{2})N\s*(\d{3})(\d{2})(\d{2})E',s.strip())
    return (int(m[4])+int(m[5])/60+int(m[6])/3600, int(m[1])+int(m[2])/60+int(m[3])/3600)
def near(p):
    return min(range(len(H)),key=lambda i:(H[i][0]-p[0])**2+(H[i][1]-p[1])**2)
def arc(a,b):
    i,j=near(a),near(b);n=len(H)
    f=[H[(i+k)%n] for k in range((j-i)%n+1)]
    r=[H[(i-k)%n] for k in range((i-j)%n+1)]
    c=f if len(f)<=len(r) else r
    dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy
    return [c[0]]+[q for q in c[1:-1] if 0<((q[0]-a[0])*dx+(q[1]-a[1])*dy)/L<1]+[c[-1]]
txt=open('/tmp/LH-ENR-5.2-en-HU.txt').read().split('\n')
# join name-only lines with next
rows=[];buf=''
for l in txt[8:]:
    if l.startswith('2. Air'): break
    buf=buf+l if buf else l
    if buf.count('|')>=3: rows.append(buf);buf=''
def lim(s):
    s=s.strip()
    m=re.match(r'FL\s*(\d+)',s)
    if m: return 'FL'+m[1]
    m=re.match(r'(\d+)\s*FT\s*(ALT|AGL)',s,re.I)
    if m: return m[1]+' ft '+m[2].upper()
    return 'GND'
out=[]
for r in rows:
    m=re.match(r'(LHTRA\w+) / ([^\d]+?)(\d{6}N.*?)\| (.*?) / (.*?) \| (.*?) \|',r)
    if not m: print('SKIP',r[:80]);continue
    id_,name,coords,up,lo,act=m.groups()
    parts=[p.strip() for p in coords.split(' - ')]
    pts=[];border=None
    for k,p in enumerate(parts):
        bm=re.match(r'(.*?)\s+along border\s+(\S+)',p)
        c=dm(bm[1] if bm else p)
        pts.append(c)
        if bm:
            nxt=dm(parts[k+1])
            pts.extend(arc(c,nxt)[1:-1])  # border vertices between
    if pts[0]==pts[-1] or math.dist(pts[0],pts[-1])<1e-6: pts=pts[:-1]
    out.append({'id':id_,'name':name.strip().title(),'raw':name.strip(),'t':'T','up':lim(up),'lo':lim(lo),'rem':'HX – aktiválás NOTAM/katonai ATC szerint','poly':[[round(x,5),round(y,5)] for x,y in pts]})
print(len(out));
for o in out[:3]+out[-3:]: print(o['id'],o['name'],o['up'],o['lo'],len(o['poly']))
json.dump(out,open('/home/claude/work/gen/tra.json','w'))
