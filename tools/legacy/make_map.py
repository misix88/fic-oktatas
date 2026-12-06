import json, math, sys
sys.path.insert(0, '/home/claude/work/data')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import shape, Point
from fra_points import points

fc = json.load(open('/home/claude/work/data/countries.geojson'))
G = {f['properties']['name']: shape(f['geometry']) for f in fc['features']}
ACC = {'Austria': ("Wien", "LOVV"), 'Slovakia': ("Bratislava", "LZBB"), 'Ukraine': ("L'viv", "UKLV"),
       'Romania': ("București", "LRBB"), 'Serbia': ("Beograd", "LYBA"), 'Croatia': ("Zagreb", "LDZO"),
       'Slovenia': ("Ljubljana", "LJLA")}
COL = {'Austria': '#c0392b', 'Slovakia': '#2471a3', 'Ukraine': '#b7950b', 'Romania': '#7d3c98',
       'Serbia': '#117a65', 'Croatia': '#d35400', 'Slovenia': '#1f618d'}
HU_NAME = {'Austria': 'Ausztria', 'Slovakia': 'Szlovákia', 'Ukraine': 'Ukrajna', 'Romania': 'Románia',
           'Serbia': 'Szerbia', 'Croatia': 'Horvátország', 'Slovenia': 'Szlovénia'}

pts = points()
for p in pts:
    pt = Point(p['lon'], p['lat'])
    d = {k: pt.distance(G[k]) for k in ACC}
    p['nb'] = min(d, key=d.get)

LAT0 = 47.2
KX = math.cos(math.radians(LAT0))
def xy(lon, lat):
    return lon * KX, lat

XMIN, XMAX = 14.6, 24.4
YMIN, YMAX = 44.3, 49.9

def draw_geom(ax, geom, **kw):
    polys = [geom] if geom.geom_type == 'Polygon' else list(geom.geoms)
    for pg in polys:
        ext = [xy(x, y) for x, y in pg.exterior.coords]
        ax.add_patch(MPoly(ext, closed=True, **kw))

def role_txt(p):
    return p['role']

def band_txt(p):
    lo, up = p['lower'], p['upper']
    if p['name'] == 'SOPRO':
        return 'csak < 9500ft'
    if not lo and not up:
        return 'sáv: lásd AIP'
    return f"{lo}–{up}"

def par_txt(p):
    s = []
    if p['par_in'] != '-': s.append(f"BE:{p['par_in']}")
    if p['par_out'] != '-': s.append(f"KI:{p['par_out']}")
    return ' '.join(s) if s else 'paritás: nincs'

CAP = {'Austria': (15.45, 48.55), 'Slovakia': (17.3, 49.35), 'Ukraine': (23.55, 49.35), 'Romania': (23.55, 46.1),
       'Serbia': (21.2, 44.75), 'Croatia': (15.55, 44.85), 'Slovenia': (15.3, 46.0)}

def map_page():
    fig = plt.figure(figsize=(16.54, 11.69))  # A3 landscape inches
    ax = fig.add_axes([0.012, 0.045, 0.976, 0.885])
    ax.set_xlim(XMIN * KX, XMAX * KX); ax.set_ylim(YMIN, YMAX); ax.set_aspect('equal'); ax.axis('off')
    ax.add_patch(plt.Rectangle((XMIN * KX, YMIN), (XMAX - XMIN) * KX, YMAX - YMIN, fc='#eaf2f8', ec='k', lw=0.8, zorder=0))
    for name, g in G.items():
        if name == 'Hungary':
            draw_geom(ax, g, fc='#fdf6e3', ec='k', lw=1.6, zorder=2)
        else:
            draw_geom(ax, g, fc='#f2f3f4', ec='#7f8c8d', lw=0.6, zorder=1)
    # graticule
    for lon in range(15, 25):
        ax.plot([lon * KX] * 2, [YMIN, YMAX], color='#aeb6bf', lw=0.3, zorder=1)
        ax.text(lon * KX, YMIN + 0.04, f"{lon}°E", fontsize=6, ha='center', color='#566573')
    for lat in range(45, 50):
        ax.plot([XMIN * KX, XMAX * KX], [lat] * 2, color='#aeb6bf', lw=0.3, zorder=1)
        ax.text(XMIN * KX + 0.03, lat + 0.03, f"{lat}°N", fontsize=6, color='#566573')
    # country/ACC captions
    cap = CAP
    for k, (lx, ly) in cap.items():
        a, c = ACC[k]
        x, y = xy(lx, ly)
        ax.text(x, y, f"{HU_NAME[k].upper()}\n{a} ACC / FIR ({c})\nSzektor/frekv.: LoA szerint\nMin. IFR (MORA): kitöltendő",
                fontsize=7.2, color=COL[k], ha='center', va='center', fontweight='bold', zorder=5,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=COL[k], lw=0.8, alpha=0.9))
    x, y = xy(19.1, 47.15)
    ax.text(x, y, "MAGYARORSZÁG\nBudapest FIR (LHCC)\nFRA: 9500ft – FL660", fontsize=11, ha='center', va='center',
            color='#7b241c', fontweight='bold', alpha=0.85, zorder=3)
    bx, by = xy(19.04, 47.5)
    ax.plot(bx, by, marker='*', color='k', ms=7, zorder=6); ax.text(bx + 0.05, by + 0.03, 'Budapest', fontsize=6.5, zorder=6)

    # label placement: radially outward, then repel
    cx, cy = xy(19.4, 47.1)
    items = []
    for p in pts:
        px, py = xy(p['lon'], p['lat'])
        dx, dy = px - cx, py - cy
        n = math.hypot(dx, dy) or 1
        R = 0.50 if p['nb'] in ('Austria', 'Slovenia') else 0.42
        items.append(dict(p=p, px=px, py=py, lx=px + dx / n * R, ly=py + dy / n * R))
    W, H = 0.80, 0.23
    obst = [dict(lx=xy(*CAP[k])[0], ly=xy(*CAP[k])[1]) for k in CAP]
    for _ in range(600):
        moved = False
        for i, a in enumerate(items):
            for b in items[i + 1:]:
                ox = (W - abs(a['lx'] - b['lx'])); oy = (H - abs(a['ly'] - b['ly']))
                if ox > 0 and oy > 0:
                    sy = 1 if a['ly'] >= b['ly'] else -1
                    a['ly'] += sy * oy * 0.12; b['ly'] -= sy * oy * 0.12
                    sx = 1 if a['lx'] >= b['lx'] else -1
                    a['lx'] += sx * ox * 0.02; b['lx'] -= sx * ox * 0.02
                    moved = True
        for a in items:
            for o in obst:
                ox = (W / 2 + 0.95 - abs(a['lx'] - o['lx'])); oy = (H / 2 + 0.33 - abs(a['ly'] - o['ly']))
                if ox > 0 and oy > 0:
                    if oy < ox:
                        a['ly'] += (1 if a['ly'] >= o['ly'] else -1) * oy * 0.2
                    else:
                        a['lx'] += (1 if a['lx'] >= o['lx'] else -1) * ox * 0.2
                    moved = True
        for a in items:  # keep labels clear of their own point
            a['lx'] = min(max(a['lx'], XMIN * KX + W / 2 + 0.05), XMAX * KX - W / 2 - 0.05)
            a['ly'] = min(max(a['ly'], YMIN + 0.35), YMAX - 0.3)
        if not moved: break
    for it in items:
        p = it['p']; c = COL[p['nb']]
        ax.plot([it['px'], it['lx']], [it['py'], it['ly']], color=c, lw=0.6, zorder=4)
        mk = {'E': 'v', 'X': '^', 'EX': 'D'}[p['role']]
        ax.plot(it['px'], it['py'], marker=mk, color=c, mec='k', mew=0.5, ms=5.2, zorder=7)
        ax.text(it['lx'], it['ly'], f"{p['name']}  {role_txt(p)}\n{band_txt(p)}\n{par_txt(p)}",
                fontsize=5.3, ha='center', va='center', zorder=8, linespacing=1.15,
                bbox=dict(boxstyle='round,pad=0.18', fc='white', ec=c, lw=0.7))
    # header + legend + footer
    fig.text(0.012, 0.962, "Magyarország – FRA ki-/belépő pontok és a szomszédos ACC-k", fontsize=20, fontweight='bold')
    fig.text(0.012, 0.942, "FIC oktatási segédlet · Budapest FIR (LHCC) · FRA horizontális belépő/kilépő pontok (AIP HU ENR 4.4.1)", fontsize=9.5, color='#34495e')
    lx = 0.60
    fig.text(lx, 0.962, "Jelmagyarázat", fontsize=9, fontweight='bold')
    fig.text(lx, 0.949, "▼ E  belépő   ▲ X  kilépő   ◆ EX  be- és kilépő      BE:/KI: = az AIP szerinti páratlan (ODD) / páros (EVEN) FL-szabály", fontsize=7.2)
    fig.text(lx, 0.936, "Sáv = a pont FRA belépő/kilépő sávja (9500ft AMSL-től a megadott FL-ig); fölötte a pont „I” (köztes) – határon átnyúló FRA", fontsize=7.2)
    fig.text(0.012, 0.022,
             "Forrás: AIP Hungary ENR 4.4.1, eAIP hatályos: 2026-06-11 (AIRAC AMDT 005/2026) – ELLENŐRIZENDŐ a jelenleg hatályos 006/2026 (2026-09-03) és a 007/2026 (2026-11-26) kiadással. "
             "Határok: Natural Earth (world-atlas), a FIR-határ az államhatárral közelítve.",
             fontsize=6.6, color='#566573')
    fig.text(0.012, 0.009,
             "A szomszéd ACC megnevezése földrajzi hozzárendelés; szektor, frekvencia és koordinációs partner a LoA szerint töltendő. "
             "Oktatási célú anyag – műveleti használatra NEM alkalmas. Az AIP a HungaroControl szerzői jogvédelme alatt áll.",
             fontsize=6.6, color='#922b21')
    return fig

def table_page():
    fig = plt.figure(figsize=(16.54, 11.69))
    fig.text(0.02, 0.955, "Keresőtábla – FRA ki-/belépő pont → szomszéd ACC → koordináció", fontsize=18, fontweight='bold')
    fig.text(0.02, 0.935, "Szektor, frekvencia és Min. IFR (MORA) oszlop: üres, LoA / szomszéd AIP alapján töltendő. Rendezés: szomszéd ACC, majd pont.", fontsize=9, color='#922b21')
    cols = ["Szomszéd ACC (FIR)", "Pont", "Típus", "Koordináta", "FRA sáv", "BE-paritás", "KI-paritás", "Megjegyzés (AIP)", "Szektor", "Frekv.", "Min. IFR"]
    widths = [0.105, 0.05, 0.035, 0.105, 0.085, 0.06, 0.06, 0.20, 0.07, 0.06, 0.06]
    rows = []
    order = list(ACC.keys())
    for k in order:
        for p in sorted([q for q in pts if q['nb'] == k], key=lambda q: q['name']):
            def f(t, ndeg):
                return f"{t[:ndeg]}°{t[ndeg:ndeg+2]}'{t[ndeg+2:]}\""
            rows.append([f"{ACC[k][0]} ({ACC[k][1]})", p['name'], p['role'], f"{f(p['lat_s'],2)}N {f(p['lon_s'],3)}E", band_txt(p),
                         p['par_in'], p['par_out'], p['remark'], "", "", ""])
    n = len(rows)
    top, bottom = 0.915, 0.04
    rh = (top - bottom) / (n + 1)
    x = 0.02; xs = []
    for w in widths:
        xs.append(x); x += w
    fig.patches.append(plt.Rectangle((0.02, top - rh), sum(widths), rh, transform=fig.transFigure, fc='#d6eaf8', ec='k', lw=0.4))
    for c, xx in zip(cols, xs):
        fig.text(xx + 0.003, top - rh * 0.65, c, fontsize=6.4, fontweight='bold')
    prev = None
    for i, r in enumerate(rows):
        y = top - rh * (i + 2)
        nbk = [k for k in ACC if f"{ACC[k][0]} ({ACC[k][1]})" == r[0]][0]
        if r[0] != prev:
            fig.patches.append(plt.Rectangle((0.02, y), sum(widths), rh, transform=fig.transFigure, fc=COL[nbk], alpha=0.14, ec='none'))
            prev = r[0]
        fig.patches.append(plt.Rectangle((0.02, y), sum(widths), rh, transform=fig.transFigure, fc='none', ec='#ccd1d1', lw=0.3))
        for c, (val, xx) in enumerate(zip(r, xs)):
            fig.text(xx + 0.003, y + rh * 0.3, val, fontsize=5.7, color=COL[nbk] if c == 0 else 'k',
                     fontweight='bold' if c in (0, 1) else 'normal')
    fig.text(0.02, 0.018, "Forrás: AIP Hungary ENR 4.4.1 (eAIP 2026-06-11, AMDT 005/2026) – ellenőrizendő a hatályos kiadással. Oktatási célú anyag, műveleti használatra nem alkalmas.", fontsize=6.6, color='#566573')
    return fig

if __name__ == '__main__':
    out = '/home/claude/work/FRA_ki-belepo_pontok_terkep.pdf'
    with PdfPages(out) as pdf:
        f1 = map_page(); pdf.savefig(f1); f1.savefig('/home/claude/work/map_preview.png', dpi=70)
        f2 = table_page(); pdf.savefig(f2); f2.savefig('/home/claude/work/table_preview.png', dpi=70)
    import csv
    with open('/home/claude/work/FRA_ki-belepo_pontok.csv','w',newline='',encoding='utf-8-sig') as fh:
        w=csv.writer(fh,delimiter=';'); w.writerow(['Szomszéd ACC','FIR','Pont','Típus','Lat','Lon','FRA sáv','BE paritás','KI paritás','AIP megjegyzés','Szektor (LoA)','Frekvencia (LoA)','Min. IFR (MORA)'])
        for k in ACC:
            for p in sorted([q for q in pts if q['nb']==k], key=lambda q:q['name']):
                w.writerow([ACC[k][0],ACC[k][1],p['name'],p['role'],p['lat_s']+'N',p['lon_s']+'E',band_txt(p),p['par_in'],p['par_out'],p['remark'],'','',''])
    print('ok', len(pts))
