"""Ikon tombol Tembak dan Tendang: model senapan dan tungkai sendiri difoto dari samping, lalu diperkecil jadi gambar piksel 4 warna.
Jalankan dari folder ini: THREE_LOKAL=/folder/three python3 ikon.py  -> ../src/ikon.css (butuh playwright, pillow, numpy)"""
import json, base64, io, os
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
T = os.environ['THREE_LOKAL']; M = {n: json.load(open(f'../model/{n}.json')) for n in ('senapan', 'tungkai', 'senjata')}
H = '''<body><script type=importmap>{"imports":{"three":"http://x/three/build/three.module.js"}}</script><script type=module>
import * as THREE from 'three'; const M=%s, raw=(b,A)=>new A(Uint8Array.from(atob(b),c=>c.charCodeAt(0)).buffer), G={};
for(const f in M)for(const k in M[f]){const q=M[f][k],b=new THREE.BufferGeometry();b.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(raw(q.p,Int16Array),v=>v/32767*q.s),3));b.setIndex(new THREE.BufferAttribute(raw(q.i,Uint16Array),1));b.computeVertexNormals();G[k]=b}
const r=new THREE.WebGLRenderer({alpha:true,preserveDrawingBuffer:true}); r.outputColorSpace=THREE.LinearSRGBColorSpace;
window.foto=(isi,W,H,cx,cy,w)=>{r.setSize(W*12,H*12,false);const s=new THREE.Scene(),m=new THREE.MeshLambertMaterial({color:'#fff',side:2}),d=new THREE.DirectionalLight('#fff',3.0);d.position.set(-1.2,3,1.6);s.add(d,new THREE.AmbientLight('#fff',.45));const g=new THREE.Group();s.add(g);for(const [k,p,rt,c] of isi){const o=new THREE.Mesh(G[k],c?new THREE.MeshLambertMaterial({color:c,side:2}):m);o.position.set(...p);o.rotation.set(...rt);g.add(o)}const h=w*H/W,c=new THREE.OrthographicCamera(-w/2,w/2,h/2,-h/2,-5,5);c.position.set(1,cy,cx);c.up.set(0,1,0);c.lookAt(0,cy,cx);window.G4=g;r.setClearColor(0,0);r.render(s,c);return r.domElement.toDataURL()}; document.title='siap'</script>''' % json.dumps(M)
def rute(r): r.fulfill(body=H, content_type='text/html') if r.request.url.endswith('/i') else r.fulfill(path=T + '/' + r.request.url.split('/three/')[1], content_type='text/javascript')
# kamera melihat ke -x: +z ada di kiri layar, jadi laras (-z) perlu dibalik lewat cermin di bawah
SEN = [['laras', [0, 0, 0], [0, 0, 0], '#c9c9c9'], ['badan', [0, 0, 0], [0, 0, 0], None], ['palu', [0, .031, .086], [.5, 0, 0], None]]
KAKI = [['paha', [0, 0, 0], [-1.02, 0, 0], None], ['betis', [0, -.225, .366], [-1.50, 0, 0], None]]
def piksel(img, W, H, cermin, putar=0, ambang=.42):
    a = np.array(img).astype(float) / 255
    if cermin: a = a[:, ::-1]
    if putar: a = np.array(Image.fromarray((a * 255).astype('u1')).rotate(putar, resample=Image.BICUBIC)).astype(float) / 255
    a = a.reshape(H, 12, W, 12, 4).mean((1, 3)); al = a[..., 3]; lum = a[..., :3].max(-1) / np.maximum(al, .05); return al > ambang, lum
def warna(ms, lum, batas=(.30, .62, .90), pal=('#5b4a34', '#a8946a', '#dccb9b', '#fff4cf')):
    H, W = ms.shape; o = np.zeros((H, W, 4), 'u1'); hx = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [255]
    q = lum[ms]; lo, hi = np.percentile(q, 4), np.percentile(q, 97); n = (lum - lo) / (hi - lo)
    for i, c in enumerate(pal): m = ms & (n >= ([-9] + list(batas))[i]); o[m] = hx(c)
    return o
def tepi(o):
    ms = o[..., 3] > 0; p = np.pad(ms, 1); d = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]; o[d & ~ms] = [18, 9, 7, 255]; return o
def titik(o, L, c):
    for x, y in L:
        if 0 <= y < o.shape[0] and 0 <= x < o.shape[1] and o[y, x, 3] == 0: o[y, x] = [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [255]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(); g.on('pageerror', lambda e: print('GALAT', e)); g.route('http://x/**', rute); g.goto('http://x/i'); g.wait_for_function("document.title==='siap'")
    buka = lambda isi, W, H, cx, cy, w: Image.open(io.BytesIO(base64.b64decode(g.evaluate('(a)=>foto(...a)', [isi, W, H, cx, cy, w]).split(',')[1]))).convert('RGBA')
    W, H = 40, 16; ms, lu = piksel(buka(SEN, W, H, -.165, -.035, .84), W, H, False); print('senapan', ms.sum(), ms.any(0).argmax(), W - ms.any(0)[::-1].argmax()); S_ = (ms, lu)
    W2, H2 = 32, 22; mk, lk = piksel(buka(KAKI, W2, H2, .40, -.16, 1.28), W2, H2, False); print('kaki', mk.sum(), mk.any(0).argmax(), W2 - mk.any(0)[::-1].argmax())
    RF = [['bedil', [0, 0, 0], [0, 0, 0], None], ['kunci', [0, .03, 0], [0, 0, 0], None]]; TS = [['kejut', [0, 0, 0], [0, 0, 0], None]]
    R_ = piksel(buka(RF, 40, 16, -.170, -.030, 1.14), 40, 16, False, 0, .26); T_ = piksel(buka(TS, 40, 16, -.035, -.040, .56), 40, 16, False, 0, .30); b.close()
def ramp(ms, lum, wilayah, pal):
    """Warnai satu wilayah dengan gradasinya sendiri, supaya kayu/baja dan sol/kulit/celana terbaca beda."""
    m = ms & wilayah; o = np.zeros((*ms.shape, 4), 'u1')
    if m.any(): o = warna(m, lum, pal=pal)
    return o
def gabung(*L):
    o = L[0].copy()
    for q in L[1:]: m = q[..., 3] > 0; o[m] = q[m]
    return o
BAJA = ('#4d5a63', '#8597a1', '#bccbd2', '#f4fbff'); KAYU = ('#5e2c10', '#9a5422', '#cf8238', '#f7bd6c'); KULIT = ('#3a2414', '#6e4524', '#a87038', '#e6b26a'); KAIN = ('#2c3d55', '#48617f', '#7391b0', '#abc6de')
ms, lu = S_; Y, X = np.mgrid[:ms.shape[0], :ms.shape[1]]; kayu = (X < 10) | ((Y > 9) & (X > 13) & (X < 22)); a = gabung(ramp(ms, lu, ~kayu, BAJA), ramp(ms, lu, kayu, KAYU))
a = tepi(a); titik(a, [(x, y) for x, y in ((36, 5), (37, 5), (38, 5), (39, 5), (36, 4), (37, 4), (36, 6), (37, 6), (37, 2), (38, 1), (37, 8), (38, 9))], '#ffd45a')
ms, lu = mk, lk; Y, X = np.mgrid[:ms.shape[0], :ms.shape[1]]; sepatu = X < 13; k = gabung(ramp(ms, lu, ~sepatu, KAIN), ramp(ms, lu, sepatu, KULIT))
kiri = ms.argmax(1)
for y in range(ms.shape[0]):
    if ms[y].any() and kiri[y] < 8: k[y, kiri[y]] = [231, 220, 190, 255]
k = tepi(k); titik(k, [(3, 11), (2, 11), (1, 11), (3, 7), (2, 6), (1, 5), (3, 15), (2, 16), (1, 17)], '#ffd45a')
KUNING = ('#6b4708', '#b07c18', '#e6b338', '#ffe58a'); TEMB = ('#6e2b12', '#b0522a', '#e08248', '#ffbe8c'); PUTIH = ('#8f8a78', '#c9c3ac', '#efe8d0', '#ffffff')
ms, lu = R_; Y, X = np.mgrid[:16, :40]; baja = ((Y <= 5) & (X >= 9)) | ((Y == 6) & (X >= 27)) | (X <= 1); rf = gabung(ramp(ms, lu, ~baja, KAYU), ramp(ms, lu, baja, BAJA)); rf = tepi(rf)
ms, lu = T_; atas = Y <= 6; kot = (X >= 9) & (X <= 16) & atas; pita = kot & ((X <= 10) | (X >= 16)); kump = (X >= 17) & (X <= 26) & atas; isol = (X >= 27) & (X <= 29); ujung = X >= 30
pel = (Y >= 7) & (X >= 9); L = [(~(kot | kump | isol | ujung | pel), KULIT), (kot, KAYU), (pita, KUNING), (kump, TEMB), (isol, PUTIH), (ujung, KUNING), (pel & ~isol & ~ujung, KUNING)]; ts = gabung(*[ramp(ms, lu, w, q) for w, q in L])
for x in (19, 21, 23, 25): m = ms & kump & (X == x); ts[m] = [94, 34, 14, 255]          # lilitan kawat
ts = tepi(ts); X9 = np.where(ts[..., 3].any(0))[0].max(); titik(ts, [(min(39, X9 + dx), 3 + dy) for dx, dy in ((1, 0), (2, -1), (1, -2), (3, 1), (2, 2), (4, -2), (3, -3), (4, 3), (1, 1))], '#9fe0ff')
# gerbong dilihat dari samping, 40 x 18
gbg = np.zeros((18, 40, 4), 'u1'); hx3 = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [255]
gbg[4:14, 2:38] = hx3('#8a2f22'); gbg[4, 2:38] = hx3('#c25a3e'); gbg[12:14, 2:38] = hx3('#5e1c14'); gbg[2:4, 3:37] = hx3('#6b7b76'); gbg[1, 6:34] = hx3('#93a39c'); gbg[11, 2:38] = hx3('#d9a43c')
for x9 in (5, 11, 25, 31): gbg[6:10, x9:x9 + 4] = hx3('#ffd98a'); gbg[6, x9:x9 + 4] = hx3('#fff1c4')
gbg[5:13, 18:22] = hx3('#2a100b'); gbg[14, 3:37] = hx3('#2f3a38')
for x9 in (6, 10, 28, 32): gbg[14:17, x9:x9 + 3] = hx3('#a9b6b0'); gbg[15, x9 + 1] = hx3('#4d5a56')
gbg = tepi(gbg)
# panah memutar untuk tombol isi peluru: 30 x 30, digambar langsung
Yv, Xv = np.mgrid[:30, :30]; dx, dy = Xv - 14.5, Yv - 14.5; rr = np.hypot(dx, dy); an = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360; isi = np.zeros((30, 30, 4), 'u1')
isi[rr < 14.4] = [10, 15, 14, 215]; cin = (rr > 10.2) & (rr < 13.2) & (an > 48) & (an < 352); isi[cin] = [220, 203, 155, 255]; isi[cin & (dx + dy > 6)] = [168, 148, 106, 255]; isi[cin & (dx + dy < -9)] = [255, 244, 207, 255]
for q9 in range(7): isi[max(0, 3 - (6 - q9)):min(30, 3 + (6 - q9) + 1), 14 + q9] = [255, 212, 90, 255]      # mata panah menghadap kanan di puncak cincin
def url(o):
    f = io.BytesIO(); Image.fromarray(o).save(f, 'PNG'); return 'url(data:image/png;base64,' + base64.b64encode(f.getvalue()).decode() + ')'
open('../src/ikon.css', 'w').write(f'#fire i,#gnt.sg i,#gbr .sg{{background-image:{url(a)}}}#fire.rf i,#gnt.rf i,#gbr .rf{{background-image:{url(rf)}}}#str i,#gbr .ts{{background-image:{url(ts)}}}#tdg i{{background-image:{url(k)}}}#isi::before{{background-image:{url(isi)}}}#gbg i{{background-image:{url(gbg)}}}')
if os.environ.get('LIHAT'): Image.fromarray(a).save(os.environ['LIHAT'] + '/a.png'); Image.fromarray(k).save(os.environ['LIHAT'] + '/k.png'); Image.fromarray(rf).save(os.environ['LIHAT'] + '/rf.png'); Image.fromarray(ts).save(os.environ['LIHAT'] + '/ts.png')
