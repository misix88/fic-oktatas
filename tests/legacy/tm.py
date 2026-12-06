from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    pg.goto('http://localhost:8791/frekvenciak.html');pg.wait_for_timeout(1500)
    t=pg.inner_text('body');i=t.index('Katonai rept');print(t[i:i+2500])
    b.close()
