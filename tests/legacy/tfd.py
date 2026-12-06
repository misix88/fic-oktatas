from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('http://localhost:8791/frekvenciak.html');pg.wait_for_timeout(1500)
    print(pg.evaluate("[...document.querySelectorAll('a')].map(a=>a.getAttribute('href')).filter(h=>/repterek/.test(h||'')).slice(0,3)"));b.close()
