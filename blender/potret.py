"""Gambar buku panduan: makhluk dan barang dari model gim sendiri, difoto satu-satu lalu dijadikan cukilan tinta (satu warna, arsir garis) seperti buku lapangan tua.
Butuh index.html yang sudah dibangun dan THREE_LOKAL (folder package three). Jalankan dari folder ini: THREE_LOKAL=/folder/package python3 potret.py  -> ../model/potret.json"""
import base64, io, json, os, sys
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
T = os.environ['THREE_LOKAL'].rstrip('/') + '/'; W, H = 132, 120; LIHAT = os.environ.get('LIHAT')
JS = r"""
()=>{ window.HOLD=1; const PR=K.w.PR, L={}; let kv=null; PR.s.traverse(o=>{ if(o.isLight&&!L[o.type]) L[o.type]=o.constructor }); K.w.scene.traverse(o=>{ if(o.isLight&&!L[o.type]) L[o.type]=o.constructor });
 const Cam=PR.cam.constructor, V=PR.cam.position.constructor, Col=K.w.kios.s.background.constructor, r=K.r;
 // potret satu kelompok: arah kamera (derajat putar, derajat naik), pusat dan lebar bidang, atau kotak otomatis
 window.potret=(s,G,az,el,cx,cy,cz,w,cahaya=1)=>{ const sem=[]; const di=new Set(); (Array.isArray(G)?G:[G]).forEach(q=>q.traverse(o=>di.add(o))); s.updateMatrixWorld(true);
  s.traverse(o=>{ if((o.isMesh||o.isPoints||o.isLine||o.isSprite||o.isLight)&&!di.has(o)){ sem.push([o,o.visible]); o.visible=false } });
  const c=new Cam(20,132/120,.05,60), p=new V(cx,cy,cz), d=w/2/Math.tan(10*Math.PI/180)/(132/120), a=az*Math.PI/180, e=el*Math.PI/180; c.position.set(cx+Math.sin(a)*Math.cos(e)*d,cy+Math.sin(e)*d,cz+Math.cos(a)*Math.cos(e)*d); c.lookAt(p); c.updateMatrixWorld();
  const l=[]; const D=L.DirectionalLight||L.PointLight, A=L.HemisphereLight; const k=new L.PointLight('#fff',60*cahaya,0,1.2); k.position.copy(c.position).add(new V(Math.cos(a)*-d*.55,d*.62,-Math.sin(a)*-d*.55)); k.intensity=5.5*cahaya*Math.pow(d,1.2); const h=new A('#fff','#444',.45*cahaya); s.add(k,h); l.push(k,h);
  const b=s.background,f=s.fog; s.background=new Col(1,0,1); s.fog=null; const vp=c.layers; vp.enable(1); r.setRenderTarget(null); r.render(s,c); const u=r.domElement.toDataURL('image/png'); s.background=b; s.fog=f; l.forEach(q=>s.remove(q)); sem.forEach(([o,v])=>o.visible=v); return u };
 const O={}; mulaiPeron('',''); const P=S.pr; P.kedip=P.padam=-1; P.loot=[]; S.gelap=0; const npc0=P.npc[0]; let id=70000;
 const main=(f,n=40)=>{ P.id=++id; f(); P.x=2;P.z=9;P.yaw=0; for(let i=0;i<n;i++){ for(const m of P.mon)m.t+=1/30; for(const q of P.npc)q.t+=1/30; for(const b of P.kl){b.t+=1/30;b.f+=.25} K.frame(1/30,S) } };
 const M=(jenis,st,o={})=>({x:3,z:3,jenis,ry:0,st,t:0,hp:9,step:.8,laju:0,kena:0,klik:.6,bunyi:9,tx:3,tz:3,...o}), N=(o)=>({...npc0,duduk:0,omong:0,monster:false,tanda:'',st:'tunggu',t:1,x:3,z:3,ry:0,laju:0,step:0,tinggi:1,bawa:'kosong',hilang:false,...o});
 main(()=>{P.npc=[];P.kl=[];P.mon=[M('d','kejar',{laju:3.4,step:1.9})]}); O.darat=potret(PR.s,PR.potret.mon[0].r||PR.potret.mon[0],52,8,3,.8,3.1,2.6);
 main(()=>{P.mon=[M('s','ancang',{lama:9,kali:0})]}); O.seruduk=potret(PR.s,PR.potret.ser[0].r||PR.potret.ser[0],42,6,3,.86,3.1,2.1);
 for(const [j,az,w] of [['sonar',18,1.9],['asam',18,1.7],['tukik',24,1.9]]){ main(()=>{P.mon=[];P.kl=[{jenis:j,x:3,y:2,z:3,rumah:[3,2,3],st:'incar',t:.3,hp:3,rx:0,ry:0,f:1.2,vx:0,vy:0,vz:0,kena:0,kantuk:0,kali:0,sudut:0,umur:1,bunyi:9}]},8); let q=null; PR.s.traverse(o=>{ if(!q&&o.visible&&o.type==='Group'&&o.rotation.order==='YXZ'&&Math.abs(o.position.x-3)<.6&&Math.abs(o.position.y-2)<.9&&o.position.z>2) q=o }); O[j]=q?potret(PR.s,q,az,-6,q.position.x,q.position.y,q.position.z,w):null }
 const org=(o,az,el,cy,w,n=40)=>{ main(()=>{P.kl=[];P.mon=[];P.npc=[N(o)];P.sorot=null},n); const q=PR.potret.org[0]; const L2=[q.r||q]; for(const k of ['kop','kar'])if(q[k])L2.push(q[k]); return potret(PR.s,L2,az,el,3,cy,3,w) };
 O.penyamar=org({kepala:0,warna:2,monster:true,tanda:'leher'},14,2,1.36,.95); O.kembar=org({kepala:0,warna:7,masinis:1,tinggi:1.02},-16,0,1.38,1.0); O.leher=org({kepala:2,warna:3,monster:true,tanda:'leher'},-24,3,1.40,.85); O.tatap=org({kepala:1,warna:5,monster:true,tanda:'tatap'},4,0,1.50,.50); O.getar=org({kepala:1,warna:4,monster:true,tanda:'getar'},20,2,1.05,1.5,47); O.diam=org({kepala:2,warna:1,monster:true,tanda:'diam'},-8,0,1.22,.95); O.kaki=org({kepala:0,warna:6,monster:true,tanda:'kaki'},24,8,.32,.95);
 { S.mode='shop'; S.stock=[]; K.frame(1/30,S); const k=K.w.kios; O.penjual=potret(k.s,k.pj,0,2,0,1.52,-.62,1.5); for(const n in k.it){ const q=k.it[n]; q.visible=true; q.position.set(0,1,0); q.rotation.set(0,0,0); q.scale.setScalar(1); O['b_'+n]=potret(k.s,q,28,22,0,1.17,0,.74); q.visible=false } S.mode='peron' }
 S.pr=null; Object.assign(S,{mode:'run',len:1000,dist:500,v:8,glass:100,tr:null,trAt:1e9,ev:[],turn:0,lean:0,flash:0,shake:0,lamp:1,dead:null,listrik:true}); S.stand={on:1,walk:1,pos:506,dir:1,x:0,step:1.2,look:.4,hold:0,first:0}; for(let i=0;i<4;i++)K.frame(1/30,S); { const q=K.w.man; q.updateMatrixWorld(true); const e=q.matrixWorld.elements; O.palang=[K.w.scene,q,e] } 
 { const e=O.palang[2]; O.palang=potret(K.w.scene,K.w.man,14,4,e[12],e[13]+1.9,e[14],6.2) } S.stand=null;
 S.fly={on:1,ph:'on',p:0,f:50,x:0,stress:0,n:0}; for(let i=0;i<20;i++)K.frame(1/30,S); { const e=K.w.mjd.matrixWorld.elements; O.gumpal=potret(K.w.scene,K.w.mjd,0,0,e[12],e[13],e[14],1.75) } S.fly=null;
 S.bos={hp:3,st:'raung',t:.3,d:14,n:0,tng:0}; S.v=0; for(let i=0;i<40;i++){S.bos.t=.3;K.frame(1/30,S)} { const q=K.w.bos.g.position; O.ferrox=potret(K.w.scene,K.w.bos.g,38,4,q.x,q.y+.45,q.z,9.4,.9) } S.bos=null;
 return O }"""
KERTAS, TINTA = np.array([226, 210, 166]) / 255, np.array([43, 26, 16]) / 255
def cukil(png, pas=True):
    """PNG berlatar magenta -> cetakan litografi: warna pudar beberapa tingkat, bayangan diarsir tinta"""
    a = np.asarray(Image.open(io.BytesIO(png)).convert('RGB')).astype(float) / 255; bg = (a[..., 0] - a[..., 1] > .55) & (a[..., 2] - a[..., 1] > .55); h, w = bg.shape
    if pas:                                   # bingkai mengikuti bentuknya
        ys, xs = np.where(~bg); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; k = max((x1 - x0) / (W - 8), (y1 - y0) / (H - 8)); lw, lh = int(W * k), int(H * k); cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; P = max(lw, lh)
        a = np.pad(a, ((P, P), (P, P), (0, 0))); bg = np.pad(bg, P, constant_values=True); X0, Y0 = cx + P - lw // 2, cy + P - lh // 2; a = a[Y0:Y0 + lh, X0:X0 + lw]; bg = bg[Y0:Y0 + lh, X0:X0 + lw]
    else: lw = int(h * W / H); x0 = max(0, (w - lw) // 2); a = a[:, x0:x0 + lw]; bg = bg[:, x0:x0 + lw]
    n = 4; al = np.asarray(Image.fromarray(((~bg) * 255).astype('u1')).resize((W * n, H * n), Image.BOX)).astype(float) / 255; c = np.where(bg[..., None], 0, np.power(np.clip(a, 0, 1), .62)); c = np.asarray(Image.fromarray((c * 255).astype('u1')).resize((W * n, H * n), Image.BOX)).astype(float) / 255
    al1 = al.reshape(H, n, W, n).mean((1, 3)); C = c.reshape(H, n, W, n, 3).mean((1, 3)) / np.maximum(al1, .05)[..., None]; m = al1 > .45; L = C @ [.3, .59, .11]
    lo, hi = np.percentile(L[m], 2), np.percentile(L[m], 97); v = np.clip((L - lo) / max(.05, hi - lo), 0, 1); hal = np.asarray(Image.fromarray((v * 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.4))).astype(float) / 255; v = np.clip(v + (v - hal) * 1.2, 0, 1)
    warna = C / np.maximum(L, .04)[..., None]; warna = 1 + (np.clip(warna, 0, 2.2) - 1) * .72; tg = np.digitize(v, (.16, .36, .60, .82)) / 4; dasar = np.clip(warna * (.26 + .66 * tg)[..., None], 0, 1); o = np.clip(dasar * .80 + KERTAS * .20 * (.4 + tg[..., None]), 0, 1)
    Y, X = np.mgrid[:H, :W]; t = v < .07; t |= (v < .22) & ((X + Y) % 2 == 0); t |= (v < .36) & ((X + Y) % 3 == 0); t |= (v < .50) & ((X + Y) % 4 == 0) & (X % 2 == 0); p = np.pad(m, 1); dl = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]; t = (t & m) | (m & ~dl); o[t] = TINTA
    o = np.where(t[..., None], o, o * (KERTAS * .5 + .44)); q = np.zeros((H, W, 4), 'u1'); q[m, :3] = (o[m] * 255).astype('u1'); q[m, 3] = 255; return q
def simpan(q):
    m = q[..., 3] > 0; im = Image.fromarray(q[..., :3]).quantize(15, method=Image.MEDIANCUT, dither=Image.NONE); d = np.asarray(im).copy() + 1; d[~m] = 0; o = Image.fromarray(d.astype('u1'), 'P'); o.putpalette([0, 0, 0] + im.getpalette()[:45]); f = io.BytesIO(); o.save(f, 'PNG', transparency=0, bits=4, optimize=True); return base64.b64encode(f.getvalue()).decode(), o
def karcis():
    from huruf import bitmap
    q = np.zeros((H, W, 4), 'u1'); hx = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [255]; Y, X = np.mgrid[:H, :W]; a = .13; u, v = (X - 66) * np.cos(a) + (Y - 60) * np.sin(a), -(X - 66) * np.sin(a) + (Y - 60) * np.cos(a); isi = (np.abs(u) < 58) & (np.abs(v) < 33); isi &= ~(np.hypot(np.abs(u) - 58, v) < 6); q[isi] = hx('#dcc58a'); q[isi & (v < -14)] = hx('#b8543c'); q[isi & (v > -14) & (np.abs(v + 12) < 1)] = hx('#2b1a10')
    def tl(t, x, y, k, w):
        b, l = bitmap(t); m = np.zeros((H, W), bool); U, V = np.round((u - x) / k).astype(int), np.round((v - y) / k).astype(int); ok = (U >= 0) & (U < b.shape[1]) & (V >= 0) & (V < b.shape[0]); m[ok] = b[V[ok], U[ok]]; q[m & isi] = hx(w)
    tl('KARCIS', -34, -35, .92, '#efe2b4'); tl('Jebres', -50, -12, .95, '#2b1a10'); tl('Kursi 9', -50, 8, .85, '#2b1a10'); r = np.abs(np.hypot(u - 34, (v - 12)) - 13) < 1.7; q[r & isi] = hx('#a3231a'); q[isi & (np.abs((u - 34) - (v - 12)) < 1.6) & (np.hypot(u - 34, v - 12) < 13)] = hx('#a3231a')
    p2 = np.pad(isi, 1); q[isi & ~(p2[:-2, 1:-1] & p2[2:, 1:-1] & p2[1:-1, :-2] & p2[1:-1, 2:])] = hx('#2b1a10'); return q
def jalan():
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 792, 'height': 720}); g.on('pageerror', lambda e: print('GALAT', e))
        g.route('**/*', lambda r: r.fulfill(path=T + r.request.url.split('three@0.170.0/')[1], content_type='text/javascript', headers={'access-control-allow-origin': '*'}) if 'three@0.170.0/' in r.request.url else r.continue_() if r.request.url[:5] in ('file:', 'data:') else r.abort())
        g.goto('file://' + os.path.abspath('../index.html')); g.wait_for_function('window.K&&window.step&&window.pcUji', timeout=90000); g.wait_for_timeout(1500); g.evaluate('window.HOLD=1;window.UJI=1;K.size(792,720,1)'); r = g.evaluate(JS); b.close(); return r
if __name__ == '__main__':
    LEKAT = ('penyamar', 'kembar', 'leher', 'tatap', 'getar', 'diam', 'kaki', 'penjual', 'b_kaca'); R = jalan(); K = {}; ims = []
    for k, u in R.items():
        if not u: print('KOSONG', k); continue
        raw = base64.b64decode(u.split(',')[1]); K[k], im = simpan(cukil(raw, k not in LEKAT)); ims.append((k, im, raw)); print(k, len(K[k]), end=' ')
    K['karcis'], im = simpan(karcis()); LIHAT and im.convert('RGBA').resize((W * 4, H * 4), 0).save(LIHAT.replace('.png', '_k.png'))
    json.dump(K, open('../model/potret.json', 'w')); print(len(json.dumps(K)), 'byte')
    if LIHAT:
        C = 6; n = len(ims); s = Image.new('RGB', (C * W * 2, ((n + C - 1) // C) * H * 2), '#e2d2a6'); s2 = Image.new('RGB', (C * W * 2, ((n + C - 1) // C) * H * 2))
        for i, (k, im, raw) in enumerate(ims): z = im.convert('RGBA').resize((W * 2, H * 2), 0); s.paste(z, (i % C * W * 2, i // C * H * 2), z); s2.paste(Image.open(io.BytesIO(raw)).convert('RGB').resize((W * 2, H * 2)), (i % C * W * 2, i // C * H * 2))
        s.save(LIHAT); s2.save(LIHAT.replace('.png', '_asli.png'))
