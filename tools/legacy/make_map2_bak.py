import json, math, sys, csv
sys.path.insert(0, '/home/claude/work/data')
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

fc = json.load(open('/home/claude/work/data/countries.geojson'))
G = {f['properties']['name']: shape(f['geometry']) for f in fc['features']}
ACC = {'Austria': ("Wien", "LOVV"), 'Slovakia': ("Bratislava", "LZBB"), 'Ukraine': ("L'viv", "UKLV"),
       'Romania': ("București", "LRBB"), 'Serbia': ("Beograd", "LYBA"), 'Croatia': ("Zagreb", "LDZO"),
       'Slovenia': ("Ljubljana", "LJLA")}
COL = {'Austria': '#c0392b', 'Slovakia': '#2471a3', 'Ukraine': '#b7950b', 'Romania': '#7d3c98',
       'Serbia': '#117a65', 'Croatia': '#d35400', 'Slovenia': '#c2185b'}
HU = {'Austria': 'Ausztria', 'Slovakia': 'Szlovákia', 'Ukraine': 'Ukrajna', 'Romania': 'Románia',
      'Serbia': 'Szerbia', 'Croatia': 'Horvátország', 'Slovenia': 'Szlovénia'}

pts = points()
EXTRA = ['BADOV','STEIN','SASAL','PESAT','KUVEX','EDEMU','ABETI','ADGOH','GOTAR','GASNA','BEGLA','VERIG','ARSIN','SUNIS','NATEX']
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

KX = math.cos(math.radians(47.2))
START_ANGLE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
def xy(lon, lat): return lon * KX, lat

XMIN, XMAX, YMIN, YMAX = 13.3, 25.5, 44.3, 49.9
X0, X1 = XMIN * KX, XMAX * KX
WR = 0.50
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
                take = D[k - 1, j - 1] + C[k - 1, j - 1]; skip = D[k, j - 1]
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
            if ncross(t) <= ncross(asg): asg = t
    print('SK:', [(pts[i]['name'], side_of(asg[i])) for i in pord if pts[i]['nb']=='Slovakia'])
    print('country order:', ' '.join(pts[i]['nb'][:2] for i in pord))
    return {i: (slots[j], anch[j], SWID[j]) for i, j in asg.items()}, P

def lbl_page():
    amap, P = assign()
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
        col = '#2e86c1' if cls == 'C' else '#16a085'
        ax.add_patch(MPoly([xy(*q) for q in poly], closed=True, fc=col, alpha=0.22, ec=col, lw=0.7, zorder=2.8))
        gx, gy = SPoly(poly).representative_point().coords[0]; tx, ty = xy(gx, gy)
        TMAB.append(sbox(tx - 0.2, ty - 0.07, tx + 0.2, ty + 0.07))
        short = nme.replace('BRATISLAVA ', 'BA ').replace('KOŠICE ', 'KE ')
        ax.text(tx, ty, f"{short}\n{cls} {lo.replace(' AMSL','').replace(' ft','')}–{up.replace(' AMSL','').replace(' ft','')}", fontsize=4.1, color='#1b2631', ha='center', va='center', zorder=2.9, path_effects=[pe.withStroke(linewidth=1.2, foreground='white')])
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
        for fr_ in (0.27, 0.68):
            xv = lx - BW / 2 + BW * fr_
            ax.plot([xv, xv], [ly - H / 2, ly + H / 2 - hh], color=c, lw=0.6, zorder=9)
        for fr_, tx_ in ((0.135, 'magasság'), (0.475, 'szektor'), (0.84, 'frekv.')):
            ax.text(lx - BW / 2 + BW * fr_, ly + H / 2 - hh - 0.012, tx_, fontsize=3.2, color='#999999', ha='center', va='top', zorder=9)
        ax.text(lx - BW / 2 + 0.03, ly + H / 2 - hh / 2, p['name'], fontsize=6.6, fontweight='bold', va='center', ha='left', zorder=10)
        ax.text(lx + BW / 2 - 0.03, ly + H / 2 - hh / 2, p['role'], fontsize=5.8, va='center', ha='right', color=c, fontweight='bold', zorder=10)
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
    boxes_all = [sbox(amap[k][0][0] - amap[k][2] / 2, amap[k][0][1] - H / 2, amap[k][0][0] + amap[k][2] / 2, amap[k][0][1] + H / 2) for k in amap]
    HUi = HUS.buffer(-0.012); c0x, c0y = HUS.centroid.x, HUS.centroid.y
    order = sorted(range(len(pts)), key=lambda i: HUS.exterior.distance(Point(*P[i])))
    for i in order:
        p = pts[i]; c = COL[p['nb']]
        if RLON[0] <= p['lon'] <= RLON[1] and RLAT[0] <= p['lat'] <= RLAT[1]: continue
        wd = 0.0235 * len(p['name']) + 0.02; ht = 0.052
        bestc = None; besto = None
        for r in (0.05, 0.08, 0.11, 0.15, 0.2, 0.26, 0.33, 0.42, 0.52, 0.64):
            for a_ in range(0, 360, 10):
                cx_ = P[i, 0] + r * math.cos(math.radians(a_)); cy_ = P[i, 1] + r * math.sin(math.radians(a_))
                bb = sbox(cx_ - wd / 2, cy_ - ht / 2, cx_ + wd / 2, cy_ + ht / 2)
                if any(bb.intersects(o) for o in placed): continue
                th0 = math.atan2(c0y - P[i, 1], c0x - P[i, 0]); dv = abs((math.radians(a_) - th0 + math.pi) % (2 * math.pi) - math.pi)
                q0_ = bb.exterior.interpolate(bb.exterior.project(Point(P[i, 0], P[i, 1])))
                cn = LineString([(P[i, 0], P[i, 1]), (q0_.x, q0_.y)]) if r > 0.09 else None
                pen = r * 10 + dv * 1.2 + sum(bb.intersects(sg) for sg in segs) * 40
                if cn is not None:
                    pen += sum(cn.intersects(o) for k_, o in enumerate(placed) if k_ != i) * 40 + sum(cn.crosses(o) for o in conns) * 40 + sum(cn.intersects(sg) and False for sg in segs)
                if p['name'] in FORCE_SK:
                    if SKS.contains(bb) and (besto is None or pen < besto[0]): besto = (pen, cx_, cy_, bb, r)
                    continue
                if HUi.contains(bb):
                    if bestc is None or pen < bestc[0]: bestc = (pen, cx_, cy_, bb, r)
                elif r <= 0.15 and not HUS.intersects(bb) and not any(bb.intersects(o) for o in boxes_all):
                    if besto is None or pen < besto[0]: besto = (pen, cx_, cy_, bb, r)
            if bestc and bestc[0] < r * 10 + 2.0: break
        if p['name'] in FORCE_SK and besto: bestc = besto[:4]; OUT.append(p['name'])
        elif besto and besto[0] < 3.5 and (bestc is None or (bestc[4] > 0.26 and besto[4] < bestc[4] * 0.6)):
            bestc = besto[:4]; OUT.append(p['name'])
        elif bestc: bestc = bestc[:4]
        if bestc is None:
            print('NO label:', p['name']); continue
        _, cx_, cy_, bb = bestc; placed.append(bb)
        dd = math.hypot(cx_ - P[i, 0], cy_ - P[i, 1])
        if dd > 0.09:
            q0 = bb.exterior.interpolate(bb.exterior.project(Point(P[i, 0], P[i, 1])))
            ax.plot([P[i, 0], q0.x], [P[i, 1], q0.y], color=c, lw=0.5, zorder=10.5); conns.append(LineString([(P[i, 0], P[i, 1]), (q0.x, q0.y)]))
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
    fig.text(0.995, 0.006, "Oktatási célú anyag, műveleti használatra NEM alkalmas. Forrás: AIP HU ENR 4.4.1 (eAIP 2026-06-11) – ellenőrizendő.", fontsize=5.8, color='#922b21', ha='right')
    return fig


def legend_page():
    fig = plt.figure(figsize=(16.54, 11.69)); px = 0.04
    fig.text(px, 0.94, "Jelmagyarázat és szomszédos ACC-k", fontsize=18, fontweight='bold')
    fig.text(px, 0.89, "▼ E  belépő pont      ▲ X  kilépő pont      ◆ EX  be- és kilépő pont      ○ I  közbenső / összekötő pont (STEIN, SASAL, ARSIN stb.)", fontsize=11)
    fig.text(px, 0.85, "Doboz: pont neve; alatta két sor, mindegyikben három oszlop: magasság (min. IFR / légtérhatár) | szomszédos szektor neve | frekvencia (min. 6 karakter, pl. 123.456).", fontsize=9.5, color='#34495e')
    fig.text(px, 0.82, "Szomszédos légterek: Szlovákia – AIP SR ENR 2.1 (AMDT 04/26, hatályos 2026-04-16): TMA-k (C kék / D zöld), FIS WEST/EAST (G, GND–8000 ft, sárga/narancs), CTA-szektorhatárok szaggatott vonallal.", fontsize=9, color='#34495e')
    fig.text(px, 0.795, "A \"along state boundary\" szakaszok egyenes vonalként rajzoltak (közelítés). LESMO AREA (HU AIP ENR 2.2) berajzolva. Bécsi TMA, Arad TMA/LRAR/LROD/LRSM, Szerbia, Horvátország, Szlovénia, Ukrajna légterei még hiányoznak – a hatályos AIP-ből pótolandók.", fontsize=9, color='#922b21')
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
        fig.text(0.02, 0.935, "A szomszéd szektor, frekvencia, koordinációs partner és Min. IFR oszlopok kézzel / LoA alapján töltendők.", fontsize=9, color='#922b21')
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
    out = '/home/claude/work/FIC_GND-9500ft_ki-belepo_pontok_terkep.pdf'
    with PdfPages(out) as pdf:
        f1 = lbl_page(); pdf.savefig(f1); f1.savefig('/home/claude/work/map2_preview.png', dpi=90)
        fl = legend_page(); pdf.savefig(fl)
        for i, f in enumerate(table_pages()):
            pdf.savefig(f); f.savefig(f'/home/claude/work/table2_{i+1}.png', dpi=60)
    with open('/home/claude/work/FIC_GND-9500ft_pontok.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh, delimiter=';')
        w.writerow(['Szomszéd ACC', 'FIR', 'Pont', 'Típus', 'Lat', 'Lon', 'Légtér', 'AIP megjegyzés', 'Szomszéd szektor', 'Frekvencia', 'Koordinációs partner', 'Min. IFR (MORA)'])
        for k in ACC:
            for p in sorted([q for q in pts if q['nb'] == k], key=lambda q: q['name']):
                rem = 'AIP: csak 9500 ft AMSL alatt' if p['name'] == 'SOPRO' else ''
                w.writerow([ACC[k][0], ACC[k][1], p['name'], p['role'], p['lat_s'] + 'N', p['lon_s'] + 'E', 'GND–9500 ft', rem, '', '', '', ''])
    print('done')
