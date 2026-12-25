"""Uji cepat: buka index.html di Chrome tanpa layar, main beberapa detik, simpan tangkapan layar.
Butuh playwright dan akses ke cdn.jsdelivr.net. Kalau CDN diblokir: `npm pack three@0.170.0`, ekstrak, lalu isi THREE_LOKAL."""
import os
from playwright.sync_api import sync_playwright
THREE_LOKAL = os.environ.get('THREE_LOKAL', '')   # folder berisi build/ dan examples/
idx = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html'))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    g = b.new_page(viewport={'width': 780, 'height': 360}); g.on('pageerror', lambda e: print('GALAT', e))
    if THREE_LOKAL: g.route('**/npm/three@0.170.0/**', lambda r: r.fulfill(path=THREE_LOKAL + '/' + r.request.url.split('three@0.170.0/')[1], content_type='text/javascript', headers={'access-control-allow-origin': '*'}))
    g.goto(idx); g.wait_for_selector('#go:enabled', timeout=90000); g.evaluate('window.UJI=1'); g.click('#go'); g.wait_for_timeout(3000); g.screenshot(path='peron.png')
    g.evaluate("S.pr.mon.length=0;S.pr.yakin=1;S.pr.aksi={k:'lok'};aksi()"); g.wait_for_timeout(3000); g.screenshot(path='kabin.png'); print(g.evaluate('[S.mode, S.dist.toFixed(0)]')); b.close()
