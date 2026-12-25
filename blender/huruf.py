"""Huruf judul "Jebres": dibuat dari nol di berkas ini, tanpa huruf unduhan. Gaya papan stasiun awal 1900-an (garis tengah rendah, kaki melebar), dipotong ke kisi piksel.
Huruf besar setinggi 18 piksel, huruf kecil = huruf besar mungil setinggi 13 piksel. Jalankan: python3 huruf.py  -> ../model/jebres.woff2"""
import numpy as np, sys, os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
SS = 6
class Kanvas:
    def __init__(s, W, H, dasar=5):
        s.W, s.H, s.d = int(np.ceil(W)), H, dasar; n = SS; s.Y, s.X = np.mgrid[0:(H + dasar + 3) * n, 0:(s.W + 6) * n]; s.X = (s.X + .5) / n - 3; s.Y = (s.Y + .5) / n - dasar; s.m = np.zeros(s.X.shape, bool)
    def garis(s, x1, y1, x2, y2, w, w2=None):
        w2 = w if w2 is None else w2; dx, dy = x2 - x1, y2 - y1; L = np.hypot(dx, dy); t = ((s.X - x1) * dx + (s.Y - y1) * dy) / L ** 2; e = np.abs((s.X - x1) * dy - (s.Y - y1) * dx) / L
        s.m |= (t >= 0) & (t <= 1) & (e <= (w + (w2 - w) * t) / 2)
    def kotak(s, x1, y1, x2, y2, isi=True): q = (s.X >= x1) & (s.X <= x2) & (s.Y >= y1) & (s.Y <= y2); s.m = s.m | q if isi else s.m & ~q
    def cincin(s, cx, cy, rx, ry, wx, wy, a0=0, a1=360, p=2.35):
        """cincin lonjong; wx tebal di sisi, wy tebal di puncak; a0..a1 derajat berlawanan jarum jam dari kanan"""
        u, v = np.abs((s.X - cx) / rx), np.abs((s.Y - cy) / ry); lu = u ** p + v ** p <= 1; iu, iv = np.abs((s.X - cx) / max(.1, rx - wx)), np.abs((s.Y - cy) / max(.1, ry - wy)); dl = iu ** p + iv ** p < 1
        a = (np.degrees(np.arctan2((s.Y - cy) / ry, (s.X - cx) / rx)) - a0) % 360; s.m |= lu & ~dl & (a <= (a1 - a0) if a1 - a0 < 360 else True)
    def titik(s, cx, cy, r): s.m |= np.hypot(s.X - cx, s.Y - cy) <= r
    def segi(s, P):
        P = np.array(P, float); d = np.ones(s.X.shape, bool); A = np.roll(P, -1, 0) - P; k = np.sign(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))
        for (x, y), (a, b) in zip(P, A): d &= k * (a * (s.Y - y) - b * (s.X - x)) >= 0
        s.m |= d
    def piksel(s, n=None): n = n or SS; h, w = s.m.shape; return s.m.reshape(h // n, n, w // n, n).mean((1, 3)) >= .5
def glif(c, H, t, r):
    """t = tebal batang, r = tebal garis tipis"""
    b = round(H * .36); W = round(H * .62); k = Kanvas(H * 1.3, H); f = max(1, round(t * .34))      # b = tinggi garis tengah, f = lebar kaki
    def tiang(x, y0=0, y1=H, atas=1, bawah=1):
        k.kotak(x, y0, x + t, y1)
        if bawah: k.kotak(x - f, y0, x + t + f, y0 + 1); k.segi([(x - f * .3, y0 + 1), (x + t + f * .3, y0 + 1), (x + t, y0 + 3), (x, y0 + 3)])
        if atas: k.kotak(x - f, y1 - 1, x + t + f, y1); k.segi([(x, y1 - 3), (x + t, y1 - 3), (x + t + f * .3, y1 - 1), (x - f * .3, y1 - 1)])
    def ujung(x, y0, y1): k.kotak(x - r, y0, x, y1)                     # taji di ujung palang
    a = f
    if c == 'A': W += 1; k.segi([(a, 0), (a + r, 0), (a + W / 2 + r * .2, H), (a + W / 2 - r * 1.0, H)]); k.segi([(a + W - t, 0), (a + W, 0), (a + W / 2 + t * .42, H), (a + W / 2 - t * .72, H)]); k.kotak(a + 2, b - r - 1, a + W - 2, b - 1); k.kotak(a - f, 0, a + r + f, 1); k.kotak(a + W - t - f, 0, a + W + f, 1); w = W + 2 * f
    elif c == 'B': tiang(a); k.cincin(a + W * .40, b + (H - b) / 2, W * .52, (H - b) / 2, t, r, -90, 90); k.cincin(a + W * .42, b / 2 + r / 2, W * .58, b / 2 + r / 2, t, r, -90, 90); [k.kotak(a, y, a + W * .43, y + r) for y in (0, b, H - r)]; w = W + 2 * f - .5
    elif c in 'CG':
        k.cincin(a + W / 2, H / 2, W / 2 + .5, H / 2, t, r, 38, 322); k.kotak(a + W - r + .5, H - 6, a + W + .5, H - 1.4)
        if c == 'G': k.kotak(a + W - t + .5, 1.2, a + W + .5, b + 1); k.kotak(a + W * .5, b + 1 - r, a + W + 1.5, b + 1)
        w = W + f + (2 if c == 'G' else 1)
    elif c == 'D': tiang(a); k.cincin(a + W * .40, H / 2, W * .66, H / 2, t, r, -90, 90); [k.kotak(a, y, a + W * .42, y + r) for y in (0, H - r)]; w = W + 2 * f + .5
    elif c in 'EF':
        tiang(a, bawah=1); W -= 1; k.kotak(a, H - r, a + W, H); ujung(a + W, H - 5, H); k.kotak(a, b, a + W - 2, b + r); ujung(a + W - 2, b - 1, b + r + 1)
        if c == 'E': k.kotak(a, 0, a + W + .5, r); ujung(a + W + .5, 0, 5)
        w = W + 2 * f
    elif c == 'H': W += 1; tiang(a); tiang(a + W - t); k.kotak(a, b, a + W, b + r); w = W + 2 * f
    elif c == 'I': tiang(a); w = t + 2 * f
    elif c == 'J': W -= 2; k.kotak(a + W - t, 1, a + W, H); k.kotak(a + W - t - f, H - 1, a + W + f, H); k.kotak(a + W - t - f - 1, H - 1, a + W, H); k.cincin(a + W / 2 - .5, 2.2, W / 2 + .5, 5.6, t, r, 180, 360); k.titik(a + 1.4, 2.6, t * .62); w = W + 2 * f
    elif c == 'K': tiang(a); k.segi([(a + t, b - 1), (a + t, b + r + .6), (a + W - r - .6, H), (a + W + .6, H)]); k.segi([(a + t + 1.2, b + 2.4), (a + W - t + .5, 0), (a + W + 1, 0), (a + t + 3.4, b + 4.6)]); k.kotak(a + W - r - f, H - 1, a + W + f + .5, H); k.kotak(a + W - t, 0, a + W + f + .5, 1); w = W + 2 * f + 1
    elif c == 'L': W -= 1; tiang(a); k.kotak(a, 0, a + W, r); ujung(a + W, 0, 5.4); w = W + 2 * f - 1
    elif c == 'M': W = round(H * .84); k.kotak(a, 0, a + r, H); k.kotak(a - f, 0, a + r + f, 1); k.kotak(a + W - t, 0, a + W, H); k.kotak(a + W - t - f, 0, a + W + f, 1); k.kotak(a - f, H - 1, a + r, H); k.kotak(a + W - t, H - 1, a + W + f, H); m_ = a + W / 2 - .4; k.segi([(a, H), (a + t, H), (m_ + t * .4, b), (m_ - t * .45, b)]); k.segi([(a + W - r, H), (a + W, H), (m_ + r * .5, b), (m_ - r * .5, b)]); w = W + 2 * f
    elif c == 'N': W += 1; k.kotak(a, 0, a + r, H); k.kotak(a - f, 0, a + r + f, 1); k.kotak(a + W - r, 0, a + W, H); k.kotak(a + W - r - f, H - 1, a + W + f, H); k.kotak(a - f, H - 1, a + r, H); k.segi([(a, H), (a + t, H), (a + W, 0), (a + W - t, 0)]); w = W + 2 * f
    elif c in 'OQ0': W += 1 if c != '0' else -1; k.cincin(a + W / 2, H / 2, W / 2, H / 2, t, r); w = W + 2 * f - 1; c == 'Q' and k.segi([(a + W * .45, 4.6), (a + W * .62, 5.4), (a + W + 1.6, -2.4), (a + W - 1.6, -2.4)])
    elif c == 'P': tiang(a); k.cincin(a + W * .40, b - 1 + (H - b + 1) / 2, W * .60, (H - b + 1) / 2, t, r, -90, 90); [k.kotak(a, y, a + W * .42, y + r) for y in (b - 1, H - r)]; w = W + 2 * f
    elif c == 'R': tiang(a); k.cincin(a + W * .40, b + (H - b) / 2, W * .58, (H - b) / 2, t, r, -90, 90); [k.kotak(a, y, a + W * .42, y + r) for y in (b, H - r)]; k.segi([(a + W * .36, b + .6), (a + W * .36 + t + .6, b + .6), (a + W + 1, 0), (a + W + 1 - t, 0)]); k.kotak(a + W - 1.4, 0, a + W + f + 1, 1); w = W + 2 * f + 1
    elif c == 'S':
        hb = b + 1.0; k.cincin(a + W / 2, hb + (H - hb) / 2 - r * .25, W / 2, (H - hb) / 2 + r * .25, t, r, 40, 252); k.cincin(a + W / 2, hb / 2 + r * .45, W / 2 + .3, hb / 2 + r * .45, t, r, -152, 82); k.garis(a + t * .55, hb + 2.6, a + W - t * .55, hb - 1.6, t * 1.02); k.kotak(a + W - r, H - 5.4, a + W, H - 1.2); k.kotak(a - .2, 1.0, a + r - .2, 5.0); w = W + f + 1
    elif c == 'T': W += 1; tiang(a + (W - t) / 2, atas=0); k.kotak(a - .2, H - r, a + W + .2, H); k.kotak(a - .2, H - 5, a - .2 + r, H); ujung(a + W + .2, H - 5, H); w = W + 2 * f - 1
    elif c == 'U': W += 1; k.kotak(a, H * .3, a + t, H); k.kotak(a + W - r, H * .3, a + W, H); k.cincin(a + W / 2, H * .34, W / 2, H * .34, t, r, 180, 360); k.kotak(a - f, H - 1, a + t + f, H); k.kotak(a + W - r - f, H - 1, a + W + f, H); k.kotak(a + W - r, H * .2, a + W, H * .4); w = W + 2 * f
    elif c == 'V': W += 1; k.segi([(a, H), (a + t, H), (a + W / 2 + t * .45, 0), (a + W / 2 - t * .4, 0)]); k.segi([(a + W - r, H), (a + W, H), (a + W / 2 + t * .45, 0), (a + W / 2 - r * .3, 0)]); k.kotak(a - f, H - 1, a + t + f, H); k.kotak(a + W - r - f, H - 1, a + W + f, H); w = W + 2 * f
    elif c == 'W': W = round(H * .92); q = W / 2 + .8; [(k.segi([(x, H), (x + t, H), (x + q / 2 + t * .4, 0), (x + q / 2 - t * .5, 0)]), k.segi([(x + q - r, H), (x + q, H), (x + q / 2 + t * .4, 0), (x + q / 2 - r * .4, 0)])) for x in (a, a + W - q)]; k.kotak(a - f, H - 1, a + t + f, H); k.kotak(a + W - r - f, H - 1, a + W + f, H); w = W + 2 * f
    elif c == 'X': k.segi([(a, H), (a + t, H), (a + W, 0), (a + W - t, 0)]); k.segi([(a + W - r, H), (a + W, H), (a + r, 0), (a, 0)]); [k.kotak(x - f, y, x + l + f, y + 1) for x, y, l in ((a, H - 1, t), (a + W - r, H - 1, r), (a, 0, r), (a + W - t, 0, t))]; w = W + 2 * f
    elif c == 'Y': W += 1; tiang(a + (W - t) / 2, 0, b + 1, atas=0); m_ = a + W / 2; k.segi([(a, H), (a + t, H), (m_ + t / 2, b), (m_ - t / 2, b)]); k.segi([(a + W - r, H), (a + W, H), (m_ + t / 2, b), (m_ + t / 2 - r, b)]); k.kotak(a - f, H - 1, a + t + f, H); k.kotak(a + W - r - f, H - 1, a + W + f, H); w = W + 2 * f
    elif c == 'Z': k.kotak(a, H - r, a + W, H); k.kotak(a, 0, a + W, r); k.segi([(a + W - t, H), (a + W, H), (a + t, 0), (a, 0)]); k.kotak(a, H - 5, a + r, H); ujung(a + W, 0, 5); w = W + 2 * f
    elif c == '1': k.kotak(a + 2, 0, a + 2 + t, H); k.segi([(a - .5, H - 5), (a - .5, H - 3), (a + 2.5, H), (a + 2.5, H - 3)]); k.kotak(a, 0, a + t + 4, 1.2); w = t + 4 + f
    elif c == '2': W -= 1; k.cincin(a + W / 2, H - 5.4, W / 2, 5.4, t, r, -30, 175); k.segi([(a + W - t + .4, H - 6.4), (a + W - .2, H - 7.0), (a + t, r), (a, r)]); k.kotak(a, 0, a + W, r + .4); ujung(a + W, 0, 4.4); w = W + f + 1
    elif c == '3': W -= 1; k.cincin(a + W / 2 - .4, H * .74, W / 2 - .3, H * .26, t, r, -90, 150); k.cincin(a + W / 2 - .4, H * .28, W / 2 + .3, H * .28, t, r, -150, 90); k.kotak(a + W * .3, H * .5 - r / 2, a + W * .5, H * .5 + r / 2 + .3); w = W + f + 1
    elif c == '4': k.kotak(a + W - t - 2, 0, a + W - 2, H); k.segi([(a - .5, b - 1), (a + 1.7, b - 1), (a + W - 2, H), (a + W - 3.8, H)]); k.kotak(a - .5, b - 2, a + W + .5, b - 2 + r); w = W + f + 1
    elif c == '5': W -= 1; k.kotak(a + .6, H - r, a + W - .4, H); k.kotak(a + .6, H * .5, a + .6 + r, H); k.cincin(a + W / 2 - .4, H * .31, W / 2 + .3, H * .31, t, r, -150, 128); w = W + f + 1
    elif c in '69':
        W -= 1; k.cincin(a + W / 2, H * .31, W / 2, H * .31, t, r); k.kotak(a, H * .3, a + t, H * .62); k.cincin(a + W * .5, H * .62, W / 2, H * .38, t, r, 62, 180); w = W + f + 1
        if c == '9': j = k.d * SS; q = k.m[j:j + H * SS]; i0 = int(3 * SS); q[:, i0 + a * SS:i0 + (a + W) * SS] = q[::-1, i0 + a * SS:i0 + (a + W) * SS][:, ::-1].copy()
    elif c == '7': W -= 1; k.kotak(a, H - r - .4, a + W, H); k.kotak(a, H - 4.6, a + r, H); k.segi([(a + W - t, H - 1), (a + W, H - 1), (a + W * .5, 0), (a + W * .5 - t, 0)]); w = W + f + 1
    elif c == '8': W -= 1; k.cincin(a + W / 2, H * .745, W / 2 - .4, H * .255, t, r); k.cincin(a + W / 2, H * .275, W / 2 + .3, H * .275, t, r); w = W + f + 1
    elif c == '.': k.kotak(a, 0, a + t, 3); w = t + 2 * f - 1
    elif c == ',': k.kotak(a, 0, a + t, 3); k.segi([(a + t - r, 0), (a + t, 0), (a + t - 2, -3), (a, -3)]); w = t + 2 * f - 1
    elif c == ':': k.kotak(a, 1, a + t, 4); k.kotak(a, H * .5, a + t, H * .5 + 3); w = t + 2 * f - 1
    elif c == '!': k.kotak(a, 0, a + t, 3); k.segi([(a - .3, H), (a + t + .3, H), (a + t - .8, 5), (a + .8, 5)]); w = t + 2 * f - 1
    elif c == '?': W -= 2; k.cincin(a + W / 2, H - 5, W / 2, 5, t, r, -70, 170); k.kotak(a + W / 2 - t / 2, 5, a + W / 2 + t / 2, H - 9); k.kotak(a + W / 2 - t / 2, 0, a + W / 2 + t / 2, 3); w = W + f + 1
    elif c == '-': k.kotak(a - .5, b + .0, a + 4.5, b + r + .4); w = 5 + f
    elif c == '/': k.segi([(a, 0), (a + r, 0), (a + 7, H), (a + 7 - r, H)]); w = 8
    elif c == '%': k.cincin(a + 2.6, H - 3.6, 2.8, 3.6, r - .4, r - .4); k.cincin(a + 9.4, 3.6, 2.8, 3.6, r - .4, r - .4); k.segi([(a + 1, 0), (a + 3, 0), (a + 11, H), (a + 9, H)]); w = 13
    elif c == '+': k.kotak(a, b, a + 8, b + r); k.kotak(a + 4 - r / 2, b - 3, a + 4 + r / 2, b + r + 3); w = 9
    elif c == "'": k.kotak(a, H - 5, a + r, H); w = r + 2
    else: w = 5
    return k.piksel(), int(np.ceil(w)), k
ISI = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; LAIN = "0123456789.,:!?-/%+'"
def semua():
    G = {}
    for c in ISI: G[c] = glif(c, 18, 4, 2); G[c.lower()] = glif(c, 13, 3, 2)
    for c in LAIN: G[c] = glif(c, 18, 4, 2)
    return G
def bitmap(teks, G=None, jarak=1, spasi=6):
    """teks jadi gambar piksel (True = tinta), baris 0 di atas; garis dasar 5 piksel dari bawah"""
    G = G or semua(); X = 0; L = []
    for c in teks:
        if c == ' ': X += spasi; continue
        m, w, k = G[c]; L.append((X, m)); X += w + jarak
    o = np.zeros((26, X + 8), bool)
    for x, m in L: h = m.shape[0]; o[:h, x:x + m.shape[1]] |= m[:, 3 - 0:][:, :o.shape[1] - x][:, :m.shape[1]] if False else np.pad(m[:, 3:], ((0, 0), (0, 3)))[:, :o.shape[1] - x]
    return o[::-1], X
if __name__ == '__main__':
    G = semua(); U = 50; nama = {c: f'g{ord(c):04x}' for c in G}; urut = ['.notdef', 'space'] + [nama[c] for c in G]; fb = FontBuilder(26 * U, isTTF=True); fb.setupGlyphOrder(urut); fb.setupCharacterMap({32: 'space', 160: 'space', **{ord(c): nama[c] for c in G}}); kosong = TTGlyphPen(None).glyph(); gl = {'.notdef': kosong, 'space': kosong}; mt = {'.notdef': (300, 0), 'space': (6 * U, 0)}
    for c, (m, w, k) in G.items():
        p = TTGlyphPen(None)
        for y in range(m.shape[0]):           # satu persegi per deret piksel
            x = 0; b = m[y]
            while x < len(b):
                if b[x]:
                    x0 = x
                    while x < len(b) and b[x]: x += 1
                    X0, X1, Y0 = (x0 - 3) * U, (x - 3) * U, (y - k.d) * U; p.moveTo((X0, Y0)); p.lineTo((X0, Y0 + U)); p.lineTo((X1, Y0 + U)); p.lineTo((X1, Y0)); p.closePath()
                else: x += 1
        gl[nama[c]] = p.glyph(); xs = [q[0] for q in p.points] or [0]; mt[nama[c]] = ((w + (2 if c in ISI else 1)) * U, min(xs))
    fb.setupGlyf(gl); fb.setupHorizontalMetrics(mt); fb.setupHorizontalHeader(ascent=20 * U, descent=-5 * U); fb.setupNameTable({'familyName': 'Jebres', 'styleName': 'Regular'}); fb.setupOS2(sTypoAscender=20 * U, sTypoDescender=-5 * U, usWinAscent=20 * U, usWinDescent=5 * U, sCapHeight=18 * U, sxHeight=13 * U); fb.setupPost(); fb.font.flavor = 'woff2'; fb.save('../model/jebres.woff2'); print('jebres.woff2', os.path.getsize('../model/jebres.woff2'), 'byte', len(G), 'huruf')
    if os.environ.get('LIHAT'):
        from PIL import Image
        B = [bitmap(t, G)[0] for t in ('ABCDEFGHIJKLM', 'NOPQRSTUVWXYZ', "0123456789.,:!?-/%+'", 'Train To Jebres', 'Buku Panduan Pencapaian', 'Lanjut: Kedungrejo 3/12')]; W = max(q.shape[1] for q in B); a = np.vstack([np.pad(q, ((2, 2), (2, W - q.shape[1] + 2))) for q in B]); Image.fromarray(np.where(a, 20, 235).astype('u1')).resize((a.shape[1] * 5, a.shape[0] * 5), 0).save(os.environ['LIHAT'])
