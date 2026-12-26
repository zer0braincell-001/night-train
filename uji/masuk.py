"""masuk.py [ambang_cm] [nama...]: benda mana di stasiun yang menembus benda lain, dan sedalam apa.
Menyisipkan pencatat ke salinan index.html: tiap potong bentuk diberi label fungsi pembuatnya (bangku, tembok, pot, ...) dan letak barisnya, lalu titik-titik di permukaannya diuji apakah berada di dalam bentuk tertutup lain."""
import sys, os, json, subprocess
import numpy as np
from playwright.sync_api import sync_playwright
AMB=float(sys.argv[1])/100 if len(sys.argv)>1 else .015; CARI=sys.argv[2:]; D=os.path.dirname(os.path.abspath(__file__)); T='/home/claude/kerja/package/'
h=open(os.path.join(D,'..','index.html')).read()
a="const add2 = (geo, m, x = 0, y = 0, z = 0, ry = 0, p = g) => { const o = new THREE.Mesh(geo, m);"; assert h.count(a)==1
h=h.replace(a,a+" { const f = new Error().stack.split('\\n').slice(2).map((q) => (q.match(/at (?:(\\S+) \\()?.*?:(\\d+):(\\d+)\\)?$/) || []).slice(1, 4)); let i = f.findIndex((q) => q[0] === 'bangun'); i = i < 0 ? f.length : i; const c = f.slice(0, Math.max(0, i - 1)).filter((q) => q[0] && !/map|forEach|from|Array/.test(q[0])); o.tag = (c.length ? c.at(-1)[0] : 'add2') + '@' + (f[i - 1] || [])[1] + ':' + (f[i - 1] || [])[2]; }")
a="const satukan = () => { g.updateMatrixWorld(true);"; assert h.count(a)==1
h=h.replace(a,a+" (window.BNDL ??= []).push((() => { const L = []; g.traverse((o) => { if (!o.isMesh) return; const e = (o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone()).applyMatrix4(o.matrixWorld); let r = o; while (r.parent && r.parent !== g) r = r.parent; L.push({ t: o.tag || o.parent?.tag || '?', r: r.id, p: Array.from(e.attributes.position.array, (v) => +v.toFixed(4)) }); }); return L; })());")
f='/tmp/masuk.html'; open(f,'w').write(h)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(viewport={'width':780,'height':360})
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); g.goto('file://'+f); g.wait_for_selector('#pbk.siap',timeout=120000); S=g.evaluate("window.BNDL"); b.close()
print('stasiun',len(S),[len(q) for q in S]); pickle=__import__('pickle'); pickle.dump(S,open('/tmp/masuk.pkl','wb'))
sys.path.insert(0,D); import masuk_hitung; masuk_hitung.jalan(S,AMB,CARI)
