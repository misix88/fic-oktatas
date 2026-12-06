from playwright.sync_api import sync_playwright
URL='http://localhost:8790/fic-99b916ca/'
errs=[]; res=[]
def ok(c,m): res.append((bool(c),m)); print('ok  ' if c else 'FAIL',m)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    def mk():
        c=b.new_context(viewport={'width':1400,'height':900}); c.add_init_script("window.__si=window.setInterval;window.setInterval=(f,t)=>window.__si(f,t===45000?600:t)")
        pg=c.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.route('**/elevation-tiles-prod/**',lambda r:r.abort()); pg.on('dialog',lambda d:(res.append((True,'dialog: '+d.message[:60].replace('\n',' '))),print('    dialog:',d.message[:70].replace('\n',' ')),d.accept()))
        pg.goto(URL); pg.wait_for_timeout(4000); pg.click('#tabs button[data-i="1"]'); return pg
    A=mk(); B=mk()
    vis=lambda pg: pg.evaluate("(()=>{const d=document.querySelector('details.sec[data-k=\"Közös mentés\"]');return !!d&&getComputedStyle(d).display!=='none'&&d.offsetHeight>0})()")
    ok(vis(A) and vis(B),'Közös mentés blokk látszik mindkét kliensnél')
    ok('#0' in A.inner_text('#cfSt'),'A: kezdő állapot #0 -> '+A.inner_text('#cfSt')[:60])
    A.evaluate("__cf.st.edits['TEST']=[[],['a1']]; __cf.save()")
    ok('●' in A.inner_text('#cfSave') and 'nem mentett' in A.inner_text('#cfSt').lower(),'A: módosítás után dirty jelző')
    A.fill('#cfBy','Anna'); A.fill('#cfNote','első teszt'); A.click('#cfSave'); A.wait_for_timeout(800)
    ok('#1' in A.inner_text('#cfSt') and '●' not in A.inner_text('#cfSave'),'A: mentés után rev #1, nincs dirty -> '+A.inner_text('#cfSt')[:70])
    B.wait_for_timeout(1500)
    ok(B.evaluate("JSON.stringify(__cf.st.edits.TEST)")=='[[],["a1"]]','B: poll átvette A mentését automatikusan')
    ok('#1' in B.inner_text('#cfSt'),'B: státusz #1')
    B.evaluate("__cf.st.edits['TEST'][1][1]='b2'; __cf.save()"); B.fill('#cfBy','Béla'); B.click('#cfSave'); B.wait_for_timeout(800)
    ok('#2' in B.inner_text('#cfSt'),'B: mentés #2')
    # A szerkeszt a #1 alapján még poll előtt -> dirty, konfliktus
    A.evaluate("window.__cf.CF.rev=1; window.__cf.st.edits['TEST']=[[],['a1','A-felulir']]; __cf.save()")
    A.click('#cfSave'); A.wait_for_timeout(1200)
    ok('#3' in A.inner_text('#cfSt'),'A: konfliktus után felülírással #3 -> '+A.inner_text('#cfSt')[:60])
    h=A.text_content('#cfHist'); ok('#3' in h and '#2' in h and '#1' in h and 'Anna' in h and 'Béla' in h,'Előzmények: 3 verzió, nevek -> '+h.replace('\n',' | ')[:120])
    # vissza a #1-re
    A.evaluate("[...document.querySelectorAll('#cfHist button')].pop().click()"); A.wait_for_timeout(800)
    ok(A.evaluate("JSON.stringify(__cf.st.edits.TEST)")=='[[],["a1"]]' and '●' in A.inner_text('#cfSave'),'A: #1 betöltve szerkesztésre, dirty')
    A.reload(); A.wait_for_timeout(4000); A.click('#tabs button[data-i="1"]')
    ok('●' in A.inner_text('#cfSave') and A.evaluate("JSON.stringify(__cf.st.edits.TEST)")=='[[],["a1"]]','A: újratöltés után a nem mentett állapot megmaradt')
    A.click('#cfSave'); A.wait_for_timeout(1000)
    ok('#4' in A.inner_text('#cfSt'),'A: visszaállítás mentése #4')
    # új, üres kliens
    C=mk(); ok(C.evaluate("JSON.stringify(__cf.st.edits.TEST)")=='[[],["a1"]]' and '#4' in C.inner_text('#cfSt'),'C: friss kliens a legfrissebbet kapja')
    # offline (pages.dev-szerű): api 404 -> blokk rejtve
    D=b.new_context().new_page(); D.route('**/api/**',lambda r:r.fulfill(status=404,body='')); D.route('**/elevation-tiles-prod/**',lambda r:r.abort()); D.goto(URL); D.wait_for_timeout(3500); D.click('#tabs button[data-i="1"]')
    ok(not vis(D),'API nélkül a blokk rejtve marad, régi mentés-szöveg látszik')
    print('JS hibák:',errs)
    ok(not errs,'nincs JS hiba'); b.close()
print('ÖSSZ', sum(1 for r in res if r[0]), '/', len(res))
