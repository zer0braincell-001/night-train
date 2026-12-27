import sys
from playwright.sync_api import sync_playwright
import os
T='/home/claude/kerja/package/'; os.makedirs('/home/claude/kerja/lihat',exist_ok=True)
def rt(r):
    u=r.request.url
    if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
    elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
    elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'})
    elif u.startswith('file:') or u.startswith('data:'): r.continue_()
    else: r.abort()
TOLAK=len(sys.argv)>1 and sys.argv[1]=='tolak'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':1280,'height':720}); g=c.new_page(); g.on('pageerror',lambda e:print('GALAT',e)); g.route('**/*',rt)
    if TOLAK: g.add_init_script("Element.prototype.requestPointerLock=function(){return Promise.reject(new DOMException('x','SecurityError'))}")
    n=[0]
    def foto(): g.screenshot(path=f'/home/claude/kerja/lihat/pc{n[0]}.png'); n[0]+=1
    J=lambda s:g.evaluate(s); W=g.wait_for_timeout; k=g.keyboard; m=g.mouse
    def tahan(t,ms): k.down(t); W(ms); k.up(t)
    g.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))); g.wait_for_selector('#pbk.siap',timeout=120000); W(300); foto(); print('mode pc',J("pcUji.pc")); k.press('Enter'); W(2500); J("S.pr.mon.length=0;S.pr.kl.length=0;S.pr.lagi=1"); print('terkunci',J("[pcUji.terkunci(),pcUji.bisaKunci()]"))
    if TOLAK: m.move(600,400); m.down(); m.up(); W(900); m.down(); m.up(); W(900); print('ditolak -> bebas',J("pcUji.bisaKunci()"))
    a=J("[S.pr.yaw,S.pr.pitch]"); m.move(640,360); m.move(700,340); W(300); print('menengok',a,J("[S.pr.yaw,S.pr.pitch]"))
    if TOLAK: m.move(1275,360); y=J("S.pr.yaw"); W(700); print('tepi memutar',J("S.pr.yaw")-y); m.move(640,360)
    a=J("[S.pr.x,S.pr.z]"); tahan('w',700); print('jalan',a,J("[S.pr.x,S.pr.z]"),J("S.pr.jy")); foto()
    J("G.mag=2;G.ammo=6"); m.down(); m.up(); W(400); print('klik kiri tembak',J("[G.mag,G.ammo]")); m.down(button='right'); m.up(button='right'); W(500); print('klik kanan setrum',J("[G.bat,!!S.pr.str]")); W(1200); k.press('r'); W(600); print('R mengisi',J("S.gun.rl>0")); W(2400); print('terisi',J("[G.mag,G.ammo]")); k.press('f'); W(150); print('F tendang',J("!!S.pr.tdg")); W(1200); m.wheel(0,100); W(900); print('roda ganti',J("G.sj")); k.press('1'); W(900); print('1',J("G.sj"))
    J("(()=>{const q=S.pr.npc[0];q.st='tunggu';q.monster=false;S.pr.x=q.x+Math.sin(q.ry)*1.5;S.pr.z=q.z+Math.cos(q.ry)*1.5;S.pr.yaw=q.ry;S.pr.pitch=-.05;S.pr.npc.forEach(n=>n.st='tunggu')})()"); W(500); k.press('e'); W(900); print('E bicara',J("[!document.getElementById('dlg').hidden,pcUji.terkunci()]")); foto(); k.press('2'); W(700); print('2 ditanya',J("S.pr.npc[0].ditanya")); k.press('4'); W(700); print('4 naik',J("S.pr.naik.length"),'kunci lagi',J("pcUji.terkunci()"))
    J("G.badan.tanganL.l=1;G.obat.perban=1"); k.press('h'); W(500); foto(); k.press('1'); W(300); print('H,1 mengobati',J("!!S.pr.rawat")); W(3500)
    J("S.pr.x=4.2;S.pr.z=6;S.pr.yaw=-Math.PI/2"); W(500); k.press('e'); W(800); print('E toko',J("S.mode")); J("G.shop=['peluru','perban','batu'];S.stock=G.shop"); k.press('1'); W(500); foto(); u=J("[G.coin,S.sel,document.getElementById('buy').disabled,document.getElementById('buy').textContent]"); k.press('e'); W(300); print('beli',u,J("G.coin")); k.press('Escape'); W(500); print('Esc keluar',J("S.mode"),J("pcUji.terkunci()"))
    k.press('p'); W(400); foto(); print('P jeda',J("!document.getElementById('jd').hidden"),J("pcUji.terkunci()")); k.press('Enter'); W(500); print('Enter lanjut',J("document.getElementById('jd').hidden"),J("pcUji.terkunci()"))
    J("document.exitPointerLock()"); W(400); print('kunci lepas -> jeda',J("!document.getElementById('jd').hidden")); 
    if J("!document.getElementById('jd').hidden"): k.press('Enter'); W(500)
    J("S.pr.x=.7;S.pr.z=-11.4;S.pr.yaw=Math.PI/2;S.pr.npc[1].st='hilang';S.pr.npc[2].st='hilang'"); W(500); k.press('e'); W(1500); print('E berangkat',J("[S.mode,pcUji.terkunci()]")); J("S.ev=[];S.trAt=1e9;S.selAt=1e9"); m.move(640,300); W(500); foto(); m.move(1230,300); W(900); print('kabin menoleh',J("K.yaw")); m.move(640,300); W(700)
    k.press('Space'); W(300); print('Spasi rem',J("S.brake")); k.press('Space'); W(300); print('lepas',J("S.brake")); B=J("(()=>{const r=document.getElementById('brake').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()"); m.move(*B); W(900); B=J("(()=>{const r=document.getElementById('brake').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()"); m.move(*B); W(500); m.down(); m.up(); W(200); print('klik rem',J('S.brake')); k.press('Space'); W(200); print('klik rem lalu spasi',J("S.brake")); k.press('f'); W(700); a=J("[S.freq,S.vol,S.view]"); tahan('d',500); tahan('w',400); print('speaker',a,J("[S.freq,S.vol]")); k.press('f'); W(300)
    k.press('s'); W(1300); print('S tungku',J("S.view")); foto(); k.press('Space'); W(300); print('Spasi lempar',J("S.sh>=0")); W(1500); k.press('e'); W(1500); print('E gerbong',J("[S.mode,S.pr.gerbong,pcUji.terkunci()]")); foto()
    J("(()=>{const n=S.pr.npc.find(n=>!n.hilang);S.pr.x=6.35;S.pr.z=n.z+Math.cos(n.ry)*.7;S.pr.yaw=Math.atan2(-(n.x-S.pr.x),-(n.z-S.pr.z))})()"); W(500); k.press('e'); W(900); foto(); k.press('1'); W(400); print('karcis sah',J("S.pr.npc.map(n=>n.cap)")); b.close()
