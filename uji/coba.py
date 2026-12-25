"""coba.py folder [lebar tinggi]: halaman artifact (python3 build.py <berkas>, lalu BERKAS=<berkas>): menu Coba, semua tombolnya, setelan, dan simpanan tetap utuh."""
import sys, os
from playwright.sync_api import sync_playwright
out=sys.argv[1]; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (780,360); T='/home/claude/kerja/package/'; os.makedirs(out,exist_ok=True); HP=W<1000
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':W,'height':H},has_touch=HP,is_mobile=HP); g=c.new_page(); g.on('pageerror',lambda e:print('GALAT',e)); g.on('console',lambda m:print('konsol',m.text[:300]) if m.type=='error' and 'Failed to load' not in m.text else None)
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
        elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; tap=(lambda s:g.tap(s,force=True)) if HP else (lambda s:g.click(s,force=True))
    def C(k,v): print(('ok    ' if v else 'SALAH ')+k)
    f=lambda k:g.screenshot(path=f'{out}/{k}.png')
    g.goto('file://'+os.path.abspath(os.environ['BERKAS'])); g.wait_for_selector('#pbk.siap',timeout=120000); tap('#pbk'); w(900); J("(()=>{mulaiBaru();usaiFilm();G.leg=3;G.coin=77;mulaiPeron('','');keRumah()})()"); w(500); f('depan')
    sv=J("localStorage.getItem('ttj-simpan')"); g0=J("JSON.stringify(G)")
    tap('#keSt'); w(300); f('setelan'); J("(()=>{const e=document.getElementById('pkS');e.value=80;e.dispatchEvent(new Event('input'))})()"); C('kepekaan tersimpan',J("+localStorage.getItem('ttj-geser')")>2); tap('#stlR'); C('kepekaan kembali 1',J("+localStorage.getItem('ttj-geser')")==1); tap('#stlX'); C('setelan tertutup',J("document.getElementById('stl').hidden"))
    n=J("cobaUji.COBA.map(q=>q[1].length)")
    for i,m in enumerate(n):
        if i==1: tap('#keCb'); w(200); tap('#ctnT button >> nth=1'); w(200); f('menu1'); tap('#ctnX'); continue
        for k in range(m):
            tap('#keCb'); w(150); tap(f'#ctnT button >> nth={i}'); w(150)
            if k==0: f(f'menu{i}')
            nm=J(f"cobaUji.COBA[{i}][1][{k}][0]"); tap(f'#ctnL button >> nth={k}'); w(2600); st=J("[S.mode,G.leg,S.pr?S.pr.acara+' '+S.pr.nama:'',S.bos?S.bos.st:'',S.fly?'fly':'',S.stand?'stand':'',S.listrik===false?'padam':'',S.pr?S.pr.mon.length+'/'+S.pr.kl.length:'']"); f(f'{i}{k}'); C(f'{nm}: {st}',st[0] in('run','peron','film')); 
            J("(()=>{if(S.mode==='film')usaiFilm();keRumah()})()"); w(200); C('  pulang utuh',sv==J("localStorage.getItem('ttj-simpan')") and g0==J("JSON.stringify(G)") and J("S.mode==='intro'&&!cobaUji.on"))
    b.close()
