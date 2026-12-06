from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1500,'height':1000}); m=[]
    pg.on('pageerror',lambda e:m.append(str(e)))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(3000)
    # date filter
    pg.evaluate("document.querySelector('[data-g=spec]').closest('details').open=true")
    pg.evaluate("document.getElementById('spdD').value='2026-12-15'; document.getElementById('spdOn').click()"); pg.wait_for_timeout(500)
    print(pg.inner_text('#spdI'))
    pg.evaluate("document.getElementById('spdD').value='2026-05-10'; document.getElementById('spdD').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(300)
    print(pg.inner_text('#spdI'))
    pg.click('#zq'); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelectorAll('.qc').forEach(c=>c.checked=['vmc','clr','afreq','vfrmin'].includes(c.value))")
    pg.select_option('#qn','20'); pg.click('#qs')
    for i in range(20):
        pg.wait_for_timeout(80)
        t=pg.evaluate("document.querySelector('.qo')? document.querySelector('.qo').parentElement.innerText : 'NOQ'")
        opts=pg.query_selector_all('.qo')
        if not opts: print('end',t[:100]); break
        if i<8: print(i, t.replace('\n',' | ')[:330])
        opts[0].click(); pg.wait_for_timeout(60)
        nx=pg.query_selector('#qnx')
        if nx: nx.click()
    print(m); pg.screenshot(path='/home/claude/work/sq1.png'); b.close()
