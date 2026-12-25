"""depan.py folder [lebar tinggi]: jalankan halaman sungguhan: pembuka, layar depan, tawaran latihan, seluruh latihan, buku, pencapaian, jeda, keluar."""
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
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; n=[0]; tap=(lambda s:g.tap(s,force=True)) if HP else (lambda s:g.click(s,force=True) if J('!!S.rumah') else g.locator(s).evaluate('e=>e.click()'))
    def foto(k): g.screenshot(path=f'{out}/{n[0]:02d}_{k}.png'); n[0]+=1
    def C(k,v): print(('ok    ' if v else 'SALAH ')+k)
    g.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))); g.wait_for_selector('#pbk.siap',timeout=120000); w(700); foto('pembuka'); tap('#pbk'); w(1500); foto('depan'); C('layar penuh diminta',J("!!document.fullscreenElement")); C('mode depan',J("S.mode==='intro'&&S.rumah===1"))
    tap('#kePnd'); w(400); foto('buku_kosong'); tap('#pndX'); w(200); tap('#keCp'); w(400); foto('capai_kosong'); tap('#cpX'); w(200); tap('#mulai'); w(500); foto('tawaran'); tap('#ljY'); w(900); C('latihan mulai',J("latihUji.i===0")); foto('latihan0')
    # setiap tahap dijawab lewat keadaan permainan, supaya yang diuji adalah urutannya
    aks={0:"S.pr.z+=2.6",1:"S.pr.yaw+=1.0",2:"(()=>{const l=S.pr.loot[0];S.pr.x=l.x;S.pr.z=l.z+1.1;S.pr.yaw=0;S.pr.pitch=-.6})()",3:"(()=>{const n=S.pr.npc[0];S.pr.x=n.x-1.6;S.pr.z=n.z;S.pr.yaw=-Math.PI/2;S.pr.pitch=0})()",5:"(()=>{const n=S.pr.npc[1];S.pr.x=n.x-1.7;S.pr.z=n.z;S.pr.yaw=-Math.PI/2;S.pr.pitch=0})()",8:"(()=>{S.pr.x=1.0;S.pr.z=-10.4;S.pr.yaw=Math.PI/2;S.pr.pitch=0})()"}
    def tunggu(i,det=20):
        for _ in range(det*5):
            if J("latihUji.i??99")>i: return True
            w(200)
        return False
    for i in range(18):
        w(300)
        if i in aks: J(aks[i]); w(700)
        if i==1: J("S.pr.yaw-=1.2"); w(300)
        if i in (2,3,5,8): foto(f'latihan{i}'); tap('#aksi') if J("!document.getElementById('aksi').hidden") else print('SALAH tombol aksi tidak muncul di tahap',i)
        if i==3: w(700); foto('tanya'); tap('.tny >> nth=0')
        if i==4: w(500); tap('#naik')
        if i==5: w(700); foto('kedok'); tap('#kedok')
        if i==6: w(1800); foto('tembak'); J("(()=>{const m=S.pr.mon[0];m.hp=.1;S.pr.x=m.x-1.2;S.pr.z=m.z;S.pr.yaw=-Math.PI/2})()"); w(60); [ (J("tendang()") if False else J("window.tembak()"),w(500)) for _ in range(6) if J("latihUji.i")==6 ]
        if i==7: tap('#isi')
        if i==9: w(900); foto('latihan9'); tap('#back')
        if i==10: w(700); foto('tungku'); J("(()=>{S.ang=S.arc})()"); [ (J("S.ang=S.arc"),g.dispatch_event('#coal','pointerdown'),w(900)) for _ in range(4) if J("latihUji.i")==10 ]
        if i==11: tap('#back')
        if i==12: w(1200); foto('palang'); tap('#brake')
        if i==14: tap('#brake')
        if i==15: w(1500); foto('kaca'); tap('#spk')
        if i==16: w(400); foto('corong'); J("(()=>{const q=(i,v)=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input'))};q('freq',S.fly.f);q('vol',100)})()")
        if i==17: w(300); foto('rem'); tap('#brake')
        ok=tunggu(i,60 if i in (13,17) else 25); C(f'tahap {i+1}: '+J(f"latihUji.TAHAP[{i}].t[0]"),ok)
        if not ok: foto('macet'); print(J("JSON.stringify({m:S.mode,v:S.view,mon:S.pr&&S.pr.mon.map(m=>[m.st,m.hp]),fly:S.fly,rem:S.brake,hp:G.hp,mag:G.mag,npc:S.pr&&S.pr.npc.map(n=>n.st)})")); break
    w(900); foto('lulus'); C('kembali ke layar depan',J("S.rumah===1&&S.mode==='intro'")); C('capaian lulus',J("!!bukuUji.cp.lulus")); C('latihan tidak mengisi buku',J("Object.keys(bukuUji.bk).length===0")); C('latihan tidak menyimpan',J("localStorage.getItem('ttj-simpan')===null"))
    tap('#mulai'); w(1500); C('mulai langsung film',J("S.mode==='film'")); tap('#flX'); w(1200); J("(()=>{for(const q of ['palang','darat','penyamar','sonar','sg','batu','perban','leher'])catatB(q);capai('kedok')})()"); w(900); foto('kabar'); w(1500); tap('#jdB'); w(300); foto('jeda'); tap('#jdP'); w(300); foto('buku'); tap('#pndX'); w(200); tap('#jdK'); w(200); foto('yakin'); tap('#jdK'); w(900); foto('depan_lanjut'); C('keluar ke depan',J("S.rumah===1")); tap('#keCp'); w(300); foto('capai'); tap('#cpX'); tap('#kePnd'); w(200); tap('#dft button >> nth=2'); w(200); foto('buku2'); tap('#tbs button >> nth=1'); w(200); foto('buku_barang'); tap('#pndX'); w(200); tap('#mulai'); w(900); print('lanjut',J("[S.mode,G.leg,S.pr.nama]")); b.close()
