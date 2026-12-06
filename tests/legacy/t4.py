from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1700,'height':1000}); msgs=[]
    pg.on('pageerror',lambda e:msgs.append(str(e)))
    pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(1500)
    for k in ['terrain','water','roads']: pg.check(f'input[data-l={k}]')
    for k in ['as_HU','as_SK','as_AT','as_RO','as_RS','as_SI','as_HR','aslab','fis','lesmo']: pg.uncheck(f'input[data-l={k}]')
    pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/app5.png'); print(msgs)
    b.close()
