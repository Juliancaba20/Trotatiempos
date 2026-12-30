# Prueba de humo con capturas. Requiere: npm run build && npx vite preview --port 4173
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1100,'height':700});err=[]
    g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:m.type=='error' and err.append(m.text))
    g.goto('http://localhost:4173');g.wait_for_timeout(3000);g.screenshot(path='/tmp/menu.png')
    g.get_by_role('button',name='Jugar',exact=True).click();g.get_by_role('button',name='Jugar',exact=True).first.click();g.wait_for_timeout(3000);g.screenshot(path='/tmp/juego.png')
    print(err[:5]);b.close()
