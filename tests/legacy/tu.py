from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    pg.goto('http://localhost:8791/repterek.html#LHUD');pg.wait_for_timeout(1800)
    print(pg.inner_text('#ops')[:1500]);b.close()
