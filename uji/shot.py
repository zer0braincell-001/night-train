"""shot.py index.html out.png kolom 'js yang mengembalikan array dataURL'  -> lembar kontak"""
import sys, base64, io, os
from playwright.sync_api import sync_playwright
from PIL import Image
idx, out, cols, js = sys.argv[1], sys.argv[2], int(sys.argv[3]), open(sys.argv[4]).read()
W,H=int(os.environ.get('VW',780)),int(os.environ.get('VH',360)); T='/home/claude/kerja/package/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_page(viewport={'width':W,'height':H})
    g.on('pageerror',lambda e:print('GALAT',e)); g.on('console',lambda m:print('konsol',m.text[:300]) if m.type=='error' and 'net::' not in m.text and 'Failed to load' not in m.text else None)
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif 'fonts.googleapis' in u: r.fulfill(body="@font-face{font-family:'Jersey 15';src:url(https://fonts.gstatic.com/j.woff2)}",content_type='text/css')
        elif 'j.woff2' in u: r.fulfill(path='/home/claude/kerja/font/package/files/jersey-15-latin-400-normal.woff2',content_type='font/woff2',headers={'access-control-allow-origin':'*'}) # jersey
        elif u.startswith('file:') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); g.goto('file://'+os.path.abspath(idx)); g.wait_for_selector('#go:enabled',timeout=40000); g.evaluate("window.HOLD=1;window.UJI=%d" % (0 if os.environ.get("CERITA") else 1))
    g.evaluate("""()=>{window.lari=(n,dt=1/30)=>{for(let i=0;i<n;i++)step(dt)};window.foto=(dt=1/30)=>{K.frame(dt,S);ui();return document.getElementById('cv').toDataURL('image/jpeg',.9)}}""")
    r=g.evaluate(js)
    if r and isinstance(r,list) and r and str(r[0]).startswith('data:'):
        im=[Image.open(io.BytesIO(base64.b64decode(x.split(',')[1]))) for x in r]; w,h=im[0].size; s=Image.new('RGB',(w*cols,h*((len(im)+cols-1)//cols)))
        for i,q in enumerate(im): s.paste(q,(i%cols*w,i//cols*h))
        s.save(out); print(out,s.size)
    else: print(r)
    if os.environ.get('UI'): g.screenshot(path=os.environ['UI'])
    b.close()
