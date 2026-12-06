import json,re
from shapely.geometry import Polygon
from audit_aip import parse
d=json.load(open('app/app_data.json')); KX=d['KX']
aip={}
for x in parse('/tmp/LH-ENR-2.1-en-HU.txt'):
    n=re.sub(r'(MTMA\d)/[AB]',r'\1',re.sub(r'\s+','',x['name'])); aip.setdefault(n,x)
def ours(a): return Polygon([(p[0]/KX,p[1]) for p in a['poly']]).buffer(0)
for a in d['as']:
    k=re.sub(r'\s+','',a['name'])
    if k in aip:
        P=ours(a); Q=Polygon(aip[k]['pts']).buffer(0)
        iou=P.intersection(Q).area/max(P.union(Q).area,1e-12)
        print(a['name'].ljust(22),'IoU=%.3f'%iou,'ourN',len(a['poly']),'aipN',len(aip[k]['pts']),'border' if aip[k]['border'] else '')
