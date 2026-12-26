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
    EN=os.environ.get('BAHASA')=='en'; EN and c.add_init_script("localStorage.getItem('ttj-setelan')||localStorage.setItem('ttj-setelan','{\"bahasa\":1}')")
    g.route('**/*',rt); J=lambda s:g.evaluate(s); w=g.wait_for_timeout; n=[0]; tap=(lambda s:g.tap(s,force=True)) if HP else (lambda s:g.click(s,force=True) if J('!!S.rumah') else g.locator(s).evaluate('e=>e.click()'))
    def foto(k): g.screenshot(path=f'{out}/{n[0]:02d}_{k}.png'); n[0]+=1; [leber.add(q) for q in J(LEBER)]
    LEBER="[...document.querySelectorAll('button,#ltr,#msg,.win,.kcs,#dlg p,#flT')].filter(e=>e.offsetParent&&(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+3)&&e.clientWidth>0&&!['fire','tdg','isi','gnt','jdB'].includes(e.id)).map(e=>(e.id||e.className)+': '+e.innerText.slice(0,60))"; leber=set()
    def C(k,v): print(('ok    ' if v else 'SALAH ')+k)
    g.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','index.html'))); g.wait_for_selector('#pbk.siap',timeout=120000); w(700); foto('pembuka'); tap('#pbk'); w(1500); foto('depan'); C('layar penuh diminta',J("!!document.fullscreenElement")); C('mode depan',J("S.mode==='intro'&&S.rumah===1"))
    tap('#kePnd'); w(400); foto('buku_kosong'); tap('#pndX'); w(200); tap('#keCp'); w(400); foto('capai_kosong'); tap('#cpX'); w(200); tap('#mulai'); w(500); foto('tawaran'); tap('#ljY'); w(900); C('latihan mulai',J("latihUji.id==='jalan'")); foto('latihan0')
    # setiap tahap dijawab lewat tombol sungguhan; hanya posisi pemain yang dipindah, supaya yang diuji adalah urutan dan tombolnya
    ada=lambda q:J(f"!document.querySelector('{q}').hidden&&document.querySelector('{q}').getClientRects().length>0")
    def ketuk(q):
        if not ada(q): print('SALAH tombol',q,'tidak terlihat di',J('latihUji.id'))
        if q=='#tdg' and not HP: J("dispatchEvent(new KeyboardEvent('keydown',{code:'KeyF',key:'f',bubbles:true}))"); return
        tap(q)
    hadap=lambda o,d=1.6:J(f"(()=>{{const o={o};S.pr.x=o.x-{d};S.pr.z=o.z;S.pr.yaw=-Math.PI/2;S.pr.pitch=0}})()")
    diri=lambda x,z,y:J(f"(()=>{{S.pr.x={x};S.pr.z={z};S.pr.yaw={y};S.pr.pitch=0}})()")
    def orang(o,b):  # duduk: berdiri di lorong, menghadap kursinya
        J(f"(()=>{{const o={o};S.pr.x=latihUji.XL;S.pr.z=o.z;S.pr.yaw=Math.atan2(-(o.x-latihUji.XL),0.001);S.pr.pitch=-.15}})()"); w(500); ketuk('#aksi'); w(700)
    def lemparB():
        for _ in range(5):
            if J("latihUji.id")!='lempar': return
            J("S.ang=S.arc"); g.dispatch_event('#coal','pointerdown'); w(900)
    def tembakB():
        w(1800); foto('tembak'); hadap("S.pr.mon[0]",1.2); J("S.pr.mon[0].hp=.1"); w(60)
        for _ in range(14):
            if J("latihUji.id")=='tembak': J("(()=>{const m=S.pr.mon.find(latihUji.hidupM);if(!m)return;S.pr.x=Math.max(.6,m.x);S.pr.z=m.z-1.5;S.pr.yaw=Math.atan2(-(m.x-S.pr.x),-(m.z-S.pr.z));S.pr.pitch=-.1})()"); w(40); J("window.tembak()"); w(500)
    def tendangB(poto):
        w(900); foto(poto)
        if poto=='usir':  # pancing sungguhan: berdiri di seberang pintu, tendang waktu dia sampai
            diri(5.35,0,-1.5708)
            for _ in range(60):
                if J("latihUji.id")!=poto: return
                J("(()=>{const m=S.pr.mon.find(latihUji.hidupM);if(m)S.pr.yaw=Math.atan2(-(m.x-S.pr.x),-(m.z-S.pr.z))})()")
                if J("(()=>{const m=S.pr.mon.find(latihUji.hidupM);return m&&Math.hypot(m.x-S.pr.x,m.z-S.pr.z)<1.95&&Math.abs(m.z)<1})()"): foto('usir2'); ada('#tdg') and ketuk('#tdg')
                w(250)
            return
        for _ in range(14):
            if J("latihUji.id")!=poto: return
            J("(()=>{const m=S.pr.mon.find(latihUji.hidupM);if(!m)return;S.pr.x=latihUji.XL;S.pr.z=m.z-1;S.pr.yaw=Math.PI})()"); w(50); ada('#tdg') and ketuk('#tdg'); w(800)
    def engkolB():
        J("(()=>{const o=S.pr.benda[0];S.pr.x=latihUji.XL;S.pr.z=o.z;S.pr.yaw=-Math.PI/2*Math.sign(o.x-latihUji.XL);S.pr.pitch=-.3})()"); w(500); foto('engkol')
        for _ in range(4): ketuk('#aksi'); w(1000)
    def nadaB(): w(400); foto('corong'); J("(()=>{const q=(i,v)=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input'))};q('freq',S.fly.f);q('vol',100)})()")
    def aksi(*a): diri(*a); w(500); ketuk('#aksi')
    def isiB(o,b=None): w(300); hadap(o); w(500); foto(J("latihUji.id")); ketuk('#aksi'); w(700); foto('tanya') if b else None; tap(b) if b else None
    aks={'jalan':lambda:J("S.pr.z+=2.6"),'tengok':lambda:(J("S.pr.yaw+=1"),w(300),J("S.pr.yaw-=1.2")),'ambil':lambda:(J("(()=>{const l=S.pr.loot[0];S.pr.x=l.x;S.pr.z=l.z+1.1;S.pr.yaw=0;S.pr.pitch=-.6})()"),w(500),ketuk('#aksi')),
      'tanya':lambda:isiB("S.pr.npc[0]",'.tny >> nth=0'),'naik':lambda:(w(500),ketuk('#naik')),'kedok':lambda:isiB("S.pr.npc[1]",'#kedok'),'tembak':tembakB,'isi':lambda:ketuk('#isi'),'loko':lambda:aksi(1.0,-10.4,1.5708),
      'badan':lambda:(w(500),foto('badan'),ketuk('#hK')),'perban':lambda:(foto('perban'),ketuk('.obt[data-a=perban]')),'medkit':lambda:(foto('medkit'),ketuk('.obt[data-a=medkit]')),'pinset':lambda:(foto('pinset'),ketuk('.obt[data-a=pinset]')),'balut':lambda:ketuk('.obt[data-a=perban]'),
      'kios':lambda:(foto('kios'),ketuk('#bdX'),w(300),J("(()=>{const t=latihUji.ST().toko;S.pr.x=t.titik[0];S.pr.z=t.titik[1]})()"),w(500),[(J(f"S.pr.yaw={y}"),w(250)) for y in (0,1.57,3.14,-1.57) if not ada('#aksi')],foto('kios2'),ketuk('#aksi')),
      'pilih':lambda:(w(500),foto('toko'),J("document.querySelectorAll('.pick')[G.shop.indexOf('speaker')].click()")),'beli':lambda:(w(300),foto('beli'),ketuk('#buy')),'acak':lambda:(foto('acak'),ketuk('#roll')),'pergi':lambda:ketuk('#dep'),
      'tungku':lambda:(w(700),foto('tungku'),ketuk('#back')),'lempar':lemparB,'depan':lambda:ketuk('#back'),'palang':lambda:(w(1200),foto('palang'),ketuk('#brake')),'lepas':lambda:ketuk('#brake'),'kaca':lambda:(w(1500),foto('kaca'),ketuk('#spk')),'nada':nadaB,
      'hancur':lambda:(w(300),foto('hancur'),ketuk('#brake')),'pasang':lambda:(foto('pasang'),ketuk('#spk'),w(1200),foto('pasang2')),'lanjut':lambda:(w(300),foto('lanjut'),ketuk('#brake')),'stasiun':lambda:(w(300),foto('rem'),ketuk('#brake')),
      'gerbong':lambda:(w(500),foto('gerbong'),ketuk('#back'),w(1300),foto('gerbong2'),ketuk('#gbg')),'dekati':lambda:(w(500),foto('dekati'),orang("S.gb.npc.find(n=>!n.monster)",0)),'cocok':lambda:(w(500),foto('cocok')),'sah':lambda:(foto('sah'),ketuk('#sah')),
      'palsu':lambda:(w(400),orang("S.gb.npc.find(n=>n.monster)",0),foto('palsu'),ketuk('#palsu')),'usir':lambda:tendangB('usir'),'pulang':lambda:(foto('pulang'),aksi('latihUji.XL',-7.4,0)),
      'padam':lambda:(w(600),foto('padam')),'masuk':lambda:(ada('#gbg') or (ketuk('#back'),w(1300)),foto('masuk'),ketuk('#gbg')),'belakang':lambda:(w(600),foto('belakang'),aksi('latihUji.XL',7.4,3.1416)),'penjaga':lambda:tendangB('penjaga'),'engkol':engkolB,'kabin':lambda:(foto('kabin'),aksi('latihUji.XL',-10.4,0),w(900),aksi('latihUji.XL',-7.4,0))}
    # pemain bandel: di tiap langkah semua tombol lain dan semua tombol keyboard dipencet dulu; keadaannya tidak boleh berubah
    KEAD="(()=>{const P=S.pr,G2=G;return JSON.stringify([latihUji.id,S.mode,S.view,S.brake,S.sh>=0,G2.mag,G2.ammo,G2.coin,G2.sj,G2.bat,G2.rolls,G2.spare,S.sel,JSON.stringify(G2.obat),P?[P.npc.map(n=>[n.st,n.cap||0,n.ditanya.length]),!!P.tdg,!!P.str,!!P.rawat,!document.getElementById('dlg').hidden,!document.getElementById('bd').hidden]:0])})()"
    TB={'fire':'tembak','tdg':'tendang','isi':'isi','str':'setrum','gnt':'ganti','naik':'naik','kedok':'kedok','sah':'sah','palsu':'palsu','dlgX':'dlgX','bdX':'bdX','brake':'rem','spk':'spk','ampX':'ampX','back':'back','coal':'coal','gbg':'gbg','aksi':'aksi','buy':'buy','roll':'roll','dep':'dep','hK':'badan'}
    TK={'KeyF':['tendang','spk','ampX'],'KeyR':['isi','roll'],'KeyQ':['setrum','dep'],'KeyT':['setrum'],'KeyX':['ganti'],'KeyH':['badan','bdX'],'KeyE':['aksi','buy','gbg','dlgX','bdX'],'KeyG':['gbg'],'Space':['tembak','tendang','rem','coal','buy','ampX'],'KeyS':['back'],'Digit1':['perban','pick','tny','sah'],'Digit2':['medkit','pick','naik','tny','palsu'],'Digit3':['pinset','pick','tny'],'Digit4':['naik'],'Digit5':['kedok']}
    def bandel(id_):
        boleh=J(f"latihUji.IZIN['{id_}']"); a=J(KEAD); mj=J("JSON.stringify([S.pr&&S.pr.x,S.pr&&S.pr.z])")
        J("(()=>{const b=%s,T=%s;for(const i in T)if(!b.includes(T[i])){const e=document.getElementById(i);if(!e.getClientRects().length)continue;for(const t of ['pointerdown','click'])t==='click'?e.click():e.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:9}))}for(const e of document.querySelectorAll('.tny'))b.includes('tny')||!e.getClientRects().length||e.click();for(const e of document.querySelectorAll('.obt'))b.includes(e.dataset.a)||!e.getClientRects().length||e.click();b.includes('pick')||document.querySelectorAll('.pick').forEach(e=>e.getClientRects().length&&e.click())})()"%(__import__('json').dumps(boleh),__import__('json').dumps(TB)))
        if not HP:
            for k,v in TK.items():
                if not set(v)&set(boleh): J(f"['keydown','keyup'].forEach(t=>dispatchEvent(new KeyboardEvent(t,{{code:'{k}',bubbles:true,cancelable:true}})))")
        w(120); b2=J(KEAD); C(f'  {id_}: tombol lain tidak berpengaruh',a==b2 or id_ in ('tahan','padam','cocok') and J('latihUji.id')!=id_)
        if a!=b2: print('    ',a,'->',b2)
    semua=J("latihUji.BAB.map(b=>[b[0],b[2].map(q=>[q.id,q.t[0]])])"); macet=False
    for nb,isi in semua:
        for id_,kal in isi:
            w(300)
            if J("latihUji.id")!=id_: print('SALAH urutan: harusnya',id_,'ternyata',J('latihUji.id')); macet=True; break
            bandel(id_)
            if id_ in aks: aks[id_]()
            ok=False
            for _ in range(5*(70 if id_ in('tahan','stasiun','hancur') else 25)):
                if J("latihUji.id")!=id_: ok=True; break
                w(200)
            C(f'{nb}/{id_}: {kal}',ok)
            if not ok: foto('macet'); print(J("JSON.stringify({m:S.mode,v:S.view,x:S.pr&&S.pr.x,z:S.pr&&S.pr.z,mon:S.pr&&S.pr.mon.map(m=>[m.st,m.hp]),fly:S.fly,spk:S.spk,rem:S.brake,laju:S.v,hp:G.hp,mag:G.mag,npc:S.pr&&S.pr.npc.map(n=>n.st)})")); macet=True; break
        if macet: break
    w(900); foto('lulus'); C('kembali ke layar depan',J("S.rumah===1&&S.mode==='intro'")); C('capaian lulus',J("!!bukuUji.cp.lulus")); C('latihan tidak mengisi buku',J("Object.keys(bukuUji.bk).length===0")); C('latihan tidak menyimpan',J("localStorage.getItem('ttj-simpan')===null"))
    tap('#keLt'); w(400); foto('bab'); C('lima bagian selesai',J("document.querySelectorAll('#babL .sudah').length===5")); tap('#babX'); w(200)
    tap('#mulai'); w(1500); C('mulai langsung film',J("S.mode==='film'")); tap('#flX'); w(1200); J("(()=>{for(const q of ['palang','darat','penyamar','sonar','sg','batu','perban','leher'])catatB(q);capai('kedok')})()"); w(900); foto('kabar'); w(1500); tap('#jdB'); w(300); foto('jeda'); tap('#jdP'); w(300); foto('buku'); tap('#pndX'); w(200); tap('#jdK'); w(200); foto('yakin'); tap('#jdK'); w(900); foto('depan_lanjut'); C('keluar ke depan',J("S.rumah===1")); tap('#keCp'); w(300); foto('capai'); tap('#cpX'); tap('#kePnd'); w(200); tap('#dft button >> nth=2'); w(200); foto('buku2'); tap('#tbs button >> nth=1'); w(200); foto('buku_barang'); tap('#pndX'); w(200); tap('#mulai'); w(900); print('lanjut',J("[S.mode,G.leg,S.pr.nama]")); EN and print('belum diterjemahkan',J('[...bahasaUji.luput]')); print('keluar kotak',sorted(leber)); b.close()
