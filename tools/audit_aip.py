import re,json
from shapely.geometry import Polygon
def dms(s):
    m=re.match(r'(\d{2,3})(\d{2})(\d{2})([NSEW])',s); v=int(m[1])+int(m[2])/60+int(m[3])/3600
    return -v if m[4] in 'SW' else v
CO=re.compile(r'(\d{6}N)\s+(\d{7}E)')
def parse(path):
    out=[]
    for l in open(path,encoding='utf-8'):
        l=l.strip()
        pts=CO.findall(l)
        if len(pts)<3: continue
        first=CO.search(l); name=l[:first.start()].strip()
        # tail after last coordinate
        last=list(CO.finditer(l))[-1]; tail=l[last.end():]
        out.append(dict(name=name,pts=[(dms(b),dms(a)) for a,b in pts],tail=tail,border='along' in l,raw=l))
    return out
if __name__=='__main__':
    for p in ['/tmp/LH-ENR-2.1-en-HU.txt']:
        r=parse(p); print(len(r))
        for x in r: print(x['name'][:34].ljust(34),len(x['pts']),x['border'],'|',x['tail'][:70])
