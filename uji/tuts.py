"""tuts.py folder : alur cerita dengan keyboard saja di layar komputer."""
import sys, os
from playwright.sync_api import sync_playwright
out=sys.argv[1]; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (1280,720); T='/home/claude/kerja/package/'; os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':W,'height':H},has_touch=False); g=c.new_page(); g.on('pageerror',lambda e:print('GALAT',e)); g.on('console',lambda m:print('konsol',m.text[:300]) if m.type=='error' and 'Failed to load' not in m.text else None)
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
        elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; n=[0]
    def foto(k): g.screenshot(path=f'{out}/{n[0]:02d}_{k}.png'); n[0]+=1
    k=g.keyboard; g.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))); g.wait_for_selector('#pbk.siap',timeout=120000); k.press('Enter'); w(900); foto('depan'); k.press('Enter'); w(300); J("document.getElementById('ljT').click()"); w(2500); foto('film'); k.press('KeyE'); w(1200); print('E melewati film',J("S.mode"))
    J("(()=>{S.pr.mon=[];S.pr.kl=[];S.pr.lagi=1;S.pr.z=-3})()"); k.down('KeyW'); w(900); a=J("S.pr.laju"); k.down('ShiftLeft'); w(900); print('Shift jalan pelan',round(a,1),round(J("S.pr.laju"),1)); k.up('ShiftLeft'); k.up('KeyW')
    J("(()=>{S.pr.x=9.6;S.pr.z=-5.6;S.pr.yaw=-.35;S.pr.pitch=-.3})()"); w(600); k.press('KeyE'); w(500); print('E membaca',J("S.mode"),J("pcUji.terkunci()")); foto('surat'); k.press('KeyE'); w(500); print('E menutup',J("S.mode"),J("pcUji.terkunci()")); k.press('KeyP'); w(400); foto('jeda'); k.press('KeyP'); w(300)
    J("(()=>{S.pr.npc.forEach(n=>{n.st='naik';n.monster=false});S.pr.naik=[...S.pr.npc];G.leg=1;G.dinDi=[2];S.pr.aksi={k:'lok'};aksi();S.ev=[];S.trAt=1e9;S.dist=S.len*.24})()"); w(1500); foto('padam'); print('listrik',J("S.listrik")); k.press('KeyF'); w(700); foto('corong'); k.press('KeyF'); w(300); k.press('KeyE'); w(1200); print('E ke gerbong',J("[S.mode,S.pr.jenis]")); foto('gerbong'); J("S.pr.z=7.1;S.pr.yaw=Math.PI"); w(300); k.press('KeyE'); w(1200); print('E ke bagasi',J("S.pr.jenis")); foto('lorong'); J("S.pr.mon[0].hilang=true;S.pr.z=-7.2"); k.down('KeyW'); w(1500); k.up('KeyW'); print('jalan di lorong',round(J('S.pr.z'),1)); foto('lorong2'); J("S.pr.z=-2.9"); w(300); foto('pintu'); J("S.pr.z=3.2;S.pr.pitch=-.2"); w(300); foto('dinamo')
    for i in range(4): k.press('KeyE'); w(900)
    print('empat putaran',J("S.listrik")); foto('nyala'); print('segitiga',J("[K.r.info.render.triangles,K.r.info.render.calls,K.r.info.memory.geometries]")); b.close()
