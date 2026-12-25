"""layar.py folder [lebar tinggi] : jalankan halaman sungguhan (waktu nyata, tuts dan klik asli) dan simpan tangkapan layar cerita."""
import sys, os
from playwright.sync_api import sync_playwright
out=sys.argv[1]; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (780,360); T='/home/claude/kerja/package/'; os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':W,'height':H},has_touch=W<1000,is_mobile=W<1000); g=c.new_page(); g.on('pageerror',lambda e:print('GALAT',e)); g.on('console',lambda m:print('konsol',m.text[:300]) if m.type=='error' and 'Failed to load' not in m.text else None)
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
        elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; n=[0]
    def foto(k): g.screenshot(path=f'{out}/{n[0]:02d}_{k}.png'); n[0]+=1
    idx='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html')); g.goto(idx); g.wait_for_selector('#pbk.siap',timeout=120000); foto('awal'); g.tap('#pbk',force=True); w(900); foto('depan'); g.tap('#mulai',force=True); w(300); g.tap('#ljT',force=True); w(4500); foto('film'); print('film',J("[S.mode,S.film&&S.film.nama]")); g.tap('#flX',force=True); w(1500); print('lewati',J("S.mode"))
    J("(()=>{S.pr.mon=[];S.pr.kl=[];S.pr.lagi=1;S.pr.x=9.6;S.pr.z=-5.6;S.pr.yaw=-.35;S.pr.pitch=-.3})()"); w(900); foto('surat_tombol'); print('aksi',J("document.getElementById('aksi').textContent")); g.tap('#aksi',force=True); w(700); foto('surat'); g.tap('#krtX',force=True); w(500)
    J("G.dinDi=[]"); atur=lambda n,a,s='':J("(()=>{window.PAKSA=null;G.leg=%d;window.ACARA=[];window.ACARA[%d]='%s';mulaiPeron('','');S.pr.lagi=1;%s})()"%(n,n,a,s))
    atur(1,'padam',"S.pr.mon=[]"); w(1500); foto('padam'); atur(2,'kosong',"S.pr.mon=[]"); w(900); J("(()=>{S.pr.mon=[];const t=K.w.PR.STN[S.pr.jenis].toko.titik;S.pr.x=t[0]-.8;S.pr.z=t[1];S.pr.yaw=-Math.PI/2;S.pr.pitch=0})()"); w(700); foto('kios_kosong'); g.tap('#aksi',force=True); w(1500); g.tap('.pick >> nth=0',force=True); w(600); foto('gratis'); print('beli',J("[document.getElementById('buy').textContent,document.getElementById('buy').disabled]")); J("document.getElementById('buy').click()"); w(1500); foto('gratis2'); g.tap('#dep',force=True); w(400)
    J("(()=>{S.pr.mon=[];S.pr.aksi=null;S.pr.benda[0].pakai()})()"); w(4500); foto('buku_film'); w(6500); foto('buku'); g.tap('#krtX',force=True); w(400)
    atur(4,'tidur'); w(600); J("(()=>{const m=S.pr.mon[0];S.pr.x=m.x-.3;S.pr.z=m.z+3.2;S.pr.yaw=0;S.pr.pitch=-.2;S.pr.bising=.45})()"); w(400); foto('tidur')
    J("G.utang=61"); atur(5,'tagih',"S.pr.mon=[]"); w(400); J("(()=>{S.pr.mon=[];const t=K.w.PR.STN[S.pr.jenis].toko.titik;S.pr.x=t[0]-.8;S.pr.z=t[1];S.pr.yaw=-Math.PI/2})()"); w(500); g.tap('#aksi',force=True); w(4200); foto('tagih'); g.tap('#buy',force=True); w(700); foto('titipan'); g.tap('#krtX',force=True); w(2500); foto('kios'); g.tap('#dep',force=True); w(300)
    atur(6,'wajah'); w(1200); foto('wajah'); J("(()=>{const n=S.pr.npc.find(q=>q.wajah);S.pr.x=n.x;S.pr.z=n.z-5;S.pr.yaw=Math.PI;S.pr.pitch=0})()"); w(500); foto('wajah2')
    J("G.tahu={panggil:1,bawa:1,pohon:1}"); atur(7,'ibu'); w(900); J("(()=>{const n=S.pr.npc[0];S.pr.x=n.x-1.7;S.pr.z=n.z;S.pr.yaw=-Math.PI/2})()"); w(500); g.tap('#aksi',force=True); w(1200); g.tap('.tny >> nth=2',force=True); w(2600); foto('ibu'); g.tap('#naik',force=True); w(600); J("jeda=0" if False else "0"); g.tap('#jdB',force=True); w(300); foto('jeda'); g.tap('#jdL',force=True); w(300); J("(()=>{S.pr.aksi={k:'lok'};aksi()})()"); w(3000); foto('akhir'); g.tap('#flX',force=True); w(600); foto('tamat')
    J("(()=>{mulaiBaru();usaiFilm();G.leg=4;window.ACARA=null;mulaiPeron('','')})()"); g.reload(); g.wait_for_selector('#pbk.siap',timeout=120000); g.tap('#pbk',force=True); w(900); foto('lanjut'); print('simpanan',J("document.getElementById('mulai').textContent")); g.tap('#awal',force=True); print('yakin',J("document.getElementById('awal').textContent")); g.tap('#mulai',force=True); w(1200); print('muat',J("[S.mode,G.leg]"))
    b.close()
