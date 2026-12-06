import json,re
rows=json.load(open('raw.json'))
def dms(s):
    m=re.match(r"(\d+)°\s*(\d+)'\s*(?:(\d+(?:\.\d+)?)\")?",s.strip())
    if not m: return None
    return int(m.group(1))+int(m.group(2))/60+(float(m.group(3)) if m.group(3) else 0)/3600
out=[]
for r in rows:
    g=lambda k:[x for x in r.get(k,[])]
    j=lambda k:' '.join(g(k)).strip()
    rec={'sec':r['sec'],'no':int(j('no') or 0)}
    ic=re.search(r'\bLH[A-Z0-9]{2}\b',j('icao')); rec['icao']=ic.group(0) if ic else ''
    rec['name']=j('name'); rec['town']=j('town'); rec['cat']=j('cat'); rec['op']=j('op'); rec['addr']=j('addr')
    rec['tel']=[t for t in g('tel')]
    lat=dms(j('n')) ; lon=dms(j('e'))
    rec['lat']=round(lat,5) if lat else None; rec['lon']=round(lon,5) if lon else None
    rec['rwy_raw']=g('rwy'); rec['size_raw']=g('size'); rec['surf']=g('surf'); rec['elev']=j('elev'); rec['freq']=g('freq'); rec['web']=g('web')
    out.append(rec)
json.dump(out,open('clean.json','w'),ensure_ascii=False,indent=1)
import collections
print(len(out),'nocoord',[ (o['no'],o['name']) for o in out if o['lat'] is None])
print('noicao',sum(1 for o in out if not o['icao']))
for o in out[:6]+out[16:20]+out[100:104]+out[-4:]: print(json.dumps(o,ensure_ascii=False))
