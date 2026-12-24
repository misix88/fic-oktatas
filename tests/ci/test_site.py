# FIC térkép – automatikus tesztek (pytest + Playwright).
# Futtatás helyben:  cd public && SRVDIR=. python3 ../tests/srv3.py &   majd   pytest -q tests/ci
# A BASE környezeti változóval más cím is tesztelhető (pl. BASE=https://bryellecollection.com/fic/).
import os, re, pytest
from playwright.sync_api import sync_playwright

BASE = os.environ.get('BASE', 'http://localhost:8791/')
IGNORE = ('arcgis', 'openstreetmap', 'opentopomap', 'wikipedia', 'wikimedia', 'api/', 'tile')


# Az első indítási ablak (nyilatkozat + szerep) a régi teszteket ne zavarja: alapból elfogadottnak vesszük.
SKIP_WELCOME = "if (!localStorage.getItem('ficNotice')) { localStorage.setItem('ficNotice', JSON.stringify('2026-12')); localStorage.setItem('ficRole', JSON.stringify('fic')); }"


class _B:
    def __init__(self, b):
        self.b = b

    def new_page(self, welcome=False, **kw):
        pg = self.b.new_page(**kw)
        if not welcome:
            pg.add_init_script(SKIP_WELCOME)
        return pg

    def close(self):
        self.b.close()


@pytest.fixture(scope='module')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch()
        b._pw = p
        yield _B(b)
        b.close()


@pytest.fixture(autouse=True)
def close_pages(browser):
    """Minden teszt után lezár minden lapot: egy nyitva maradt 3D-s lap a háttérben is rajzol, és lelassítja a többit."""
    yield
    for c in list(getattr(browser, 'b', browser).contexts):
        c.close()


def open_page(browser, path='', w=1400, h=900, theme=None):
    pg = browser.new_page(viewport={'width': w, 'height': h})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + path)
    pg.evaluate("t => { localStorage.clear(); if (t !== null) localStorage.setItem('ficTheme', t); }", theme)
    pg.reload()
    pg.wait_for_timeout(2500)
    return pg, errs


def ti_fill(pg, m, use_min=False):
    """Egy tájékoztatás elemeinek kitöltése a megadott megoldással."""
    pg.click('g.cb[data-cl="%d"]' % m['cl'])
    pg.click('.tich[data-g=alt] button[data-v="%d"]' % m['alt'])
    pg.click('.tich[data-g=jl] button[data-t=dir][data-v="%s"]' % m['dir'])
    if m['ex']:
        pg.click('.tich[data-g=jl] button[data-t=ex][data-v="%s"]' % m['ex'])
    pg.click('.tich[data-g=typ] button[data-v="%s"]' % m['typ'])
    if use_min and m['ex'] != 'div':
        pg.click('.tich[data-g=dm] button[data-v="%d"]' % max(1, round(m['t'])))
    else:
        pg.click('.tich[data-g=d] button[data-v="%d"]' % m['d'])
    if m['vt'] != 'lvl':
        pg.click('.tich[data-g=vt] button[data-v="%s"]' % m['vt'])


def ti_answer(pg, reverse=False, use_min=False):
    """A teljes feladat megoldása: minden címzett (a forgalom is, ha elérhető), a megadott sorrendben."""
    sv = pg.evaluate("window.__tiSolve()")
    if sv['nc']:
        pg.click('.tinc')
        return sv
    seq = list(reversed(sv['seq'])) if reverse else sv['seq']
    for k in seq:
        ti_send(pg, sv, k, use_min)
    return sv


def ti_pick(pg, sv, k):
    """A címzett gép kiválasztása a radarképen (a saját gépnél, ha kell, a forgalomé is)."""
    m = sv['ms'][k]
    if m['rc']:
        pg.click('#tiSvg g.tiac[data-ac="%d"] circle' % m['i'])
    else:
        pg.click('#tiSvg g.tiac[data-ac="o"] circle')
        if pg.locator('.tiab button[data-v="%d"]' % k).count():
            pg.click('.tiab button[data-v="%d"]' % k)


def ti_send(pg, sv, k, use_min=False):
    """Egy tájékoztatás: gépre kattintás, kitöltés, OK."""
    ti_pick(pg, sv, k)
    ti_fill(pg, sv['ms'][k], use_min)
    pg.click('#tiOk')


def test_home_loads_and_nav(browser):
    pg, errs = open_page(browser)
    assert 'AIRAC' in pg.inner_text('#ftr')
    strips = pg.evaluate("document.querySelectorAll('#tabs.home button.strip').length")
    assert strips == 11  # a Források fül csak admin kóddal látszik; +Tananyag
    groups = pg.evaluate("[...document.querySelectorAll('#tabs.home .grp')].map(g => g.textContent)")
    assert groups == ['Térkép', 'Adatok', 'Tervezés', 'Tanulás']   # az Admin csak a fejléc lakatja mögött
    assert pg.locator('#tabs .areas button.area').count() == 4
    assert not errs, errs


def test_sources_tab_admin_only(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE)
    pg.evaluate("localStorage.clear(); sessionStorage.clear(); localStorage.setItem('ficTab', 'info')")
    pg.reload()
    pg.wait_for_timeout(2500)
    has_info = "[...document.querySelectorAll('#tabs.home button.strip .cd')].some(e => e.textContent === 'AIS')"
    # látogató: nincs Források a menüben, a mentett fül sem nyílik meg, közvetlen hívásra is a menü marad
    assert pg.evaluate("document.getElementById('tabs').className") == 'home'
    assert pg.evaluate(has_info) is False
    pg.evaluate("window.__showTabN('info')")
    assert pg.evaluate("document.getElementById('tabs').className") == 'home'
    pg.keyboard.press('/')
    pg.keyboard.type('forras')
    pg.wait_for_timeout(300)
    assert pg.locator('#qr .qcmd').count() == 0
    pg.keyboard.press('Escape')
    # admin (mockolt API, helyi tesztkód): megjelenik és megnyitható
    pg.evaluate("window.__showTabN('admin')")
    pg.wait_for_timeout(300)
    pg.fill('#admC', 'teszt-kod-lokalis')  # helyi, mockolt teszt – nem valódi kód
    pg.click('#admGo')
    pg.wait_for_timeout(600)
    pg.evaluate("window.__showTab(-1)")
    assert pg.evaluate(has_info) is True
    pg.evaluate("window.__showTabN('info')")
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Források'
    # újratöltés admin nélkül: a menü marad; a fejléc 🔒 gombjával belépve a mentett Források fül megnyílik
    pg.evaluate("sessionStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    assert pg.evaluate("document.getElementById('tabs').className") == 'home'
    pg.click('#admLock')
    pg.fill('#admMi', 'teszt-kod-lokalis')  # helyi, mockolt teszt – nem valódi kód
    pg.click('#admMo')
    pg.wait_for_timeout(600)
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Források'
    # a lakat belépve az Admin részt nyitja (ott van a Kilépés is); kilépés után visszaesik a menübe
    pg.evaluate("window.__showTabN('map')")
    pg.click('#admLock')
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Admin'
    pg.click('#admOut')
    pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('tabs').className") == 'home'
    assert pg.evaluate(has_info) is False
    assert not errs, errs


def test_search_menu_command(browser):
    pg, errs = open_page(browser)
    pg.keyboard.press('/')
    pg.keyboard.type('frek')
    pg.wait_for_timeout(300)
    pg.keyboard.press('Enter')
    pg.wait_for_timeout(600)
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Frekvenciák'
    assert not errs, errs


def test_layer_filter_and_tiz_layer(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__showTabN('map')")
    pg.wait_for_timeout(300)
    assert pg.locator('input[data-l=aptT]').count() == 1
    pg.click('#lyDet > summary')
    pg.fill('#lyq', 'TRA')
    pg.wait_for_timeout(300)
    vis = pg.evaluate("[...document.querySelectorAll('#layers details.lg')].filter(d => d.style.display !== 'none').length")
    assert 1 <= vis <= 3
    pg.fill('#lyq', 'xyzqw')
    pg.wait_for_timeout(200)
    assert pg.evaluate("getComputedStyle(document.getElementById('lyqn')).display") == 'block'
    pg.evaluate("i => { i = document.querySelector('input[data-l=aptT]'); i.checked = true; i.dispatchEvent(new Event('change', { bubbles:true })); }")
    pg.fill('#lyq', '')
    pg.wait_for_timeout(600)
    codes = pg.evaluate("[...new Set([...document.querySelectorAll('#map text')].map(t => (t.textContent.match(/\\bLH(BC|DC|NY|PP|PR|SM|UD)\\b/) || [''])[0]).filter(Boolean))].sort()")
    assert codes == ['LHBC', 'LHDC', 'LHNY', 'LHPP', 'LHPR', 'LHSM', 'LHUD']
    assert not errs, errs


def test_box_pinning(browser):
    pg, errs = open_page(browser)
    pg.evaluate("document.getElementById('smartBox').click()")
    m = pg.locator('#map').bounding_box()
    for _ in range(6):
        pg.mouse.move(m['x'] + m['width'] * .5, m['y'] + m['height'] * .5)
        pg.mouse.wheel(0, -300)
        pg.wait_for_timeout(100)
    pg.evaluate("document.getElementById('pinBox').click()")
    pg.wait_for_timeout(700)
    assert pg.evaluate("document.querySelectorAll('#map line[id^=ld]').length") == 54
    assert not errs, errs


def test_sector_default_alt_and_flash(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__showTabN('sec')")
    pg.wait_for_timeout(300)
    assert pg.input_value('#sxA') == '2000'
    pg.fill('#sxP', 'ABULI')
    pg.dispatch_event('#sxP', 'input')
    pg.locator('#sxJ0').click()
    pg.wait_for_timeout(600)
    assert pg.evaluate("document.querySelectorAll('#map animate').length") >= 2
    assert not errs, errs


def test_sector_select_highlights_without_zoom(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__showTabN('sec')")
    pg.wait_for_timeout(300)
    # a LoA-jegyzetek a Források fülön vannak, nem a Szektor fülön
    assert pg.evaluate("!!document.querySelector('.tabpane.on details.sec[data-k=\"LoA-jegyzetek\"]')") is False
    vb0 = pg.evaluate("document.getElementById('map').getAttribute('viewBox')")
    pg.click('#sxP')
    pg.keyboard.type('ABU')
    pg.wait_for_timeout(200)
    pg.locator('#sxM .sxi').first.dispatch_event('mousedown')
    pg.wait_for_timeout(400)
    assert pg.evaluate("document.getElementById('map').getAttribute('viewBox')") == vb0
    assert pg.evaluate("document.querySelectorAll('#map animate').length") >= 2
    # nézeten kívüli pont: nyíl a térkép szélén
    pg.evaluate("window.__setView([0, 0, 0.5, 0.35])")
    pg.fill('#sxP', 'DIMLO')
    pg.keyboard.press('Enter')
    pg.wait_for_timeout(400)
    assert pg.evaluate("[...document.querySelectorAll('#map circle')].some(c => c.getAttribute('fill') === '#e91e63')")
    assert not errs, errs


def test_route_planner(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__rtAuto()")
    pg.wait_for_timeout(400)
    pg.fill('#rtad', 'LHBP'); pg.dispatch_event('#rtad', 'change'); pg.wait_for_timeout(200)
    pg.fill('#rtas', 'LHSM'); pg.dispatch_event('#rtas', 'change'); pg.wait_for_timeout(300)
    assert pg.input_value('#rtad') == 'LHBP' and pg.input_value('#rtas') == 'LHSM'
    pg.fill('#rttx', 'N0100A030 LHBP DCT GYR DCT LHSM')
    pg.click('#rtgo')
    pg.wait_for_timeout(600)
    labels = pg.evaluate("[...document.querySelectorAll('#rtsvg text')].map(t => t.textContent).join(' ')")
    assert 'A005' in labels and 'A030' in labels   # LHBP 495 ft terepszintről indul
    assert not errs, errs


def test_route_planner_never_stays_on(browser):
    pg, errs = open_page(browser)
    on = lambda: pg.evaluate("[RT.on, RT.pts.length, !!document.getElementById('rtChip')]")
    pg.evaluate("__showTabN('route')"); pg.wait_for_timeout(200)
    assert on() == [True, 0, True]
    pg.evaluate("__showTabN('map')"); pg.wait_for_timeout(200)          # üres tervvel a fül elhagyása kikapcsolja
    assert on() == [False, 0, False]
    assert pg.evaluate("localStorage.getItem('ficTab')") == 'map'
    pg.evaluate("__showTabN('route')")
    pg.fill('#rttx', 'N0100A030 LHBP DCT GYR'); pg.click('#rtgo'); pg.wait_for_timeout(400)
    n = on()[1]
    assert n >= 2
    pg.evaluate("__showTabN('map')"); pg.wait_for_timeout(200)          # a kész útvonal látszik, de a koppintás nem rak le pontot
    bb = pg.locator('#map').bounding_box()
    pg.mouse.click(bb['x'] + bb['width'] * .55, bb['y'] + bb['height'] * .55); pg.wait_for_timeout(400)
    assert on() == [True, n, True]
    pg.evaluate("document.getElementById('rtOffB').click()"); pg.wait_for_timeout(200)
    assert on() == [False, 0, False]
    assert pg.evaluate("localStorage.getItem('ficTab')") == 'map'
    assert not errs, errs


def test_subpages(browser):
    pg, errs = open_page(browser, 'repterek')
    chips = pg.evaluate("[...document.querySelectorAll('#fl button')].map(b => b.textContent).join('|')")
    assert 'TIZ-ek (7)' in chips
    pg.fill('#q', 'LHUD'); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(400)
    assert 'VFR érkező' in pg.inner_text('.card')
    assert pg.evaluate("document.documentElement.classList.contains('fsub')")
    for path in ('frekvenciak', 'lajstrom', 'tipusok'):
        p2, e2 = open_page(browser, path)
        assert p2.evaluate("document.querySelectorAll('header h1 .cd').length") == 1
        assert not e2, e2
    assert not errs, errs


def test_dark_theme_and_mobile(browser):
    pg, errs = open_page(browser, theme='th-dark')
    assert pg.evaluate("document.body.classList.contains('th-dark')")
    m, e2 = open_page(browser, w=400, h=820)
    # álló telefon: térkép felül teljes szélességben, a menü alatta (nincs lebegő menügomb)
    assert m.evaluate("document.body.classList.contains('ptab')")
    r = m.evaluate("(() => { const a = document.getElementById('stagewrap').getBoundingClientRect(), c = document.getElementById('ctl').getBoundingClientRect(); return [a.width, a.bottom, c.top, c.width]; })()")
    assert r[0] >= 390 and r[2] >= r[1] - 2 and r[3] >= 390, r
    assert not m.locator('#fab').is_visible()
    assert not errs and not e2, (errs, e2)


def mock_api(pg, review=None, scores=None):
    """Worker-API helyettesítése a statikus tesztszerveren (state/admin/review/scores)."""
    import json
    rv = {'items': dict(review or {})}

    def h(route):
        u, m = route.request.url, route.request.method
        if '/api/state' in u:
            return route.fulfill(json={'rev': 0, 'adm': True, 'json': '{}', 'layout': '{}'})
        if '/api/admin' in u:
            return route.fulfill(json={'ok': True})
        if '/api/review' in u:
            if m == 'POST':
                b = json.loads(route.request.post_data or '{}')
                if b.get('st') == 'clear':
                    rv['items'].pop(b['k'], None)
                else:
                    rv['items'][b['k']] = {'st': b['st'], 'note': b.get('note', ''), 'by': b.get('by', ''), 'at': 1764800000000}
            return route.fulfill(json={'items': rv['items'], 'adm': True})
        if '/api/scores' in u:
            return route.fulfill(json=scores or {})
        return route.continue_()
    pg.route('**/api/**', h)
    return rv


def test_review_mode(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    rv = mock_api(pg, review={'pt:ABULI': {'st': 'ok', 'at': 1764800000000}})
    pg.goto(BASE)
    pg.evaluate("localStorage.clear(); sessionStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    # látogató: a lektorált pont jelvénye látszik a kattintási ablakban (név/megjegyzés nélkül)
    h = pg.evaluate("window.__infoAt(48.4842, 20.486666666666668)")
    assert 'Lektorálva' in h and 'ABULI' in h and 'Lektorálás' not in h
    pg.evaluate("window.__showTabN('admin')")
    pg.wait_for_timeout(300)
    pg.fill('#admC', 'teszt-kod-lokalis')  # helyi, mockolt teszt – nem valódi kód
    pg.click('#admGo')
    pg.wait_for_timeout(800)
    assert pg.locator('#rvOn').count() == 1
    assert 'Ki-/belépő pontok' in pg.inner_text('#rvAdm')
    assert re.search(r'Ki-/belépő pontok 1/\d+', pg.inner_text('#rvAdm'))
    pg.fill('#rvBy', 'Teszt Lektor')
    pg.dispatch_event('#rvBy', 'change')
    pg.check('#rvOn')
    pg.wait_for_timeout(300)
    # hibás jelölés megjegyzés nélkül nem megy át
    first = pg.locator('#rvAdm .rvc').first
    first.locator('[data-rvs=err]').click()
    pg.wait_for_timeout(300)
    assert not any(v['st'] == 'err' for v in rv['items'].values())
    first.locator('.rvn').fill('LoA szerint 5500 ft')
    first.locator('[data-rvs=err]').click()
    pg.wait_for_timeout(600)
    errs_items = [k for k, v in rv['items'].items() if v['st'] == 'err']
    assert len(errs_items) == 1 and rv['items'][errs_items[0]]['by'] == 'Teszt Lektor'
    assert 'Jelzett hibák (1)' in pg.inner_text('#rvAdm')
    # térképes jelölők lektori módban
    pg.evaluate("window.__showTabN('map')")
    pg.wait_for_timeout(400)
    assert pg.evaluate("document.querySelectorAll('svg circle[fill=\"#1e8449\"]').length") >= 1
    assert not errs, errs


def test_quiz_leaderboards(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    sc = {'nb': [{'n': 'Anna', 'p': 90, 's': 9, 't': 10, 'at': 1764800000000}, {'n': 'Béla', 'p': 70, 's': 7, 't': 10, 'at': 1764800000001}]}
    mock_api(pg, scores=sc)
    pg.goto(BASE)
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('quiz')")
    pg.wait_for_timeout(600)
    g = pg.inner_text('#qzG')
    assert 'Anna' in g and '90%' in g and 'Béla' in g
    assert not errs, errs


def test_traffic_info_drill(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 950})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    posted = []
    mock_api(pg)
    pg.on('request', lambda r: posted.append(r.post_data) if '/api/scores' in r.url and r.method == 'POST' else None)
    pg.goto(BASE + '#forgalom')
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(3000)
    assert pg.locator('#tiGo').count() == 1
    # generátor: óraállás és irány konzisztens a geometriával
    bad = pg.evaluate("""(() => { let n = 0; for (let i = 0; i < 300; i++) { const g = window.__tiGen(2);
        const rel = ((Math.atan2(g.tx, g.ty) * 180 / Math.PI - g.ot) % 360 + 360) % 360; const cl = Math.round(rel / 30) % 12 || 12;
        if (cl !== g.cl || g.d < 2 || g.d > 9) n++; } return n; })()""")
    assert bad == 0
    # konfliktus-arány és -feltétel; címkebecslés: nincs átfedés, a szkópon belül marad
    st = pg.evaluate("""(() => { let nc = 0, badc = 0, ovl = 0, out = 0; for (let i = 0; i < 400; i++) { const g = window.__tiGen(2); if (g.nc) nc++; else if (!(g.cpa.t > 0.8 && g.cpa.t < 6 && g.cpa.d < 2 && Math.abs(g.cpa.dz) <= 900)) badc++;
        const L = window.__tiLay(g), a = L.own, b = L.tgt; if (!(a.x1 < b.x0 || b.x1 < a.x0 || a.y1 < b.y0 || b.y1 < a.y0)) ovl++; [a, b].forEach(q => { [[q.x0,q.y0],[q.x1,q.y1],[q.x0,q.y1],[q.x1,q.y0]].forEach(p => { if (Math.hypot(p[0], p[1]) > 10.4) out++; }); }); }
        const n = window.__tiGen(2, null, true); return { nc, badc, ovl, out, ncOk: n.nc && (n.cpa.t <= 0 || n.cpa.d > 4) }; })()""")
    assert st['badc'] == 0 and st['ovl'] == 0 and st['out'] == 0 and st['ncOk'] and st['nc'] <= 20, st
    # valós helyszín: a saját gép a G légtér plafonja alatt (BFIC), Magyarországon belül
    lc = pg.evaluate("""(() => { let bad = 0, n = 0; for (let i = 0; i < 40; i++) { const l = window.__tiLoc(); if (!l) continue; n++; const g = window.__tiGen(2, null, false, l.ceil); if (!(g.oalt <= l.ceil - 500 && l.ceil >= 2500)) bad++; } return { n, bad }; })()""")
    assert lc['n'] >= 35 and lc['bad'] == 0, lc
    pg.select_option('#tiN', '5')
    pg.fill('#tiNm', 'Teszt')
    pg.click('#tiGo')
    pg.wait_for_timeout(150)
    # távolságkörök: alapból ki, feladat közben kapcsolható (R / gomb), megjegyzi
    assert pg.locator('#tiSvg circle.tirg').count() == 0 and pg.locator('#tiSvg .tisb').count() == 1
    pg.click('#tiRg')
    assert pg.locator('#tiSvg circle.tirg').count() == 5
    pg.keyboard.press('r')
    assert pg.locator('#tiSvg circle.tirg').count() == 0
    pg.keyboard.press('r')
    assert pg.evaluate("localStorage.getItem('ficTiRing')") == '1'
    # QDM: saját gép, majd a forgalom – vonal, távolság, irányszög az elsőtől a második felé
    c = pg.evaluate("window.__tiCur()")
    to_px = "([x, y]) => { const sv = document.querySelector('#tiSvg svg'), p = sv.createSVGPoint(); p.x = x; p.y = -y; const q = p.matrixTransform(sv.getScreenCTM()); return [q.x, q.y]; }"
    pg.click('#tiQd')
    pg.mouse.click(*pg.evaluate(to_px, [0.25, -0.2]))
    pg.mouse.click(*pg.evaluate(to_px, [c['tx'] + 0.2, c['ty'] + 0.15]))
    import math
    brg = round(math.degrees(math.atan2(c['tx'], c['ty'])) % 360) % 360 or 360
    txt = pg.inner_text('#tiQdTx')
    assert c['ocs'] in txt and c['tcs'] in txt and ('%03d°' % brg) in txt and ('%.1f NM' % c['d']).replace('.', ',') in txt, txt
    assert pg.locator('#tiSvg g.tiqd line').count() == 1
    pg.click('#tiQd')
    assert pg.locator('#tiSvg g.tiqd').count() == 0
    for i in range(5):
        pg.wait_for_timeout(150)
        c = pg.evaluate("window.__tiCur()")
        # a címkék nem fedik egymást (valódi, kirajzolt méretekkel)
        ov = pg.evaluate("""(() => { const a = document.querySelector('#tiSc g.tlo').getBBox(), b = document.querySelector('#tiSc g.tlt').getBBox();
            return !(a.x + a.width < b.x || b.x + b.width < a.x || a.y + a.height < b.y || b.y + b.height < a.y); })()""")
        assert not ov
        if c['nc']:
            pg.click('.tinc')
            assert 'nem mérvadó' in pg.inner_text('#tiPh')
        else:
            ti_answer(pg, use_min=bool(i % 2))
            ph = pg.inner_text('#tiPh')
            # sorrend: óraállás, magasság, jelleg, típus, távolság, (emelkedik/süllyed)
            assert ph.index("O'CLOCK") < ph.index('FEET') < ph.index('UNKNOWN' if c.get('unk') else c['tac'][1]) < ph.rindex('MI'), ph
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(150)
        assert pg.locator('.tirs .n').count() == 0
        assert 'mérvadó?' in pg.inner_text('#tiRs')
        pg.keyboard.press('Enter')
    pg.wait_for_timeout(500)
    assert 'Eredmény: 100%' in pg.inner_text('#tiBox')
    assert posted and '"topic":"ti"' in posted[0]
    assert not errs, errs


def test_traffic_info_hard_multi(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 950})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE + '#forgalom')
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(3000)
    # nehéz szint: 2–3 konfliktusos forgalom, eltérő típus és óraállás, egyértelmű sorrend, átfedésmentes címkék
    st = pg.evaluate("""(() => { let bad = 0, ov = 0, n3 = 0; for (let i = 0; i < 80; i++) { const s = window.__tiScene(9500); if (s.length < 2 || s.length > 3) bad++; if (s.length === 3) n3++;
        if (new Set(s.map(z => z.tac[0])).size !== s.length || new Set(s.map(z => z.cl)).size !== s.length) bad++;
        const ts = s.map(z => z.cpa.t).sort((a, b) => a - b); for (let k = 1; k < ts.length; k++) if (ts[k] - ts[k-1] < 1) bad++;
        s.forEach(z => { if (z.nc || !(z.cpa.t > 0.8 && z.cpa.t < 6 && z.cpa.d < 2 && Math.abs(z.cpa.dz) <= 900) || z.ot !== s[0].ot || z.oalt !== s[0].oalt) bad++; });
        const B = [s.lay.own].concat(s.lay.tg.map(q => q.b)); for (let a = 0; a < B.length; a++) for (let b = a + 1; b < B.length; b++) { const x = B[a], y = B[b]; if (!(x.x1 < y.x0 || y.x1 < x.x0 || x.y1 < y.y0 || y.y1 < x.y0)) ov++; } }
        return { bad, ov, n3 }; })()""")
    assert st['bad'] == 0 and st['ov'] == 0 and st['n3'] > 5, st
    pg.select_option('#tiN', '5')
    pg.select_option('#tiL', '3')
    pg.click('#tiGo')
    for task in range(2):
        pg.wait_for_timeout(150)
        s = pg.evaluate("window.__tiSet().map(z => ({ t:z.cpa.t }))")
        assert len(s) >= 2 and pg.locator('.tinc').count() == 0
        # minden ismert forgalomnak is szólhatunk: több címzett, mint forgalom
        assert pg.locator('#tiSvg g.tiac').count() == len(s) + 1
        sv = ti_answer(pg, reverse=(task == 1))
        first = sv['seq'][-1] if task == 1 else sv['seq'][0]
        ph = pg.inner_text('#tiPh')
        assert sv['ms'][first]['nm'] in ph.split('\n')[0], ph
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(150)
        rs = pg.inner_text('#tiRs')
        if task == 0:
            assert pg.locator('.tirs .n').count() == 0 and 'Sorrend' in rs and 'Címzettek' in rs
            assert pg.locator('#tiSvg g.tirk').count() == len(s)
        else:
            assert '(te: ' in rs and pg.locator('#tiSent .tisi.obad').count() >= 2
        pg.keyboard.press('Enter')
    # második feladat: minden adat jó, mindenki megkapta, de fordított sorrend → 0,6 + 0,4 × (0,6 × 0 + 0,4 × 1)
    pts = pg.evaluate("window.__tiPts()")
    assert abs(pts - 1.76) < 1e-6, pts
    assert not errs, errs


def test_msa_layer(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__showTabN('map')")
    pg.wait_for_timeout(300)
    pg.evaluate("(() => { const i = document.querySelector('input[data-l=msa]'); let d = i.closest('details'); while (d) { d.open = true; d = d.parentElement.closest('details'); } i.click(); })()")
    pg.wait_for_timeout(600)
    assert pg.evaluate("document.querySelectorAll('#msalayer path').length") >= 20
    txt = pg.evaluate("document.getElementById('msalayer').textContent")
    for v in ('3800', '2200', '3600', '3100', '2100', '3500', '2900'):
        assert v in txt
    # TPS-től ÉK-re 7–8 NM: belső ív (2200), 19–20 NM: 3800
    import re
    a = re.sub('<[^>]+>', ' ', pg.evaluate("window.__infoAt(47.6, 19.55)"))
    b = re.sub('<[^>]+>', ' ', pg.evaluate("window.__infoAt(47.75, 19.75)"))
    assert 'MSA 2200 ft' in a and 'MSA 3800 ft' in b
    assert not errs, errs


def test_ama_in_boxes_and_layer(browser):
    pg, errs = open_page(browser)
    txt = pg.evaluate("document.getElementById('map').textContent")
    assert 'SK 4700 / HU 4000' in txt and 'RO FL40 / HU 4000' in txt and 'HR nincs adat / HU 4000' in txt and 'AMA 9100 ft' not in txt
    # minden pontnak van értéke: elöl a túloldal (hangsúlyos), utána a magyar 4000
    a = pg.evaluate("window.__min()"); v = {x[0]: x[1] for x in a}; i = {x[0]: re.sub('<[^>]+>', ' ', x[2]) for x in a}
    assert len(v) == 54 and all(x.endswith('HU 4000') for x in v.values()), v
    assert v['NATEX'] == 'HU 4000' and v['BADOR'] == 'RO 4900 / HU 4000' and v['SOPRO'] == 'AT 3000–5000 / HU 4000' and sum('nincs adat' in x for x in v.values()) == 7
    # az adatlap Tudnivalói: területi minimum, radarminimum, ismeretlen túloldal; az operatív indok külön jelölve
    assert '9100 ft' in i['AMRAX'] and 'Budapest 6000 ft' in i['AMRAX'] and 'nem AIP-adat' in i['AMRAX'] and 'Kifelé koordinációnál' in i['AMRAX']
    assert 'Košice: 2500 ft' in i['KEKED'] and 'nem ismert' in i['NEKIN'] and 'Kifelé koordinációnál' not in i['GASNA']
    pg.evaluate("window.__showTabN('map')")
    pg.evaluate("(() => { const i = document.querySelector('input[data-l=ama]'); let d = i.closest('details'); while (d) { d.open = true; d = d.parentElement.closest('details'); } i.click(); })()")
    pg.wait_for_timeout(500)
    assert pg.evaluate("document.querySelectorAll('#amalayer rect').length") == 18
    assert not errs, errs


def test_min_ifr_admin_edit(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE)
    pg.evaluate("localStorage.clear(); sessionStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2600)
    pg.evaluate("window.__showTabN('admin')")
    pg.wait_for_timeout(300)
    pg.fill('#admC', 'teszt-kod-lokalis')  # helyi, mockolt teszt – nem valódi kód
    pg.click('#admGo')
    pg.wait_for_timeout(600)
    pg.evaluate("window.__showTabN('map')")
    pg.wait_for_timeout(300)
    # MIN IFR sor kattintása (SOPRO, AT 3000–5000 / HU 4000) → szerkesztő, kézi érték felülírja
    pg.evaluate("document.querySelector('#map rect.mcell[data-p=\"SOPRO\"]').dispatchEvent(new MouseEvent('click', { bubbles: true }))")
    pg.wait_for_timeout(200)
    ed = pg.evaluate("(() => { const e = [...document.querySelectorAll('input')].find(i => i.style.display === 'block' && /^AT 3000–5000/.test(i.placeholder)); if (!e) return null; e.value = '3500 ft'; e.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); return true; })()")
    assert ed
    pg.wait_for_timeout(300)
    t = pg.evaluate("[...document.querySelectorAll('#map g')].map(g => g.textContent).find(x => x.includes('SOPRO') && x.includes('MIN IFR')) || ''")
    assert '3500 ft' in t and 'AT 3000' not in t
    assert not errs, errs


def test_procedures_layer(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__showTabN('map')")
    pg.wait_for_timeout(300)
    pg.evaluate("(() => { const d = document.querySelector('details.sec[data-k=\"Eljárások\"]'); d.open = true; })()")
    assert pg.locator('#prcB .prcC').count() >= 8
    pg.click('.prcZ')
    pg.wait_for_timeout(600)
    assert pg.evaluate("document.querySelectorAll('#proclayer path').length") > 30
    import re
    h = re.sub('<[^>]+>', ' ', pg.evaluate("window.__infoAt(47.5822222, 17.9256667)"))
    assert 'PR133' in h and 'FAF' in h and '≥2100' in h
    # egy eljárás kikapcsolása
    pg.evaluate("(() => { const c = document.querySelector('.prcC[data-k=\"LHPR|RNP 29\"]'); c.click(); })()")
    pg.wait_for_timeout(300)
    assert pg.evaluate("JSON.parse(localStorage.getItem('ficProcSel'))['LHPR|RNP 29']") == 0
    assert not errs, errs


def test_search_small_villages(browser):
    pg, errs = open_page(browser)
    pg.click('#q')
    pg.keyboard.type('Vácrátót')
    pg.wait_for_timeout(1500)
    t = pg.inner_text('#qres')
    assert 'Vácrátót' in t and 'kisebb' in t
    pg.fill('#q', '')
    pg.keyboard.type('Mánfa')
    pg.wait_for_timeout(500)
    assert 'Mánfa' in pg.inner_text('#qres')
    assert not errs, errs


def test_type_reference(browser):
    pg, errs = open_page(browser, 'tipusok')
    n = pg.evaluate("document.querySelectorAll('.card').length")
    assert n >= 400
    # a lajstromból számolt darabszámok megjelennek, a leggyakoribb típus elöl van
    assert pg.evaluate("__typ.BY.C172.ha") > 40
    assert pg.evaluate("__typ.BY.KA26.ha") >= 15
    assert pg.evaluate("__typ.T.filter(x => x.c === 'gli').reduce((a, x) => a + x.ha, 0)") > 100
    first = pg.evaluate("document.querySelector('.card').dataset.k")
    assert first == 'A21N'  # a lajstrom leggyakoribb típusa (A321neo)
    assert pg.evaluate("__typ.BY.A21N.ha") > 50 and pg.evaluate("__typ.BY.MI8.ha") >= 2
    # keresés ICAO-jelölőre és névre
    pg.fill('#q', 'kamov'); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(200)
    assert pg.evaluate("[...document.querySelectorAll('.card')].map(c => c.dataset.k)") == ['KA26', 'KA52']
    pg.fill('#q', ''); pg.dispatch_event('#q', 'input')
    pg.click('#fl button[data-c="hel"]'); pg.wait_for_timeout(200)
    ks = pg.evaluate("[...document.querySelectorAll('.card')].map(c => c.dataset.k)")
    assert set(ks) >= {'KA26', 'EC35', 'ALO2', 'GAZL', 'B06', 'R44', 'AS50', 'AS55', 'AS65', 'EC45', 'EC25', 'MI8', 'MI24', 'H60', 'H47', 'H160', 'R22', 'H64'} and not {'C172', 'A320', 'GYRO'} & set(ks)
    # adatlap: FIC-blokk elöl, FPL 9. mező, leíráskód feloldása, lajstromjelek
    pg.click('.card[data-k="KA26"]'); pg.wait_for_timeout(300)
    t = pg.inner_text('#dd')
    assert 'KA26/L' in t and 'FPL 9. mező' in t and 'helikopter, 2 dugattyús' in t
    assert t.index('FIC-szempontból') < t.index('Részletes adatok') < t.index('Magyar lajstrom') < t.index('Források')
    assert pg.evaluate("document.querySelectorAll('#dd .regs span').length") >= 15
    assert pg.evaluate("[...document.querySelectorAll('#dd .lk a')].some(a => a.href.includes('faa.gov'))")
    pg.click('#dd [data-x]')
    # összehasonlítás: 2 kell, 4 a maximum, összezáródási idők
    pg.click('#fl button[data-c="all"]'); pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('cgo').disabled")
    for k in ('C152', 'R44', 'AN2', 'SF25'):
        pg.check(f'[data-cmp="{k}"]')
    pg.click('[data-cmp="DA40"]')
    assert not pg.is_checked('[data-cmp="DA40"]')
    pg.click('#cgo'); pg.wait_for_timeout(300)
    c = pg.inner_text('#dc')
    assert 'Összezáródás' in c and 'C152 – R44' in c and '216 kt' in c
    assert pg.evaluate("document.querySelectorAll('#dc .bar').length") == 4
    pg.fill('#cdist', '10'); pg.dispatch_event('#cdist', 'input'); pg.wait_for_timeout(100)
    assert '2 perc 47 mp' in pg.inner_text('#ccls')
    # mélylink
    p2, e2 = open_page(browser, 'tipusok#SF25')
    assert p2.evaluate("document.getElementById('dd').open")
    assert 'SF25/L' in p2.inner_text('#ddh')
    assert not errs and not e2, (errs, e2)


def test_type_sort_and_military(browser):
    pg, errs = open_page(browser, 'tipusok')
    keys = lambda: pg.evaluate("[...document.querySelectorAll('.card')].map(c => c.dataset.k)")
    # rendezés MTOW szerint: alapból csökkenő, a kártyán az MTOW kiemelve
    pg.select_option('#so', 'mtow'); pg.wait_for_timeout(200)
    assert keys()[:3] == ['A225', 'A388', 'B748']
    assert pg.inner_text('#sd').startswith('Csökkenő')
    assert pg.evaluate("document.querySelector('.card .kv dt').textContent") == 'MTOW'
    assert pg.evaluate("document.querySelector('.card .kv dd').classList.contains('on')")
    assert 'nincs adat' in pg.inner_text('#cnt')
    # irányváltás: a legkönnyebb elöl, az adat nélküliek a végén
    pg.click('#sd'); pg.wait_for_timeout(200)
    k = keys()
    assert k[0] == 'LSPZ' and pg.evaluate(f"__typ.BY['{k[-1]}'].mtow == null")
    # a választás megmarad újratöltés után
    pg.reload(); pg.wait_for_timeout(1500)
    assert pg.input_value('#so') == 'mtow' and keys()[0] == 'LSPZ'
    # szöveges rendezés és WTC
    pg.select_option('#so', 'k'); pg.wait_for_timeout(200)
    assert pg.inner_text('#sd') == 'A → Z' and keys()[0] == 'A10'
    pg.select_option('#so', 'wtc'); pg.wait_for_timeout(200)
    assert keys()[0] == 'A388'
    # katonai szűrő
    pg.click('#ml button[data-ml="mil"]'); pg.wait_for_timeout(200)
    k = keys()
    assert {'SGCD', 'C17', 'H60', 'EC45', 'Z42', 'F15'} <= set(k) and 'C172' not in k
    assert pg.evaluate("__typ.T.filter(x => x.mil >= 1).length") == len(k)
    assert 'MH14' in pg.inner_text('.card[data-k="SGCD"] .sp').replace('\n', '').replace(' ', '')
    pg.click('#ml button[data-ml="civ"]'); pg.wait_for_timeout(200)
    k = keys()
    assert 'SGCD' not in k and 'EC45' in k and 'C172' in k
    # minden adatlapon érvényes ICAO-jelölő áll (Doc 8643); a megváltozott jelölő régi alakjával is megtalálható
    pg.click('#ml button[data-ml="all"]'); pg.wait_for_timeout(200)
    bad = pg.evaluate("""(async () => { const D = (await (await fetch('doc8643.json')).json()).t; return __typ.T.filter(x => !D[x.dk || x.k] && !['BALL', 'GLID', 'ULAC', 'GYRO', 'SHIP'].includes(x.dk || x.k) && !x.nv).map(x => x.k); })()""")
    assert bad == [], bad
    assert pg.evaluate("__typ.T.filter(x => x.nv).map(x => x.k).sort().join()") == 'A225,CONC,GERL,SR71'
    pg.fill('#q', 'C390'); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(200)
    assert keys() == ['E390']
    pg.click('.card[data-k="E390"]'); pg.wait_for_timeout(300)
    t = pg.inner_text('#dd')
    assert 'E390/M' in t and 'korábbi jelölő: C390' in t and 'Katonai üzemeltetés' in t
    pg.click('#dd [data-x]'); pg.fill('#q', ''); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(200)
    pg.click('.card[data-k="SGCD"]'); pg.wait_for_timeout(300)
    t = pg.inner_text('#dd')
    assert 'SGCD/M' in t and 'Kecskemét' in t and 'polgári lajstromban nem szerepel' in t and 'SERA' in t
    assert not errs, errs


def test_type_performance_marks(browser):
    pg, errs = open_page(browser, 'tipusok')
    mt = lambda k: pg.evaluate(f"""[...document.querySelectorAll('.card[data-k="{k}"] .pf .mt')].map(m => m.className + ':' + m.querySelectorAll('i.f').length + (m.querySelector('i.u') ? 'u' : ''))""")
    # sebesség 5 fokozat (100/130/180/300 kt), emelkedés 5 fokozat (600/900/1300/2000 ft/min)
    assert mt('C172') == ['mt s s2:2', 'mt r r2:2']
    assert mt('A320') == ['mt s s5:5', 'mt r r5:5']
    assert mt('PZ01') == ['mt s s1:1', 'mt r r1:1']
    assert mt('KA26') == ['mt s s1:1u', 'mt r:0']      # csak max. sebesség ismert: csíkozott
    assert mt('SGCD')[0] == 'mt s s5:5'                 # M2 max. sebesség
    assert mt('F15') == ['mt s s5:5', 'mt r r5:5']       # F-15E: M2,5, 50 000 ft/min
    assert mt('DC6') == ['mt s s4:4', 'mt r r3:3'] and mt('B2')[0] == 'mt s s5:5'
    # F-15EX: saját kártya, de az ICAO-jelölő F15; L-39: WTC L (Doc 8643)
    assert pg.inner_text('.card[data-k="F15X"] .ic').replace('\n', '').startswith('F15/M')
    assert pg.inner_text('.card[data-k="L39"] .ic').replace('\n', '').startswith('L39/L')
    assert pg.evaluate("document.querySelectorAll('.card[data-k=\"GLID\"] .pf').length") == 0
    assert '1100 kt (M2)' in pg.inner_text('.card[data-k="SGCD"] .pf')
    # skála a lista fölött és a jelmagyarázatban
    assert pg.evaluate("document.querySelectorAll('#pkey .st i').length") == 10
    assert pg.evaluate("document.querySelectorAll('#pleg .pscale tr').length") == 5
    # rendezés sebesség szerint: a teljesítményjel sora kiemelve, a kv-ben nincs ismétlés
    pg.select_option('#so', 'tas'); pg.wait_for_timeout(200)
    assert pg.evaluate("document.querySelector('.card .pf dt').classList.contains('on')")
    assert 'Utazó' not in pg.inner_text('.card .kv')
    # adatlap és összehasonlítás
    pg.click('.card[data-k="C172"]'); pg.wait_for_timeout(300)
    t = pg.inner_text('#ddb')
    assert 'Sebességjel' in t and '2/5' in t and 'Emelkedésjel' in t
    pg.click('#dd [data-x]')
    pg.evaluate("__typ.tog('C172', true); __typ.tog('A320', true); __typ.openC()")
    pg.wait_for_timeout(300)
    assert pg.evaluate("document.querySelectorAll('#dcb .ct .mt').length") >= 4
    assert pg.evaluate("document.querySelectorAll('#dcb .bar i.s2, #dcb .bar i.s5').length") >= 2
    assert not errs, errs


def test_type_tab_in_app(browser):
    pg, errs = open_page(browser)
    pg.keyboard.press('/')
    pg.keyboard.type('tipussegedlet')
    pg.wait_for_timeout(300)
    pg.keyboard.press('Enter')
    pg.wait_for_timeout(800)
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Típusok'
    assert pg.evaluate("(document.querySelector('iframe.tabfr[data-src=\"tipusok\"]') || {}).getAttribute('src')") == 'tipusok'
    assert not errs, errs


def test_runway_geometry_filled():
    """Pótolt pályageometria: magyar mezők a VFR-kézikönyv szerint, becsült helyzet jelölve."""
    import json, pathlib
    pub = pathlib.Path(__file__).resolve().parents[2] / 'public'
    rw = json.loads((pub / 'runways.json').read_text(encoding='utf-8'))
    ap = json.loads((pub / 'airports.json').read_text(encoding='utf-8'))
    drawn = [a['i'] for a in ap if a['i'] in rw and any(r[7] for r in rw[a['i']]['r'])]
    assert len(drawn) >= 225
    sk = {r[0]: r for r in rw['LHSK']['r']}
    assert sk['15L'][3] == 50 and sk['15R'][3] == 18 and sk['15L'][7] and sk['15L'][10] == 1
    pa = rw['LHPA']['r'][0]
    assert pa[3] == 60 and pa[7] and pa[10] == 0
    assert all(r[3] for k in ('LHEM', 'LHER', 'LHKK', 'LHSZ') for r in rw[k]['r'])


def test_welcome_notice_and_role(browser):
    pg = browser.new_page(welcome=True, viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE)
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    assert pg.is_visible('#tanModal')
    assert 'Nem éles és nem hivatalos' in pg.inner_text('#tanModal .warn')
    # a szerepgombok csak a nyilatkozat elfogadása után aktívak
    assert pg.evaluate("[...document.querySelectorAll('#tanModal .rl')].every(b => b.disabled)")
    pg.click('#tanAcc')
    pg.click('#tanModal .rl[data-r=tanulo]')
    pg.wait_for_timeout(500)
    assert not pg.evaluate("!!document.getElementById('tanModal')")
    assert pg.evaluate("JSON.parse(localStorage.getItem('ficRole'))") == 'tanulo'
    assert pg.is_visible('#tanHost .tn-pri')
    pg.reload()
    pg.wait_for_timeout(2000)
    assert not pg.evaluate("!!document.getElementById('tanModal')")
    pg.evaluate("window.__showTab(-1)")
    groups = pg.evaluate("[...document.querySelectorAll('#tabs.home .grp')].map(g => g.textContent)")
    assert groups[0] == 'Tanulás'
    assert not errs, errs


def test_tananyag_lesson_quiz_and_progress(browser):
    pg, errs = open_page(browser)
    pg.evaluate("window.__showTabN('tan')")
    pg.wait_for_timeout(300)
    n = pg.evaluate("document.querySelectorAll('#tanHost .tn-l').length")
    assert n == len(pg.evaluate("window.__tan.lessons"))
    pg.evaluate("window.__tan.open('air')")
    pg.wait_for_timeout(300)
    # rossz válasz: nem teljesít
    pg.click('#tanHost [data-q="0"] input[value="0"]')
    pg.click('#tanHost [data-q="1"] input[value="2"]')
    pg.click('#tanHost [data-q="2"] input[value="1"]')
    pg.click('#tanHost [data-x=check]')
    assert 'Helyes: 9500 ft AMSL' in pg.inner_text('#tanHost [data-q="0"] .fb')
    assert pg.evaluate("!(JSON.parse(localStorage.getItem('ficTan') || '{}').air)")
    pg.click('#tanHost [data-q="0"] input[value="1"]')
    pg.click('#tanHost [data-x=check]')
    assert pg.evaluate("!!JSON.parse(localStorage.getItem('ficTan')).air")
    # minden lecke kérdésében a helyes index létező válasz, és minden pontnak van forrása
    bad = pg.evaluate("window.__tan.lessons.flatMap(l => l.qs.filter(q => !(q.a >= 0 && q.a < q.o.length)).map(q => l.id).concat(l.pts.filter(p => !p[1] || !p[1][0]).map(p => l.id)))")
    assert bad == []
    # gyakorló gomb: kvíz témára ugrik
    pg.evaluate("window.__tan.open('vfr')")
    pg.wait_for_timeout(200)
    pg.click('#tanHost [data-a="quiz:sera"]')
    pg.wait_for_timeout(1200)
    assert pg.evaluate("!!document.querySelector('.qzp')")
    assert not errs, errs


def test_instructor_features_admin_only(browser):
    pg = browser.new_page(viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE)
    pg.evaluate("localStorage.clear(); sessionStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    pg.evaluate("window.__showTabN('edu')")
    pg.wait_for_timeout(300)
    gone = "s => { const e = document.querySelector(s); return !!e && !!e.closest('.adm-only') && getComputedStyle(e.closest('.adm-only')).display === 'none'; }"
    # látogató: nincs Oktató előbeállítás, saját feladat mentése és csomagkészítés; a csomag betöltése marad
    for s in ['#pO', '#edSave', '#pkMake']:
        assert pg.evaluate(gone, s), s
    assert pg.evaluate("getComputedStyle(document.getElementById('pkLoad')).display") != 'none'
    # admin módban megjelennek
    pg.evaluate("window.__showTabN('admin')")
    pg.wait_for_timeout(300)
    pg.fill('#admC', 'teszt-kod-lokalis')  # helyi, mockolt teszt – nem valódi kód
    pg.click('#admGo')
    pg.wait_for_timeout(600)
    for s in ['#pO', '#edSave', '#pkMake']:
        assert not pg.evaluate(gone, s), s
    # kilépés után újra rejtve
    pg.click('#admOut')
    pg.wait_for_timeout(300)
    for s in ['#pO', '#edSave', '#pkMake']:
        assert pg.evaluate(gone, s), s
    assert not errs, errs


def test_instructor_role_admin_only(browser):
    pg = browser.new_page(welcome=True, viewport={'width': 1400, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE)
    pg.evaluate("localStorage.clear(); sessionStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    roles = "[...document.querySelectorAll('#tanModal .rl')].map(b => b.dataset.r)"
    assert pg.evaluate(roles) == ['tanulo', 'fic']
    # korábban mentett oktatói szerep admin nélkül tanulóként viselkedik, és nem kérdez újra
    pg.evaluate("localStorage.setItem('ficNotice', JSON.stringify('2026-12')); localStorage.setItem('ficRole', JSON.stringify('oktato'))")
    pg.reload()
    pg.wait_for_timeout(2500)
    assert not pg.evaluate("!!document.getElementById('tanModal')")
    pg.evaluate("window.__showTabN('tan')")
    pg.wait_for_timeout(200)
    assert 'Tanulok' in pg.inner_text('#tanHost')
    assert 'Oktatói eszközök' not in pg.inner_text('#tanHost')
    # admin módban az oktatói szerep érvényes és választható
    pg.click('#admLock')
    pg.fill('#admMi', 'teszt-kod-lokalis')  # helyi, mockolt teszt – nem valódi kód
    pg.click('#admMo')
    pg.wait_for_timeout(600)
    pg.evaluate("window.__showTabN('tan')")
    pg.wait_for_timeout(200)
    assert 'Oktatói eszközök' in pg.inner_text('#tanHost')
    pg.evaluate("window.__tan.welcome(true)")
    assert pg.evaluate(roles) == ['tanulo', 'fic', 'oktato']

def test_romanian_routes_layer_and_boxes(browser):
    pg, errs = open_page(browser)
    assert pg.evaluate("document.querySelector('#map .rort') !== null")  # alapból bekapcsolva
    h = re.sub('<[^>]+>', ' ', pg.evaluate("window.__infoAt(46.6875, 21.4967)"))  # BUDOP
    assert 'M423' in h and 'FL55' in h and 'BUDOP' in h
    h = re.sub('<[^>]+>', ' ', pg.evaluate("window.__infoAt(47.3442, 21.9233)"))  # IZDUW: folyosón kívül
    assert 'Román útvonalfolyosó' not in h and 'ARDEAL' in h
    assert not errs, errs


def test_common_symbol_game(browser):
    pg, errs = open_page(browser)
    ok = pg.evaluate("""() => { const t = n => { const D = window.__fcDeck(n); for (let i = 0; i < D.length; i++) for (let j = i + 1; j < D.length; j++) if (D[i].filter(x => D[j].includes(x)).length !== 1) return false; return D.length === n*n+n+1; }; return t(5) && t(7); }""")
    assert ok
    pg.evaluate("window.__fic.openQuiz()")
    pg.wait_for_timeout(300)
    pg.click('#qzFc')
    pg.wait_for_timeout(300)
    pg.click('#fcs')
    pg.wait_for_timeout(300)
    labels = pg.eval_on_selector_all('.fcs', 'els => els.map(e => e.textContent)')
    assert len(labels) == 12
    common = [x for x in set(labels[:6]) if x in labels[6:]]
    assert len(common) == 1 and len(set(labels[:6])) == 6 and len(set(labels[6:])) == 6
    pg.locator('.fcs', has_text=common[0]).first.click()
    assert '✅' in pg.inner_text('#fcfb')
    assert not errs


def test_3d_ignores_keyevents_without_key(browser):
    pg, errs = open_page(browser)
    pg.click('#z3d', no_wait_after=True)
    pg.wait_for_timeout(1500)
    pg.evaluate("[window, document, document.body].forEach(t => { t.dispatchEvent(new Event('keydown', {bubbles:true})); t.dispatchEvent(new Event('keyup', {bubbles:true})); })")
    pg.wait_for_timeout(300)
    assert not [e for e in errs if 'length' in e]


def test_tiz_procedures_all_airports(browser):
    pg, errs = open_page(browser)
    pg.wait_for_function("document.querySelectorAll('.prcA').length >= 6", timeout=15000)
    ics = pg.eval_on_selector_all('.prcA', 'els => els.map(e => e.dataset.ic)')
    assert set(['LHPR', 'LHBC', 'LHPP', 'LHSM', 'LHDC', 'LHNY']) <= set(ics)
    pg.evaluate("document.querySelector('.prcA[data-ic=LHDC]').click()")
    pg.wait_for_timeout(600)
    sel = pg.evaluate("JSON.parse(localStorage.getItem('ficProcSel'))")
    assert sel.get('LHDC|RNP 22L') == 1 and sel.get('LHDC|PERIT7A') == 1
    assert pg.locator('#proclayer path').count() > 10
    assert pg.evaluate("document.querySelector('#proclayer').textContent").count('DC00') >= 2
    pg.click('#z3d', no_wait_after=True)
    pg.wait_for_timeout(2500)
    assert pg.evaluate("document.getElementById('v3').__prl") > 10
    assert not errs


def test_sun_box_and_austrian_dynamic_units(browser):
    pg, errs = open_page(browser)
    pg.wait_for_selector('#sunbx', timeout=15000)
    import re
    assert re.search(r'\d\d:\d\d.*ECET \d\d:\d\d', pg.inner_text('#sunbx'))
    txt = pg.evaluate("[...document.querySelectorAll('g.bx')].map(g => [...g.querySelectorAll('text')].map(x => x.textContent).join('|')).filter(s => /\\|SOPRO\\|/.test(s)).join('')")
    assert re.search(r'WIEN (INFO \((TFI|FIC N)\)|RADAR \(APP\))', txt)
    assert not errs


def test_duty_group_next_to_sunset(browser):
    """A napnyugta mellett az aznapi csoport: 2026-12-23 = E, utána A, B, C, D és újra E; a váltás helyi éjfélkor."""
    pg, errs = open_page(browser)
    pg.wait_for_selector('#sunbx .dgr', timeout=15000)
    got = pg.evaluate("['2026-12-22T12:00Z','2026-12-23T22:59Z','2026-12-23T23:01Z','2026-12-25T12:00Z','2026-12-26T12:00Z','2026-12-27T12:00Z','2026-12-28T12:00Z','2027-03-28T12:00Z','2027-06-01T21:59Z','2027-06-01T22:01Z'].map(x => window.__dutyGrp(new Date(x))).join('')")
    assert got == 'DEABCDEEEA', got
    assert pg.inner_text('#sunbx .dgr') == pg.evaluate("window.__dutyGrp()") + ' csoport'
    assert not errs


def test_box_text_locked_without_unlock(browser):
    """Feloldás nélkül a doboz szövege nem írható (nincs szerkesztő, nincs kódkérés), a helyzete viszont mozgatható."""
    pg, errs = open_page(browser)
    pg.evaluate("document.querySelector('#map rect.cell[data-p=\"SOPRO\"]').dispatchEvent(new MouseEvent('click', { bubbles: true }))")
    pg.evaluate("document.querySelector('#map rect.mcell[data-p=\"SOPRO\"]').dispatchEvent(new MouseEvent('click', { bubbles: true }))")
    pg.wait_for_timeout(300)
    assert pg.evaluate("![...document.querySelectorAll('input')].some(i => i.style.display === 'block' && i.offsetParent !== null && !i.closest('#ctl'))")
    assert pg.locator('#admModal').count() == 0 or pg.locator('#admModal').is_hidden()
    pg.evaluate("window.__boxEd('SOPRO')")
    pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('beM').readOnly") and pg.locator('#beK').is_hidden()
    assert not errs


def test_simple_view_and_touch(browser):
    """Egyszerűsített nézet (kapcsoló, megjegyzi, visszaállít) és iPad-érintés: koppintás = adatlap, gyors húzás = térkép, hosszú nyomás = doboz mozgatása."""
    pg, errs = open_page(browser)
    n0 = pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => window.__cf.st.layers[k]).length")
    pg.click('#zview')
    pg.click('#zvM button[data-v=simple]')
    pg.wait_for_timeout(400)
    assert pg.evaluate("document.body.classList.contains('simple') && window.__simple()")
    assert pg.locator('#z3d').is_visible() and pg.locator('#zq').is_hidden()
    on = pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => window.__cf.st.layers[k]).sort().join(',')")
    assert on == 'as_HU,boxes,countries,hufir,mark,ptlab', on
    assert pg.evaluate("[...document.querySelectorAll('#map text')].every(t => t.textContent !== 'MIN IFR')")
    pg.reload()
    pg.wait_for_timeout(2500)
    assert pg.evaluate("window.__simple()")
    assert pg.inner_text('#zviewL') == 'Egyszerű'
    pg.click('#zview')
    pg.click('#zvM button[data-v=fic]')
    pg.wait_for_timeout(400)
    assert not pg.evaluate("window.__simple()")
    assert pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => window.__cf.st.layers[k]).length") == n0
    assert not errs
    pg.close()
    # érintés (iPad-emuláció)
    ctx = browser.b.new_context(viewport={'width': 1194, 'height': 834}, has_touch=True, is_mobile=False, device_scale_factor=1)
    ctx.add_init_script(SKIP_WELCOME)
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE)
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(3000)
    cdp = ctx.new_cdp_session(pg)
    def touch(t, x=0, y=0):
        cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [] if t == 'touchEnd' else [{'x': x, 'y': y}]})
    def boxc():
        return pg.evaluate("(() => { const g = [...document.querySelectorAll('#map g.bx')].find(g => /VAMOG/.test(g.textContent)); const r = g.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height*0.7]; })()")
    x, y = boxc()
    touch('touchStart', x, y); pg.wait_for_timeout(60); touch('touchEnd'); pg.wait_for_timeout(500)
    assert pg.evaluate("document.getElementById('boxEd') && document.getElementById('boxEd').style.display === 'block'")
    assert pg.locator('#admModal').count() == 0 or pg.locator('#admModal').is_hidden()
    pg.evaluate("document.getElementById('beX').click()")
    # gyors húzás üres térképrészen: a nézet elmozdul, semmi nem kerül át
    pg.evaluate("(() => { const v = window.__curView(); window.__setView([v[0]+v[2]*0.1, v[1]+v[3]*0.1, v[2]*0.6, v[3]*0.6]); })()")
    pg.wait_for_timeout(300)
    v0 = pg.evaluate("window.__curView()")
    l0 = pg.evaluate("JSON.stringify(window.__cf.st.layout)")
    free = pg.evaluate("""(() => { const out = []; for (let y = 300; y <= 700 && out.length < 3; y += 40) for (let x = 500; x <= 1000 && out.length < 3; x += 40) {
        const e = document.elementFromPoint(x, y); if (!e || !e.closest('#map') || e.closest('g.bx') || /plab|dlab|hdr|cell/.test(e.getAttribute('class') || '')) continue;
        const e2 = document.elementFromPoint(x + 105, y + 35); if (e2 && (e2.closest('g.bx') || /plab|dlab|hdr/.test(e2.getAttribute('class') || ''))) continue; out.push([x, y]); } return out; })()""")
    assert free, 'nincs szabad térképrész'
    for (sx, sy) in free:
        touch('touchStart', sx, sy); pg.wait_for_timeout(30)
        for k in range(1, 8):
            touch('touchMove', sx + k*15, sy + k*5)
            pg.wait_for_timeout(30)
        touch('touchEnd'); pg.wait_for_timeout(400)
        if pg.evaluate("window.__curView()") != v0:
            break
    assert pg.evaluate("window.__curView()") != v0
    assert pg.evaluate("JSON.stringify(window.__cf.st.layout)") == l0
    # hosszú nyomás + húzás: a doboz áthelyeződik
    pg.click('#zres'); pg.wait_for_timeout(300)
    x, y = boxc()
    touch('touchStart', x, y); pg.wait_for_timeout(650)
    for k in range(1, 11):
        touch('touchMove', x + k*12, y + k*10)
        pg.wait_for_timeout(16)
    touch('touchEnd'); pg.wait_for_timeout(500)
    assert pg.evaluate("!!window.__cf.st.layout.VAMOG")
    assert not errs
    ctx.close()


def test_box_sheet_fits_and_fullscreen(browser):
    """A doboz-adatlap mindig a képernyőn belül marad, és teljes képernyőre nyitható."""
    pg, errs = open_page(browser, '')
    pg.set_viewport_size({'width': 1024, 'height': 520})
    pg.wait_for_timeout(500)
    for n in ['STEIN', 'DIMLO', 'TONDO', 'VAMOG']:
        pg.evaluate("n => window.__boxEd(n)", n); pg.wait_for_timeout(150)
        r = pg.evaluate("(() => { const a = document.getElementById('boxEd').getBoundingClientRect(), x = document.getElementById('beX').getBoundingClientRect(); return [a.top, a.bottom, a.left, a.right, x.top, x.bottom]; })()")
        assert r[0] >= 0 and r[1] <= 520 and r[2] >= 0 and r[3] <= 1024, (n, r)
        assert r[4] >= 0 and r[5] <= 520, (n, r)
    pg.click('#beF'); pg.wait_for_timeout(150)
    r = pg.evaluate("(() => { const a = document.getElementById('boxEd').getBoundingClientRect(); return [a.left, a.top, a.width, a.height]; })()")
    assert r[0] == 0 and r[1] == 0 and r[2] >= 1000 and r[3] >= 515, r
    pg.click('#beX'); pg.wait_for_timeout(100)
    assert pg.evaluate("document.getElementById('boxEd').style.display") == 'none'
    pg.evaluate("window.__boxEd('VAMOG')"); pg.wait_for_timeout(100)
    assert pg.evaluate("document.getElementById('boxEd').classList.contains('befs')")
    pg.click('#beF'); pg.wait_for_timeout(100)
    assert not pg.evaluate("document.getElementById('boxEd').classList.contains('befs')")
    assert not errs
    pg.close()


def test_box_sheet_nav_and_toolbar(browser):
    """Az adatlap nem kerül a vezérlősáv alá; ‹ › nyíllal az ország pontjai a határ mentén léptethetők."""
    pg, errs = open_page(browser, '', w=956, h=440)
    pg.evaluate("document.body.classList.add('noside')"); pg.wait_for_timeout(100)  # rejtett menünél a vezérlősáv lebeg
    assert pg.evaluate("window.__beSeq('Austria')") == ['GOTAR', 'SUNIS', 'ADGOH', 'SASAL', 'STEIN', 'ARSIN', 'SOPRO', 'ABETI', 'PESAT', 'BEGLA', 'GASNA', 'NATEX']
    assert pg.evaluate("window.__beSeq('Serbia')") == ['PARAK', 'KEROP', 'TONDO', 'BABIT']
    pg.evaluate("window.__boxEd('TONDO')"); pg.wait_for_timeout(150)
    r = pg.evaluate("(() => { const a = document.getElementById('boxEd').getBoundingClientRect(), z = document.getElementById('zoomui').getBoundingClientRect(); return [a.top, a.bottom, a.left, a.right, z.top, z.left, z.right, z.bottom]; })()")
    assert r[0] >= 0 and r[1] <= 440 and (r[1] <= r[4] or r[2] >= r[6] or r[3] <= r[5]), r
    assert r[7] <= 440 and (r[4] > 300 or r[6] >= 940), r  # a vezérlősáv fixen a kép alján, alacsony fekvő képernyőn a jobb szélen
    assert pg.inner_text('#beI') == '3/4'
    pg.click('#beN2'); pg.wait_for_timeout(100)
    assert pg.inner_text('#beH').startswith('BABIT')
    # a kiemelés követi a kiválasztást: doboz keret, vezetővonal, pont gyűrű, a többi doboz halványabb
    sel = pg.evaluate("(() => { const g = [...document.querySelectorAll('#map g.bx.sel')]; return [g.length, g.length ? /BABIT/.test(g[0].textContent) : false, document.querySelectorAll('#map .ptsel').length, document.querySelectorAll('#map line.ldsel').length, getComputedStyle(document.querySelector('#map g.bx:not(.sel)')).opacity]; })()")
    assert sel[:4] == [1, True, 1, 1] and float(sel[4]) < 0.8, sel
    pg.click('#beN2'); pg.wait_for_timeout(100)
    assert pg.inner_text('#beH').startswith('PARAK')
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(100)
    assert pg.inner_text('#beH').startswith('BABIT')
    pg.evaluate("window.__boxEd('DIMLO')"); pg.wait_for_timeout(100)
    assert pg.locator('#beL').count() == 0
    # a vezérlősáv bezárható, bezárva kis fül marad, és újranyitható (megjegyzi)
    pg.click('#zhide'); pg.wait_for_timeout(100)
    assert not pg.locator('#zoomui').is_visible() and pg.locator('#ztab').is_visible()
    pg.reload(); pg.wait_for_timeout(2000)
    pg.evaluate("document.body.classList.add('noside')"); pg.wait_for_timeout(100)
    assert not pg.locator('#zoomui').is_visible()
    pg.click('#ztab'); pg.wait_for_timeout(100)
    assert pg.locator('#zoomui').is_visible() and not pg.locator('#ztab').is_visible()
    assert not errs
    pg.close()


def test_hems_bases_layer(browser):
    """Külön kapcsolható réteg: 7 légimentő bázis, sárga helikopter, jelölés + név + hívójel."""
    pg, errs = open_page(browser, '')
    assert pg.locator('#hemslayer').count() == 0
    pg.evaluate("window.__cf.st.layers.hems = true; window.__setView(window.__curView())"); pg.wait_for_timeout(500)
    t = pg.evaluate("[...document.querySelectorAll('#hemslayer g.hemsb')].map(g => [...g.querySelectorAll('text tspan')].map(s => s.textContent).join('|'))")
    assert len(t) == 7, t
    assert 'LHBB|Budaörs|MEDIC 1' in t and 'LHDC|Debrecen|MEDIC 7' in t, t
    assert pg.evaluate("document.querySelector('#hemslayer path[fill=\"#ffd600\"]') !== null")
    assert not errs
    pg.close()


def test_layer_filter_can_be_cleared(browser):
    """A beragadt rétegszűrő törölhető, és betöltéskor nem marad meg."""
    pg, errs = open_page(browser, '')
    pg.evaluate("(() => { const q = document.getElementById('lyq'); q.value = 'Budapest FIR – GND–9500 ft: ki-/bel'; q.dispatchEvent(new Event('input')); })()")
    assert pg.evaluate("document.getElementById('lyqn').style.display") == 'block'
    pg.evaluate("document.getElementById('lyqc').click()")
    assert pg.evaluate("document.getElementById('lyq').value") == ''
    assert pg.evaluate("document.getElementById('lyqn').style.display") == 'none'
    assert pg.evaluate("document.getElementById('lyq').autocomplete") == 'off'
    assert not errs
    pg.close()


def test_weather_layers_from_metar(browser):
    """Időjárás rétegek: METAR-ból kategória, szél, összefoglaló; a nyers METAR értelmezése."""
    import json, time
    pg = browser.new_page(viewport={'width': 1300, 'height': 800})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    now = int(time.time())
    M = {"LHBP": {"raw": "LHBP 131030Z 24012G25KT 4000 -RA BR BKN012 OVC025 08/06 Q1012", "t": now-600, "cat": "IFR", "wdir": 240, "wspd": 12, "wgst": 25, "elev": 151},
         "LOWW": {"raw": "LOWW 131030Z 30022KT 9999 VCSH FEW030CB SCT045 09/03 Q1010 NOSIG", "t": now-600, "cat": "VFR", "wdir": 300, "wspd": 22, "elev": 183}}
    pg.route('**/api/wx*', lambda r: r.fulfill(status=200, content_type='application/json', body=json.dumps({"metar": M, "taf": {}})))
    pg.goto(BASE)
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    assert pg.locator('#wxlayer').count() == 0
    pg.evaluate("['wxCat','wxWind','wxTxt'].forEach(k => window.__cf.st.layers[k] = true); window.__setView(window.__curView())")
    pg.wait_for_function("document.querySelectorAll('#wxlayer g.wxs').length === 2", timeout=8000)
    txt = pg.evaluate("[...document.querySelectorAll('#wxlayer g.wxs text')].map(t => t.textContent).join('|')")
    assert 'LHBP IFR' in txt and 'BKN012' in txt and '4000 m' in txt and '240/12G25 kt' in txt, txt
    assert 'FEW030CB' in txt, txt
    P = pg.evaluate("window.__wx.parse('LZIB 131030Z VRB02KT 0800 FG VV002 03/03 Q1018')")
    assert P['vis'] == 800 and P['ceil'] == 200 and P['wx'] == ['FG'], P
    assert pg.evaluate("window.__wx.parse('LHDC 131030Z 18005KT CAVOK 07/01 Q1015 TEMPO 3000 TSRA').cb") is False
    assert not errs
    pg.close()


def test_weather_radar_layer(browser):
    """Radarkép réteg: RainViewer legutóbbi képkocka csempékként, forrásmegjelöléssel; kikapcsolva eltűnik."""
    import base64
    png = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==')
    pg = browser.new_page(viewport={'width': 1300, 'height': 800})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/weather-maps.json', lambda r: r.fulfill(status=200, content_type='application/json', body='{"host":"https://tilecache.rainviewer.com","radar":{"past":[{"time":1765619400,"path":"/v2/radar/old"},{"time":1765620000,"path":"/v2/radar/abc"}]}}'))
    pg.route('**/tilecache.rainviewer.com/**', lambda r: r.fulfill(status=200, content_type='image/png', body=png))
    pg.goto(BASE)
    pg.evaluate("localStorage.clear()")
    pg.reload()
    pg.wait_for_timeout(2500)
    pg.evaluate("window.__cf.st.layers.wxRad = true; window.__setView(window.__curView())")
    pg.wait_for_function("document.querySelectorAll('#radarg image').length > 0", timeout=8000)
    # bekapcsoláskor a lejátszás magától indul, és a képkockák váltakoznak
    pg.wait_for_function("document.getElementById('radPP').textContent === '⏸'", timeout=8000)
    pg.wait_for_function("window.__rad.i === 0", timeout=8000); pg.wait_for_function("window.__rad.i === 1", timeout=8000)
    # a szünet megmarad mozgatás után is; ki- és bekapcsolva újra indul
    pg.click('#radPP'); pg.evaluate("window.__setView(window.__curView())"); pg.wait_for_timeout(4500)
    assert pg.inner_text('#radPP') == '▶'
    sw = lambda v: pg.evaluate("v => { window.__cf.st.layers.wxRad = v; window.__setView(window.__curView()); }", v)
    sw(False); pg.wait_for_timeout(200); sw(True)
    pg.wait_for_function("document.getElementById('radPP').textContent === '⏸'", timeout=8000)
    pg.click('#radPP'); pg.evaluate("window.__radFrame(1)"); pg.wait_for_timeout(500)
    href = pg.evaluate("document.querySelector('#radarg image').getAttribute('href')")
    assert href.startswith('https://tilecache.rainviewer.com/v2/radar/abc/256/') and '/2/1_1.png' in href, href
    assert int(href.split('/256/')[1].split('/')[0]) <= 7
    # a klasszikus alaptérképen is látszik: a szárazföld-kitöltés és a domborzat fölött, a radSlot után
    pg.evaluate("window.__cf.st.base = ''; window.__setView(window.__curView())")
    pg.wait_for_timeout(300)
    assert pg.evaluate("(() => { const r = document.getElementById('radarg'), s = document.getElementById('radSlot'); return !!(r && s && s.nextSibling === r && r.parentNode.querySelector('path') && (s.compareDocumentPosition(r.parentNode.querySelector('path')) & Node.DOCUMENT_POSITION_PRECEDING)); })()")
    assert 'RainViewer' in pg.inner_text('#radAt') and '2/2' in pg.inner_text('#radT')
    # lejátszás / léptetés: a képkocka és az időpont változik
    pg.click('#radPrev')
    pg.wait_for_timeout(300)
    assert '/v2/radar/old/' in pg.evaluate("document.querySelector('#radarg image').getAttribute('href')") and '−10 perc' in pg.inner_text('#radT')
    pg.click('#radPP')
    pg.wait_for_timeout(900)
    assert pg.inner_text('#radPP') == '⏸' and '2/2' in pg.inner_text('#radT')
    pg.click('#radPP')
    assert pg.inner_text('#radPP') == '▶'
    pg.evaluate("window.__cf.st.layers.wxRad = false; window.__setView(window.__curView())")
    pg.wait_for_timeout(300)
    assert pg.locator('#radarg').count() == 0 and not pg.locator('#radAt').is_visible()
    assert not errs
    pg.close()


def test_global_search_and_base_sliders(browser):
    """Globális kereső (típus, lajstrom, réteg, frekvencia, doboz) és a csúszkák az Alaptérkép erőssége alatt."""
    pg, errs = open_page(browser, '')
    # a csúszkák a Megjelenés ablakban, a dobozok alaphelyzete az Alaptérkép alatt
    ids = pg.evaluate("[...document.querySelectorAll('#lookS input[type=range]')].map(e => e.id)")
    assert ids == ['baseOp', 'terOp', 'townFs', 'boxK', 'boxFs'], ids
    ids = pg.evaluate("[...document.querySelectorAll('#basePick button')].map(e => e.id).filter(Boolean)")
    assert 'rstBox' in ids and 'rstL' in ids, ids
    def q(v):
        pg.evaluate("v => { const q = document.getElementById('q'); q.value = v; q.dispatchEvent(new Event('input')); }", v)
        pg.wait_for_timeout(900)
        pg.evaluate("v => { const q = document.getElementById('q'); q.value = v; q.dispatchEvent(new Event('input')); }", v)
        return pg.evaluate("[...document.querySelectorAll('#qres > div')].map(d => d.textContent)")
    r = q('C152')
    assert any('Cessna 152' in t and 'Típus' in t for t in r), r
    r = q('HA-GZQ')
    assert any('HA-GZQ' in t and 'Lajstrom' in t for t in r), r
    r = q('domborzat')
    assert any('Réteg' in t for t in r), r
    pg.evaluate("[...document.querySelectorAll('#qres > div')].find(d => /Réteg/.test(d.textContent)).click()")
    assert pg.evaluate("window.__cf.st.layers.terrain") is True
    r = q('BRATISLAVA')
    assert any('ABULI' in t for t in r), r
    r = q('118.715')
    assert any('LHBP' in t and 'Frekvencia' in t for t in r), r
    assert not errs
    pg.close()


def test_side_hide_tab_and_3d_dock(browser):
    """A bal menüsáv elrejthető, füllel visszahozható; 3D-ben a vezérlés a bal sávban van."""
    pg, errs = open_page(browser, '')
    pg.evaluate("document.getElementById('zside').click()")
    assert pg.evaluate("getComputedStyle(document.getElementById('sidetab')).display") == 'block'
    pg.evaluate("document.getElementById('sidetab').click()")
    assert pg.evaluate("document.body.classList.contains('noside')") is False
    assert pg.evaluate("getComputedStyle(document.getElementById('sidetab')).display") == 'none'
    pg.evaluate("document.getElementById('z3d').click()")
    pg.wait_for_timeout(1500)
    assert pg.evaluate("!!document.querySelector('#ctl #v3dock #v3c')")
    pg.evaluate("document.getElementById('v3tg').click()")
    pg.wait_for_timeout(300)
    assert pg.evaluate("document.body.classList.contains('noside')") is True
    assert pg.evaluate("document.getElementById('v3').style.left") == '0px'
    pg.evaluate("document.getElementById('sidetab').click()")
    pg.wait_for_timeout(300)
    assert pg.evaluate("parseInt(document.getElementById('v3').style.left)") > 200
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(300)
    assert pg.evaluate("!document.getElementById('v3dock') && !document.getElementById('v3')")
    assert not errs
    pg.close()


def test_portrait_tablet_layout(browser):
    """Álló tableten a térkép teljes szélességben felül, a menü alatta; teljes képernyőn a vezérlősáv alul marad."""
    ctx = browser.b.new_context(viewport={'width': 820, 'height': 1180}, has_touch=True, is_mobile=True)
    ctx.add_init_script(SKIP_WELCOME)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE); pg.wait_for_selector('#sunbx', timeout=20000)
    assert pg.evaluate("document.body.classList.contains('ptab')")
    st = pg.evaluate("(() => { const s = document.getElementById('stage').getBoundingClientRect(), c = document.getElementById('ctl').getBoundingClientRect(); return [s.width, s.bottom, c.top, c.height]; })()")
    assert st[0] > 780 and st[2] >= st[1] - 2 and st[3] > 300, st
    assert pg.evaluate("!document.querySelector('details.qs[open]')")
    pg.evaluate("document.getElementById('zfs').click()")
    zb = pg.evaluate("(() => { const r = document.getElementById('zoomui').getBoundingClientRect(); return [r.top, r.height]; })()")
    assert zb[1] < 80 and zb[0] > 1000, zb
    assert not errs
    ctx.close()


def test_metar_in_airport_info(browser):
    """A reptérre kattintva az információs dobozban megjelenik a METAR (és a TAF), ha elérhető."""
    pg, errs = open_page(browser, '')
    pg.route('**/api/wx?*', lambda r: r.fulfill(status=200, content_type='application/json', body='{"metar":{"LHBP":{"raw":"LHBP 131230Z 31008KT 9999 FEW030 04/M01 Q1021 NOSIG","t":%d,"cat":"VFR","wdir":310,"wspd":8,"temp":4,"dewp":-1,"altim":1021}},"taf":{"LHBP":{"raw":"TAF LHBP 131100Z 1312/1418 30008KT CAVOK","issue":0}}}' % int(__import__('time').time())))
    pg.wait_for_function("window.__infoAt && /METAR LHBP/.test(window.__infoAt(47.4369, 19.2556))", timeout=15000)
    pg.wait_for_function("/31008KT/.test(window.__infoAt(47.4369, 19.2556))", timeout=15000)
    h = pg.evaluate("window.__infoAt(47.4369, 19.2556)")
    assert 'VFR' in h and 'QNH 1021' in h and 'TAF LHBP' in h, h[:400]
    assert not errs
    pg.close()


def test_keked_box_matches_kosice_ctr(browser):
    """KEKED: a torony–APP váltás a dobozban a rajzolt Košice CTR tetejénél van (AIP: GND–5000 ft)."""
    pg, errs = open_page(browser, '')
    ctr = pg.evaluate("window.__D.as.filter(a => a.name === 'KOŠICE CTR')[0].txt")
    rows = pg.evaluate("window.__D.pts.filter(p => p.name === 'KEKED')[0].rows")
    assert ctr.endswith('GND–5000'), ctr
    assert [r[:2] for r in rows] == [['GND–5000', 'KOŠICE TOWER'], ['5000–FL135', 'KOŠICE APP']], rows
    pg.evaluate("window.__showTabN('sec')"); pg.wait_for_selector('#sxP', timeout=10000)
    for alt, unit in (('4000', 'KOŠICE TOWER'), ('6000', 'KOŠICE APP')):
        t = pg.evaluate("a => { const P = document.getElementById('sxP'), A = document.getElementById('sxA'); P.value = 'KEKED'; P.dispatchEvent(new Event('change')); A.value = a; A.dispatchEvent(new Event('input')); A.dispatchEvent(new Event('change')); return document.getElementById('sxO').innerText; }", alt)
        assert unit in t, (alt, t)
    assert not errs, errs
    pg.close()


def test_sopro_arsin_directional_neighbours(browser):
    """SOPRO/ARSIN: a Szektor menü irányonként adja a szomszédot (északra LESMO, nyugatra Wien TFI/TMA)."""
    pg, errs = open_page(browser, '')
    pg.evaluate("window.__showTabN && window.__showTabN('sec')")
    pg.wait_for_selector('#sxP', timeout=10000)
    def run(pt, alt):
        pg.evaluate("([p, a]) => { const P = document.getElementById('sxP'), A = document.getElementById('sxA'); P.value = p; P.dispatchEvent(new Event('change')); A.value = a; A.dispatchEvent(new Event('input')); A.dispatchEvent(new Event('change')); }", [pt, alt])
        pg.wait_for_timeout(300)
        return pg.evaluate("document.getElementById('sxO').innerText")
    t = run('SOPRO', '3000')
    assert 'Irányonként' in t and 'Északra' in t and 'Nyugatra' in t, t
    assert 'WIEN INFO (TFI)' in t and 'BUDAPEST INFO WEST' in t, t
    t = run('ARSIN', '7000')
    assert 'WIEN APP (LESMO)' in t and '129.050' in t and '134.675' in t, t
    assert not errs
    pg.close()


def test_menu_docked_controls_and_3d_fly_default(browser):
    """A vezérlősáv a bal menüben, Alapnézet gomb, dobozcsúszkák az alaptérkép-csúszkák alatt, 3D alapból szabad repülés."""
    pg, errs = open_page(browser, '')
    pg.wait_for_timeout(300)
    assert pg.evaluate("document.getElementById('zoomui').closest('#zdock') !== null")
    ids = pg.evaluate("[...document.querySelectorAll('#lookS input[type=range]')].map(e => e.id)")
    assert ids.index('townFs') < ids.index('boxK') < ids.index('boxFs'), ids
    pg.evaluate("window.__setView && window.__setView([10, 1, 1, 1])")
    pg.evaluate("document.getElementById('pDef').click()")
    pg.evaluate("document.getElementById('zfs').click()")
    pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('zoomui').closest('#zdock') === null")
    pg.evaluate("document.getElementById('zfs').click()")
    pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('z3d').click()")
    pg.wait_for_timeout(1500)
    assert pg.evaluate("document.getElementById('v3m').value") == 'fly'
    assert not errs
    pg.close()


def test_touch_pinch_pan_doubletap(browser):
    """Érintéses térképkezelés: csippentés az ujjak alatti ponton, egy ujjal folytatódó mozgatás, dupla koppintás = nagyítás, kétujjas koppintás = kicsinyítés."""
    pg, errs = open_page(browser, '', w=430, h=900)
    pg.bring_to_front()
    pg.wait_for_function("document.querySelectorAll('#map g.bx, #map .pml').length > 10 && window.__curView", timeout=20000); pg.wait_for_timeout(500)
    pg.evaluate("""void (window.PE = (t, id, x, y) => { const m = document.getElementById('map'), e = document.elementFromPoint(x, y); (t === 'pointerdown' && e && m.contains(e) ? e : m).dispatchEvent(new PointerEvent(t, { pointerId:id, pointerType:'touch', clientX:x, clientY:y, bubbles:true, cancelable:true, isPrimary:id === 1 })); })""")
    E = lambda *a: pg.evaluate("a => PE(...a)", list(a))
    w0 = pg.evaluate("window.__curView()[2]")
    q0 = pg.evaluate("(() => { const p = document.getElementById('map').createSVGPoint(); p.x = 215; p.y = 200; const q = p.matrixTransform(document.getElementById('map').getScreenCTM().inverse()); return {x:q.x, y:q.y}; })()")
    E('pointerdown', 1, 185, 200); E('pointerdown', 2, 245, 200)
    for k in range(1, 10):
        E('pointermove', 1, 185 - k*10, 200); E('pointermove', 2, 245 + k*10, 200); pg.wait_for_timeout(20)
    pg.wait_for_timeout(150)
    v = pg.evaluate("window.__curView()")
    assert abs(v[2] - w0/4) < w0*0.02, (v, w0)
    q1 = pg.evaluate("(() => { const p = document.getElementById('map').createSVGPoint(); p.x = 215; p.y = 200; const q = p.matrixTransform(document.getElementById('map').getScreenCTM().inverse()); return {x:q.x, y:q.y}; })()")
    assert abs(q1['x'] - q0['x']) < v[2]*0.02 and abs(q1['y'] - q0['y']) < v[2]*0.02, (q0, q1)  # a csippentés közepe helyben marad
    E('pointerup', 1, 95, 200); pg.wait_for_timeout(50)
    for k in range(1, 6):
        E('pointermove', 2, 335 + k*10, 200 + k*5); pg.wait_for_timeout(20)
    E('pointerup', 2, 385, 225); pg.wait_for_timeout(300)
    v2 = pg.evaluate("window.__curView()")
    assert abs(v2[2] - v[2]) < 1e-6 and v2[0] < v[0], (v, v2)
    pg.evaluate("(async () => { const w = ms => new Promise(r => setTimeout(r, ms)); for (let i = 0; i < 2; i++) { PE('pointerdown', 3, 220, 250); await w(30); PE('pointerup', 3, 220, 250); await w(60); } })()")
    pg.wait_for_timeout(500)
    assert abs(pg.evaluate("window.__curView()[2]") - v2[2]/2) < v2[2]*0.02
    assert pg.evaluate("(() => { const e = document.getElementById('infoPop'); return !e || e.style.display === 'none'; })()")
    w3 = pg.evaluate("window.__curView()[2]")
    pg.evaluate("(async () => { PE('pointerdown', 4, 180, 250); PE('pointerdown', 5, 260, 250); await new Promise(r => setTimeout(r, 50)); PE('pointerup', 4, 180, 250); PE('pointerup', 5, 260, 250); })()"); pg.wait_for_timeout(500)
    assert pg.evaluate("window.__curView()[2]") > w3*1.5
    assert not errs, errs


def test_right_and_left_mouse_drag_pan(browser):
    """Egérrel bal és jobb gombos húzás mozgatja a térképet, hiba nélkül."""
    pg, errs = open_page(browser)
    pg.evaluate("window.__setView([10, 1, 4, 2.7])"); pg.wait_for_timeout(200)
    for btn in ('right', 'left'):
        cx, cy = pg.evaluate("""(() => { const r = document.getElementById('map').getBoundingClientRect(); for (let y = r.top + r.height*.3; y < r.bottom - 60; y += 23) for (let x = r.left + r.width*.3; x < r.right - 120; x += 29) {
            const e = document.elementFromPoint(x, y); if (!e || !e.closest('#map') || e.closest('g.bx') || /plab|dlab|hdr|cell|rtpt/.test(e.getAttribute('class') || '')) continue; return [x, y]; } return [0, 0]; })()""")
        v0 = pg.evaluate("window.__curView()")
        pg.mouse.move(cx, cy); pg.mouse.down(button=btn)
        for k in range(1, 8):
            pg.mouse.move(cx + k*12, cy + k*6); pg.wait_for_timeout(20)
        pg.mouse.up(button=btn); pg.wait_for_timeout(300)
        v1 = pg.evaluate("window.__curView()")
        assert v1[0] < v0[0] and abs(v1[2] - v0[2]) < 1e-9, (btn, v0, v1)
    assert pg.locator('#bootErr').count() == 0
    assert not errs, errs


def test_traffic_conv_div_and_recipients(browser):
    """CONVERGING/DIVERGING feladatesetek, a forgalomnak is adható tájékoztatás, a döntés (címzettek, sorrend) kiértékelése."""
    pg = browser.new_page(viewport={'width': 1400, 'height': 950})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE + '#forgalom')
    pg.evaluate("localStorage.clear(); localStorage.setItem('ficTiBg', '0')")
    pg.reload()
    pg.wait_for_timeout(3000)
    st = pg.evaluate("""(() => { const T = { lvl: 2 }; let conv = 0, div = 0, bad = 0, mir = 0, n = 0;
        for (let i = 0; i < 300; i++) { const z = window.__tiPick(T, 9500)[0]; if (z.nc) continue; n++; if (z.m) mir++;
          if (z.ex === 'conv') { conv++; if (!(['l2r', 'r2l'].includes(z.dir) && Math.abs(z.dl) >= 12 && Math.abs(z.dl) <= 45 && z.cpa.t > 0)) bad++; }
          if (z.ex === 'div') { div++; if (!(z.cpa.t < 0 && z.d <= 4.5) || !z.m || z.m.ex !== 'div') bad++; }
          if (z.m && (z.m.ocs !== z.tcs || z.m.talt !== z.oalt || z.m.tac !== z.oac || Math.abs(z.m.d - z.d) > 1e-9)) bad++; }
        return { conv, div, bad, mir, n }; })()""")
    assert st['bad'] == 0 and st['conv'] > 10 and st['div'] > 10 and st['mir'] > st['n'] * 0.8, st
    pg.select_option('#tiN', '5')
    pg.select_option('#tiL', '2')
    pg.click('#tiGo')
    seen_dec = False
    for i in range(5):
        pg.wait_for_timeout(150)
        sv = pg.evaluate("window.__tiSolve()")
        if not sv['nc'] and len(sv['ms']) > 1 and not seen_dec:
            # csak a saját gépnek szólunk: a forgalom tájékoztatása kimarad → a döntés hibás, magyarázattal
            ti_send(pg, sv, 0)
            p0 = pg.evaluate("window.__tiPts()")
            pg.click('#tiChk')
            rs = pg.inner_text('#tiRs')
            assert 'Címzettek' in rs and 'kimaradt' in rs and 'SERA.3210' in rs or 'szabadon' in rs, rs
            assert pg.evaluate("window.__tiPts()") - p0 < 1
            seen_dec = True
        else:
            ti_answer(pg)
            pg.click('#tiChk')
        pg.click('#tiChk')
    assert not errs, errs


def test_traffic_visibility_note(browser):
    """Láthatósági zárójeles megjegyzés: szárnytakarás, hátulról jövő forgalom, alacsony nap a forgalom irányában."""
    pg, errs = open_page(browser, '#forgalom')
    pg.wait_for_selector('#tiGo')
    r = pg.evaluate("""(() => { const own = ['C172', 'CESSNA 172', 95, 120], tr = ['P28A', 'PIPER PA-28', 95, 125];
        const c = { ocs: 'HA-AAA', tcs: 'HA-BBB', oac: own, tac: tr, oalt: 2000, talt: 2500, cl: 2, brg: 90 };
        c.m = { ocs: 'HA-BBB', tcs: 'HA-AAA', oac: tr, tac: own, oalt: 2500, talt: 2000, cl: 6, brg: 270 };
        const a = window.__tiVis(c, { el: 10, az: 90 }), b = window.__tiVis(Object.assign({}, c, { talt: 2000, m: null }), { el: -5, az: 90 });
        return [a, b]; })()""")
    assert 'felsőszárnyas (C172)' in r[0] and 'hátulról' in r[0] and 'nap felé' in r[0] and r[0].startswith('<span') and '(Láthatóság' in r[0], r[0]
    assert r[1] == '', r[1]
    nose = pg.evaluate("window.__tiVis({ ocs: 'HA-AAA', tcs: 'HA-BBB', oac: ['DA40', 'DIAMOND DA40', 110, 135], tac: ['C172', 'CESSNA 172', 95, 120], oalt: 3000, talt: 2500, cl: 12, brg: 0 }, { el: -5, az: 90 })")
    assert 'orra' in nose, nose
    assert not errs, errs


def test_airspace_classes_section(browser):
    ctx = browser.b.new_context(viewport={'width': 1400, 'height': 950}); ctx.add_init_script(SKIP_WELCOME); pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE + '#legter')
    pg.wait_for_selector('#ltBox #ltTbl', timeout=15000)
    # SERA táblázat: 7 osztály, 14 sor, A-ban VFR nem megengedett
    assert pg.locator('#ltTbl tbody tr').count() == 14
    assert pg.locator('#ltTbl td.ltk').count() == 7
    assert 'VFR nem megengedett' in pg.locator('#ltTbl').inner_text()
    pg.click('#ltBox .lttab button[data-t=v]')
    assert pg.locator('#ltVmc tbody tr').count() == 4
    assert '8 km' in pg.locator('#ltVmc').inner_text()
    pg.click('#ltBox .lttab button[data-t=h]')
    tx = pg.locator('#ltBox').inner_text()
    assert 'Košice TMA 2' in tx and '9500 ft' in tx and 'FL285' in tx
    # kérdések: a bank minden kérdésének 4 egyedi válasza van
    qb = pg.evaluate("window.__ltQB.map(q=>[q.o.length, new Set(q.o).size])")
    assert len(qb) >= 25 and all(a == 4 and b == 4 for a, b in qb)
    pg.click('#ltBox .lttab button[data-t=q]')
    for i in range(10):
        pg.locator('#ltBox .ltO').first.click()
        assert pg.locator('#ltBox .ltqf').count() == 1
        pg.click('#ltNext')
    assert 'Eredmény' in pg.locator('#ltBody').inner_text()
    pg.keyboard.press('Escape')
    assert pg.locator('#ltBox').count() == 0
    # a Gyakorlás gombjából is nyílik
    pg.goto(BASE + '#kviz'); pg.reload(); pg.wait_for_selector('#qzLt', timeout=15000)
    pg.click('#qzLt')
    pg.wait_for_selector('#ltBox .lttab')
    pg.evaluate("window.ficLtClose()")
    assert not errs, errs
    pg.close()
    ctx = browser.b.new_context(viewport={'width': 390, 'height': 800}, has_touch=True, is_mobile=True); ctx.add_init_script(SKIP_WELCOME); pg = ctx.new_page()
    mock_api(pg)
    pg.goto(BASE + '#legter')
    pg.wait_for_selector('#ltBox #ltTbl', timeout=15000)
    # telefonon a táblázat vízszintesen görgethető, az oldal nem lóg ki
    w = pg.evaluate("[document.querySelector('#ltBox .ltw').scrollWidth > document.querySelector('#ltBox .ltw').clientWidth, document.querySelector('#ltBox').scrollWidth <= window.innerWidth + 1]")
    assert w == [True, True], w
    pg.close()


def test_traffic_status_and_attribution(browser):
    """Forráshibánál közérthető jelzés (a részletek csak adminnak); FlyItalyADSB-adatnál kötelező forrásmegjelölés; közvetlen lekérdezés nincs."""
    import json, time
    now = int(time.time()*1000)
    bad = {"now": now, "adsb": [], "ogn": [], "src": {"adsb": "", "ogn": "OGN"}, "err": {"adsb": "adsb.lol 429, adsb.fi 403", "ogn": None}}
    ok = {"now": now, "adsb": [{"id": "abc123", "cs": "WZZ1", "reg": "HA-LYA", "ty": "A21N", "lat": 47.4, "lon": 19.2, "alt": 9000, "gnd": False, "ag": None, "gs": 250, "trk": 90, "vs": 0, "sq": "", "age": 0, "mil": False, "cat": ""}], "ogn": [], "src": {"adsb": "FlyItalyADSB", "ogn": "OGN"}, "err": {"adsb": None, "ogn": None}}
    st = {'b': bad}
    pg = browser.new_page(viewport={'width': 1300, 'height': 900})
    ext = []
    pg.on('request', lambda r: ext.append(r.url) if ('airplanes.live' in r.url or 'adsb' in r.url.split('?')[0]) else None)
    mock_api(pg)
    pg.route('**/api/traffic*', lambda r: r.fulfill(status=200, body=json.dumps(st['b']), content_type='application/json'))
    pg.goto(BASE)
    pg.wait_for_timeout(2500)
    pg.evaluate("document.querySelector('#layers input[data-l=trf]').click()")
    pg.wait_for_function("(document.getElementById('trS') || {}).textContent && document.getElementById('trS').textContent.indexOf('nem ad friss adatot') >= 0", timeout=10000)
    assert '429' not in pg.inner_text('#trS')
    st['b'] = ok
    pg.wait_for_function("document.getElementById('trS').textContent.indexOf('CC BY-SA 4.0') >= 0", timeout=15000)
    tx = pg.inner_text('#trS')
    assert '1 légijármű' in tx and 'nem ad friss' not in tx, tx
    assert pg.locator('#trS a[href="https://flyitalyadsb.com"]').count() == 1
    assert not ext, ext
    pg.close()


def test_max_zoom_no_drift(browser):
    """Házszintű maximális nagyítás (~150000%), a korlátnál további nagyítás nem tolja el a térképet;
    a feliratok mérsékelten igazodnak, a pontdobozok nagyon nagy nagyításnál rejtve."""
    ctx = browser.b.new_context(viewport={'width': 1300, 'height': 900}); ctx.add_init_script(SKIP_WELCOME); pg = ctx.new_page()
    mock_api(pg)
    pg.goto(BASE)
    pg.wait_for_timeout(2500)
    box = pg.locator('#map').bounding_box()
    x, y = box['x'] + box['width']*0.3, box['y'] + box['height']*0.35
    assert pg.locator('#map g.bx').count() > 0
    fs0 = pg.evaluate("parseFloat(document.querySelector('#map text').getAttribute('font-size'))")
    pg.mouse.move(x, y)
    for i in range(140):
        pg.mouse.wheel(0, -600)
        pg.wait_for_timeout(30)
    pg.wait_for_timeout(600)
    v1 = pg.evaluate("window.__curView()")
    zi = int(pg.inner_text('#zinfo').strip('%'))
    assert zi >= 380000, zi
    assert pg.locator('#map g.bx').count() == 0
    fs1 = pg.evaluate("parseFloat(document.querySelector('#map text').getAttribute('font-size'))")
    assert fs1 < fs0/100, (fs0, fs1)
    for i in range(8):
        pg.mouse.wheel(0, -600)
        pg.wait_for_timeout(30)
    pg.wait_for_timeout(400)
    v2 = pg.evaluate("window.__curView()")
    assert all(abs(a - b) < 1e-6 for a, b in zip(v1, v2)), (v1, v2)
    pg.close()


def test_info_popup_off_note(browser):
    """Kikapcsolt infóablak: koppintásra jelzés jön, onnan megnyitható és visszakapcsolható; a jelölő pont megmarad."""
    pg, errs = open_page(browser)
    bb = pg.locator('#map').bounding_box(); x, y = bb['x'] + bb['width']*0.55, bb['y'] + bb['height']*0.5
    pg.mouse.click(x, y); pg.wait_for_timeout(500)
    assert pg.evaluate("getComputedStyle(document.getElementById('infoPop')).display") == 'flex'
    pg.check('#ipOff'); pg.click('#ipX'); pg.wait_for_timeout(200)
    pg.mouse.click(x + 20, y); pg.wait_for_timeout(500)
    assert pg.evaluate("document.getElementById('infoPop').style.display") == 'none'
    assert pg.locator('#popOffN').is_visible()
    assert pg.locator('#map circle[stroke="#e67e22"]').count() == 1
    pg.click('#popOffO'); pg.wait_for_timeout(200)
    assert pg.evaluate("document.getElementById('infoPop').style.display") == 'flex'
    assert pg.evaluate("localStorage.getItem('ficPopOff')") == '1'
    pg.click('#ipX'); pg.mouse.click(x, y + 20); pg.wait_for_timeout(400)
    pg.click('#popOffB'); pg.wait_for_timeout(200)
    assert pg.evaluate("localStorage.getItem('ficPopOff')") == '0'
    assert pg.evaluate("document.getElementById('infoPop').style.display") == 'flex'
    assert not pg.locator('#popOffN').is_visible()
    assert not errs
    pg.close()


def test_types_encyclopedia_expansion(browser):
    """Bővített típuskör: nagy utasszállítók, katonai, drón, helikopter, tűzoltó, UL; a magyar lajstrom új egyezései."""
    pg, errs = open_page(browser, 'tipusok#B748')
    pg.wait_for_selector('.card[data-k="B748"]', timeout=15000)
    for k in ('B752', 'B763', 'B789', 'B744', 'MD11', 'L101', 'SR71', 'K35R', 'Q9', 'Q1', 'F22', 'H64', 'TIGR', 'KA52',
              'H160', 'EC55', 'A139', 'R22', 'R66', 'CL2T', 'M18', 'AT8T', 'C42', 'PIVI', 'WT9'):
        assert pg.locator('.card[data-k="%s"]' % k).count() == 1, k
    assert pg.locator('.card').count() >= 220
    assert pg.locator('.card[data-k="EC60"]').count() == 0
    assert not errs
    pg.close()


def test_legal_disclaimer(browser):
    """Jogi nyilatkozat: elfogadásra vár (v2-ben az üdvözlő ablak kéri) (gomb csak a jelölés után), utána nem jön fel; a linkről újra olvasható."""
    pg, errs = open_page(browser)
    assert 'jogi nyilatkozat' in pg.evaluate("document.body.innerHTML").lower()
    pg.evaluate("window.ficDisclOpen(false)")
    assert pg.locator('#dsM').is_visible()
    t = pg.inner_text('#dsM')
    assert 'Nem éles és nem hivatalos oktatási célú oldal' in t and 'A felelősség kizárása' in t and 'HungaroControl' in t
    assert 'LoA' not in t
    assert pg.is_disabled('#dsOk')
    pg.keyboard.press('Escape'); assert pg.locator('#dsM').count() == 1
    pg.check('#dsC'); pg.click('#dsOk')
    assert pg.locator('#dsM').count() == 0
    assert pg.evaluate("localStorage.getItem('ficDiscl') === window.FIC_DISCL_V")
    pg.evaluate("window.ficDisclOpen(true)")
    assert pg.locator('#dsM #dsX').is_visible() and pg.locator('#dsOk').count() == 0
    pg.keyboard.press('Escape'); assert pg.locator('#dsM').count() == 0
    assert not errs
    pg.close()


def test_deep_zoom_tiles_and_pick(browser):
    """Házszintű nagyításnál az alaptérkép-csempék nem lógnak egymásra (arányos ráhagyás), a kijelölés képernyőn kicsi marad."""
    pg, errs = open_page(browser)
    pg.route('**/tile.openstreetmap.org/**', lambda r: r.fulfill(status=404))
    pg.evaluate("document.querySelector('[data-b=osm]').click()"); pg.wait_for_timeout(400)
    pg.evaluate("window.__geoView(47.4325, 19.2355, 1500)"); pg.wait_for_timeout(1200)
    t = pg.evaluate("[...document.querySelectorAll('#map > g svg')].map(s => [+s.getAttribute('x'), +s.getAttribute('width')])")
    xs = sorted(set(round(a[0], 6) for a in t)); assert len(xs) >= 2
    step = xs[1] - xs[0]; assert all(a[1] < step*1.02 for a in t), (step, t[:3])
    bb = pg.locator('#map').bounding_box(); pg.mouse.click(bb['x'] + bb['width']*0.5, bb['y'] + bb['height']*0.5); pg.wait_for_timeout(500)
    w = pg.evaluate("document.querySelector('#map g.pick circle').getBoundingClientRect().width")
    assert 10 < w < 30, w
    assert not errs
    pg.close()


def test_label_drag_switch(browser):
    """A feliratok alapból nem mozdíthatók; a „Feliratok mozgatása” kapcsolóval húzhatók."""
    pg, errs = open_page(browser)
    def drag():
        r = pg.evaluate("(() => { const e = [...document.querySelectorAll('#map rect.plab')].find(r => { const b = r.getBoundingClientRect(); const t = document.elementFromPoint(b.x + b.width/2, b.y + b.height/2); return b.width > 4 && t === r; }); if (!e) return null; const b = e.getBoundingClientRect(); return [b.x + b.width/2, b.y + b.height/2]; })()")
        assert r, 'nincs látható pontfelirat'
        pg.mouse.move(r[0], r[1]); pg.mouse.down(); pg.mouse.move(r[0] + 40, r[1] + 30, steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    l0 = pg.evaluate("JSON.stringify(window.__cf.st.layout)")
    drag()
    assert pg.evaluate("JSON.stringify(window.__cf.st.layout)") == l0
    assert pg.locator('#labDrag').count() == 1 and not pg.is_checked('#labDrag')
    pg.evaluate("(() => { const c = document.getElementById('labDrag'); c.checked = true; c.dispatchEvent(new Event('change')); })()")
    drag()
    assert pg.evaluate("JSON.stringify(window.__cf.st.layout)") != l0
    assert not errs
    pg.close()


def test_ofm_vfr_overlay(browser):
    """open flightmaps VFR-fedvény: külön kapcsolható réteg, AIRAC-ciklus az útvonalban, nem hivatalos jelöléssel."""
    pg, errs = open_page(browser)
    pg.route('**/nwy-tiles-api.prod.newaydata.com/**', lambda r: r.fulfill(status=200, content_type='image/png', body=b''))
    assert pg.evaluate("window.__airacId(new Date('2026-12-21T12:00Z'))") == '2612'
    assert pg.evaluate("window.__airacId(new Date('2026-12-24T12:00Z'))") == '2613'
    assert pg.evaluate("window.__airacId(new Date('2027-01-21T12:00Z'))") == '2701'
    assert pg.locator('#ofmg').count() == 0
    assert pg.locator('#layers input[data-l=ofm]').count() == 0 and pg.locator('#basePick #ofmPick').count() == 1
    pg.evaluate("(() => { const c = document.getElementById('ofmPick'); c.checked = true; c.dispatchEvent(new Event('change', {bubbles:true})); })()")
    pg.wait_for_timeout(800)
    h = pg.evaluate("document.querySelector('#ofmg image').getAttribute('href')")
    assert 'nwy-tiles-api.prod.newaydata.com/tiles/' in h and '/aero/latest' in h, h
    t = pg.inner_text('#ofmAt'); assert 'open flightmaps' in t and 'nem hivatalos' in t
    # a teljes FIR nézetben is látszik valami (z7 alatt üresek a csempék), de jelzi, hogy a feliratokhoz nagyítani kell
    b = pg.locator('#bigL button[data-big=vfr]')
    assert int(h.split('/tiles/')[1].split('/')[0]) >= 7 and 'Nagyíts közelebb' in t and 'nagyíts közelebb' in b.inner_text() and 'on' in b.get_attribute('class').split()
    pg.evaluate("window.__geoView(47.44, 19.25, 25)"); pg.wait_for_timeout(800)
    assert 'Nagyíts közelebb' not in pg.inner_text('#ofmAt') and 'nagyíts közelebb' not in b.inner_text()
    assert '/tiles/11/' in pg.evaluate("document.querySelector('#ofmg image').getAttribute('href')")
    pg.evaluate("(() => { const c = document.getElementById('ofmPick'); c.checked = false; c.dispatchEvent(new Event('change', {bubbles:true})); })()")
    pg.wait_for_timeout(500)
    assert pg.locator('#ofmg').count() == 0 and not pg.locator('#ofmAt').is_visible()
    # a saját gomb és a választó jelölője együtt mozog; a Légterek gomb nem kapcsolja
    pg.evaluate("window.__showTabN('map')"); b.click(); pg.wait_for_timeout(400); assert pg.locator('#ofmg').count() == 1 and pg.locator('#ofmPick').is_checked()
    pg.click('#bigL button[data-big=as]'); pg.wait_for_timeout(300); assert pg.evaluate("window.__cf.st.layers.ofm")
    b.click(); pg.wait_for_timeout(400); assert pg.locator('#ofmg').count() == 0 and not pg.locator('#ofmPick').is_checked()
    assert not errs
    pg.close()


def test_overlay_tiles_fit_at_deep_zoom(browser):
    """A VFR-fedvény csempéi házszinten is pontosan illeszkednek (legfeljebb kb. 1 képpont átfedés), és közelről áttetszővé válnak; távolabbról indulva is"""
    pg, errs = open_page(browser)
    pg.route('**/nwy-tiles-api.prod.newaydata.com/**', lambda r: r.fulfill(status=200, content_type='image/png', body=b''))
    pg.evaluate("(() => { const c = document.getElementById('ofmPick'); c.checked = true; c.dispatchEvent(new Event('change', {bubbles:true})); })()")
    for zf, op in ((60, None), (600, None), (3500, '0.50')):   # a z12-es csempék az első nézetben készülnek, utána csak igazodnak
        pg.evaluate("z => window.__geoView(47.548957, 19.248047, z)", zf); pg.wait_for_timeout(900)
        r = pg.evaluate("[...document.querySelectorAll('#ofmg svg')].map(s => { const b = s.getScreenCTM && document.getElementById('map').getScreenCTM().a; return [+s.getAttribute('x')*b, +s.getAttribute('width')*b, +s.getAttribute('y')*b, +s.getAttribute('height')*b]; })")
        for a, w in ((0, 1), (2, 3)):
            c = sorted(set((round(q[a], 2), round(q[w], 2)) for q in r))
            for (x0, w0), (x1, _) in zip(c, c[1:]):
                assert -0.1 <= x0 + w0 - x1 <= 1.6, (zf, x0 + w0 - x1)
        assert len(set(round(q[0], 1) for q in r)) >= 2, (zf, r)
        if op: assert pg.get_attribute('#ofmg', 'opacity') == op
    assert not errs
    pg.close()


def test_ti_click_aircraft_flow(browser):
    """Forgalmi gyakorló: a címzett a radarképen kattintva, OK után azonnali ellenőrzés, a végén sorrend."""
    pg, errs = open_page(browser)
    mock_api(pg)
    pg.goto(BASE + '#forgalom')
    pg.evaluate("localStorage.clear(); localStorage.setItem('ficTiBg', '0')")
    pg.reload()
    pg.wait_for_selector('#tiGo')
    pg.select_option('#tiN', '20')
    pg.select_option('#tiL', '2')
    pg.click('#tiGo')
    for _ in range(19):
        pg.wait_for_timeout(120)
        sv = pg.evaluate("window.__tiSolve()")
        if not sv['nc'] and len(sv['ms']) > 1:
            break
        ti_answer(pg)
        pg.click('#tiChk')
        pg.click('#tiChk')
    assert not sv['nc'] and len(sv['ms']) > 1
    # kezdetben nincs adatbevitel, csak a kattintható gépek
    assert pg.locator('#tiIn .tich').count() == 0 and pg.locator('#tiSvg g.tiac').count() == 2
    assert pg.locator('#tiOk').is_hidden()
    # hiányos adat: OK figyelmeztet
    ti_pick(pg, sv, 0)
    assert pg.locator('#tiSvg circle.tisr').count() == 1 and pg.locator('#tiIn .tich').count() > 0
    pg.click('#tiOk')
    assert 'hiányzik' in pg.inner_text('#tiStep')
    # Mégse → vissza a választáshoz
    pg.click('#tiStep [data-ti=cx]')
    assert pg.locator('#tiIn .tich').count() == 0
    # rossz magassággal leadva → azonnali ellenőrzés
    m = dict(sv['ms'][0])
    ti_pick(pg, sv, 0)
    ti_fill(pg, m)
    wrong = [b for b in pg.evaluate("[...document.querySelectorAll('.tich[data-g=alt] button')].map(b => +b.dataset.v)") if b != m['alt']][0]
    pg.click('.tich[data-g=alt] button[data-v="%d"]' % wrong)
    pg.click('#tiOk')
    st = pg.inner_text('#tiStep')
    assert '1. tájékoztatás' in st and 'Helyesen' in st, st
    assert pg.locator('.tich[data-g=alt] button.bad').count() == 1 and pg.locator('.tich[data-g=alt] button.sol').count() == 1
    assert pg.locator('#tiSvg g.tibd').count() == 1 and pg.locator('#tiSent .tisi').count() == 1
    assert pg.locator('#tiCont').is_visible()
    # a már tájékoztatott gépre újra kattintva figyelmeztet
    pg.click('#tiCont')
    pg.click('#tiSvg g.tiac[data-ac="o"] circle')
    assert 'már' in pg.inner_text('#tiStep')
    # a forgalomnak is: kattintás a forgalomra
    k1 = [k for k, q in enumerate(sv['ms']) if q['rc'] == 1][0]
    ti_send(pg, sv, k1)
    assert pg.locator('#tiSent .tisi').count() == 2 and pg.locator('#tiCont').is_hidden()
    pg.keyboard.press('Enter')
    pg.wait_for_timeout(150)
    rs = pg.inner_text('#tiRs')
    assert 'Sorrend' in rs and 'Címzettek' in rs
    assert pg.locator('#tiSent .tisi').count() == 2 and 'Sorrend és címzettek' in pg.inner_text('#tiSent')
    assert pg.locator('#tiSvg g.tiac').count() == 0
    assert not errs, errs


def test_simplified_ui_areas_layers_view(browser):
    """Egyszerűsített felület: 5 fő terület, nagy rétegkapcsolók, Nézet-választó, Megjelenés ablak; tableten alsó sáv."""
    pg, errs = open_page(browser)
    # fő területek és alpontok
    pg.evaluate("window.__showTabN('freq')")
    assert pg.locator('#tabs .areas button.area.on').inner_text().strip() == 'Adatok'
    # az Adatok alpontjai állandó gyorssorban, a kereső alatt; az aktív kiemelve
    subs = pg.evaluate("[...document.querySelectorAll('#qnav button')].map(b => b.textContent)")
    assert subs == ['Szektor', 'Repterek', 'Frekv.', 'Lajstrom', 'Típusok'], subs
    assert pg.locator('#qnav button.on').inner_text() == 'Frekv.' and pg.locator('#tabs .subs button.sub').count() == 0
    pg.click('#tabs .areas button.area[data-a="3"]')
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") in ('Tananyag', 'Kvíz', 'Gyakorlás')
    pg.click('#tabs .areas button.area[data-a="1"]')  # a terület megjegyzi az utolsó alpontot
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Frekvenciák'
    # a Források csak adminnak; a mentés-sor csak feloldva látszik
    pg.evaluate("window.__showTabN('admin')")
    assert 'Források' not in pg.evaluate("(document.querySelector('#tabs .subs') || document.getElementById('ctl')).innerText")
    assert pg.locator('#cfbar').is_hidden()
    # nagy rétegkapcsolók: ki, majd vissza ugyanarra
    pg.evaluate("window.__showTabN('map')")
    assert pg.locator('#bigL button[data-big]').count() == 7 and pg.locator('#bigL button[data-bigm]').count() == 6
    on0 = pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => k.startsWith('as_') && window.__cf.st.layers[k]).sort().join()")
    assert on0 and pg.locator('#bigL button[data-big=as].on').count() == 1
    pg.click('#bigL button[data-big=as]')
    assert pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => k.startsWith('as_') && window.__cf.st.layers[k]).length") == 0
    assert pg.locator('#bigL button[data-big=as].on').count() == 0
    pg.click('#bigL button[data-big=as]')
    assert pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => k.startsWith('as_') && window.__cf.st.layers[k]).sort().join()") == on0
    pg.click('#bigL button[data-big=nav]')
    assert pg.evaluate("window.__cf.st.layers.vor && window.__cf.st.layers.wpEX")
    # a részletes lista alapból csukva
    assert not pg.evaluate("document.getElementById('lyDet').open")
    # Nézet-választó
    pg.click('#zview')
    assert pg.locator('#zvM button').count() == 4
    pg.click('#zvM button[data-v=full]')
    assert pg.inner_text('#zviewL') == 'Teljes' and pg.evaluate("window.__cf.st.layers.rail && window.__cf.st.layers.vor")
    pg.click('#zview')
    pg.click('#zvM button[data-v=print]')
    assert pg.evaluate("(document.querySelector('#tabs.in .tx') || {}).textContent") == 'Nyomtatás'
    pg.click('#zview')
    pg.click('#zvM button[data-v=fic]')
    assert pg.inner_text('#zviewL') == 'FIC' and not pg.evaluate("window.__cf.st.layers.rail")
    # nincs dupla gomb a vezérlősávban
    assert pg.locator('#zrt').is_hidden() and pg.locator('#zq').is_hidden()
    # Megjelenés: téma és csúszkák egy helyen
    assert 'Megjelenés' in pg.get_attribute('#thBtn', 'aria-label')
    pg.click('#thBtn')
    for i in ['baseOp', 'terOp', 'townFs', 'boxK', 'boxFs']:
        assert pg.locator('#lookS #' + i).count() == 1, i
    assert pg.locator('[id=baseOp]').count() == 1
    pg.click('#lookX')
    assert not pg.evaluate("document.body.classList.contains('thpop')")
    assert not errs, errs
    pg.close()
    # álló tablet: a fő területek alsó sávban, a hüvelykujj alatt
    ctx = browser.b.new_context(viewport={'width': 820, 'height': 1180}, has_touch=True, is_mobile=True, device_scale_factor=1)
    ctx.add_init_script(SKIP_WELCOME)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE); pg.wait_for_timeout(3000)
    r = pg.evaluate("(() => { const a = document.querySelector('#tabs .areas').getBoundingClientRect(); return { b: Math.round(a.bottom), h: innerHeight, pos: getComputedStyle(document.querySelector('#tabs .areas')).position }; })()")
    assert r['pos'] == 'fixed' and abs(r['b'] - r['h']) <= 1, r
    pg.click('#tabs .areas button.area[data-a="1"]')
    # az Adatok alpontjai mindig látható gyorssorban, a kereső alatt
    assert pg.locator('#qnav button').count() == 5 and pg.locator('#qnav').is_visible()
    pg.click('#zview')
    assert pg.evaluate("document.getElementById('zvM').classList.contains('sheet')")
    assert not errs, errs
    ctx.close()


def test_route_panel_width_returns(browser):
    """Az Útvonal fül széles sávja másik fülre lépve visszaszűkül, a térkép újra kitölti a helyet."""
    pg, errs = open_page(browser, w=1440, h=900)
    w = "document.getElementById('ctl').offsetWidth"
    sw = "document.getElementById('sheet').getBoundingClientRect().width"
    pg.evaluate("window.__showTabN('sec')")
    pg.wait_for_timeout(400)
    w0, s0 = pg.evaluate(w), pg.evaluate(sw)
    pg.evaluate("window.__showTabN('route')")
    pg.wait_for_timeout(600)
    assert pg.evaluate(w) > w0 + 200
    pg.evaluate("window.__showTabN('sec')")
    pg.wait_for_timeout(600)
    assert pg.evaluate(w) == w0
    assert abs(pg.evaluate(sw) - s0) < 2
    assert not errs, errs


def test_fixed_bars_in_every_theme(browser):
    """Telefonon és tableten, minden témában: az alsó sáv görgetés közben is a képernyő alján marad, és a sávokon nem üt át a tartalom."""
    for w, h in ((440, 780), (820, 1100)):
        pg = browser.new_page(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        mock_api(pg)
        pg.goto(BASE)
        pg.wait_for_function("window.__setTh && document.body.classList.contains('ptab')")
        pg.wait_for_timeout(800)
        for th in ('', 'th-modern', 'th-dark', 'th-chart', 'th-hc'):
            pg.evaluate("t => { window.__setTh(t); document.getElementById('ctl').scrollTop = 500; }", th)
            pg.wait_for_timeout(150)
            r = pg.evaluate("""(() => { const op = s => { const m = getComputedStyle(document.querySelector(s)).backgroundColor.match(/[\\d.]+/g); return m.length < 4 || +m[3] === 1; };
                return { top: document.getElementById('ctl').scrollTop, gap: innerHeight - document.querySelector('#tabs .areas').getBoundingClientRect().bottom, bar: op('#tabs .areas'), head: op('#hdrfix') }; })()""")
            assert r['top'] > 100 and abs(r['gap']) < 1 and r['bar'] and r['head'], (w, th, r)
        # elforgatás után sincs becsúszó átmenet, amely alatt a sáv elmozdulna
        pg.set_viewport_size({'width': h, 'height': w})
        pg.wait_for_timeout(300)
        pg.set_viewport_size({'width': w, 'height': h})
        pg.wait_for_function("document.body.classList.contains('ptab')")
        assert pg.evaluate("document.getElementById('ctl').getAnimations().length") == 0
        g = pg.evaluate("innerHeight - document.querySelector('#tabs .areas').getBoundingClientRect().bottom")
        assert abs(g) < 1, (w, g)
        assert not errs, errs
        pg.close()


def test_trainer_aircraft_not_covered(browser):
    """A radarképen egyik gép felirata sem takarja el a másik gép jelét a koppintás elől."""
    pg, errs = open_page(browser, '#forgalom', w=1400, h=950)
    pg.wait_for_selector('#tiGo')
    r = pg.evaluate("""(() => { let n = 0; const bad = [];
        for (let i = 0; i < 45; i++) { window.__tiOpen(); document.getElementById('tiL').value = String(1 + i % 3); document.getElementById('tiGo').click(); document.getElementById('tiSc').scrollIntoView({ block: 'center' });
            const L = [...document.querySelectorAll('#tiSvg .tial, #tiSvg .tiac')].map(e => e.classList.contains('tial') ? 0 : 1);
            if (L.join('') !== L.slice().sort().join('') || !L.includes(0)) bad.push('sorrend ' + L.join(''));
            document.querySelectorAll('#tiSvg .tiac circle').forEach(q => { const b = q.getBoundingClientRect(), e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2), g = e && e.closest('.tiac, .tial'); n++; if (!g || g.dataset.ac !== q.parentNode.dataset.ac) bad.push(q.parentNode.dataset.ac); });
            document.getElementById('tiX').click(); }
        return { n, bad }; })()""")
    assert r['n'] >= 90 and not r['bad'], r
    assert not errs, errs


def test_phone_sheet(browser):
    """Álló telefon: a magyar FIR kitölti a szélességet, a pont adatlapja koppintásra nyílik, nagy térkép mód, Papírlap nézet, nyomtatás."""
    ctx = browser.b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, device_scale_factor=1)
    ctx.add_init_script(SKIP_WELCOME)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.goto(BASE); pg.wait_for_timeout(3000)
    pm = lambda: pg.evaluate("window.__pm()")
    assert pm()['on'] == 1 and pm()['w'] == 390
    r = pg.evaluate("(() => { const b = document.getElementById('mapbox').getBoundingClientRect(); return [b.left, b.width, b.height]; })()")
    assert r[0] == 0 and r[1] == 390 and r[2] > 300, r
    assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
    # első indításkor Egyszerű nézet, a papírméretű dobozok helyett olvasható, egymást nem takaró pontnevek
    assert pg.inner_text('#zviewL') == 'Egyszerű' and pg.locator('#map g.bx').count() == 0
    L = pg.evaluate("[...document.querySelectorAll('#map .pml text')].map(t => { const b = t.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom, parseFloat(t.getAttribute('font-size')) * document.getElementById('map').getScreenCTM().a]; })")
    assert len(L) >= 25 and min(x[4] for x in L) >= 10, len(L)
    ov = [1 for i, a in enumerate(L) for b in L[i+1:] if min(a[2], b[2]) - max(a[0], b[0]) > 3 and min(a[3], b[3]) - max(a[1], b[1]) > 4]
    assert not ov, len(ov)
    # a jogi nyilatkozat linkje telefonon is elérhető, képernyőn belül
    b = pg.locator('#disclL').bounding_box()
    assert b and b['x'] + b['width'] <= 390
    # koppintás a pontra: adatlap a térkép alatt, a léptetés a térképen tartja a pontot
    q = pg.evaluate("(() => { const p = document.querySelector('#map .pml[data-n=KARIL] text').getBoundingClientRect(); return [p.right + 5, p.top + p.height/2]; })()")
    pg.touchscreen.tap(q[0], q[1]); pg.wait_for_timeout(600)
    assert 'KARIL' in pg.inner_text('#beH')
    bt = pg.locator('#boxEd').bounding_box()
    assert bt['y'] >= r[2] - 2, bt
    pg.evaluate("window.__geoView(47.5, 17.0, 5)"); pg.wait_for_timeout(300)
    pg.click('#beN2'); pg.wait_for_timeout(700)
    s = pg.evaluate("(() => { const c = document.querySelector('#map .ptsel circle:last-child').getBoundingClientRect(), m = document.getElementById('mapbox').getBoundingClientRect(); return c.left >= m.left && c.right <= m.right && c.top >= m.top && c.bottom <= m.bottom; })()")
    assert s
    pg.click('#beX')
    # nagy térkép: a menü összecsukva, az alsó sáv marad; egy terület megnyitása visszahozza a menüt
    pg.locator('#pmTog').tap(); pg.wait_for_timeout(500)
    assert pm()['h'] > 650 and not pg.is_visible('#q') and pg.is_visible('#tabs .areas button.area[data-a="1"]')
    pg.locator('#tabs .areas button.area[data-a="1"]').tap(); pg.wait_for_timeout(500)
    assert pm()['h'] < 400 and pg.is_visible('#qnav')
    # Papírlap: a teljes A4-es lap a dobozokkal, majd vissza
    pg.evaluate("window.__zview('paper')"); pg.wait_for_timeout(500)
    assert pm()['on'] == 0 and pg.locator('#map g.bx').count() > 40
    pg.evaluate("window.__zview('paper')"); pg.wait_for_timeout(500)
    assert pm()['on'] == 1
    # nyomtatáskor a teljes papírlap készül
    pg.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    pr = pg.evaluate("[document.body.classList.contains('pm'), parseFloat(document.getElementById('sheet').style.width), document.querySelectorAll('#map g.bx').length]")
    assert pr[0] is False and pr[1] > 1000 and pr[2] > 40, pr
    pg.evaluate("window.dispatchEvent(new Event('afterprint'))"); pg.wait_for_timeout(300)
    assert pm()['on'] == 1
    # a pont neve is koppintható, nem csak a jele
    q = pg.evaluate("(() => { const p = document.querySelector('#map .pml[data-n=KARIL] text').getBoundingClientRect(); return [p.left + 6, p.top + p.height/2]; })()")
    pg.touchscreen.tap(q[0], q[1]); pg.wait_for_timeout(600)
    assert 'KARIL' in pg.inner_text('#beH')
    pg.click('#beX')
    # fekvő helyzetben (a térkép tölti ki a képernyőt) és vissza
    pg.set_viewport_size({'width': 844, 'height': 390}); pg.wait_for_function("window.__pm().on === 1 && window.__pm().w === 844 && !document.body.classList.contains('ptab')", timeout=8000)
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_function("window.__pm().on === 1 && window.__pm().w === 390", timeout=8000)
    assert not errs, errs
    ctx.close()


def test_direction_rules_in_trainer(browser):
    """Azonos irány csak legfeljebb 5° eltérésnél; keresztezésnél mindig mindkét irány választható."""
    pg, errs = open_page(browser, '#forgalom')
    pg.wait_for_selector('#tiGo')
    r = pg.evaluate("""(() => { const o = { n: 0, bad: [], dirs: {} };
      for (let i = 0; i < 240; i++) { const s = [null, null, 'ovt', 'pre', 'slow', 'fast'][i % 6];
        const c = window.__tiGen(1 + i % 3, null, null, 9500, null, [], s); if (!c) continue; o.n++; o.dirs[c.dir] = 1;
        if (c.dir === 'same' && Math.abs(c.dl) > 5) o.bad.push('same ' + c.dl);
        if (c.dir !== 'same' && Math.abs(c.dl) <= 5) o.bad.push('notsame ' + c.dl);
        const jl = window.__tiJl(c), d = jl.filter(x => x[0] === 'dir').map(x => x[1]);
        if (jl.length !== 6) o.bad.push('len');
        if (d.includes('l2r') !== d.includes('r2l')) o.bad.push('cross ' + d.join(','));
        if (!d.includes(c.dir)) o.bad.push('nodir'); }
      return o; })()""")
    assert r['n'] >= 220, r
    assert not r['bad'], r['bad'][:5]
    assert set(r['dirs']) == {'same', 'opp', 'l2r', 'r2l'}, r['dirs']
    assert not errs
    pg.close()


def test_traffic_situations_in_trainer(browser):
    """Különböző jellegű forgalom a forgalmi tájékoztatás gyakorlóban (előző, előtted haladó, lassú, gyors, ismeretlen)."""
    pg, errs = open_page(browser, '#forgalom')
    pg.wait_for_selector('#tiGo')
    st = pg.evaluate("""(() => { const out = {}, bad = [];
      for (const s of ['ovt', 'pre', 'slow', 'fast', 'unk']) { let ok = 0;
        for (let i = 0; i < 60; i++) { const g = window.__tiGen(2, null, false, 9500, null, null, s); if (!g) continue;
          const conf = g.cpa.t > 0.8 && g.cpa.t < 6 && g.cpa.d < 2; if (!conf) bad.push(s + ':conf');
          const good = s === 'ovt' ? g.ex === 'ovt' && g.dir === 'same' && g.cl >= 4 && g.cl <= 8 && g.tgs > g.ogs
            : s === 'pre' ? g.dir === 'same' && (g.cl >= 11 || g.cl <= 1) && g.tgs < g.ogs && g.ex !== 'ovt'
            : s === 'slow' ? g.ex === 'slow' && g.tgs / g.ogs <= 0.5
            : s === 'fast' ? g.ex === 'fast' && g.tgs / g.ogs >= 2
            : g.unk && g.tcs === '7000';
          if (good && g.sit === s) ok++; }
        out[s] = ok; }
      for (let i = 0; i < 300; i++) { const g = window.__tiGen(2); const r = g.tgs / g.ogs;
        const want = g.dir === 'same' && g.cl >= 4 && g.cl <= 8 ? 'ovt' : r <= 0.5 ? 'slow' : r >= 2 ? 'fast' : ['l2r', 'r2l'].includes(g.dir) && Math.abs(g.dl) <= 45 ? 'conv' : '';
        if (!g.nc && (g.ex || '') !== want) bad.push('ex'); }
      return { out, bad: bad.slice(0, 5) }; })()""")
    assert st['bad'] == [], st
    assert all(v >= 50 for v in st['out'].values()), st
    # a külön modul megszűnt
    assert pg.evaluate("typeof window.ficTsOpen") == 'undefined'
    assert pg.locator('#tiTs').count() == 0
    assert 'OVERTAKING' in pg.inner_text('#tiBox')
    pg.select_option('#tiN', '5')
    pg.click('#tiGo')
    pg.wait_for_selector('#tiSvg g.tiac')
    pg.click('#tiSvg g.tiac[data-ac="o"] circle')
    if pg.locator('.tiab button').count():
        pg.locator('.tiab button').first.click()
    pg.wait_for_selector('.tich[data-g=jl] button[data-t=ex]')
    assert pg.locator('.tich[data-g=jl] button').count() == 6
    # egymást követő feladatokban ritkán ugyanaz a jelleg
    rep = pg.evaluate("""(() => { const T = { lvl: 2 }; let prev = '', same = 0; for (let i = 0; i < 200; i++) { const z = window.__tiPick(T, 9500)[0]; const k = z.dir + '|' + (z.ex || '') + '|' + (z.unk ? 'u' : ''); if (k === prev) same++; prev = k;
        const jl = window.__tiJl(z); if (jl.length !== 6 || !jl.some(o => o[0] === 'dir' && o[1] === z.dir) || (z.ex && !jl.some(o => o[0] === 'ex' && o[1] === z.ex))) return -1; } return same; })()""")
    assert 0 <= rep <= 20, rep
    assert pg.locator('.tich[data-g=typ] button[data-v=UNK]').count() == 1
    # helyes válasz megadása a kiegészítővel együtt → 100%
    for i in range(5):
        ti_answer(pg)
        pg.click('#tiChk')
        pg.click('#tiChk')
    pg.wait_for_selector('text=Eredmény: 100%')
    assert not errs


def test_hems_matias_extras(browser):
    pg, errs = open_page(browser)
    reg = pg.evaluate("fetch('ad_reg.json').then(r => r.json())")
    hems = [q for q in reg if q.get('src') == 'hems']
    assert len(hems) >= 30 and all(not q['tel'] for q in hems)
    cs = {q['cs']: q for q in reg if q.get('cs')}
    assert set(cs) == {'MEDIC %d' % i for i in range(1, 8)}
    assert 'MACI' in cs['MEDIC 3']['mat'] and abs(cs['MEDIC 3']['y'] - 46.589) < 0.01
    pg.fill('#q', 'XKKR')
    pg.wait_for_function("document.getElementById('qres').textContent.indexOf('XKKR') >= 0", timeout=10000)
    assert not errs


def test_colleague_feedback_dec08(browser):
    pg, errs = open_page(browser)
    pg.wait_for_function("window.__edu && window.RT", timeout=15000)
    w = pg.evaluate("fetch('water2.json').then(r => r.json()).then(j => j.lakes.some(l => l.n === 'Velencei-tó'))")
    assert w
    hr = pg.evaluate("fetch('hu_roads.json').then(r => r.json()).then(j => j.r.filter(x => x.t !== '1').map(x => x.n))")
    assert 'M1' in hr and 'M0' in hr
    # útvonal: eljárás a tervben
    pg.wait_for_function("document.querySelector('#prcB input')", timeout=15000)
    pg.evaluate("window.__edu.rtLoad('IFR N0120A050 LHPR VAMOG1W VAMOG DCT LHBP', 'da62')")
    pg.wait_for_timeout(500)
    n = pg.evaluate("RT.pts.length"); names = pg.evaluate("RT.pts.map(p => p.nm).join(' ')")
    assert n >= 4 and 'PR201' in names and not any('VAMOG1W' in x for x in pg.evaluate("RT.warn"))
    # koordinációs adatlap gomb csak oktató módban
    pg.wait_for_timeout(1500)
    vis = pg.evaluate("[...document.querySelectorAll('.rtco')].filter(b => b.offsetParent).length")
    assert vis == 0
    # rétegcsoportonkénti Mind be / Mind ki
    assert pg.locator('.lyab').count() >= 3
    assert not errs
    assert vis == 0
    # rétegcsoportonkénti Mind be / Mind ki
    assert pg.locator('.lyab').count() >= 3
    assert not errs


def test_types_beechcraft_and_peers(browser):
    pg, errs = open_page(browser, 'tipusok#BE20')
    pg.wait_for_selector('.card[data-k="BE20"]', timeout=15000)
    for k in ('BE20', 'BE9L', 'B350', 'BE58', 'BE36', 'PC12', 'TBM9', 'P180', 'PA46', 'M20P', 'PC24'):
        assert pg.locator('.card[data-k="%s"]' % k).count() == 1, k
    assert not errs


def touch_page(browser, w, h, traffic=None):
    """Érintéses oldal (telefon/tablet) mock API-val; traffic: az /api/traffic válasza."""
    import json, time
    ctx = browser.b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True, device_scale_factor=1)
    ctx.add_init_script(SKIP_WELCOME)
    pg = ctx.new_page(); errs = []
    pg.set_default_timeout(90000)   # a 3D a tesztgépen szoftveresen, lassan rajzol
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    if traffic is not None:   # az idő mindig friss, különben lassú gépen a mintagép elavul
        pg.route('**/api/traffic*', lambda r: r.fulfill(status=200, body=json.dumps(dict(traffic, now=int(time.time()*1000))), content_type='application/json'))
    pg.goto(BASE); pg.wait_for_function("window.__pm && window.__cf && document.querySelector('#map path')", timeout=20000); pg.wait_for_timeout(1200)
    return ctx, pg, errs


HIT = """s => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); if (r.width < 24 || r.height < 24 || r.left < 0 || r.top < 0 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1) return false; const h = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2); return !!h && (e === h || e.contains(h)); }"""


def test_menu_reachable_in_every_state(browser):
    """A menü telefonon és tableten mindig egy koppintással visszahozható: nagy térkép, teljes képernyő, 3D, álló és fekvő helyzet."""
    # álló telefon, 3D: a menü és az alsó sáv a 3D alatt is ott van
    ctx, pg, errs = touch_page(browser, 390, 844)
    see = lambda *a: [pg.wait_for_function(HIT, arg=x, timeout=20000) for x in a]
    see('#pmTog', '#z3d', '#zaa', '#zin')
    pg.locator('#z3d').tap(); pg.wait_for_selector('#v3 canvas', timeout=60000); pg.wait_for_timeout(600)
    see('#tabs .areas button.area[data-a="0"]', '#q', '#v3x', '#z3d')
    b = pg.locator('#v3').bounding_box()
    assert b['y'] + b['height'] < 480, b
    pg.locator('#pmTog').tap(); pg.wait_for_timeout(500)          # nagyobb 3D, majd vissza a menühöz
    pg.wait_for_function("document.getElementById('v3').offsetHeight > 600", timeout=20000); see('#pmTog')
    assert not pg.is_visible('#q')
    pg.locator('#pmTog').tap(); pg.wait_for_timeout(500)
    see('#q')
    pg.locator('#tabs .areas button.area[data-a="1"]').tap(); pg.wait_for_timeout(300)
    see('#qnav button')
    assert pg.evaluate("!!document.getElementById('v3')")   # a menü használata nem zárja be a 3D-t
    pg.locator('#z3d').tap(); pg.wait_for_timeout(400)
    assert not pg.evaluate("!!document.getElementById('v3')")
    assert not errs, errs
    ctx.close()
    # fekvő telefon: a ☰ a térkép és a 3D fölött is megnyitja a menüt
    ctx, pg, errs = touch_page(browser, 844, 390)
    see = lambda *a: [pg.wait_for_function(HIT, arg=x, timeout=20000) for x in a]
    see('#fab')
    z = pg.locator('#zoomui').bounding_box()
    assert z['width'] <= 80, z                                    # keskeny sáv, nem takarja a térképet
    pg.locator('#fab').tap(); pg.wait_for_timeout(500)
    see('#q')
    pg.evaluate("document.body.classList.remove('menu')"); pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('z3d').click()"); pg.wait_for_selector('#v3 canvas', timeout=60000); pg.wait_for_timeout(600)
    see('#v3tg')
    pg.locator('#v3tg').tap(); pg.wait_for_timeout(500)
    see('#q')
    assert not errs, errs
    ctx.close()
    # álló tablet, teljes képernyő: Menü gomb és alsó sáv
    ctx, pg, errs = touch_page(browser, 820, 1180)
    see = lambda *a: [pg.wait_for_function(HIT, arg=x, timeout=20000) for x in a]
    pg.locator('#zfs').tap(); pg.wait_for_timeout(400)
    see('#zmenu', '#tabs .areas button.area[data-a="3"]')
    pg.locator('#zmenu').tap(); pg.wait_for_timeout(400)
    see('#q')
    assert not pg.evaluate("document.body.classList.contains('mfs')")
    assert not errs, errs
    ctx.close()


def test_layer_sheet_on_long_press(browser):
    """Gyorskapcsoló: koppintás = be/ki, nyomva tartás vagy ⋯ = a benne lévő rétegek választéka (a kapcsoló állapota nem változik)."""
    ctx, pg, errs = touch_page(browser, 390, 844)
    pg.locator('#tabs .areas button.area[data-a="0"]').tap(); pg.wait_for_timeout(400)
    on = lambda: pg.evaluate("Object.keys(window.__cf.st.layers).filter(k => window.__cf.st.layers[k]).sort().join()")
    a = on()
    pg.evaluate("""() => { const b = document.querySelector('#bigL button[data-big=as]'), r = b.getBoundingClientRect(), o = { pointerId:5, pointerType:'touch', isPrimary:true, bubbles:true, cancelable:true, clientX:r.left + 20, clientY:r.top + 30, button:0 };
      window.__lp = () => { b.dispatchEvent(new PointerEvent('pointerup', o)); b.dispatchEvent(new MouseEvent('click', { bubbles:true, cancelable:true, clientX:o.clientX, clientY:o.clientY })); }; b.dispatchEvent(new PointerEvent('pointerdown', o)); }""")
    pg.wait_for_function("document.getElementById('bigS') && document.getElementById('bigS').offsetHeight > 100", timeout=5000)
    pg.evaluate("window.__lp()"); pg.wait_for_timeout(300)
    assert on() == a and pg.is_visible('#bigS')
    r0 = pg.locator('#bigS input[type=checkbox]')
    assert r0.count() >= 8 and pg.inner_text('#bigS').strip().startswith('Légterek')
    assert 'Magyar légterek' in pg.evaluate("document.querySelector('#bigS .k2l').innerText.split('\\n')[0]")
    pg.locator('#bigS input[type=checkbox]').nth(1).evaluate("e => e.click()"); pg.wait_for_timeout(300)
    assert on() != a
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    assert not pg.is_visible('#bigS')
    for k in ['ad', 'nav', 'wx', 'tr', 'bg']:                       # mindegyik csoportnak van választéka
        pg.evaluate("k => document.querySelector('#bigL button[data-bigm=' + k + ']').click()", k); pg.wait_for_timeout(150)
        assert pg.locator('#bigS input[type=checkbox]').count() >= 1, k
        pg.keyboard.press('Escape')
    assert not errs, errs
    ctx.close()


def test_text_size_controls(browser):
    """Szövegméret: az Aa gombbal bárhonnan elérhető, a térkép feliratai nőnek, a beállítás megmarad."""
    ctx, pg, errs = touch_page(browser, 390, 844)
    sz = lambda: pg.evaluate("Math.max(...[...document.querySelectorAll('#map .pml text')].map(t => parseFloat(t.getAttribute('font-size')) * document.getElementById('map').getScreenCTM().a))")
    s0 = sz()
    assert s0 >= 12, s0
    pg.locator('#zaa').tap(); pg.wait_for_selector('#txS', timeout=5000)
    assert pg.locator('#txS input[type=range]').count() == 4
    pg.locator('#txS button[data-ts=txt][data-d="1"]').tap(); pg.locator('#txS button[data-ts=txt][data-d="1"]').tap()
    pg.wait_for_function("s => Math.max(...[...document.querySelectorAll('#map .pml text')].map(t => parseFloat(t.getAttribute('font-size')) * document.getElementById('map').getScreenCTM().a)) > s", arg=s0*1.2, timeout=20000)   # 115% -> 145%
    s1 = sz()
    pg.reload(); pg.wait_for_function("document.querySelector('#map .pml text')", timeout=20000); pg.wait_for_timeout(1200)
    assert abs(sz() - s1) < 0.5
    assert not errs, errs
    ctx.close()


def test_basemap_tiles_label_below_pattern(browser):
    """Alaptérkép-választó: a felirat a minta alatt van, nem takarja ki."""
    ctx, pg, errs = touch_page(browser, 390, 844)
    pg.evaluate("window.__showTabN('map')"); pg.wait_for_timeout(300)
    r = pg.evaluate("""[...document.querySelectorAll('#basePick .bpk button')].map(b => { const i = b.querySelector('.sw').getBoundingClientRect(), t = b.querySelector('span.t').getBoundingClientRect(); return [i.width, i.height, t.top - i.bottom, t.height]; })""")
    assert len(r) >= 6 and all(x[0] > 60 and x[1] >= 40 and x[2] >= -1 and x[3] > 8 for x in r), r
    assert not errs, errs
    ctx.close()


def test_traffic_type_opens_type_page(browser):
    """2D, asztali gép: az élő forgalom adatdobozában a típus a Típussegédlet lapját nyitja; ismeretlen típus sima szöveg."""
    import json, time
    ac = {"id": "abc123", "cs": "WZZ1", "reg": "HA-LYA", "ty": "BCS3", "lat": 47.0, "lon": 18.6, "alt": 9000, "gnd": False, "ag": None, "gs": 0, "trk": 90, "vs": 0, "sq": "", "age": 0, "mil": False, "cat": ""}
    pg = browser.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    mock_api(pg)
    pg.route('**/api/traffic*', lambda r: r.fulfill(status=200, body=json.dumps({"now": int(time.time()*1000), "adsb": [ac], "ogn": [], "src": {"adsb": "FlyItalyADSB", "ogn": "OGN"}, "err": {"adsb": None, "ogn": None}}), content_type='application/json'))
    pg.goto(BASE); pg.wait_for_function("window.__big && window.__trf && document.querySelector('#map path')", timeout=20000); pg.wait_for_timeout(1000)
    pg.evaluate("window.__showTabN('typ')"); pg.wait_for_timeout(300)
    pg.evaluate("window.__big('tr', true); window.__geoView(47.0, 18.6, 8)"); pg.wait_for_function("window.__trf.TR.drawn.length === 1", timeout=15000)
    p = pg.evaluate("(() => { const r = document.querySelector('svg#map').getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2]; })()")   # a gép a nézet közepén van
    pg.mouse.click(p[0], p[1])
    pg.wait_for_selector('#infoPop .tyo', timeout=15000); assert 'A220-300' in pg.inner_text('#infoPop .tyo')
    pg.click('#infoPop .tyo')
    pg.wait_for_function("(() => { const f = document.querySelector('#dw.on iframe.tabfr.on'); return f && f.contentWindow.__typOpen === 'BCS3'; })()", timeout=30000)
    pg.click('#dw .dwx'); pg.wait_for_timeout(300)
    assert not pg.is_visible('#dw') and pg.is_visible('#infoPop')
    assert pg.evaluate("!!window.__tabFr('typ').closest('.tabpane.on')")   # a menüben nyitott Típusok lap visszakerül a helyére
    assert pg.evaluate("['A21N','KODI','K100','ELA7','A332','DC3','XXXX','KA7','ZZZZ','A33F'].map(k => (window.__tyFor(k) || {}).k || null)") == ['A21N', 'K100', 'K100', 'EL10', 'A332', 'DC3', None, None, None, None]
    assert not errs, errs
    pg.close()


def test_3d_tap_shows_info(browser):
    """3D: a koppintás kis címkét ad (légtér, repülő), a teljes adatlap csak a címkére nyílik; máshová koppintva eltűnik."""
    ac = {"id": "abc123", "cs": "WZZ1", "reg": "HA-LYA", "ty": "A21N", "lat": 46.9, "lon": 17.6, "alt": 9000, "gnd": False, "ag": None, "gs": 250, "trk": 90, "vs": 0, "sq": "", "age": 0, "mil": False, "cat": ""}
    d = {"adsb": [ac], "ogn": [], "src": {"adsb": "FlyItalyADSB", "ogn": "OGN"}, "err": {"adsb": None, "ogn": None}}
    ctx, pg, errs = touch_page(browser, 390, 844, d)
    pg.evaluate("window.__big('tr', true)"); pg.wait_for_function("window.__trf.all().length === 1", timeout=15000)
    pg.locator('#z3d').tap(); pg.wait_for_selector('#v3 canvas', timeout=60000); pg.wait_for_function("window.__v3hits && window.__v3hits().ac.length === 1", timeout=60000)
    assert not pg.is_visible('#v3i')
    o = pg.locator('#v3').bounding_box()
    q = pg.wait_for_function("window.__v3hits().ac[0]", timeout=60000).json_value()
    # a kis címke 9 s után magától eltűnik, ezért lassú gépen az olvasás és a megnyitás egy lépésben megy
    pg.evaluate("window.__ct = null; window.__ctI = setInterval(() => { const c = document.getElementById('v3i'); if (!c || !c.classList.contains('on')) return; clearInterval(window.__ctI); window.__ct = [c.innerText, c.offsetHeight]; c.querySelector('button').click(); }, 50)")
    pg.touchscreen.tap(o['x'] + q['x'], o['y'] + q['y'])
    t = pg.wait_for_function("window.__ct", timeout=20000).json_value()
    assert 'WZZ1' in t[0] and 40 <= t[1] < 130, t
    pg.wait_for_timeout(300)
    t = pg.inner_text('#v3i')
    assert 'HA-LYA' in t and pg.evaluate("document.getElementById('v3i').classList.contains('full')"), t
    b = pg.locator('#v3i').bounding_box()
    # a típusra koppintva a típus oldala a 3D nézet fölött nyílik, bezárás után minden a helyén van
    pg.wait_for_selector('#v3i .tyo', timeout=20000); pg.locator('#v3i .tyo').tap()
    pg.wait_for_function("(() => { const f = document.querySelector('#dw.on iframe.tabfr.on'); return f && f.contentWindow.__typOpen === 'A21N'; })()", timeout=30000)
    pg.locator('#dw .dwx').tap(); pg.wait_for_timeout(300)
    assert not pg.is_visible('#dw') and pg.is_visible('#v3 canvas') and pg.is_visible('#v3i .tyo')
    assert b['y'] >= o['y'] + o['height'] - 2 and b['y'] + b['height'] <= 845, b   # a 3D alatt nyílik, nem takarja ki a gépet
    pg.locator('#v3i [data-x]').tap(); pg.wait_for_function("!document.querySelector('#v3i.on')", timeout=20000)
    # légtér: név és függőleges határok
    pg.touchscreen.tap(o['x'] + o['width']*0.5, o['y'] + o['height']*0.43)
    t = pg.wait_for_function("(document.querySelector('#v3i.on') || {}).innerText", timeout=20000).json_value()
    assert 'TMA' in t and ('FL' in t or 'ft' in t or '–' in t), t
    # katonai légtérnél az A/B a légtér része, nem légtérosztály
    q = pg.evaluate("[...document.querySelectorAll('#v3i')].length && window.__v3as('KECSKEMET MTMA 1')")
    assert q == ['A rész · 2000–7500', 'B rész · 7500–FL125'], q
    # forgatás közben nem ugrik fel semmi, és üres helyre koppintva eltűnik
    pg.touchscreen.tap(o['x'] + 12, o['y'] + 60); pg.wait_for_function("!document.querySelector('#v3i.on')", timeout=20000)
    assert not errs, errs
    ctx.close()


def test_data_window_on_touch(browser):
    """Tableten és telefonon a Repterek, Frekvenciák, Lajstrom és Típusok külön, bezárható ablakban nyílik; minden menügombon van piktogram."""
    for w, h in [(820, 1180), (1180, 820), (390, 844)]:
        ctx, pg, errs = touch_page(browser, w, h)
        pg.evaluate("window.__menuShow()"); pg.wait_for_timeout(300)
        assert pg.evaluate("[...document.querySelectorAll('#qnav button, #tabs .areas button')].every(b => b.querySelector('svg') && b.textContent.trim())")
        pane = lambda: pg.evaluate("(document.querySelector('.tabpane.on') || { dataset:{} }).dataset.i || ''")
        p0, m0 = pane(), pg.evaluate("document.getElementById('sheet').getBoundingClientRect().width")
        pg.locator('#qnav button[data-qn=ap]').tap()
        pg.wait_for_function("(() => { const f = document.querySelector('#dw.on iframe.on'); return f && f.contentDocument && f.contentDocument.querySelector('.card'); })()", timeout=30000)
        b = pg.locator('#dw iframe.on').bounding_box()
        assert b['width'] >= min(w - 40, 1180) and b['height'] >= h - 110, (w, b)   # az ablak kitölti a képernyőt
        assert pane() == p0 and abs(pg.evaluate("document.getElementById('sheet').getBoundingClientRect().width") - m0) < 1   # a menü és a térkép a helyén marad
        for k, f in [('freq', 'frekvenciak'), ('lj', 'lajstrom'), ('typ', 'tipusok')]:       # váltás az ablakon belül; semmi nem lóg ki oldalra
            pg.locator(f'#dw nav button[data-dw={k}]').tap()
            pg.wait_for_function("(f => { const e = document.querySelector('#dw iframe.on'); return e.getAttribute('src') === f && e.contentDocument && e.contentDocument.querySelector('header h1') && e.contentDocument.querySelector('td, .card'); })('" + f + "')", timeout=30000)
            pg.wait_for_timeout(300)
            assert pg.evaluate("(d => d.scrollWidth - d.clientWidth)(document.querySelector('#dw iframe.on').contentDocument.documentElement)") <= 1, (w, k)
        x = pg.locator('#dw .dwx'); xb = x.bounding_box()
        assert xb['width'] >= 40 and xb['x'] + xb['width'] <= w
        x.tap(); pg.wait_for_timeout(200)
        assert not pg.is_visible('#dw') and pane() == p0
        pg.locator('#tabs .areas button.area[data-a="1"]').tap(); pg.wait_for_timeout(300)     # az Adatok a Szektort nyitja, nem az ablakot
        assert not pg.is_visible('#dw') and pg.is_visible('#secHost')
        assert not errs, errs
        ctx.close()


def test_data_window_links_and_start(browser):
    """Keresésből és a frekvencialistából is az ablakban nyílik az adatlap; indításkor nem ugrik fel; PC-n marad a menübe ágyazott lista."""
    ctx, pg, errs = touch_page(browser, 820, 1180)
    pg.evaluate("window.__showTabN('freq')")
    pg.wait_for_function("(() => { const f = document.querySelector('#dw.on iframe.on'); return f && f.contentDocument && f.contentDocument.querySelector('a[href=\"repterek#LHBP\"]'); })()", timeout=30000)
    pg.evaluate("document.querySelector('#dw iframe.on').contentDocument.querySelector('a[href=\"repterek#LHBP\"]').click()")
    pg.wait_for_function("(() => { const f = document.querySelector('#dw iframe.on'), d = f && f.contentDocument && f.contentDocument.querySelector('dialog[open]'); return d && d.innerText.includes('LHBP') && document.querySelector('#dw nav .on').dataset.dw === 'ap'; })()", timeout=30000)
    pg.evaluate("document.querySelector('#dw iframe.on').contentDocument.querySelector('dialog[open]').close()")
    pg.locator('#dw .dwx').tap()
    pg.evaluate("localStorage.setItem('ficTab', 'ap'); localStorage.setItem('ficAreaT1', 'typ')"); pg.reload(); pg.wait_for_selector('#qnav button'); pg.wait_for_timeout(1500)
    assert not pg.is_visible('#dw')
    assert not errs, errs
    ctx.close()
    pg, errs = open_page(browser)
    pg.click('#qnav button[data-qn=typ]'); pg.wait_for_selector('.tabpane.on iframe.tabfr[src=tipusok]')
    assert pg.locator('#dw.on').count() == 0
    assert not errs, errs


def test_weather_switch_always_shows_radar(browser):
    """Az Időjárás gomb bekapcsolásakor a radarkép mindig bekapcsol, akkor is, ha legutóbb külön ki volt kapcsolva."""
    ctx, pg, errs = touch_page(browser, 820, 1180)
    pg.locator('#tabs .areas button.area[data-a="0"]').tap(); pg.wait_for_selector('#bigL button[data-big=wx]')
    lay = lambda: pg.evaluate("['wxRad','wxCat','wxWind','wxTxt','wxCld3'].filter(k => window.__cf.st.layers[k])")
    b = pg.locator('#bigL button[data-big=wx]')
    assert lay() == []
    b.tap(); pg.wait_for_timeout(300)
    assert lay() == ['wxRad', 'wxCat', 'wxWind']
    pg.evaluate("document.querySelector('#bigL button[data-bigm=wx]').click()"); pg.locator('#bigS input[data-k=wxRad]').evaluate("e => e.click()"); pg.keyboard.press('Escape')
    assert lay() == ['wxCat', 'wxWind']      # külön kikapcsolható
    b.tap(); pg.wait_for_timeout(200); assert lay() == []
    b.tap(); pg.wait_for_timeout(200); assert lay() == ['wxRad', 'wxCat', 'wxWind']   # a gombbal együtt mindig visszajön
    assert not errs, errs
    ctx.close()


def test_deep_zoom_big_units_geometry(browser):
    """Safari: mély nagyításnál a rajz nagyobb egységben áll (BU): a helyek, a koppintás és a visszaállás ugyanaz, mint az eredeti egységgel"""
    KX = 0.6794413042615165; out = {}
    for big in ('0', '1'):
        cx = getattr(browser, 'b', browser).new_context(viewport={'width': 1200, 'height': 860}); cx.add_init_script("try { localStorage.setItem('ficBigU', '%s'); localStorage.setItem('ficNotice', JSON.stringify('2026-12')); localStorage.setItem('ficRole', JSON.stringify('fic')); } catch(e) {}" % big)
        pg = cx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(BASE); pg.wait_for_function("window.__cf && window.__curView && document.querySelectorAll('#map text').length > 50"); pg.wait_for_timeout(500)
        out[big] = []
        for lon, lat, w in ((19.2611, 47.4392, 2.0), (20.0908, 46.2469, .03), (19.2611, 47.4392, .004)):
            r = pg.evaluate("""([x, y, w]) => { const m = document.getElementById('map'), b = m.getBoundingClientRect(), r = b.height/b.width; window.__setView([x-w/2, y-w*r/2, w, w*r]);
              return new Promise(R => setTimeout(() => { const p = m.createSVGPoint(); p.x = b.left + b.width/2; p.y = b.top + b.height/2; const q = p.matrixTransform(m.getScreenCTM().inverse());
                R({ S: window.__bu.S, q: [q.x, q.y], e: [...m.querySelectorAll('text, path, rect, circle, line, polygon, svg')].filter(e => !e.closest('defs')).map(e => { const c = e.getBoundingClientRect(); return [e.localName, c.left, c.top, c.width, c.height]; }) }); }, 900)); }""", [lon*KX, 49.9-lat, w])
            assert r['S'] == (65536 if big == '1' else 1) and abs(r['q'][0] - lon*KX) < 1e-4 and abs(r['q'][1] - (49.9-lat)) < 1e-4, r['q']
            out[big].append(r['e'])
        pg.evaluate("window.__setView([9.0366, 0, 8.289, 5.6])"); pg.wait_for_timeout(500)
        assert pg.evaluate("window.__bu.S === 1 && document.querySelectorAll('#map [transform*=\"65536\"]').length === 0")
        assert not errs, errs; cx.close()
    for a, b in zip(out['0'], out['1']):
        assert len(a) == len(b) > 100
        near = [(p, q) for p, q in zip(a, b) if p[1] < 1200 and p[1] + p[3] > 0 and p[2] < 860 and p[2] + p[4] > 0 and max(p[3], p[4]) < 5000]
        bad = [(p, q) for p, q in near if p[0] != q[0] or max(abs(p[i]-q[i]) for i in range(1, 5)) > 2]
        assert len(near) > 2 and not bad, bad[:3]


def test_webkit_deep_zoom_not_torn(browser):
    """A Safari motorja (WebKit) mély nagyításnál is a teljes képet rajzolja ki: képe egyezik a Chrome képével (korábban téglalapokban szétesett vagy eltűnt)"""
    import io
    from PIL import Image, ImageChops
    from playwright.sync_api import Error
    B = getattr(browser, 'b', browser)
    try: wk = B._pw.webkit.launch()
    except Error as e: pytest.skip('nincs WebKit ezen a gépen: ' + str(e)[:80])
    buf = io.BytesIO(); im0 = Image.new('RGB', (512, 512), (150, 190, 220)); im0.paste((90, 120, 150), (40, 40, 240, 180)); im0.save(buf, 'PNG'); views = ((20.0908, 46.2469, .3), (18.98, 47.45, .02), (20.0908, 46.2469, .004)); shots = []
    try:
        for br in (B, wk):
            pg = br.new_page(viewport={'width': 1200, 'height': 860}); pg.add_init_script("try { localStorage.setItem('ficNotice', JSON.stringify('2026-12')); localStorage.setItem('ficRole', JSON.stringify('fic')); } catch(e) {}")
            pg.route(re.compile(r'arcgisonline|openstreetmap|opentopomap'), lambda r: r.abort())
            pg.route(re.compile(r'newaydata'), lambda r: r.fulfill(status=200, content_type='image/png', body=buf.getvalue()))
            pg.goto(BASE); pg.wait_for_function("window.__cf && window.__curView && document.querySelectorAll('#map text').length > 50")
            pg.evaluate("window.__cf.st.base = ''; window.__cf.st.layers.ofm = true"); L = []
            for lon, lat, w in views:
                pg.evaluate("([x, y, w]) => { const b = document.getElementById('map').getBoundingClientRect(), r = b.height/b.width; window.__setView([x-w/2, y-w*r/2, w, w*r]); }", [lon*0.6794413, 49.9-lat, w]); pg.wait_for_timeout(1200)
                L.append(Image.open(io.BytesIO(pg.screenshot(clip=pg.locator('#map').bounding_box(), timeout=60000))).convert('RGB').resize((300, 200)))
            shots.append(L)
        for i, (a, b) in enumerate(zip(*shots)):
            d = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 60 else 0); bad = d.histogram()[255]/60000
            assert bad < 0.03, (views[i], round(bad, 4))
    finally: wk.close()


def commons_mock(pg):
    """A Wikimedia Commons keresőjének helyettesítése: minden kifejezésre több kép, köztük nem fotó és más típus képe is"""
    import json
    from urllib.parse import urlparse, parse_qs
    def api(r):
        q = parse_qs(urlparse(r.request.url).query); m = re.search(r'intitle:"([^"]+)"', q.get('gsrsearch', [''])[0]); ph = m.group(1) if m else 'x'; P = {}
        for i, t in enumerate([t[5:] for t in reversed(q['titles'][0].split('|'))] if 'titles' in q else [ph + ' in flight 1.jpg', ph + ' in flight 1 (cropped).jpg', ph + ' landing 2.jpg', ph + ' logo.jpg', ph + ' and F-16 Fighting Falcon formation.jpg', ph + ' parked 3.jpg', 'Something else.jpg', ph + ' crash site.jpg']):
            P[str(i)] = {'title': 'File:' + t, 'index': i, 'imageinfo': [{'url': 'https://upload.wikimedia.org/' + t, 'thumburl': 'https://upload.wikimedia.org/960px-' + t, 'width': 2000, 'height': 1300, 'mime': 'image/jpeg', 'descriptionurl': 'https://commons.wikimedia.org/wiki/File:' + t.replace(' ', '_'), 'extmetadata': {'Artist': {'value': '<b>Teszt Elek</b>'}, 'LicenseShortName': {'value': 'CC BY-SA 4.0'}}}]}
        r.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin': '*'}, body=json.dumps({'query': {'pages': P}}))
    pg.route(re.compile(r'wikipedia\.org|upload\.wikimedia'), lambda r: r.fulfill(status=404, body=''))
    pg.route(re.compile(r'commons\.wikimedia\.org/w/api'), api)


def test_type_visibility_wording(browser):
    """A kilátás leírása a pilótafülkéhez igazodik: vadászgépnél, utasszállítónál nem a szárnyelrendezésből következtet"""
    pg, errs = open_page(browser, 'tipusok')
    V = pg.evaluate("__typ.T.map(x => ({k: x.k, d: x.d || '', m: x.mtow || 0, mil: x.mil, c: x.c, v: __typ.vis(x)}))")
    assert not [x['k'] for x in V if not x['v'] and x['k'] != 'ULAC']
    big = [x['k'] for x in V if (x['d'][2:3] == 'J' or x['m'] > 5700) and 'kisgép' in x['v']]
    assert big == [], big
    f = {x['k']: x['v'] for x in V}
    for k in ('F15', 'F16', 'SGCD', 'EUFI', 'SU27', 'F22'):
        assert 'Buborékkabin' in f[k], (k, f[k])
    assert 'Nincs pilóta' in f['Q9'] and 'Zárt pilótafülke' in f['A33F'] and 'lefelé jó' in f['C172'] and 'Vitorlázó' in f['GOBE']
    assert not errs, errs


def test_type_gallery_no_duplicates(browser):
    """Gépenként több kép, de egy kép csak egyszer és csak egy típusnál; a logó, a roncs és a más típust mutató kép kimarad"""
    pg, errs = open_page(browser, 'tipusok'); commons_mock(pg); pg.evaluate("localStorage.removeItem('typGal')"); pg.reload(); pg.wait_for_selector('.card')
    R = pg.evaluate("""(async () => { const o = {}; for (const k of ['A33F', 'A332', 'A333', 'F15', 'F15X', 'F16', 'SU26', 'SU29', 'LI2', 'DC3', 'B738', 'B38M', 'C172', 'ME09', 'FW90', 'ME62', 'GOBE']) o[k] = (await __typ.gal(__typ.BY[k])).map(r => r.f); return o; })()""")
    allf = [f.replace(' (cropped)', '') for v in R.values() for f in v]
    assert len(allf) == len(set(allf)), sorted(f for f in set(allf) if allf.count(f) > 1)
    for k, v in R.items():
        assert 2 <= len(v) <= 8, (k, v)
        assert not [f for f in v if 'logo' in f or 'crash' in f or 'Something' in f or (k != 'F16' and 'F-16' in f)], (k, v)
    # az A330-200F főképe a Hungary-festésű HA-LHU, a kiválasztott képek a megadott sorrendben elöl
    pin = pg.evaluate("TYX.L.A33F"); assert 'Hungary Air Cargo, HA-LHU' in pin[0] and R['A33F'][:len(pin)] == pin and len(R['A33F']) > len(pin)
    # a korábban elmentett, régi sorrendű galéria nem marad érvényben
    pg.evaluate("(() => { const g = JSON.parse(localStorage.typGal); g.g.A33F = {t: Date.now(), a: g.g.A33F.a.slice().reverse()}; localStorage.typGal = JSON.stringify(g); })()"); pg.reload(); pg.wait_for_selector('.card')
    assert pg.evaluate("__typ.gal(__typ.BY.A33F).then(a => a[0].f)") == pin[0]
    # adatlap: nagy kép, léptetés, bélyegképek, szerző és licenc
    pg.evaluate("location.hash = ''"); pg.fill('#q', 'HA-LHU A330-200F'.split()[1]); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(200)
    pg.click('.card[data-k="A33F"]'); pg.wait_for_selector('#ddt button')
    assert pg.locator('#ddt button').count() == len(R['A33F']) and pg.inner_text('#ddp .gc').startswith('1 / ')
    pg.click('#ddp .gb.n'); assert pg.inner_text('#ddp .gc').startswith('2 / ')
    assert 'WW apukája repüli.' in pg.inner_text('#dd .fct') and 'undefined' not in pg.inner_text('#dd')
    assert 'Teszt Elek' in pg.inner_text('#ddcap') and 'CC BY-SA' in pg.inner_text('#ddcap')
    assert [e for e in errs if 'Failed' not in e] == [], errs


def test_sector_altitude_slider(browser):
    pg, errs = open_page(browser, 'index')
    pg.evaluate("window.__showTabN('sec')"); pg.wait_for_selector('#sxS', timeout=10000)
    assert pg.evaluate("(() => { const s = document.getElementById('sxS'); return [s.min, s.max, s.step, s.value]; })()") == ['500', '10000', '500', '2000']
    put = lambda id, v, ev='input': pg.evaluate("([i, v, e]) => { const x = document.getElementById(i); x.value = v; x.dispatchEvent(new Event(e)); }", [id, v, ev])
    val = lambda: (pg.input_value('#sxA'), pg.input_value('#sxU'), pg.input_value('#sxS'))
    put('sxP', 'KEKED', 'change')
    put('sxS', '3000'); assert val() == ('3000', 'ft', '3000') and '3000 ft' in pg.inner_text('#sxO')
    put('sxS', '9500'); assert val()[0] == '9500' and '9500 ft' in pg.inner_text('#sxO')
    put('sxA', '3200'); assert val()[0] == '3200' and '3200 ft' in pg.inner_text('#sxO') and val()[2] in ('3000', '3500')   # a beírt érték nem kerekedik
    put('sxS', '9500'); put('sxU', 'FL', 'change'); assert val() == ('95', 'FL', '9500')
    put('sxS', '8000'); assert val()[0] == '80' and 'FL080' in pg.inner_text('#sxO')
    put('sxU', 'ft', 'change'); assert val() == ('8000', 'ft', '8000')
    pg.focus('#sxS'); pg.keyboard.press('ArrowRight'); assert val()[0] == '8500'
    assert not errs, errs


def test_touch_inputs_do_not_trigger_ios_zoom(browser):
    # az iPhone a 16 px-nél kisebb betűjű mezőre koppintva ránagyít az egész lapra
    ctx = getattr(browser, 'b', browser).new_context(viewport={'width': 440, 'height': 956}, has_touch=True, is_mobile=True)
    base = open_page(browser, 'index')[0].url.rsplit('/', 1)[0]
    for name in ('index', 'tipusok', 'repterek', 'lajstrom', 'frekvenciak'):
        pg = ctx.new_page(); pg.goto(base + '/' + name + '.html', wait_until='domcontentloaded'); pg.wait_for_timeout(2500)
        small = pg.evaluate("[...document.querySelectorAll('input,select,textarea')].filter(e => !/checkbox|radio|range|button|file/.test(e.type) && parseFloat(getComputedStyle(e).fontSize) < 16).map(e => e.id || e.outerHTML.slice(0, 60))")
        assert not small, (name, small)
        assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        pg.close()
    ctx.close()


def test_type_speed_order_and_labels(browser):
    # valós sorrend: a legnagyobb sebesség szerint a vadászgépek elöl, az F-117 a szuperszonikus gépek mögött
    pg, errs = open_page(browser, 'tipusok')
    val = lambda: pg.evaluate("Object.fromEntries(__typ.T.map(x => [x.k, [x.mx, x.vm, x.tas || 0, x.roc || 0, x.rocN || '']]))")
    v = val()
    order = lambda so: (pg.select_option('#so', so), pg.wait_for_timeout(300), pg.evaluate("[...document.querySelectorAll('.card')].map(c => c.dataset.k)"))[2]
    mx = order('mx')
    assert mx[0] == 'SR71' and mx.index('F15') < mx.index('F16') < mx.index('SGCD') < mx.index('F117') < mx.index('B744'), mx[:40]
    assert [v[k][0] for k in mx if v[k][0]] == sorted((x[0] for x in v.values() if x[0]), reverse=True)
    assert 'max. 1434 kt (M2,5)' in pg.inner_text('.card[data-k="F15"] .pf') and 'utazó 490 kt' in pg.inner_text('.card[data-k="B744"] .pf')
    ta = order('tas')
    assert ta[0] == 'CONC' and ta.index('F15') < ta.index('B744') and ta.index('F117') > 200, ta[:20]
    # az ATC-tervezési érték nem kerülhet a vadászgépekhez, és az utazósebesség nem lehet nagyobb a legnagyobbnál
    bad = pg.evaluate("__typ.T.filter(x => (x.vm && x.tas > x.vm) || (x.vmx && !x.vm) || (x.mil === 1 && /7340/.test(x.rocN || ''))).map(x => x.k)")
    assert not bad, bad
    assert min(v[k][3] for k in ('F15', 'F15X', 'F16', 'SGCD', 'EUFI', 'F18H', 'MG29', 'RFAL', 'SU27')) >= 50000
    # feliratok: maximális magasság; LE = motorteljesítmény, kN = tolóerő
    assert 'Plafon' not in pg.content() and 'Maximális magasság' in pg.inner_text('#so')
    e = lambda k: pg.evaluate("k => __typ.engR(__typ.BY[k]).map(q => q[0])", k)
    assert e('F15') == ['Hajtómű', 'Tolóerő'] and e('C152') == ['Motor', 'Motorteljesítmény'] and e('AT72')[0] == 'Hajtómű'
    pg.evaluate("__typ.open('F15')"); pg.wait_for_timeout(300)
    t = pg.inner_text('#ddb')
    assert 'Tolóerő' in t and 'Maximális magasság' in t and 'Legnagyobb sebesség' in t and '1434 kt' in t
    # telefonon az összehasonlítás oszlopdiagramja a táblázat alatt van, és nem lóg ki
    pg.click('#dd [data-x]'); pg.set_viewport_size({'width': 390, 'height': 844})
    pg.evaluate("__typ.tog('F15', true); __typ.tog('F117', true); __typ.openC()"); pg.wait_for_timeout(300)
    r = pg.evaluate("(() => { const a = document.querySelector('#dcb .ct').getBoundingClientRect(), b = document.querySelector('#dcb .bar').getBoundingClientRect(); return [a.bottom, b.top, b.right, document.getElementById('dc').getBoundingClientRect().right]; })()")
    assert r[1] >= r[0] and r[2] <= r[3], r
    assert not errs, errs


def test_type_speeds_prices_facts(browser):
    """Fel- és leszállási sebességek, vételár és érdekességek forrással; vitorlázó és műrepülő szűrő; teljes ICAO-jegyzék a keresőben; telefonon nem lóg ki"""
    pg, errs = open_page(browser, 'tipusok')
    def sheet(k):
        pg.evaluate("k => document.querySelector('.card[data-k=\"' + k + '\"]').click()", k); pg.wait_for_timeout(250); t = pg.inner_text('#dd')
        L = pg.evaluate("[...document.querySelectorAll('#dd .fct a')].map(a => a.href)"); pg.click('#dd [data-x]'); return t, L
    t, _ = sheet('A320'); assert 'V2' in t and '145 kt' in t and 'Megközelítési sebesség' in t and 'SKYbrary' in t and 'Megközelítési kategória' in t and 'millió USD' in t
    t, _ = sheet('C172'); assert 'Vy' in t and 'Vx' in t and '74 kt' in t
    t, L = sheet('ME09'); assert 'Érdekességek' in t and 'Hartmann' in t and 'győri' in t and L and all(u.startswith('http') for u in L)
    # hazai gépek a saját ICAO-jelölőjükkel, lajstromjelekkel
    for k, d, reg in (('AFOX', 'AFOX/L', 'HA-ELB'), ('FUSI', 'FUSI/L', 'HA-XCP'), ('MT', 'MT/L', 'HA-GZB'), ('PISI', 'PISI/L', 'HA-TAM'), ('SG92', 'SG92/L', 'HA-YDH')):
        t, _ = sheet(k); assert d in t and reg in t, k
    t, _ = sheet('GERL'); assert 'ZZZZ' in t and 'HA-AAE' in t and '12 258 km' in t.replace('\u00a0', ' ') and '300 kt és fölötte' not in t
    n = pg.evaluate("fetch('lj.json').then(r => r.json()).then(L => [L.length, __typ.T.reduce((s, x) => s + x.regs.length + (x.alt || []).reduce((q, a) => q + a.n, 0), 0)])"); assert n[0] - n[1] <= 25, n
    # ha csak a max. sebesség ismert, a sebességjel ahhoz igazodik (nem lesz minden ilyen gép „különösen gyors”)
    m = pg.evaluate("Object.fromEntries(['PZ04', 'SU31', 'F16', 'MG25'].map(k => { const c = document.querySelector('.card[data-k=\"' + k + '\"] .pf dd'); return [k, c.title]; }))")
    assert '2/5' in m['PZ04'] and '3/5' in m['SU31'] and 'csak a max. sebesség ismert' in m['SU31'] and '5/5' in m['F16'] and '5/5' in m['MG25'], m
    # minden kiegészítő adat létező típushoz tartozik, és minden ár, érdekesség érvényes forrásra mutat
    bad = pg.evaluate("[...Object.entries(TYX.F).flatMap(([k, L]) => L.filter(q => !__typ.BY[k] || !'rwh'.includes(q[0]) || (q.length > 2 && !TYX.FS[q[2]])).map(() => k)), ...Object.entries(TYX.P).filter(([k, v]) => !__typ.BY[k] || !TYX.PS[v[2]]).map(x => x[0]), ...Object.keys(TYX.G).filter(k => !__typ.BY[k])]")
    assert bad == [], bad
    t, _ = sheet('PC24'); assert '440 kt' in t and '3960 ft/min' in t and 'Wikipedia' in t and '12,2 millió USD' in t.replace('\u00a0', ' ')
    t, _ = sheet('GOBE'); assert 'GLID' in t and 'GLID/L' not in t and 'siklószám' in t.lower() and 'TYP/' in t
    t, _ = sheet('LI2'); assert 'DC3/M' in t and 'HA-LIX' in t
    for sel, need in (('gli', {'GOBE', 'PIRT', 'BLAN'}), ('aer', {'SU26', 'E300', 'YK55', 'Z50', 'YK52'})):
        pg.click(f'#fl button[data-c="{sel}"]'); pg.wait_for_timeout(200)
        ks = set(pg.evaluate("[...document.querySelectorAll('.card')].map(c => c.dataset.k)")); assert need <= ks and 'A320' not in ks, need - ks
    pg.click('#fl button[data-c="all"]')
    pg.fill('#q', 'maule'); pg.dispatch_event('#q', 'input'); pg.wait_for_selector('#d86 .d8 div')
    assert 'M4/L' in pg.inner_text('#d86') and 'Doc 8643' in pg.inner_text('#d86')
    pg.fill('#q', ''); pg.dispatch_event('#q', 'input'); pg.wait_for_timeout(200); assert pg.locator('#d86 .d8').count() == 0
    # összehasonlítás új sorai
    pg.evaluate("__typ.tog('A320', true); __typ.tog('C172', true); __typ.openC()"); pg.wait_for_timeout(200)
    t = pg.inner_text('#dcb'); assert 'Megközelítés' in t and 'Vételár' in t and 'Első repülés' in t
    pg.evaluate("document.getElementById('dc').close()")
    # telefon, képekkel együtt
    commons_mock(pg); pg.set_viewport_size({'width': 360, 'height': 740}); pg.wait_for_timeout(200)
    for k in ('A33F', 'ME09', 'GOBE', 'SGCD'):
        pg.evaluate("k => document.querySelector('.card[data-k=\"' + k + '\"]').click()", k); pg.wait_for_selector('#ddt button')
        w = pg.evaluate("(() => { const b = document.getElementById('ddb'); return [b.scrollWidth - b.clientWidth, document.documentElement.scrollWidth - innerWidth]; })()"); assert max(w) <= 1, (k, w)
        pg.click('#dd [data-x]')
    assert not errs, errs


def test_deep_zoom_symbols_stay_small(browser):
    """Mély nagyításnál a pont- és reptérjelek nem nőnek a térkép fölé, a felirat a jel mellett marad"""
    pg, errs = open_page(browser)
    pg.evaluate("(() => { const s = window.__cf.st; s.layers.adf = s.layers.mark = s.layers.apt = s.layers.aptT = true; s.base = ''; })()")
    for w in (.25, .03, .006):
        r = pg.evaluate("""w => { const m = document.getElementById('map'), b = m.getBoundingClientRect(), r = b.height/b.width, x = 20.0908*0.6794413, y = 49.9 - 46.2469; window.__setView([x-w/2, y-w*r/2, w, w*r]);
          return new Promise(R => setTimeout(() => { const g = [...m.querySelectorAll('g.adf')].filter(g => /LHUD/.test(g.textContent))[0], q = g.querySelector('rect').getBoundingClientRect(), t = g.querySelector('text');
            R([q.width, t ? t.getBoundingClientRect().left - q.right : 0, Math.max(0, ...[...m.querySelectorAll('g.adf rect')].map(e => e.getBoundingClientRect().width))]); }, 500)); }""", w)
        assert 4 < r[0] < 45 and r[2] < 45 and -5 < r[1] < 60, (w, r)
    assert not errs, errs
