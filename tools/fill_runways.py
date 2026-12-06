#!/usr/bin/env python3
"""Hiányzó futópálya-geometria és -szélesség pótlása a public/runways.json-ban.

Bemenet:
  public/airports.json   – a térkép repülőterei (ICAO, ARP)
  public/runways.json    – meglévő pályaadatok (ezeket nem írjuk felül, csak kiegészítjük)
  tools/src/vfr_manual.json – HungaroControl VFR-kézikönyv (pályajel, hossz, szélesség, burkolat) – magyar mezőkre ez az első
  public/ad_reg.json     – magyar repülőtér-nyilvántartás (pályajel, hossz × szélesség, burkolat)
  data/oa_runways_subset.json – OurAirports-kivonat (közkincs): küszöbkoordináták, szélesség
  data/rw_manual.json    – kézi pótlás forrásmegjelöléssel (pl. katonai repülőterek)
  data/osm_runways.json  – (opcionális) OpenStreetMap-pályageometria, ha később elérhető

Elsőbbség: meglévő geometria > VFR-kézikönyv > magyar nyilvántartás (méret) > OurAirports (méret, koordináta) > becslés.
Becsült helyzet (r[10] = 1): ARP-középpont + pályairány (mágneses irány a jelből + WMM-deklináció),
párhuzamos pályáknál oldalirányú eltolással. A térkép szaggatott kerettel és „becsült helyzet”
felirattal jelzi.

Rekord: [le, he, hossz_m, szélesség_m, burkolat, irány_le_valós, irány_he_valós,
         [lat1, lon1, lat2, lon2], lezárt, fényjelzés, becsült]
"""
import json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

try:
    from pygeomag import GeoMag
    GM = GeoMag()
except Exception:  # pragma: no cover
    GM = None

YEAR = 2026.93
R_E = 6371008.8

SURF = {'grs': 'fű', 'grass': 'fű', 'gras': 'fű', 'graas': 'fű', 'g': 'fű', 'turf': 'fű',
        'asp': 'aszfalt', 'asph': 'aszfalt', 'asphalt': 'aszfalt', 'con': 'beton', 'concrete': 'beton',
        'pem': 'aszfalt', 'gre': 'fű', 'gvl': 'kavics', 'gravel': 'kavics', 'dirt': 'föld', 'soil': 'föld'}


def surf(s):
    s = (s or '').strip()
    if not s or s.lower() == 'unk':
        return None
    k = s.lower().split('-')[0]
    if k in SURF:
        return SURF[k]
    for w in ('fű', 'aszfalt', 'beton', 'kavics', 'föld', 'homok'):
        if s.lower().startswith(w):
            return w
    return None


def dest(lat, lon, brg, d):
    """Pont `d` méterre `brg` (fok, valós) irányban – gömbi közelítés."""
    p1, l1, b = math.radians(lat), math.radians(lon), math.radians(brg)
    dr = d / R_E
    p2 = math.asin(math.sin(p1) * math.cos(dr) + math.cos(p1) * math.sin(dr) * math.cos(b))
    l2 = l1 + math.atan2(math.sin(b) * math.sin(dr) * math.cos(p1), math.cos(dr) - math.sin(p1) * math.sin(p2))
    return math.degrees(p2), math.degrees(l2)


def bearing(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dl = math.radians(b[1] - a[1])
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def dist(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_E * math.asin(math.sqrt(h))


def num(d):
    m = re.match(r'(\d{1,2})', d or '')
    return int(m.group(1)) if m else None


def side(d):
    m = re.match(r'\d{1,2}([LRC])', d or '')
    return m.group(1) if m else ''


def same_rwy(a, b):
    """Két pályajel-pár ugyanazt a pályát jelöli-e (±1 tized eltérés megengedett, pl. 15-33 ~ 16-34)."""
    na, nb = num(a), num(b)
    if na is None or nb is None:
        return False
    diff = min(abs(na - nb), 36 - abs(na - nb))
    return diff <= 1 and side(a) == side(b)


def magvar(lat, lon):
    if GM is None:
        return 5.0
    return GM.calculate(glat=lat, glon=lon, alt=0, time=YEAR).d


def main():
    ap = json.load(open(P('public', 'airports.json'), encoding='utf-8'))
    rw = json.load(open(P('public', 'runways.json'), encoding='utf-8'))
    reg = json.load(open(P('public', 'ad_reg.json'), encoding='utf-8'))
    oa = json.load(open(P('data', 'oa_runways_subset.json'), encoding='utf-8'))
    osm = {}
    if os.path.exists(P('data', 'osm_runways.json')):
        osm = json.load(open(P('data', 'osm_runways.json'), encoding='utf-8')).get('airports', {})

    man = json.load(open(P('data', 'rw_manual.json'), encoding='utf-8'))
    vm = json.load(open(P('tools', 'src', 'vfr_manual.json'), encoding='utf-8'))
    regby = {}
    for g in reg:
        if g.get('ap') and not g.get('h'):
            regby.setdefault(g['ap'], g)

    stat = {'geo_oa': 0, 'geo_osm': 0, 'geo_est': 0, 'w_reg': 0, 'w_oa': 0, 'w_osm': 0, 'w_none': 0, 'new_ap': 0}
    log = []
    for a in ap:
        icao = a.get('i')
        if not icao:
            continue
        cur = rw.get(icao)
        if cur and all(r[7] or r[8] for r in cur['r']) and all(r[3] for r in cur['r'] if not r[8]):
            continue
        arp = (a['y'], a['x'])
        g = regby.get(icao) if icao.startswith('LH') else None
        oar = [r for r in oa['runways'].get(icao, []) if r.get('closed') != '1']
        oai = oa['airports'].get(icao, {})
        # alapsorok
        nogeo = not (cur and any(r[7] for r in cur['r']))
        vme = vm.get(icao, [None, []])[1] if icao.startswith('LH') else []
        vm_first = bool(vme) and nogeo
        reg_first = (vm_first or bool(g and g.get('rw'))) and nogeo
        if cur and not reg_first:
            recs = [list(r) for r in cur['r']]
        elif vm_first:
            recs, used = [], set()
            for i, e in enumerate(vme):
                if i in used:
                    continue
                n1 = num(e[0])
                j = next((j for j, f in enumerate(vme) if j != i and j not in used and num(f[0]) is not None and n1 is not None
                          and abs(num(f[0]) - n1) == 18 and {side(e[0]), side(f[0])} in ({''}, {'L', 'R'}, {'C'})), None)
                used.add(i)
                if j is not None:
                    used.add(j)
                he = vme[j][0] if j is not None else ''
                le, he = (e[0], he) if not he or n1 <= num(he) else (he, e[0])
                L = int(e[1]) if str(e[1]).isdigit() else None
                W = int(e[2]) if str(e[2]).isdigit() else None
                recs.append([le, he, L, W, surf(e[3]) or 'unk', None, None, None, 0, 0, 0])
                if W:
                    stat['w_vm'] = stat.get('w_vm', 0) + 1
        elif reg_first:
            recs = []
            for d, dim, s in g['rw']:
                m = re.match(r'\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)', dim or '')
                le, he = (d.split('-') + [''])[:2]
                L = round(float(m.group(1).replace(',', '.'))) if m else None
                W = round(float(m.group(2).replace(',', '.'))) if m else None
                recs.append([le, he, L, W, surf(s) or 'unk', None, None, None, 0, 0, 0])
                if W:
                    stat['w_reg'] += 1
        elif oar:
            recs = [[r['le_ident'], r['he_ident'], round(float(r['length_ft']) * 0.3048) if r['length_ft'] else None,
                     round(float(r['width_ft']) * 0.3048) if r['width_ft'] else None, surf(r['surface']) or 'unk',
                     None, None, None, 0, 1 if r.get('lighted') == '1' else 0, 0] for r in oar]
        else:
            log.append(icao + ': nincs pályaadat (sem nyilvántartás, sem OurAirports)')
            continue
        if reg_first and cur:
            log.append(icao + ': a pályák a ' + ('VFR-kézikönyv' if vm_first else 'magyar nyilvántartás') + ' szerint (korábban: ' + ', '.join(r[0] + '/' + r[1] for r in cur['r']) + ')')
            cur['r'] = recs
        elif not cur:
            stat['new_ap'] += 1
            el = g.get('el') if g else None
            if el is None and oai.get('el_ft'):
                el = round(float(oai['el_ft']) * 0.3048)
            cur = {'e': round(el) if el is not None else None, 'r': recs}
            rw[icao] = cur
        elif not reg_first:
            cur['r'] = recs

        mv = magvar(*arp)
        par = {}
        for r in recs:
            par.setdefault(num(r[0]), []).append(r)
        for r in recs:
            if r[8]:
                continue
            le, he = r[0], r[1]
            mo = next((m for m in man.get(icao, []) if same_rwy(m['rwy'].split('/')[0], le)), None)
            if mo:
                r[3] = r[3] or mo.get('w')
                if not r[7] and mo.get('g'):
                    r[7] = mo['g']
                    r[10] = 0
                    stat['geo_man'] = stat.get('geo_man', 0) + 1
            # szélesség, hossz, burkolat pótlása
            if not r[3] and g:
                for d, dim, s in g.get('rw', []):
                    if same_rwy(d.split('-')[0], le):
                        m = re.match(r'\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)', dim or '')
                        if m:
                            r[3] = round(float(m.group(2).replace(',', '.')))
                            stat['w_reg'] += 1
                            if not r[2]:
                                r[2] = round(float(m.group(1).replace(',', '.')))
                        if r[4] in (None, '', 'unk'):
                            r[4] = surf(s) or r[4]
                        break
            oam = next((x for x in oar if same_rwy(x['le_ident'], le) or same_rwy(x['he_ident'], le)), None)
            if not r[3] and oam and oam['width_ft']:
                r[3] = round(float(oam['width_ft']) * 0.3048)
                stat['w_oa'] += 1
            if not r[2] and oam and oam['length_ft']:
                r[2] = round(float(oam['length_ft']) * 0.3048)
            if r[4] in (None, '', 'unk') and oam:
                r[4] = surf(oam['surface']) or r[4]
            # geometria
            if r[7]:
                if r[5] is None:
                    a1, a2 = (r[7][0], r[7][1]), (r[7][2], r[7][3])
                    r[5], r[6] = round(bearing(a1, a2)), round(bearing(a2, a1))
                continue
            om = None
            for x in osm.get(icao, []):
                if x.get('ref') and (same_rwy(x['ref'].split('/')[0], le) or same_rwy(x['ref'].split('/')[0], he)):
                    om = x
                    break
            if om:
                p1, p2 = om['g'][0], om['g'][1]
                if same_rwy(om['ref'].split('/')[0], he):
                    p1, p2 = p2, p1
                r[7] = [round(p1[0], 6), round(p1[1], 6), round(p2[0], 6), round(p2[1], 6)]
                if not r[3] and om.get('w'):
                    r[3] = round(float(om['w']))
                    stat['w_osm'] += 1
                r[10] = 0
                stat['geo_osm'] += 1
            elif oam and oam['le_latitude_deg'] and oam['he_latitude_deg']:
                p1 = (float(oam['le_latitude_deg']), float(oam['le_longitude_deg']))
                p2 = (float(oam['he_latitude_deg']), float(oam['he_longitude_deg']))
                if not same_rwy(oam['le_ident'], le):
                    p1, p2 = p2, p1
                r[7] = [round(p1[0], 6), round(p1[1], 6), round(p2[0], 6), round(p2[1], 6)]
                r[10] = 0
                stat['geo_oa'] += 1
            else:
                n = num(le)
                if icao.startswith('LH') and not nogeo and not any(
                        same_rwy(x[0], le) for x in (vme or [])) and not any(
                        same_rwy(d.split('-')[0], le) for d, _, _ in ((g or {}).get('rw') or [])):
                    log.append(icao + ' ' + le + '/' + he + ': nem szerepel a VFR-kézikönyvben / nyilvántartásban – nem rajzoljuk')
                    continue
                if n is None or not r[2]:
                    log.append(icao + ' ' + le + '/' + he + ': nem becsülhető (nincs irány vagy hossz)')
                    continue
                hdg = (n * 10 + mv) % 360
                c = arp
                grp = par.get(n, [])
                if len(grp) > 1:
                    off = max(60, ((r[3] or 30) + 30))
                    sd = side(le)
                    if sd == 'L':
                        c = dest(arp[0], arp[1], hdg - 90, off / 2)
                    elif sd == 'R':
                        c = dest(arp[0], arp[1], hdg + 90, off / 2)
                p1 = dest(c[0], c[1], hdg + 180, r[2] / 2)
                p2 = dest(c[0], c[1], hdg, r[2] / 2)
                r[7] = [round(p1[0], 6), round(p1[1], 6), round(p2[0], 6), round(p2[1], 6)]
                r[10] = 1
                stat['geo_est'] += 1
            a1, a2 = (r[7][0], r[7][1]), (r[7][2], r[7][3])
            r[5], r[6] = round(bearing(a1, a2)), round(bearing(a2, a1))
            if not r[2]:
                r[2] = round(dist(a1, a2))
            if not r[3]:
                stat['w_none'] += 1
                log.append(icao + ' ' + le + '/' + he + ': szélesség ismeretlen')
    json.dump(rw, open(P('public', 'runways.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(json.dumps(stat, ensure_ascii=False))
    print('\n'.join(log))


if __name__ == '__main__':
    main()
