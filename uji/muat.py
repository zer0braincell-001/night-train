"""muat.py folder alamat: catat persen saat halaman dimuat lewat jaringan lambat."""
import sys, os, time
from playwright.sync_api import sync_playwright
out,url=sys.argv[1],sys.argv[2]; T='/home/claude/kerja/package/'; os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); g=b.new_context(viewport={'width':780,'height':360},has_touch=True,is_mobile=True).new_page(); g.on('pageerror',lambda e:print('GALAT',e))
    def rt(r):
        u=r.request.url
        if 'three@0.170.0/' in u: r.fulfill(path=T+u.split('three@0.170.0/')[1],content_type='text/javascript',headers={'access-control-allow-origin':'*'})
        elif u.startswith('http://127.0.0.1') or u.startswith('data:'): r.continue_()
        else: r.abort()
    g.route('**/*',rt); g.add_init_script("""window.CT=[];const t0=performance.now();let l='';setInterval(()=>{const e=document.getElementById('pbkP');if(e&&e.textContent!==l){l=e.textContent;CT.push([Math.round(performance.now()-t0),l])}},15)""")
    g.goto(url,wait_until='commit'); t=time.time(); n=0
    while time.time()-t<60:
        try: g.screenshot(path=f'{out}/{n}.png',timeout=20000); n+=1
        except Exception as e: print('foto',str(e)[:60])
        if g.evaluate("document.getElementById('pbk')?.classList.contains('siap')||false"): break
        g.wait_for_timeout(700)
    g.wait_for_timeout(600); g.screenshot(path=f'{out}/siap.png'); print(n,g.evaluate("CT.map(q=>q.join(':')).join(' ')")); g.tap('#pbk'); g.wait_for_timeout(1200); print(g.evaluate("[S.mode,S.rumah,jedaOnUji?.()]") if g.evaluate("typeof jedaOnUji!=='undefined'") else g.evaluate("[S.mode,S.rumah,document.getElementById('jd').hidden]")); b.close()
