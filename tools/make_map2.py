import os as _os
HERE=_os.path.dirname(_os.path.abspath(__file__)); ROOT=_os.path.abspath(_os.path.join(HERE,'..'))

import os
import json, math, sys, csv
sys.path.insert(0, _os.path.join(HERE,'data'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as MPoly, Rectangle
from shapely.geometry import shape, Point, LineString, box as sbox
from scipy.optimize import linear_sum_assignment
from fra_points import points
from all_pts import all_points
import sk_air
from shapely.geometry import Polygon as SPoly, LineString as SLine
from shapely.ops import split as ssplit

fc = json.load(open(_os.path.join(ROOT,'data','countries.geojson')))
G = {f['properties']['name']: shape(f['geometry']) for f in fc['features']}
sk_air.TMA = sk_air.rebuild(G['Slovakia']) + sk_air.rebuild_ro(G['Romania']) + sk_air.rebuild_at(G['Austria']) + sk_air.rebuild_hu(G['Hungary']) + sk_air.rebuild_si(G['Slovenia']) + sk_air.rebuild_rs(G['Serbia']) + sk_air.rebuild_ro2() + sk_air.rebuild_ro3(G['Romania']) + sk_air.rebuild_hr_tma(G['Croatia']) + sk_air.rebuild_hr(G['Croatia']) + sk_air.rebuild_hr_tra()
_P = lambda s: sk_air._p(s)[0]
sk_air.TMA.append(('LOWW CTR', 'D', 'GND', '2500 ft AMSL', [_P(s) for s in ('481700N/0162300E', '481700N/0162900E', '481822N/0163611E', '480440N/0165027E', '475828N/0164555E', '475134N/0163343E', '480834N/0161553E', '480930N/0161300E', '481620N/0161740E')], 'WIEN TOWER'))
ACC = {'Austria': ("Wien", "LOVV"), 'Slovakia': ("Bratislava", "LZBB"), 'Ukraine': ("L'viv", "UKLV"),
       'Romania': ("București", "LRBB"), 'Serbia': ("Beograd", "LYBA"), 'Croatia': ("Zagreb", "LDZO"),
       'Slovenia': ("Ljubljana", "LJLA")}
COL = {'Austria': '#c0392b', 'Slovakia': '#2471a3', 'Ukraine': '#b7950b', 'Romania': '#7d3c98',
       'Serbia': '#117a65', 'Croatia': '#d35400', 'Slovenia': '#c2185b'}
HU = {'Austria': 'Ausztria', 'Slovakia': 'Szlovákia', 'Ukraine': 'Ukrajna', 'Romania': 'Románia',
      'Serbia': 'Szerbia', 'Croatia': 'Horvátország', 'Slovenia': 'Szlovénia'}

pts = [p for p in points() if p['name'] != 'VERIG']
EXTRA = ['BADOV','STEIN','SASAL','PESAT','KUVEX','EDEMU','ABETI','ADGOH','GOTAR','GASNA','BEGLA','ARSIN','SUNIS','NATEX']
_have = {p['name'] for p in pts}
_ap = all_points()
for n in EXTRA:
    if n in _have: continue
    q = _ap[n]
    pts.append(dict(name=n, lat=q['lat'], lon=q['lon'], lat_s=q['lat_s'], lon_s=q['lon_s'], role={'I': 'I', 'none': '–'}.get(q['rel'], 'I/' + q['rel'].replace('I,', '').replace(',', '')),
                    remark='FRA: ' + q['rel'] + ' (köz./összekötő pont)', lower='', upper='', par_in='', par_out=''))
for p in pts:
    pt = Point(p['lon'], p['lat'])
    p['nb'] = min(ACC, key=lambda k: pt.distance(G[k]))
    if p['name'] == 'NATEX': p['nb'] = 'Austria'
    if p['name'] == 'NATEX': p['rows_override'] = [['GND–5500','BUDAPEST INFO (BFIC)','125.500'],['5500–FL245','WIEN APP','129.050']]  # LESMO AREA csúcspont
    if p['name'] == 'KEKED': p['rows_override'] = [['GND–1000 AGL','KOŠICE TOWER','120.405'],['1000 AGL–9500','KOŠICE APP','129.355']]  # KE CTR D GND–5000 (TWR 120,405) / KE TMA 2 D 1000 AGL–9500 (APP 129,355)

KX = math.cos(math.radians(47.2))
START_ANGLE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
import re as _re
def _hv(s):
    s = s.strip()
    if s in ('GND', 'SFC'): return 0
    mm = _re.match(r'FL\s*(\d+)', s)
    if mm: return int(mm.group(1)) * 100
    mm = _re.match(r'(\d+)', s)
    return int(mm.group(1)) if mm else None
def lower_first(text):
    out_lines = []
    for ln in text.split('\n'):
        segs = []
        for seg in ln.split(' | '):
            mm = _re.match(r'^((?:[A-G] )?)(.+?)–(.+?)((?: \(.*\))?)$', seg)
            if mm:
                cl, a, b, suf = mm.groups()
                va, vb = _hv(a), _hv(b)
                if va is not None and vb is not None and va > vb: a, b = b, a
                seg = f"{cl}{a}–{b}{suf}"
            segs.append(seg)
        out_lines.append(' | '.join(segs))
    return '\n'.join(out_lines)

def xy(lon, lat): return lon * KX, lat

XMIN, XMAX, YMIN, YMAX = 13.3, 25.5, 44.3, 49.9
X0, X1 = XMIN * KX, XMAX * KX
WR = 0.50
GAP_PEN = float(os.environ.get('GAP', '1.5'))
SH_AT, SH_SK, SH_UA, SH_RO, BIAS_W = 0.9, 0.5, 0.8, 0.6, 1.0
W, H = 0.50, 0.24      # label box size in map units

def draw_geom(ax, geom, **kw):
    for pg in ([geom] if geom.geom_type == 'Polygon' else list(geom.geoms)):
        ax.add_patch(MPoly([xy(x, y) for x, y in pg.exterior.coords], closed=True, **kw))

def make_slots():
    s = []
    gap = 0.04
    nx = int((X1 - X0 - 0.1) // (W + gap))
    x_start = X0 + 0.05 + W / 2
    xs = [x_start + i * (W + gap) for i in range(nx)]
    for x in xs:
        s.append((x, YMAX - H / 2 - 0.05, x, YMAX - H - 0.05, W)); s.append((x, YMIN + H / 2 + 0.05, x, YMIN + H + 0.05, W))
    ny = int((YMAX - YMIN - 2 * H - 0.5) // (H + gap))
    y_top = YMAX - H - 0.05 - gap - H / 2
    ys = [y_top - i * (H + gap) for i in range(ny)]
    for y in ys:
        s.append((X0 + 0.05 + W / 2, y, X0 + 0.05 + W, y, W)); s.append((X1 - 0.05 - WR / 2, y, X1 - 0.05 - WR, y, WR))
    return np.array(s)

def assign():
    slots_full = make_slots(); slots = slots_full[:, :2]; anch = slots_full[:, 2:4]; SWID = slots_full[:, 4]
    P = np.array([xy(p['lon'], p['lat']) for p in pts])
    HUp = shape(fc['features'][[f['properties']['name'] for f in fc['features']].index('Hungary')]['geometry'])
    from shapely.ops import transform as _tf
    HUp = _tf(lambda x, y, z=None: (x * KX, y), HUp)
    c0 = HUp.centroid; cx0, cy0 = c0.x, c0.y
    def ang(x, y): return (math.atan2(y - cy0, x - cx0)) % (2 * math.pi)     # counter-clockwise from east
    # clockwise order starting at the west side going up (=north): angle measured clockwise from west
    def cw(x, y): return (math.pi - math.atan2(y - cy0, x - cx0)) % (2 * math.pi)
    FW, FH = X1 - X0, YMAX - YMIN
    def perim(x, y):
        d = {'L': abs(x - X0), 'R': abs(X1 - x), 'B': abs(y - YMIN), 'T': abs(YMAX - y)}; k = min(d, key=d.get)
        if k == 'L': return y - YMIN
        if k == 'T': return FH + (x - X0)
        if k == 'R': return FH + FW + (YMAX - y)
        return 2 * FH + FW + (X1 - x)
    def ray_t(i):
        dx, dy = P[i, 0] - cx0, P[i, 1] - cy0; best = 1e9
        for sx in ((X0 - cx0) / dx if dx else None, (X1 - cx0) / dx if dx else None, (YMIN - cy0) / dy if dy else None, (YMAX - cy0) / dy if dy else None):
            if sx and sx > 0: best = min(best, sx)
        return perim(cx0 + dx * best, cy0 + dy * best)
    SHIFT = {'Austria': SH_AT, 'Slovakia': SH_SK, 'Ukraine': SH_UA, 'Romania': SH_RO}
    PER = sum(2 * [FW, FH])
    tslot = [perim(*anch[j]) for j in range(len(slots))]; tslot_ref = 0.0
    def bias(i, j):
        tgt = (ray_t(i) + SHIFT.get(pts[i]['nb'], 0.0)) % PER
        dd = abs(tslot[j] - tgt); dd = min(dd, PER - dd)
        return BIAS_W * dd
    CORDER = ['Slovenia', 'Austria', 'Slovakia', 'Ukraine', 'Romania', 'Serbia', 'Croatia']   # clockwise around Hungary, starting SW
    HR = HUp.exterior if HUp.geom_type == 'Polygon' else max(HUp.geoms, key=lambda g: g.area).exterior
    def rpos(x, y):
        d = HR.project(Point(x, y)); d = (HR.length - d) if HR.is_ccw else d
        return (cw_start(d) / HR.length) * 2 * math.pi
    def cw_start(d): return d
    # per-country order: along the border of Hungary (clockwise), cut at the country's largest gap
    pord = []
    for k in CORDER:
        idx = [i for i in range(len(pts)) if pts[i]['nb'] == k]
        if not idx: continue
        an = sorted(cw(*P[i]) for i in idx)
        gaps = [((an[(t + 1) % len(an)] - an[t]) % (2 * math.pi), an[(t + 1) % len(an)]) for t in range(len(an))]
        st0 = max(gaps)[1] if len(an) > 1 else an[0]
        pord += sorted(idx, key=lambda i: P[i, 0]) if k == 'Slovakia' else sorted(idx, key=lambda i: (cw(*P[i]) - st0 + 1e-9) % (2 * math.pi))
    n = len(pord)
    pcost = {}
    def cost(i, j):
        if (i, j) not in pcost:
            L = LineString([tuple(P[i]), tuple(anch[j])])
            pcost[(i, j)] = L.length + 3 * L.intersection(HUp).length + bias(i, j)
        return pcost[(i, j)]
    best = None
    for st in np.linspace(0, 2 * math.pi, 48, endpoint=False):
        sord = sorted(range(len(slots)), key=lambda j: (cw(*anch[j]) - st) % (2 * math.pi))
        m = len(sord)
        C = np.array([[cost(i, j) for j in sord] for i in pord])
        INF = 1e9
        D = np.full((n + 1, m + 1), INF); D[0, :] = 0
        B = np.zeros((n + 1, m + 1), dtype=int)
        for k in range(1, n + 1):
            for j in range(k, m + 1):
                take = D[k - 1, j - 1] + C[k - 1, j - 1]
                skip = D[k, j - 1] + (GAP_PEN if 0 < k < n and pts[pord[k - 1]]['nb'] == pts[pord[k]]['nb'] else 0.0)
                if take <= skip: D[k, j] = take; B[k, j] = 1
                else: D[k, j] = skip; B[k, j] = 0
        if best is None or D[n, m] < best[0]: best = (D[n, m], st, sord, B)
    _, st, sord, B = best
    j = len(sord); k = n; asg = {}
    while k > 0:
        if B[k, j] == 1: asg[pord[k - 1]] = sord[j - 1]; k -= 1; j -= 1
        else: j -= 1
    boxes = [sbox(slots[j][0] - SWID[j] / 2 - 0.02, slots[j][1] - H / 2 - 0.02, slots[j][0] + SWID[j] / 2 + 0.02, slots[j][1] + H / 2 + 0.02) for j in range(len(slots))]
    def score(a):
        sg = {i: LineString([tuple(P[i]), tuple(anch[j])]) for i, j in a.items()}
        cr = sum(sg[i].crosses(sg[k]) for i in sg for k in sg if i < k)
        ov = sum(1 for i in sg for k, j in a.items() if k != i and sg[i].intersects(boxes[j]))
        return cr * 100 + ov * 10 + sum(sg[i].length for i in sg) * 0.3 + sum(sg[i].intersection(HUp).length for i in sg) * 3
    from scipy.optimize import linear_sum_assignment
    def side_of(j):
        cx_, cy_ = slots[j]
        if cy_ > YMAX - H - 0.1: return 1
        if cy_ < YMIN + H + 0.1: return 3
        return 0 if cx_ < (X0 + X1) / 2 else 2
    for k in CORDER:
        for sd in (0, 1, 2, 3):
            pg = [i for i in asg if pts[i]['nb'] == k and side_of(asg[i]) == sd]
            if len(pg) < 2: continue
            grp = [asg[i] for i in pg]
            M = np.array([[LineString([tuple(P[i]), tuple(anch[j])]).length for j in grp] for i in pg])
            r_, c_ = linear_sum_assignment(M)
            for a_, b_ in zip(r_, c_): asg[pg[a_]] = grp[b_]
            # prefer plain geometric order along the side if it does not add crossings
            keyp = {0: lambda i: -P[i, 1], 1: lambda i: P[i, 0], 2: lambda i: -P[i, 1], 3: lambda i: -P[i, 0]}[sd]
            keys = {0: lambda j: -anch[j][1], 1: lambda j: anch[j][0], 2: lambda j: -anch[j][1], 3: lambda j: -anch[j][0]}[sd]
            t = dict(asg)
            for i, j in zip(sorted(pg, key=keyp), sorted(grp, key=keys)): t[i] = j
            def ncross(a):
                sg = [LineString([tuple(P[i]), tuple(anch[j])]) for i, j in a.items()]
                return sum(sg[x].crosses(sg[y]) for x in range(len(sg)) for y in range(x + 1, len(sg)))
            if os.environ.get('STRICT'): asg = t
            elif ncross(t) <= ncross(asg): asg = t
            if sd == 1 and len(pg) > 9 and not os.environ.get('STRICT'):
                import itertools
                def segx(a, b, c, d):
                    def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
                    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
                byx = sorted(pg, key=lambda i: P[i, 0]); win = byx[-8:]; rest = byx[:-8]
                wslots = sorted((asg[i] for i in win), key=lambda j: anch[j][0])
                fixed = [(tuple(P[i]), tuple(anch[asg[i]])) for i in rest]
                bestp = None
                for perm in itertools.permutations(range(8)):
                    ln = [(tuple(P[win[a]]), tuple(anch[wslots[perm[a]]])) for a in range(8)]
                    cr = sum(segx(*ln[a], *ln[b]) for a in range(8) for b in range(a + 1, 8)) + sum(segx(*l1, *l2) for l1 in ln for l2 in fixed)
                    inv = sum(1 for a in range(8) for b in range(a + 1, 8) if perm[a] > perm[b])
                    key = (cr, inv)
                    if bestp is None or key < bestp[0]: bestp = (key, perm)
                for a in range(8): asg[win[a]] = wslots[bestp[1][a]]
                print('SK window crossings, inversions:', bestp[0])
    print('SK:', [(pts[i]['name'], side_of(asg[i])) for i in pord if pts[i]['nb']=='Slovakia'])
    print('country order:', ' '.join(pts[i]['nb'][:2] for i in pord))
    return {i: (slots[j], anch[j], SWID[j]) for i, j in asg.items()}, P


def near_assign():
    P = np.array([xy(p['lon'], p['lat']) for p in pts])
    from shapely import affinity as _af
    HUg = G['Hungary']; HUq = _af.scale(HUg, xfact=KX, yfact=1, origin=(0, 0))
    HUb = HUq.buffer(0.035)
    cen = HUq.centroid
    TM = [SPoly([xy(*q) for q in poly]) for _n, _c, _l, _u, poly, _f in sk_air.TMA]
    from shapely.ops import unary_union as _uu
    TMU = _uu(TM)
    frame = sbox(X0 + 0.03, YMIN + 0.03, X1 - 0.03, YMAX - 0.03)
    Wb, Hb = W, H
    _HR = HUq.exterior if HUq.geom_type == 'Polygon' else max(HUq.geoms, key=lambda g: g.area).exterior
    order = sorted(range(len(pts)), key=lambda i: _HR.project(Point(*P[i])))   # along the border
    def attach(i, bx):
        c = bx.centroid; ln = LineString([tuple(P[i]), (c.x, c.y)]); q = ln.intersection(bx.exterior)
        pt = q if q.geom_type == 'Point' else list(q.geoms)[0]
        return (pt.x, pt.y)
    def run(order):
      placed = {}; leads = {}; res = {}
      for strict in (2, 1, 0):
          for i in order:
              if i in res: continue
              ox, oy = P[i, 0] - cen.x, P[i, 1] - cen.y; on = math.hypot(ox, oy) or 1; th0 = math.atan2(oy, ox)
              best = None; dbg = dict(fr=0, hu=0, ov=0, ln=0, cr=0, pt=0, ok=0)
              for r in np.arange(0.18, 2.6, 0.08):
                  for a_ in range(0, 360, 12):
                      th = math.radians(a_); cx_ = P[i, 0] + r * math.cos(th); cy_ = P[i, 1] + r * math.sin(th)
                      bx = sbox(cx_ - Wb / 2, cy_ - Hb / 2, cx_ + Wb / 2, cy_ + Hb / 2)
                      if not frame.contains(bx): dbg['fr'] += 1; continue
                      if bx.intersects(HUb): dbg['hu'] += 1; continue
                      if any(bx.buffer(0.03).intersects(o) for o in placed.values()): dbg['ov'] += 1; continue
                      ap = attach(i, bx); ln = LineString([tuple(P[i]), ap])
                      if ln.length < 0.02: continue
                      if strict >= 1 and any(ln.intersects(o) for o in placed.values()): dbg['ln'] += 1; continue
                      if any(ln.crosses(o) or ln.intersects(o) for k_, o in leads.items()) and strict == 2: continue
                      if any(LineString([tuple(P[k]), tuple(P[k])]).distance(bx) < 0 for k in range(0)): pass
                      if any(bx.contains(Point(*P[k])) or bx.distance(Point(*P[k])) < 0.04 for k in range(len(pts))): continue
                      dv = abs((th - th0 + math.pi) % (2 * math.pi) - math.pi)
                      pen = ln.length + dv * 0.25 + (1.5 if bx.intersects(TMU) else 0) + 0.0
                      if best is None or pen < best[0]: best = (pen, bx, ap, ln)
                  if best and r > best[3].length + 0.3: break
              if best: res[i] = best; placed[i] = best[1]; leads[i] = best[3]
  

      return res
    import random
    rnd = random.Random(1); base = list(order); res = run(base); bestres = res
    tries = 0
    while len(bestres) < len(pts) and tries < 8:
        tries += 1
        o = list(base)
        miss = [i for i in range(len(pts)) if i not in bestres]
        for m in miss: o.remove(m)
        o = miss + o if tries % 2 else o[:rnd.randrange(len(o))] + miss + o[rnd.randrange(len(o)):] 
        o = list(dict.fromkeys(o + [i for i in range(len(pts)) if i not in o]))
        r2 = run(o)
        if len(r2) > len(bestres): bestres = r2
    res = bestres
    amap = {}
    for i, (pen, bx, ap, ln) in res.items():
        c = bx.centroid; amap[i] = ((c.x, c.y), ap, W)
    miss = [pts[i]['name'] for i in range(len(pts)) if i not in amap]
    print('near layout missing:', miss)
    return amap, P

EXPORT_AS = []
def lbl_page():
    amap, P = near_assign() if os.environ.get('LAYOUT') == 'near' else assign()
    fig = plt.figure(figsize=(16.54, 11.69))
    ax = fig.add_axes([0.005, 0.02, 0.99, 0.925])
    ax.set_xlim(X0, X1); ax.set_ylim(YMIN, YMAX); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(Rectangle((X0, YMIN), X1 - X0, YMAX - YMIN, fc='#eaf2f8', ec='k', lw=0.8, zorder=0))
    for n, g in G.items():
        if n == 'Hungary': draw_geom(ax, g, fc='#fdf6e3', ec='k', lw=1.7, zorder=2)
        else: draw_geom(ax, g, fc='#f2f3f4', ec='#7f8c8d', lw=0.6, zorder=1)
    for lon in range(13, 27):
        ax.plot([lon * KX] * 2, [YMIN, YMAX], color='#aeb6bf', lw=0.3, zorder=1)
        ax.text(lon * KX + 0.02, YMIN + 0.02, f"{lon}°E", fontsize=5.5, color='#566573', zorder=1)
    for lat in range(44, 51):
        ax.plot([X0, X1], [lat] * 2, color='#aeb6bf', lw=0.3, zorder=1)
        ax.text(X0 + 0.03, lat + 0.03, f"{lat}°N", fontsize=5.5, color='#566573', zorder=1)
    # ---- terrain: soft hillshade (AWS Terrain Tiles), drawn above country fills, below airspace ---- -- OFF by default; enable with TERRAIN=1
    if os.environ.get('TERRAIN') == '1':
        import numpy as _np
        from PIL import Image as _Im
        _h = _np.asarray(_Im.open(_os.path.join(ROOT,'data','terrain_hillshade.png')).convert('L'), dtype=float)
        _s = (_h - 128.0) / 128.0
        _rgba = _np.zeros(_h.shape + (4,))
        _dark = _np.clip(-_s, 0, 1); _lite = _np.clip(_s, 0, 1)
        _rgba[..., :3] = _np.where((_s < 0)[..., None], 0.10, 1.0)
        _rgba[..., 3] = _np.where(_s < 0, _dark * 0.30, _lite * 0.16)
        ax.imshow(_rgba, extent=(X0, X1, YMIN, YMAX), origin='upper', aspect='equal', zorder=2.05, interpolation='bilinear')
        ax.set_xlim(X0, X1); ax.set_ylim(YMIN, YMAX)
    # ---- neighbouring airspace (AIP Slovak Republic ENR 2.1, AMDT 04/26) ----
    sk = G['Slovakia']
    def extend(line, k=2.0):
        (x0, y0), (x1, y1) = line[0], line[1]; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy)
        (xa, ya), (xb, yb) = line[-2], line[-1]; ex, ey = xb - xa, yb - ya; m = math.hypot(ex, ey)
        return [(x0 - dx / n * k, y0 - dy / n * k)] + list(line) + [(xb + ex / m * k, yb + ey / m * k)]
    div = SLine(extend(sk_air.FIS_DIV))
    parts = list(ssplit(sk, div).geoms)
    west = [g for g in parts if g.contains(Point(17.1, 48.5))] or [g for g in parts if g.centroid.x < 19]
    west_g = max(west, key=lambda g: g.area); east_g = unary = None
    from shapely.ops import unary_union
    east_g = sk.difference(west_g)
    draw_geom(ax, west_g, fc='#f9e79f', ec='none', alpha=0.45, zorder=1.5)
    draw_geom(ax, east_g, fc='#fad7a0', ec='none', alpha=0.35, zorder=1.5)
    ax.plot(*zip(*[xy(*q) for q in sk_air.FIS_DIV]), color='#b9770e', lw=0.9, ls='-.', zorder=2.6)
    wx, wy = xy(18.55, 48.55); ax.text(wx, wy, 'FIS WEST (G)\nGND–8000 ft\nBratislava Info', fontsize=4.6, color='#7e5109', ha='center', zorder=2.7, fontweight='bold')
    ex_, ey_ = xy(20.4, 48.78); ax.text(ex_, ey_, 'FIS EAST (G)\nGND–8000 ft\nBratislava Info', fontsize=4.6, color='#7e5109', ha='center', zorder=2.7, fontweight='bold')
    for line, lab in ((sk_air.CTA_W_LINE, 'CTA W | C'), (sk_air.CTA_E_LINE, 'C | E')):
        ax.plot(*zip(*[xy(*q) for q in line]), color='#566573', lw=0.7, ls=(0, (4, 3)), zorder=2.6)
    cx_, cy_ = xy(19.0, 49.0); ax.text(cx_, cy_ + 0.12, 'Bratislava CTA (C) 8000 ft–FL660: sektorhatárok szaggatott vonallal (W | CENTRAL | E)', fontsize=4.2, color='#566573', ha='center', zorder=2.7)
    TMAB = []
    for nme, cls, lo, up, poly, fr in sk_air.TMA:
        col = {'C': '#2e86c1', 'G': '#d68910', 'M': '#7d3c98'}.get(cls, '#16a085')
        ax.add_patch(MPoly([xy(*q) for q in poly], closed=True, fc=col, alpha=0.22, ec=col, lw=0.7, zorder=2.8))
        gx, gy = SPoly(poly).representative_point().coords[0]
        gx, gy = {'KOŠICE TMA 4': (21.0, 48.98), 'KOŠICE TMA 3': (21.72, 48.66), 'KOŠICE TMA 1A': (21.38, 48.85), 'KOŠICE TMA 1B': (21.42, 48.6), 'KOŠICE TMA 1C': (20.98, 48.56), 'KOŠICE CTR': (21.15, 48.7), 'KOŠICE TMA 2': (21.0, 48.2), 'ARAD TMA 1': (21.55, 46.4), 'BUDAPEST TMA 1': (18.55, 47.1), 'BUDAPEST TMA 2/A': (19.2, 47.95), 'BUDAPEST TMA 2/B': (19.95, 47.55), 'BUDAPEST TMA 3': (18.72, 47.64), 'BUDAPEST TMA 4': (19.1, 47.66), 'BUDAPEST TMA 5': (19.3, 47.28), 'BUDAPEST TMA 6': (19.8, 47.38), 'BUDAPEST TMA 7': (19.9, 48.0), 'BUDAPEST CTR': (19.2, 47.45), 'KECSKEMET MTMA 1': (20.15, 46.7), 'KECSKEMET MTMA 2': (19.6, 46.55), 'KECSKEMET MTMA 3': (19.3, 46.85), 'KECSKEMET MTMA 4': (19.65, 47.08), 'KECSKEMET MCTR': (19.75, 46.9), 'SZOLNOK MTMA': (20.45, 46.85), 'SZOLNOK MCTR': (20.22, 47.12), 'PAPA MTMA': (17.55, 47.05), 'PAPA MCTR': (17.5, 47.38), 'DEBRECEN TIZ1': (21.63, 47.5), 'DEBRECEN TIZ2': (21.42, 47.12), 'DEBRECEN TIZ3': (21.62, 47.75), 'NYÍREGYHÁZA TIZ1': (21.68, 47.98), 'NYÍREGYHÁZA TIZ2': (21.6, 48.2), 'SZEGED TIZ1': (20.1, 46.25), 'SZEGED TIZ2': (20.22, 46.5), 'SÁRMELLÉK TIZ1': (17.2, 46.45), 'SÁRMELLÉK TIZ2': (16.87, 46.8),  'ARAD CTR': (21.3, 46.2), 'LOWW CTR': (16.45, 48.05), 'TMA LOWW 1': (16.62, 48.27), 'TMA LOWW 2': (16.88, 47.93), 'TMA LOWW 3': (16.5, 48.42), 'TMA LOWW 4': (16.0, 48.5), 'TMA LOWW 5': (16.33, 47.6), 'TMA LOWW 6': (15.9, 48.7), 'TMA LOWW 7': (16.25, 47.4), 'TMA LOWW 8': (15.62, 48.15), 'TMA LOWG 1': (15.52, 46.9), 'TMA LOWG 2': (15.55, 46.86), 'TMA LOWG 3': (15.37, 47.24), 'TMA LOWG 4': (15.3, 47.14), 'TMA LOWG 5': (15.7, 47.38), 'ARAD TMA 2': (21.85, 46.1), 'MURA TMA': (15.85, 46.56), 'ORADEA CTR': (22.2, 46.97), 'OSIJEK CTR': (18.62, 45.44), 'ZAGREB TMA': (16.75, 45.75), 'OSIJEK TMA': (18.3, 45.85), 'SATU MARE CTR': (22.95, 47.55), 'TIMIȘOARA CTR': (21.15, 45.55), 'BATAJNICA TMA': (19.62, 45.55), 'BEOGRAD TMA (felső)': (19.65, 44.9), 'VRŠAC TMA': (21.12, 44.98), 'MARIBOR 2 TMA': (15.6, 46.42), 'MARIBOR 1 TMA': (15.85, 46.33), 'MURA 2 CTA': (16.25, 46.55), 'ARAD TMA 3': (21.9, 45.6), 'ARAD TMA 4': (22.3, 45.9)}.get(nme, (gx, gy))
        tx, ty = xy(gx, gy)
        TMAB.append(sbox(tx - 0.25, ty - 0.09, tx + 0.25, ty + 0.09))
        short = nme.replace('BRATISLAVA ', 'BA ').replace('KOŠICE ', 'KE ').replace('ŠTEFÁNIK CTR', 'LZIB CTR').replace('KOŠICE CTR', 'LZKZ CTR')
        txt_ = f"{short}\n{lower_first(lo[1:])}" if lo.startswith('@') else f"{short}\n{cls} {lo.replace(' AMSL','').replace(' ft','')}–{up.replace(' AMSL','').replace(' ft','')}"
        if os.environ.get('DUMPLAB'): print('LAB|', nme, '|', repr(cls), '|', repr(lo), '|', repr(up))
        ax.text(tx, ty, txt_, fontsize=(3.5 if lo.startswith('@') else 4.1), color='#1b2631', ha='center', va='center', zorder=2.9, path_effects=[pe.withStroke(linewidth=1.2, foreground='white')])
        EXPORT_AS.append(dict(name=nme, cls=cls, col=col, poly=[list(xy(*q)) for q in poly], lx=tx, ly=ty, txt=txt_, fs=(3.5 if lo.startswith('@') else 4.1), freq=fr))
    for lx_, ly_ in ((17.88, 47.84),):
        ex2, ey2 = xy(lx_, ly_)
        ax.text(ex2, ey2, 'BA TMA 4  C 5000–FL125', fontsize=3.5, color='#1b2631', ha='center', va='center', zorder=2.95, path_effects=[pe.withStroke(linewidth=1.1, foreground='white')])
    cx, cy = xy(20.5, 47.45)
    ax.text(cx, cy, "MAGYARORSZÁG\nBudapest FIR (LHCC)\nGND – 9500 ft AMSL", fontsize=9, ha='center', va='center',
            color='#7b241c', fontweight='bold', alpha=0.85, zorder=3)
    bx, by = xy(19.04, 47.5)
    ax.plot(bx, by, marker='*', color='k', ms=7, zorder=6); ax.text(bx + 0.05, by + 0.03, 'Budapest', fontsize=6.5, zorder=6)
    RLON, RLAT = (99, 99), (99, 99)
    # ---- LESMO AREA (AIP HU ENR 2.2): Wien ATCC, C, 5500 ft ALT - FL245 ----
    HUS = SPoly([xy(*q) for q in G['Hungary'].exterior.coords] if G['Hungary'].geom_type == 'Polygon' else [xy(*q) for q in max(G['Hungary'].geoms, key=lambda g: g.area).exterior.coords])
    hu_poly = G['Hungary'] if G['Hungary'].geom_type == 'Polygon' else max(G['Hungary'].geoms, key=lambda g: g.area)
    ring = hu_poly.exterior
    def dms(v, n): return int(v[:n]) + int(v[n:n+2]) / 60 + int(v[n+2:n+4]) / 3600
    def pt_(la, lo): return (dms(lo, 3), dms(la, 2))
    def along(a, b):
        L = ring.length; da, db = ring.project(Point(a)), ring.project(Point(b))
        lo_, hi_ = min(da, db), max(da, db)
        seg1 = [ring.interpolate(d).coords[0] for d in np.linspace(lo_, hi_, 80)]
        seg2 = [ring.interpolate(d % L).coords[0] for d in np.linspace(hi_, lo_ + L, 80)]
        sg = seg1 if (hi_ - lo_) < L / 2 else seg2
        return sg if da <= db or sg is seg2 else sg[::-1]
    V = [pt_('474906', '0173651'), pt_('474449', '0173000'), pt_('473559', '0172918'), pt_('473559', '0171554'), pt_('473555', '0164005')]
    nw, bw = pt_('480024', '0170939'), V[-1]
    s1 = along(bw, nw); s1 = s1 if Point(s1[0]).distance(Point(bw)) < Point(s1[-1]).distance(Point(bw)) else s1[::-1]
    s2 = along(nw, V[0]); s2 = s2 if Point(s2[0]).distance(Point(nw)) < Point(s2[-1]).distance(Point(nw)) else s2[::-1]
    LES = V + s1 + [nw] + s2
    ax.add_patch(MPoly([xy(*q) for q in LES], closed=True, fc=COL['Austria'], alpha=0.14, ec=COL['Austria'], lw=1.0, ls=(0, (5, 2)), zorder=2.7))
    lx_, ly_ = xy(17.4, 47.683)
    ax.text(lx_, ly_, 'LESMO AREA\nC 5500–FL245', fontsize=2.8, color='#1b2631', ha='center', va='center', zorder=2.9, path_effects=[pe.withStroke(linewidth=1.2, foreground='white')])
    # leader lines first (below boxes)
    segs = []
    for i, p in enumerate(pts):
        (lx, ly), (ax_, ay_), _w = amap[i]; c = COL[p['nb']]
        ax.plot([P[i, 0], ax_], [P[i, 1], ay_], color=c, lw=0.6, zorder=4)
        segs.append(LineString([(P[i, 0], P[i, 1]), (ax_, ay_)]))
    # boxes
    for i, p in enumerate(pts):
        (lx, ly), _, BW = amap[i]; c = COL[p['nb']]
        ax.add_patch(Rectangle((lx - BW / 2, ly - H / 2), BW, H, fc='white', ec=c, lw=1.0, zorder=8))
        hh = H * 0.30
        ax.plot([lx - BW / 2, lx + BW / 2], [ly + H / 2 - hh] * 2, color=c, lw=0.7, zorder=9)
        rows_h = (H - hh) / 2
        ym = ly + H / 2 - hh - rows_h
        ax.plot([lx - BW / 2, lx + BW / 2], [ym] * 2, color=c, lw=0.7, zorder=9)
        for fr_ in (0.25, 0.65):
            xv = lx - BW / 2 + BW * fr_
            ax.plot([xv, xv], [ly - H / 2, ly + H / 2 - hh], color=c, lw=0.6, zorder=9)
        ax.text(lx - BW / 2 + 0.03, ly + H / 2 - hh / 2, p['name'], fontsize=6.6, fontweight='bold', va='center', ha='left', zorder=10)
        ax.text(lx + BW / 2 - 0.03, ly + H / 2 - hh / 2, p['role'], fontsize=5.8, va='center', ha='right', color=c, fontweight='bold', zorder=10)
        _rows = box_rows(p)
        for _r, (hgt, unit, frq) in enumerate(_rows[:2]):
            yy = ly + H / 2 - hh - rows_h * (_r + 0.5)
            for (fa, fb, tx, fs) in ((0, 0.25, hgt, 4.8), (0.25, 0.65, unit, 4.8), (0.65, 1, frq, 5.2)):
                _cw = (ax.transData.transform((BW * (fb - fa), 0)) - ax.transData.transform((0, 0)))[0] * 72 / fig.dpi * 0.92
                _fs = min(fs, _cw / (0.62 * max(len(tx), 1)))
                ax.text(lx - BW / 2 + BW * (fa + fb) / 2, yy, tx, fontsize=_fs, ha='center', va='center', zorder=10, clip_on=True)
        mk = {'E': 'v', 'X': '^', 'EX': 'D'}.get(p['role'], 'o')
        ax.plot(P[i, 0], P[i, 1], marker=mk, color=c, mec='k', mew=0.5, ms=5.2, zorder=7)
        ax.plot(P[i, 0], P[i, 1], marker=mk, color=c, mec='k', mew=0.5, ms=5.2, zorder=7)
    # point names at real positions, strictly inside Hungary
    placed = [sbox(P[k, 0] - 0.03, P[k, 1] - 0.03, P[k, 0] + 0.03, P[k, 1] + 0.03) for k in range(len(pts))]
    n_mk = len(placed); placed += TMAB
    OUT = []; conns = []
    from shapely import affinity as _af
    SKS = _af.scale(G['Slovakia'], xfact=KX, yfact=1, origin=(0, 0)).buffer(-0.01)
    FORCE_SK = {'KUVEX'}
    KUVP = SPoly([xy(*q) for q in [t for t in sk_air.TMA if t[0] == 'BRATISLAVA TMA 1'][0][4]]).buffer(-0.004)
    boxes_all = [sbox(amap[k][0][0] - amap[k][2] / 2, amap[k][0][1] - H / 2, amap[k][0][0] + amap[k][2] / 2, amap[k][0][1] + H / 2) for k in amap]
    HUi = HUS.buffer(-0.012); c0x, c0y = HUS.centroid.x, HUS.centroid.y
    order = sorted(range(len(pts)), key=lambda i: HUS.exterior.distance(Point(*P[i])))
    FORCE_OFF = {'ALAMU': (0.075, -0.065), 'GASNA': (0.105, 0.0), 'BEGLA': (0.105, 0.0), 'PATAK': (-0.09, 0.01), 'BADOV': (0.085, 0.0), 'EDEMU': (0.025, -0.075), 'BALAP': (-0.075, -0.03), 'AMRAX': (0.02, -0.065), 'WESTE': (0.09, -0.04), 'MEGIK': (-0.10, -0.17), 'XOMBA': (0.09, -0.05), 'BUDOP': (-0.06, 0.07), 'ETNIK': (-0.01, -0.075), 'ABULI': (0.05, -0.065), 'KENIN': (0.0, -0.08), 'NEKIN': (0.09, 0.03), 'VAMOG': (0.0, -0.07), 'KUVEX': (0.0, 0.07)}
    R0 = (0.05, 0.08, 0.11, 0.15, 0.2, 0.26, 0.33, 0.42, 0.52, 0.64)
    R1 = R0 + (0.78, 0.92, 1.05)
    def search(i, placed_, conns_, radii, cw, astep=10, segpen=40, hui=None):
        p = pts[i]; c = COL[p['nb']]
        wd = 0.0235 * len(p['name']) + 0.02; ht = 0.052
        bestc = None; besto = None
        for r in radii:
            for a_ in range(0, 360, astep):
                cx_ = P[i, 0] + r * math.cos(math.radians(a_)); cy_ = P[i, 1] + r * math.sin(math.radians(a_))
                bb = sbox(cx_ - wd / 2, cy_ - ht / 2, cx_ + wd / 2, cy_ + ht / 2)
                if any(bb.intersects(o) for o in placed_): continue
                th0 = math.atan2(c0y - P[i, 1], c0x - P[i, 0]); dv = abs((math.radians(a_) - th0 + math.pi) % (2 * math.pi) - math.pi)
                q0_ = bb.exterior.interpolate(bb.exterior.project(Point(P[i, 0], P[i, 1])))
                cn = LineString([(P[i, 0], P[i, 1]), (q0_.x, q0_.y)]) if r > 0.09 else None
                pen = r * 10 + dv * 1.2 + sum(bb.intersects(sg) for sg in segs) * segpen
                if cn is not None:
                    pen += sum(cn.intersects(o) for k_, o in enumerate(placed_) if k_ != i) * 40 + sum(cn.crosses(o) for o in conns_) * cw
                if p['name'] in FORCE_SK:
                    if KUVP.contains(bb) and (besto is None or pen < besto[0]): besto = (pen, cx_, cy_, bb, r)
                    continue
                if (hui if hui is not None else HUi).contains(bb):
                    if bestc is None or pen < bestc[0]: bestc = (pen, cx_, cy_, bb, r)
                elif r <= 0.15 and not HUS.intersects(bb) and not any(bb.intersects(o) for o in boxes_all):
                    if besto is None or pen < besto[0]: besto = (pen, cx_, cy_, bb, r)
            if bestc and bestc[0] < r * 10 + 2.0: break
        is_out = False
        if p['name'] in FORCE_SK and besto: bestc = besto[:4]; is_out = True
        elif besto and besto[0] < 3.5 and (bestc is None or (bestc[4] > 0.26 and besto[4] < bestc[4] * 0.6)):
            bestc = besto[:4]; is_out = True
        elif bestc: bestc = bestc[:4]
        if p['name'] in FORCE_OFF:
            fx_, fy_ = P[i, 0] + FORCE_OFF[p['name']][0], P[i, 1] + FORCE_OFF[p['name']][1]
            bestc = (0, fx_, fy_, sbox(fx_ - wd / 2, fy_ - ht / 2, fx_ + wd / 2, fy_ + ht / 2))
        if bestc is None: return None
        _, cx_, cy_, bb = bestc
        dd = math.hypot(cx_ - P[i, 0], cy_ - P[i, 1]); cn = None
        if dd > 0.09:
            q0 = bb.exterior.interpolate(bb.exterior.project(Point(P[i, 0], P[i, 1])))
            cn = LineString([(P[i, 0], P[i, 1]), (q0.x, q0.y)])
        return (cx_, cy_, bb, is_out, cn)
    LAB = {}
    for i in order:
        p = pts[i]
        if RLON[0] <= p['lon'] <= RLON[1] and RLAT[0] <= p['lat'] <= RLAT[1]: continue
        res = search(i, placed, conns, R0, 40)
        if res is None: print('NO label:', p['name']); continue
        LAB[i] = res; placed.append(res[2])
        if res[4] is not None: conns.append(res[4])
    # refinement: re-place labels whose leader crosses another label's leader
    base_placed = placed[:n_mk + len(TMAB)]
    for it in range(6):
        bad = [i for i in LAB if LAB[i][4] is not None and any(LAB[j][4] is not None and LAB[i][4].crosses(LAB[j][4]) for j in LAB if j != i)]
        if not bad: break
        for i in bad:
            others = [j for j in LAB if j != i]
            res = search(i, base_placed + [LAB[j][2] for j in others], [LAB[j][4] for j in others if LAB[j][4] is not None], R1, 400)
            if res is not None: LAB[i] = res
    # compaction: pull every label as close to its point as possible (others fixed, no new leader crossings)
    FR = (0.045, 0.06, 0.075, 0.09, 0.105, 0.12, 0.135, 0.15, 0.17, 0.19, 0.21, 0.24, 0.27, 0.31, 0.36, 0.42, 0.5)
    for it in range(4):
        moved = 0
        for i in sorted(LAB, key=lambda k: -math.hypot(LAB[k][0] - P[k, 0], LAB[k][1] - P[k, 1])):
            if pts[i]['name'] in FORCE_OFF or pts[i]['name'] in FORCE_SK: continue
            d0 = math.hypot(LAB[i][0] - P[i, 0], LAB[i][1] - P[i, 1])
            others = [j for j in LAB if j != i]
            rr = tuple(r for r in FR if r < d0 - 0.015)
            if not rr: continue
            res = search(i, base_placed + [LAB[j][2] for j in others], [LAB[j][4] for j in others if LAB[j][4] is not None], rr, 400, 5)
            if res is None or res[3] != LAB[i][3]: continue
            d1 = math.hypot(res[0] - P[i, 0], res[1] - P[i, 1])
            if d1 < d0 - 0.015 and not any(res[4] is not None and LAB[j][4] is not None and res[4].crosses(LAB[j][4]) for j in others):
                LAB[i] = res; moved += 1
        if not moved: break
    # user-requested tighter labels: allow touching a leader line (labels have a white halo)
    TIGHT = ['NEKIN','PARAK','INVED','BUDOP','KENIN','ETNIK','ABULI','PITOK','EDEMU','BADOV','XOMBA','VAMOG','NATEX']
    TR = (0.04, 0.05, 0.06, 0.065, 0.075, 0.085, 0.1, 0.115, 0.13, 0.15, 0.17)
    for it in range(2):
        for i in sorted(LAB):
            if pts[i]['name'] not in TIGHT or pts[i]['name'] in FORCE_OFF: continue
            others = [j for j in LAB if j != i]
            d0 = math.hypot(LAB[i][0] - P[i, 0], LAB[i][1] - P[i, 1])
            pl_ = [b for k_, b in enumerate(base_placed) if k_ != i] + [sbox(P[i, 0] - 0.018, P[i, 1] - 0.018, P[i, 0] + 0.018, P[i, 1] + 0.018)] + [LAB[j][2] for j in others]
            res = search(i, pl_, [LAB[j][4] for j in others if LAB[j][4] is not None], TR, 400, 5, 6, HUS.buffer(-0.004))
            if res is None: continue
            d1 = math.hypot(res[0] - P[i, 0], res[1] - P[i, 1])
            if d1 < d0 - 0.01 and not any(res[4] is not None and LAB[j][4] is not None and res[4].crosses(LAB[j][4]) for j in others):
                LAB[i] = res
    WANT = ['NEKIN','PARAK','INVED','BUDOP','KENIN','ETNIK','ABULI','PITOK','EDEMU','BADOV','XOMBA','VAMOG','NATEX']
    for i in LAB:
        if pts[i]['name'] in WANT: print('DIST', pts[i]['name'], round(math.hypot(LAB[i][0]-P[i,0], LAB[i][1]-P[i,1]),3), 'leader' if LAB[i][4] is not None else '-')
    print('leader pairs still crossing:', [(pts[i]['name'], pts[j]['name']) for i in LAB for j in LAB if i < j and LAB[i][4] is not None and LAB[j][4] is not None and LAB[i][4].crosses(LAB[j][4])])
    for i, (cx_, cy_, bb, is_out, cn) in LAB.items():
        p = pts[i]; c = COL[p['nb']]
        if is_out: OUT.append(p['name'])
        if cn is not None:
            ax.plot([cn.coords[0][0], cn.coords[1][0]], [cn.coords[0][1], cn.coords[1][1]], color=c, lw=0.5, zorder=10.5)
        ax.text(cx_, cy_, p['name'], fontsize=5.3, fontweight='bold', color=c, ha='center', va='center', zorder=11,
                path_effects=[pe.withStroke(linewidth=1.6, foreground='white')])
    print('labels outside HU:', OUT)
    # self-check: crossings and lines over other boxes
    cross = sum(segs[i].crosses(segs[j]) for i in range(len(segs)) for j in range(i + 1, len(segs)))
    over = 0
    for i, sgm in enumerate(segs):
        for j, p in enumerate(pts):
            if i != j:
                (lx, ly), _, BW = amap[j]
                if sgm.intersects(sbox(lx - BW / 2, ly - H / 2, lx + BW / 2, ly + H / 2)): over += 1
    print('X pairs:', [(pts[i]['name'], pts[j]['name']) for i in range(len(segs)) for j in range(i + 1, len(segs)) if segs[i].crosses(segs[j])])
    print('line crossings:', cross, ' lines over foreign boxes:', over)
    fig.text(0.008, 0.962, "Budapest FIR – GND–9500 ft: ki-/belépő pontok és szomszédos szektorok", fontsize=15, fontweight='bold')
    fig.text(0.008, 0.944, "FIC oktatási segédlet · dobozok: magasság | szektor | frekvencia (2 sor) · jelmagyarázat és szomszéd ACC-k a 2. oldalon", fontsize=8, color='#34495e')
    fig.text(0.995, 0.006, "Oktatási célú anyag, műveleti használatra NEM alkalmas. Forrás: AIP HU ENR 4.4.1 (eAIP 2026-06-11) – ellenőrizendő. " + ("Domborzat: AWS Terrain Tiles (SRTM, EU-DEM, nyílt adat), árnyékolt." if os.environ.get('TERRAIN') == '1' else ""), fontsize=5.8, color='#922b21', ha='right')

    # ---- export for the web app ----
    from shapely.geometry import box as _bx
    def _rings(g):
        out = []
        for pg in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
            if pg.is_empty: continue
            out.append([list(xy(x, y)) for x, y in pg.simplify(0.004).exterior.coords])
        return out
    _clip = _bx(XMIN - 0.2, YMIN - 0.2, XMAX + 0.2, YMAX + 0.2)
    EXP = dict(extent=[X0, X1, YMIN, YMAX], KX=KX, countries={}, col=COL, hu_names=HU, acc={k: list(v) for k, v in ACC.items()})
    for n_, g_ in G.items():
        gi = g_.intersection(_clip)
        if not gi.is_empty: EXP['countries'][n_] = _rings(gi)
    EXP['fis'] = dict(west=_rings(west_g.intersection(_clip)), east=_rings(east_g.intersection(_clip)), div=[list(xy(*q)) for q in sk_air.FIS_DIV], cta=[[list(xy(*q)) for q in l_] for l_ in (sk_air.CTA_W_LINE, sk_air.CTA_E_LINE)])
    EXP['lesmo'] = [list(xy(*q)) for q in LES]
    EXP['as'] = EXPORT_AS
    EXP['texts'] = [dict(x=wx, y=wy, t='FIS WEST (G)\nGND–8000 ft\nBratislava Info', fs=4.6, c='#7e5109', b=1), dict(x=ex_, y=ey_, t='FIS EAST (G)\nGND–8000 ft\nBratislava Info', fs=4.6, c='#7e5109', b=1),
                    dict(x=cx_, y=cy_ + 0.12, t='Bratislava CTA (C) 8000 ft–FL660: sektorhatárok szaggatott vonallal (W | CENTRAL | E)', fs=4.2, c='#566573', b=0),
                    dict(x=xy(17.88, 47.84)[0], y=47.84, t='BA TMA 4  C 5000–FL125', fs=3.5, c='#1b2631', b=0), dict(x=lx_, y=ly_, t='LESMO AREA\nC 5500–FL245', fs=2.8, c='#1b2631', b=0)]
    EXP['pts'] = []
    for i_, p_ in enumerate(pts):
        (lx2, ly2), (ax2, ay2), _w2 = amap[i_]
        d_ = dict(name=p_['name'], role=p_['role'], nb=p_['nb'], x=float(P[i_, 0]), y=float(P[i_, 1]), bx=lx2, by=ly2, ax=ax2, ay=ay2, bw=_w2, lat=p_['lat_s'], lon=p_['lon_s'], rows=[list(r_) for r_ in box_rows(p_)[:2]])
        if i_ in LAB:
            c_ = LAB[i_]; d_['lab'] = [c_[0], c_[1]]
            if c_[4] is not None: d_['leader'] = [list(c_[4].coords[0]), list(c_[4].coords[1])]
        EXP['pts'].append(d_)
    EXP['box'] = dict(W=W, H=H)
    import json as _j
    _j.dump(EXP, open(_os.path.join(ROOT,'build','app_data.json'), 'w'), ensure_ascii=False)
    return fig


def legend_page():
    fig = plt.figure(figsize=(16.54, 11.69)); px = 0.04
    fig.text(px, 0.94, "Jelmagyarázat és szomszédos ACC-k", fontsize=18, fontweight='bold')
    fig.text(px, 0.89, "▼ E  belépő pont      ▲ X  kilépő pont      ◆ EX  be- és kilépő pont      ○ I  közbenső / összekötő pont (STEIN, SASAL, ARSIN stb.)", fontsize=11)
    fig.text(px, 0.85, "Doboz: pont neve; alatta két sor, mindegyikben három oszlop: magasság (min. IFR / légtérhatár) | szomszédos szektor neve | frekvencia (min. 6 karakter, pl. 123.456).", fontsize=9.5, color='#34495e')
    fig.text(px, 0.82, "Szomszédos légterek: Szlovákia – AIP SR ENR 2.1 (AMDT 04/26, hatályos 2026-04-16): TMA-k (C kék / D zöld), ŠTEFÁNIK CTR – AD 2 LZIB (D), KOŠICE CTR (D, egy csúcs hiányában közelítés), FIS WEST/EAST (G, GND–8000 ft, sárga/narancs), CTA-szektorhatárok szaggatott vonallal.", fontsize=9, color='#34495e')
    fig.text(px, 0.795, "A pozsonyi légterek íveit (7 NM LZIB ARP körül) és az \"along state boundary\" szakaszait az államhatár (Natural Earth) mentén rajzoltam; a Kassai TMA-k határ menti szakaszait is. LESMO AREA (HU AIP ENR 2.2: C, 5500 ft ALT–FL245) berajzolva. Arad TMA 1–4 (AIP Románia ENR 2.1, AMDT 02/26, 2026.02.19) berajzolva; az Arad CTR oldalhatára az AIP LRAR AD 2.17 szerinti. Románia további légterei (AIP Románia, 2026.10.01-i csomag): NAPOC TMA 1–8 (ENR 2.1, AMDT 02/26), Oradea, Satu Mare és Temesvár CTR (AD 2.17); a Baia Mare CTR nem szerepel. A CTR-ek a TWR üzemideje alatt C osztályúak, azon kívül G. Magyar légterek (AIP Magyarország, AIRAC 2026-09-03): Budapest TMA 1–7 és CTR (kék/zöld), katonai MTMA/MCTR (lila), TIZ-ek (narancs, G osztály). A bécsi LOWW CTR (AD 2.17) és a TMA LOWW 1–8, TMA LOWG 1–5 (AIP Ausztria ENR 2.1, 261030-as kiadás) berajzolva; a Graz CTR oldalhatára (AD 2.17) még hiányzik; a TMA LOWG 1–5 C rétege FL245–FL195. Szlovénia: MURA TMA, MURA 2 CTA, MARIBOR 1–2 TMA berajzolva (AIP Szlovénia ENR 2.1, 2026-11-04; a Maribor CTR és a Dolsko TMA nem a magyar határon van, nincs rajta). Szerbia: BATAJNICA, BEOGRAD (alsó+felső) és VRŠAC TMA berajzolva (AIP Szerbia/Montenegró ENR 2.1, hatályos 2026.10.29-től; a határ menti szakaszok közelítések). Horvátország: ZAGREB TMA és OSIJEK TMA (AIP Horvátország ENR 2.1.3 / 2.1.8, a nyilvános eAIP utolsó csomagja, AIRAC 2025.07.10; a határszakaszok közelítések), LDTR24–27 A/B/C katonai TRA-k (A GND–FL120, B FL120–FL330, C FL330–FL660) és az OSIJEK CTR (D, GND–3000 ft; AIP Horvátország AD 2.17 LDOS, AIRAC AMDT 009/2025) van berajzolva, a Zagreb TMA/CTA és az Osijek TMA nem (az AIP az AIM Portal mögött, nem nyilvános). Ukrajna légtere nincs berajzolva (az AIP Ukraine zárt, a légtér 2022 óta lezárt a polgári forgalom előtt).", fontsize=9, color='#922b21')
    y = 0.76
    for k in ACC:
        a, c = ACC[k]
        fig.patches.append(Rectangle((px, y - 0.07), 0.45, 0.065, transform=fig.transFigure, fc='white', ec=COL[k], lw=1.4))
        fig.text(px + 0.01, y - 0.02, f"{HU[k].upper()} – {a} ACC/FIR ({c})", fontsize=11, fontweight='bold', color=COL[k], va='center')
        fig.text(px + 0.01, y - 0.050, "Min. IFR (MORA): ________ ft        Info/FIS frekv.: ______________", fontsize=10, va='center')
        y -= 0.095
    fig.text(0.008, 0.012, "Határok: Natural Earth; FIR-határ = államhatár közelítés. A szomszéd ACC földrajzi hozzárendelés, a szektor a LoA szerint. Az AIP a HungaroControl szerzői jogvédelme alatt áll.", fontsize=7, color='#922b21')
    return fig


def sk_fis(p):
    """FIS sector (AIP SK ENR 2.1) for a point on/near the Slovak border: returns (sector, freq) or None."""
    if p['nb'] != 'Slovakia': return None
    sk = G['Slovakia']
    def ext(line, k=2.0):
        (x0, y0), (x1, y1) = line[0], line[1]; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy)
        (xa, ya), (xb, yb) = line[-2], line[-1]; ex, ey = xb - xa, yb - ya; m = math.hypot(ex, ey)
        return [(x0 - dx / n * k, y0 - dy / n * k)] + list(line) + [(xb + ex / m * k, yb + ey / m * k)]
    line = ext(sk_air.FIS_DIV)
    lats = [q[1] for q in line][::-1]; lons = [q[0] for q in line][::-1]
    lon_div = float(np.interp(p['lat'], lats, lons))
    k = 'WEST' if p['lon'] < lon_div else 'EAST'
    if abs(p['lon'] - lon_div) < 0.02: return 'FIS WEST/EAST határ', f"W {sk_air.FIS['WEST'][1]} / E {sk_air.FIS['EAST'][1]}"
    nm, f1, f2 = sk_air.FIS[k]
    return nm, f"{f1} (alt {f2})"



# Szomszéd egység-sávok pontonként (román pontok: AIP Romania AIRAC 2026-11-26 – ENR 2.1, ENR 3.2, AD 2 LRAR/LROD/LRSM)
NB_ROWS = {
 'BAREB': [('GND–1000 AGL', 'ZAGREB INFO (FIC)', '135.050'), ('1000 AGL–FL125', 'OSIJEK APP', '128.350')],
 'OSDUK': [('GND–1000 AGL', 'ZAGREB INFO (FIC)', '135.050'), ('1000 AGL–FL125', 'OSIJEK APP', '128.350')],
 'VEBAL': [('GND–FL125/205', 'ZAGREB INFO (FIC)', '135.050'), ('FL125/205–FL660', 'ZAGREB LOWER', '132.715')],
 'KOPRY': [('GND–FL125/205', 'ZAGREB INFO (FIC)', '135.050'), ('FL125/205–FL660', 'ZAGREB LOWER', '132.715')],
 'NEKIN': [('GND–FL125/205', 'ZAGREB INFO (FIC)', '135.050'), ('FL125/205–FL660', 'ZAGREB LOWER', '132.715')],
 'DIMLO': [('GND–7500', 'LJUBLJANA INFO (FIS)', '118.480'), ('7500–FL125', 'MARIBOR / LJ APP', '119.205 / 135.280')],
 'BADOR': [('GND–FL45', 'BUCUREȘTI INFORMATION (ARDEAL)', '136.230'), ('FL45–FL175', 'BUCUREȘTI RADAR (NAPOC)', '127.075')],
 'BUDOP': [('GND–FL55', 'BUCUREȘTI INFORMATION (BANAT)', '136.385'), ('FL55–FL175', 'BUCUREȘTI RADAR (BUDOP)', '130.230')],
 'IZDUW': [('GND–FL105', 'BUCUREȘTI INFORMATION (ARDEAL)', '136.230'), ('FL105–FL175', 'BUCUREȘTI RADAR (NAPOC)', '127.075')],
 'KARIL': [('SFC–FL55', 'SATU MARE TWR', '119.655'), ('FL55–FL175', 'BUCUREȘTI RADAR (NAPOC)', '127.075')],
 'NARKA': [('SFC–FL55', 'ORADEA TWR', '118.455'), ('FL55–FL175', 'BUCUREȘTI RADAR (BUDOP)', '130.230')],
 'MEGIK': [('SFC–FL55', 'ORADEA TWR', '118.455'), ('FL55–FL175', 'BUCUREȘTI RADAR (BUDOP)', '130.230')],
 'ODCIH': [('SFC–FL55', 'ORADEA TWR', '118.455'), ('FL55–FL175', 'BUCUREȘTI RADAR (BUDOP)', '130.230')],
 'MOPUG': [('GND–2500 QNH', 'BUCUREȘTI INFORMATION (BANAT)', '136.385'), ('2500 QNH–FL175', 'ARAD APP', '123.530')],
 'DEGET': [('GND–2500 QNH', 'BUCUREȘTI INFORMATION (BANAT)', '136.385'), ('2500 QNH–FL175', 'ARAD APP', '123.530')],
 'INVED': [('GND–2500 QNH', 'BUCUREȘTI INFORMATION (BANAT)', '136.385'), ('2500 QNH–FL175', 'ARAD APP', '123.530')],
 'GOXGE': [('GND–2500 QNH', 'BUCUREȘTI INFORMATION (BANAT)', '136.385'), ('2500 QNH–FL175', 'ARAD APP', '123.530')],
 'BABIT': [('1500 AGL–FL125', 'BATAJNICA APP', '126.050'), ('FL125–FL285', 'BEOGRAD LOW W/N', '134.650 / 134.025')],
 'KEROP': [('1500 AGL–FL125', 'BATAJNICA APP', '126.050'), ('FL125–FL285', 'BEOGRAD LOW W/N', '134.650 / 134.025')],
 'PARAK': [('1500 AGL–FL125', 'BATAJNICA APP', '126.050'), ('FL125–FL285', 'BEOGRAD LOW W/N', '134.650 / 134.025')],
 'TONDO': [('1500 AGL–FL125', 'BATAJNICA APP', '126.050'), ('FL125–FL285', 'BEOGRAD LOW W/N', '134.650 / 134.025')],
}
SK_APP = {'BRATISLAVA': ('ŠTEFÁNIK APP', '134.930'), 'KOŠICE': ('KOŠICE APP', '129.355')}
def box_rows(p):
    """Neighbouring units at the point: [(height, unit, freq)] lowest first (max 2 rows)."""
    if p['name'] in NB_ROWS: return NB_ROWS[p['name']]
    if p['nb'] == 'Austria': return box_rows_at(p)
    if p['nb'] != 'Slovakia': return box_rows_other(p)
    pt = Point(p['lon'], p['lat'])
    fis = sk_fis(p)
    fq = '124.300' if fis and fis[0].endswith('WEST') else '131.325'
    if fis and 'határ' in fis[0]: fq = '124.300 / 131.325'
    tm = [t for t in sk_air.TMA if t[0].split()[0] in ('BRATISLAVA', 'KOŠICE') and len(t[4]) > 2 and SPoly(t[4]).buffer(0.03).contains(pt)]
    def ft(v): return {'FL125': '12500', 'FL135': '13500', 'GND': '0'}.get(v, v.split()[0])
    if tm:
        t = min(tm, key=lambda t: int(ft(t[2])))
        lo = int(ft(t[2]))
        nm, f = SK_APP[t[0].split()[0]]
        top = {'FL125': 'FL125', 'FL135': 'FL135'}.get(t[3], t[3].split()[0])
        r = [('GND–%d' % lo, 'BRATISLAVA INFO', fq), ('%d–%s' % (lo, top), nm, f)]
        if t[0].startswith('KOŠICE TMA 3'): r = [('GND–5000', 'BRATISLAVA INFO', fq), ('5000–FL135', nm, f)]
        return r
    return [('GND–8000', 'BRATISLAVA INFO', fq), ('8000–FL660', 'BRATISLAVA RADAR', '134.475')]


def box_rows_at(p):
    """Austria: TFI/FIC Wien Information below the controlled part, LESMO APP above (real top of the TMA if > 9500 ft)."""
    pt = Point(p['lon'], p['lat'])
    hit = [t for t in sk_air.TMA if t[0].startswith('TMA LOWW') and len(t[4]) > 2 and SPoly(t[4]).buffer(0.03).contains(pt)]
    if hit:
        lab = hit[0][2]
        # top of the uncontrolled/E part (= start of the D/C layer or the E ceiling), from the AIP label
        import re as _r
        nums = [int(x) for x in _r.findall(r'(\d{4})', lab.replace('FL245', '')) if int(x) >= 1100]
        cut = {'TMA LOWW 2': 2500, 'TMA LOWW 5': 5500, 'TMA LOWW 7': 5500}.get(hit[0][0], min(nums) if nums else 2500)
        return [('GND–%d' % cut, 'WIEN INFO (TFI)', '118.525'), ('%d–FL245' % cut, 'WIEN APP', '129.050')]
    if p['name'] in ('ADGOH', 'SUNIS', 'GOTAR'): return [('GND–9500', 'WIEN INFO (FIC S)', '124.400'), ('', 'WIEN RADAR', '')]
    return [('GND–9500', 'WIEN INFO (TFI)', '118.525'), ('', 'WIEN RADAR', '')]


ACC_CALL = {'Romania': 'BUCUREȘTI CONTROL', 'Serbia': 'BEOGRAD CONTROL', 'Croatia': 'ZAGREB CONTROL', 'Slovenia': 'LJUBLJANA CONTROL', 'Ukraine': "L'VIV CONTROL"}
def _rng(t):
    lo, up = t[2], t[3]
    if lo.startswith('@'):
        import re as _r
        m = _r.search(r'(?:[A-G] )?((?:FL\d+|GND|SFC|\d+)[^\s|]*)\s*[–-]\s*((?:FL\d+|GND|\d+)[^\s|]*)', lo[1:])
        if m:
            a, b = m.group(1), m.group(2)
            return (a, b) if a != 'GND' else ('GND', b)
        return None
    sh = lambda v: v.replace(' ft AMSL', '').replace(' ft QNH', '').replace(' ft', '')
    return sh(lo), sh(up)
def box_rows_other(p):
    import re as _r
    pt = Point(p['lon'], p['lat'])
    hits = []
    for t in sk_air.TMA:
        if len(t[4]) < 3 or t[0].startswith(('BUDAPEST', 'KECS', 'SZOL', 'PAPA', 'LESMO', 'LOWW', 'TMA LOW', 'SZEGED', 'BÉKÉS', 'DEBRE', 'NYÍR', 'SÁRM', 'BRATI', 'KOŠI')): continue
        if not SPoly(t[4]).buffer(0.03).contains(pt): continue
        r = _rng(t)
        if r is None: continue
        f = t[5] if len(t) > 5 else ''
        m = _r.search(r'^(.*?)\s+(\d{3},\d{2,3})', f)
        unit, fq = (m.group(1), m.group(2).replace(',', '.')) if m else (f.split(' / ')[0] if f else t[0], '')
        hits.append((r[0], r[1], unit.strip(), fq))
    def key(h):
        a = h[0]; return 0 if a in ('GND', 'SFC') else (int(_r.sub(r'\D', '', a) or 0) * (100 if a.startswith('FL') else 1))
    hits.sort(key=key)
    rows = [('%s–%s' % (a, b), u, f) for a, b, u, f in hits[:2]]
    if p['nb'] == 'Austria': return rows
    while len(rows) < 2: rows.append(('', ACC_CALL.get(p['nb'], ''), '') if len(rows) == 1 else ('', '', ''))
    return rows

def fmt(t, n): return f"{t[:n]}°{t[n:n+2]}'{t[n+2:]}\""

def table_pages():
    rows = []
    for k in ACC:
        for p in sorted([q for q in pts if q['nb'] == k], key=lambda q: q['name']):
            rem = p['remark'] if p['remark'].startswith('FRA:') else p['remark']
            if p['name'] == 'SOPRO': rem = 'AIP: csak 9500 ft AMSL alatt'
            elif p['remark'].startswith('no band') or 'no band' in p['remark']: rem = ''
            rows.append((k, p, rem))
    chunks = [rows[i:i + 21] for i in range(0, len(rows), 21)]
    figs = []
    cols = ["Szomszéd ACC (FIR)", "Pont", "Típus", "Koordináta", "Légtér", "Megjegyzés (AIP)", "Szomszéd szektor", "Frekvencia", "Koordinációs partner / megjegyzés", "Min. IFR"]
    widths = [0.095, 0.045, 0.035, 0.095, 0.06, 0.13, 0.09, 0.10, 0.25, 0.05]
    for pi, ch in enumerate(chunks):
        fig = plt.figure(figsize=(16.54, 11.69))
        fig.text(0.02, 0.955, f"Keresőtábla – GND–9500 ft: pont → szomszéd szektor → koordináció ({pi+1}/{len(chunks)})", fontsize=18, fontweight='bold')
        fig.text(0.02, 0.935, "A szomszéd szektor, frekvencia, koordinációs partner és Min. IFR oszlopok kézzel töltendők.", fontsize=9, color='#922b21')
        top, bottom = 0.915, 0.045
        hh = 0.035; rh = (top - bottom - hh) / 21
        xs = np.cumsum([0.02] + widths[:-1]); tw = sum(widths)
        fig.patches.append(Rectangle((0.02, top - hh), tw, hh, transform=fig.transFigure, fc='#d6eaf8', ec='k', lw=0.5))
        for c, xx in zip(cols, xs):
            fig.text(xx + 0.003, top - hh * 0.6, c, fontsize=6.6, fontweight='bold')
        prev = None
        for i, (k, p, rem) in enumerate(ch):
            y = top - hh - rh * (i + 1)
            if k != prev:
                fig.patches.append(Rectangle((0.02, y), tw, rh, transform=fig.transFigure, fc=COL[k], alpha=0.12, ec='none')); prev = k
            fig.patches.append(Rectangle((0.02, y), tw, rh, transform=fig.transFigure, fc='none', ec='#aab7b8', lw=0.4))
            # divider line inside the writing columns (two write-in rows)
            for ci in (6, 7, 8):
                fig.lines.append(plt.Line2D([xs[ci], xs[ci] + widths[ci]], [y + rh / 2] * 2, transform=fig.transFigure, color='#d0d3d4', lw=0.5))
            for ci in range(len(cols)):
                fig.lines.append(plt.Line2D([xs[ci]] * 2, [y, y + rh], transform=fig.transFigure, color='#aab7b8', lw=0.4))
            fz = sk_fis(p)
            vals = [f"{ACC[k][0]} ({ACC[k][1]})", p['name'], p['role'], f"{fmt(p['lat_s'],2)}N {fmt(p['lon_s'],3)}E", "GND–9500 ft", rem, (fz[0] if fz else ""), (fz[1] if fz else ""), ("AIP SK ENR 2.1 AMDT 04/26 – FIS: GND–8000 ft; 8000–9500 ft: ACC Bratislava" if fz else ""), ""]
            for ci, v in enumerate(vals):
                if v: fig.text(xs[ci] + 0.003, y + rh / 2 - 0.003, v, fontsize=6.4, va='center', color=COL[k] if ci == 0 else 'k',
                               fontweight='bold' if ci in (0, 1) else 'normal')
        fig.text(0.02, 0.020, "Forrás: AIP Hungary ENR 4.4.1 (eAIP 2026-06-11, AMDT 005/2026) – ellenőrizendő a hatályos kiadással. Oktatási célú anyag, műveleti használatra nem alkalmas.", fontsize=6.6, color='#566573')
        figs.append(fig)
    return figs

if __name__ == '__main__':
    out = _os.path.join(ROOT,'build','FIC_GND-9500ft_ki-belepo_pontok_terkep') + ('_szigoru-sorrend' if os.environ.get('STRICT') else '') + ('_hatar-melletti' if os.environ.get('LAYOUT') == 'near' else '') + '.pdf'
    with PdfPages(out) as pdf:
        f1 = lbl_page(); pdf.savefig(f1); f1.savefig(_os.path.join(ROOT,'build','map2_preview.png'), dpi=90)
        fl = legend_page(); pdf.savefig(fl)
        for i, f in enumerate(table_pages()):
            pdf.savefig(f); f.savefig(_os.path.join(ROOT,'build',f'table2_{i+1}.png'), dpi=60)
    with open(_os.path.join(ROOT,'build','FIC_GND-9500ft_pontok.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['Szomszéd ACC', 'FIR', 'Pont', 'Típus', 'Lat', 'Lon', 'Légtér', 'AIP megjegyzés', 'Szomszéd szektor', 'Frekvencia', 'Koordinációs partner', 'Min. IFR (MORA)'])
        for k in ACC:
            for p in sorted([q for q in pts if q['nb'] == k], key=lambda q: q['name']):
                rem = 'AIP: csak 9500 ft AMSL alatt' if p['name'] == 'SOPRO' else ''
                w.writerow([ACC[k][0], ACC[k][1], p['name'], p['role'], p['lat_s'] + 'N', p['lon_s'] + 'E', 'GND–9500 ft', rem, '', '', '', ''])
    print('done')
