"""musik.py: lagu mana yang menyala di layar depan, waktu main, dan di keempat akhir."""
import os,sys
from playwright.sync_api import sync_playwright
T='/home/claude/kerja/package/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']); g=b.new_page(viewport={'width':780,'height':360}); g.on('pageerror',lambda e:print('GALAT',e))
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; C=lambda k,v:print(('ok    ' if v else 'SALAH ')+k)
    g.add_init_script("const cg=AudioContext.prototype.createBufferSource;window.PUT=[];AudioContext.prototype.createBufferSource=function(){const s=cg.call(this),st=s.start;s.start=function(...a){if(s.buffer&&s.buffer.duration>20)PUT.push([+s.buffer.duration.toFixed(2),s.loop,a[1]]);return st.apply(s,a)};return s}")
    g.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),"..","index.html"))+''); g.wait_for_selector('#pbk.siap',timeout=120000); w(500); C('sunyi sebelum diketuk',J('musikUji.k===null')); g.click('#pbk',force=True); w(3500)
    C('lagu depan menyala',J("musikUji.k?.n==='depan'&&!!musikUji.k.s&&musikUji.k.g.gain.value>.9")); print(J('PUT'))
    J("mulaiBaru()"); w(2600); C('berhenti waktu main',J("musikUji.k===null"))
    for h,l in (('pulang','baik'),('jebres','baik'),('tertipu','buruk'),('tinggal','buruk')):
        J(f"(()=>{{usaiFilm();G.bos=2;G.ibu.asli={'true' if h in('pulang','tinggal') else 'false'};G.leg=7;mulaiPeron('','');if(S.mode==='film')usaiFilm();S.pr.naik={'[S.pr.npc[0]]' if h in('pulang','tertipu') else '[]'};tamat()}})()"); w(1800); C(f'{h}: lagu {l}',J(f"musikUji.k?.n==='{l}'&&!!musikUji.k.s")); J("usaiFilm()"); w(700); C('  masih menyala di layar akhir',J(f"S.akhir===1&&musikUji.k?.n==='{l}'")); J("document.getElementById('go').click()"); w(1500); C('  kembali ke lagu depan',J("musikUji.k?.n==='depan'")); J("mulaiBaru()"); w(300)
    print(J('PUT')); J("usaiFilm()"); J("keRumah()"); w(600); J("(()=>{SET.musik=.5;setelUji.BARIS[2][1].find(q=>q.k==='musik').pakai()})()"); w(400); C('volume musik',abs(J('musikUji.v')-.354)<.02); g.click('#snd2',force=True); w(400); C('suara mati = musik mati',J('musikUji.v')<.001); b.close()
