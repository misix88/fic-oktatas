from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8791/repterek.html');pg.wait_for_timeout(1500)
    print(pg.inner_text('#fl').replace('\n',' '),'|',pg.inner_text('#cnt'))
    for f in ['nvfr','ils','ifr']:
        pg.click('#fl [data-f=%s]'%f);print(f,pg.inner_text('#cnt'),[c.get_attribute('data-k') for c in pg.query_selector_all('.card')][:12])
        pg.click('#fl [data-f=%s]'%f)
    pg.click('#fl [data-f=nvfr]');pg.click('#fl [data-f=ils]');print('nvfr+ils',pg.inner_text('#cnt'))
    print(errs);b.close()
