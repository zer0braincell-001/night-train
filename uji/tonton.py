import sys; sys.path.insert(0,'/home/claude/kerja')
from playwright.sync_api import sync_playwright
import os
T='/home/claude/kerja/package/'; o='/home/claude/kerja/tt'; os.makedirs(o,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':780,'height':360},has_touch=True,is_mobile=True); g=c.new_page(); g.on('pageerror',lambda e:print('GALAT',e))
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
        elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'})
        elif u.startswith('http://127.0.0.1') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); J=g.evaluate; w=g.wait_for_timeout
    g.goto('http://127.0.0.1:8123/'); g.wait_for_selector('#pbk.siap',timeout=120000); g.tap('#pbk'); w(800)
    J("(()=>{mulaiBaru();usaiFilm();G.leg=3;G.coin=77;mulaiPeron('','')})()"); g.reload(); g.wait_for_selector('#pbk.siap',timeout=120000); g.tap('#pbk'); w(900); g.screenshot(path=o+'/0.png')
    sv=J("localStorage.getItem('ttj-simpan')"); g0=J("JSON.stringify(G)")
    def buka():
        q=g.locator('#lgo').bounding_box()
        J("(()=>{const e=document.getElementById('lgo');for(let i=0;i<5;i++)e.click()})()")
    g.tap('#lgo'); w(100); print('1 ketuk', J("document.getElementById('ctn').hidden")); w(1200); buka(); w(400); g.screenshot(path=o+'/1.png')
    for i in range(8):
        g.tap(f'#ctnL button >> nth={i}'); w(1500); print(J("[S.mode,S.film&&S.film.nama,document.getElementById('flT').textContent]")); 
        if i in(1,2): w(2500); g.screenshot(path=f'{o}/f{i}.png')
        if i==1: 
            for _ in range(60):
                if J("S.mode")=='intro': break
                w(1000)
            print('selesai sendiri',J("[S.mode,document.getElementById('ctn').hidden]"))
        else: g.tap('#flX',force=True); w(300)
        assert J("S.mode")=='intro' and not J("document.getElementById('ctn').hidden")
    print('simpanan utuh',sv==J("localStorage.getItem('ttj-simpan')"),'G utuh',g0==J("JSON.stringify(G)"),'akhir',J("localStorage.getItem('ttj-akhir')"))
    g.tap('#ctnL button >> nth=8'); L=[]
    for i in range(8): w(500); L.append(J("S.film&&S.film.nama")); g.tap('#flX',force=True)
    w(500); print(L,J("S.mode")); g.tap('#ctnX'); w(500); g.screenshot(path=o+'/2.png'); g.tap('#mulai'); w(1200); print('lanjut',J("[S.mode,G.leg,G.coin,S.pr.nama]")); g.screenshot(path=o+'/3.png'); b.close()
