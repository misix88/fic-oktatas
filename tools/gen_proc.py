#!/usr/bin/env python3
"""Eljárásadatok (data/procedures_src.json) → public/procedures.json

A forrás a HungaroControl eAIP megközelítési és SID/STAR-térképeinek 2. oldaláról
(kódolási táblázat, pontkoordináták, eljárásleírás) kézzel kiolvasott adat.
Ez a szkript csak átalakít: fok-perc-másodperc → tizedes fok, és egységes
pontsorozatot készít a térképes és 3D megjelenítéshez.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'procedures_src.json')
OUT = os.path.join(ROOT, 'public', 'procedures.json')

AD = {  # repülőtér-alapadat a megjelenítéshez (AIP AD 2.2/2.12)
    'LHPR': {'n': 'Győr-Pér', 'elev': 424, 'var': 4.85},
    'LHSM': {'n': 'Hévíz-Balaton', 'elev': 408, 'var': 4.6},
    'LHDC': {'n': 'Debrecen', 'elev': 361, 'var': 6.0},
}


def dms(s):
    p = [float(x) for x in s.split()]
    return round(p[0] + p[1] / 60 + p[2] / 3600, 7)


def leg_pts(legs):
    out = []
    for lg in legs:
        pt, wp = lg[0], lg[1]
        role = lg[2] if len(lg) > 2 else ''
        alt = lg[3] if len(lg) > 3 else ''
        spd = lg[4] if len(lg) > 4 else ''
        extra = lg[5:] if len(lg) > 5 else []
        q = {'pt': pt, 'p': wp}
        if role:
            q['r'] = role
        if alt:
            q['a'] = alt
        if spd:
            q['s'] = spd
        for e in extra:
            if e == 'fo':
                q['fo'] = 1
            elif e in ('L', 'R'):
                q['turn'] = e
            elif e.startswith('VPA'):
                q['vpa'] = e[3:].strip()
            elif re.match(r'^\d{3}(\.\d)? T', e):
                q['hold'] = e
        out.append(q)
    return out


def main():
    src = json.load(open(SRC, encoding='utf-8'))
    out = {}
    for ic, ad in src.items():
        if ic.startswith('_'):
            continue
        pts = {k: [dms(v[0]), dms(v[1])] for k, v in ad['wpt'].items()}
        procs = []
        for pr in ad['proc']:
            q = {'id': pr['id'], 't': pr['t'], 'src': pr['src']}
            if pr.get('rwy'):
                q['rwy'] = pr['rwy']
            if pr.get('txt'):
                q['txt'] = pr['txt']
            if pr['t'] == 'IAP' or pr.get('legs'):
                q['legs'] = leg_pts(pr['legs'])
                q['ma'] = leg_pts(pr.get('ma', []))
            else:
                q['path'] = pr['path']
                q['alt'] = pr.get('alt', {})
                if pr.get('pdg'):
                    q['pdg'] = pr['pdg']
            for nm in [x['p'] for x in q.get('legs', []) + q.get('ma', [])] + [x for x in q.get('path', []) if not x.startswith('@')]:
                if nm not in pts:
                    raise SystemExit('Hiányzó pont: %s %s %s' % (ic, pr['id'], nm))
            procs.append(q)
        out[ic] = dict(AD.get(ic, {}), pts=pts, proc=procs, todo=ad.get('todo', []))
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('OK', OUT, {k: len(v['proc']) for k, v in out.items()})


if __name__ == '__main__':
    main()
