from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto('http://localhost:8791/index.html');pg.wait_for_timeout(2500)
    print(pg.evaluate("[...document.querySelectorAll('button')].map(b=>b.innerText.split('\\n')[0]).filter(t=>t).slice(0,14)"))
    for name in ['Repterek','Frekvenciák','Lajstrom','Frekvenciák']:
        pg.evaluate("n=>{var b=[...document.querySelectorAll('button')].find(b=>b.innerText.split('\\n')[0].trim()===n);b.click()}",name);pg.wait_for_timeout(1500)
        print(name,'->',pg.evaluate("(function(){var p=document.querySelector('.tabpane.on');var f=p&&p.querySelector('iframe');return f?f.getAttribute('src'):'(nincs iframe)'})()"))
    b.close()
