"""setelan.py folder [lebar tinggi]: semua baris setelan dipencet sungguhan, dicek nilainya tersimpan, berlaku, dan bisa dikembalikan."""
import sys, os
from playwright.sync_api import sync_playwright
out=sys.argv[1]; W,H=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (780,360); T='/home/claude/kerja/package/'; os.makedirs(out,exist_ok=True); HP=W<1000
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':W,'height':H},has_touch=HP,is_mobile=HP); g=c.new_page(); g.on('pageerror',lambda e:print('SALAH galat',e)); g.on('console',lambda m:print('SALAH konsol',m.text[:300]) if m.type=='error' and 'Failed to load' not in m.text else None)
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
        elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; tap=(lambda s:g.tap(s,force=True)) if HP else (lambda s:g.click(s,force=True)); foto=lambda k:g.screenshot(path=f'{out}/{k}.png')
    def C(k,v): print(('ok    ' if v else 'SALAH ')+k)
    url='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html')); masuk=lambda:(g.goto(url),g.wait_for_selector('#pbk.siap',timeout=120000),tap('#pbk'),w(900))
    if not HP: J_mouse=lambda:(g.mouse.move(300,300),g.mouse.move(320,310))
    masuk(); HP or J_mouse()
    simpan=lambda k:J(f"(JSON.parse(localStorage.getItem('ttj-setelan'))||{{}})['{k}']")
    J("(()=>{mulaiBaru();usaiFilm();G.leg=3;mulaiPeron('','');S.pr.mon=[];S.pr.kl=[];S.pr.lagi=1})()"); w(1500); foto('0_awal'); tap('#jdB') if HP else g.keyboard.press('p'); w(400); tap('#jdS'); w(400)
    nt=J("setelUji.BARIS.length"); awal=J("JSON.stringify(SET0)")
    for t in range(nt):
        tap(f'#stlT button >> nth={t}'); w(300); foto(f'tab{t}')
        muat=J("(()=>{const L=document.getElementById('stlL'),c=document.querySelector('.stl').getBoundingClientRect();return [L.scrollHeight<=L.clientHeight+1,c.left>=0&&c.top>=0&&c.right<=innerWidth+1&&c.bottom<=innerHeight+1,[...L.querySelectorAll('label,span,output,button')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent)]})()"); C(f'tab {t} muat {muat[2]}',muat[0] and muat[1] and not muat[2])
        for q in g.query_selector_all('#stlL .pil'):
            id_=q.get_attribute('id'); n=len(q.query_selector_all('button')); k=id_[3:]
            for i in list(range(n))[::-1]:
                tap(f'#{id_} button >> nth={i}'); w(60); C(f'{k}={i}',simpan(k)==i and J(f"SET['{k}']")==i)
        for q in g.query_selector_all('#stlL input'):
            id_=q.get_attribute('id'); bx=q.bounding_box(); a=J(f"document.getElementById('{id_}o').textContent"); tegak=bx['height']>bx['width']
            x,y=(bx['x']+bx['width']/2,bx['y']+bx['height']*.9) if tegak else (bx['x']+bx['width']*.2,bx['y']+bx['height']/2)
            g.touchscreen.tap(x,y) if HP else g.mouse.click(x,y); w(80); C(f"{id_}: {a} -> {J(f'document.getElementById(`{id_}o`).textContent')}",a!=J(f"document.getElementById('{id_}o').textContent"))
        foto(f'tab{t}_ubah'); tap('#stlR'); w(150)
    C('kembalikan mengembalikan semua',J("JSON.stringify(SET)")==awal)
    # yang mengubah tampilan: pencet tombolnya, tutup setelan, ukur di layar (tanpa memanggil fungsinya langsung)
    def lewatTombol(tab,k,i):
        if J("document.getElementById('jd').hidden"): (tap('#jdB') if HP else g.keyboard.press('p')); w(250)
        tap('#jdS'); w(200); tap(f'#stlT button >> nth={tab}'); w(150); tap(f'#st_{k} button >> nth={i}'); w(100); tap('#stlX'); w(100); tap('#jdL'); w(500)
    aim=lambda:J("(()=>{const e=document.getElementById('aim'),c=getComputedStyle(e);return [e.hidden?'sembunyi':c.display,c.width]})()")
    A=[]
    for i in (1,2,0): lewatTombol(3,'bidikan',i); A.append(aim()); foto(f'bidikan{i}')
    print('bidikan titik, mati, silang',A); C('bidikan berubah lewat tombol',A[0]==['block','8px'] and A[1][0]=='none' and A[2]==['block','52px'])
    lewatTombol(1,'hitung',1); C('penghitung fps tampil',J("!document.getElementById('fps').hidden&&/fps/.test(document.getElementById('fps').textContent)")); lewatTombol(1,'hitung',0); C('penghitung fps hilang',J("document.getElementById('fps').hidden"))
    lebar=[]
    for i in (0,2,1): lewatTombol(1,'halus',i); lebar.append(J("document.getElementById('cv').width"))
    print('titik gambar kasar, halus, biasa',lebar); C('kehalusan berubah',lebar[0]<lebar[2]<lebar[1])
    lewatTombol(3,'bahasa',1); tek=J("[document.documentElement.lang,document.getElementById('fireT').innerText,document.querySelector('#jdL').innerText,document.getElementById('tdg').innerText]"); print('bahasa',tek); C('bahasa Inggris lewat tombol',tek[0]=='en' and tek[1]=='Shoot'); foto('inggris')
    lewatTombol(3,'bahasa',0); C('kembali ke bahasa Indonesia',J("document.documentElement.lang==='id'&&document.getElementById('fireT').innerText==='Tembak'&&document.querySelector('#jdK').textContent==='Layar depan'"))
    pesan=[]
    for i in (0,1): lewatTombol(3,'petunjuk',i); J("(()=>{S.pr.t=3;S.pr.sapa=1})()"); w(4500 if i==0 else 1500); pesan.append(J("document.getElementById('msg').textContent"))
    print('petunjuk mati, nyala',pesan); C('petunjuk berubah',pesan[0]=='' and pesan[1]!='')
    if HP:
        kiri=lambda:J("(()=>{const r=document.getElementById('fire').getBoundingClientRect();return innerWidth>innerHeight?r.left<innerWidth/2:r.top<innerHeight/2})()"); lewatTombol(0,'kidal',1); a=kiri(); lewatTombol(0,'kidal',0); C('letak analog berubah',a and not kiri())
    tap('#jdB') if HP else g.keyboard.press('p'); w(250); tap('#jdS'); w(150)
    # tiap pengaruh, satu per satu
    J("void(window.tulis=(k,v)=>{const b=setelUji.BARIS.flatMap(q=>q[1]).find(q=>q.k===k);SET[k]=v;localStorage.setItem('ttj-setelan',JSON.stringify(SET));b.pakai?.()})")
    tap('#stlX'); w(100); tap('#jdL'); w(300)
    for nama,js in [('fov52',"tulis('fov',52)"),('fov82',"tulis('fov',82)"),('kasar',"tulis('fov',62);tulis('halus',0)"),('halus',"tulis('halus',2)"),('gelap',"tulis('halus',1);tulis('terang',.7)"),('terang',"tulis('terang',1.3)"),('kidal',"tulis('terang',1);tulis('kidal',1)"),('besar',"tulis('tombol',1.25)"),('besar_kiri',"tulis('kidal',0)"),('kecil',"tulis('tombol',.75)"),('titik',"tulis('tombol',1);tulis('bidikan',1);tulis('hitung',1)")]: J(f"(()=>{{{js}}})()"); w(900); foto('p_'+nama)
    J("(()=>{tulis('bidikan',0);tulis('hitung',0)})()")
    luka=lambda s:J(f"(()=>{{SET.sulit={s};G.hp=50;for(const q of Object.values(G.badan)){{q.l=0;q.g=0}};S.pr.mon=[{{x:S.pr.x,z:S.pr.z-1,jenis:'d',st:'pulih',t:0,hp:9}}];gigit(0);const h=50-G.hp;S.pr.mon=[];return h}})()"); L=[luka(i) for i in (0,1,2)]; print('luka per gigitan',L); C('santai < biasa < sulit',L[0]<L[1]<L[2]); J("SET.sulit=1")
    J("(()=>{G.hp=100;SET.petunjuk=0})()"); w(300)
    J("(()=>{tulis('kidal',1);tulis('fov',70);tulis('vol',.4)})()"); masuk(); C('tersimpan setelah dibuka ulang',J("SET.kidal===1&&SET.fov===70&&SET.vol===.4&&document.getElementById('g').classList.contains('kidal')")); tap('#keSt'); w(300); foto('depan'); tap('#stlT button >> nth=1'); w(400); foto('depan_gambar'); g.keyboard.press('Escape') if not HP else tap('#stlX'); w(200); C('tertutup',J("document.getElementById('stl').hidden&&!document.getElementById('g').classList.contains('intip')")); b.close()
