"""Logo "Train To Jebres": hurufnya dari huruf.py. Huruf O = lampu lokomotif; cahayanya mengenai satu sosok di rel (orang atau monster, sengaja ragu).
Jalankan: python3 logo.py  -> ../model/logo.png (latar bening) dan ../model/ikon.png"""
import numpy as np, os
from PIL import Image
from huruf import glif, SS
W, H = 212, 96; o = np.zeros((H, W, 4), 'u1'); hx = lambda c, a=255: [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [a]
Y, X = np.mgrid[:H, :W]; BY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32; D = BY[Y % 4, X % 4]
def cap(m, x, y):                       # tempel bitmap (baris 0 = bawah) dengan garis dasar di y
    q = np.zeros((H, W), bool); h, w = m.shape
    for j in range(h):
        yy = y - j
        if 0 <= yy < H: ww = min(w, W - x); q[yy, x:x + ww] |= m[j, :ww]
    return q
def tulis(t, x, y, HH, tb, r, hal, jarak):
    m = np.zeros((H, W), bool); pos = []
    for c in t:
        if c == ' ': x += 8; continue
        _, w, k = glif(c, HH, tb, r); b = k.piksel(SS // hal)[:, 3 * hal:]; m |= cap(b, x, y + k.d * hal); pos.append((x, w * hal)); x += w * hal + jarak
    return m, pos, x
# rel melintang: lengkung kait J menjadi rel di bawah kata
jb, pj, xj = tulis('JEBRES', 8, 74, 18, 4, 2, 2, 3); tt, pt, xt = tulis('TRAIN T', 14, 26, 18, 4, 2, 1, 2)
lx, ly, lr = xt + 9, 17, 9
# cahaya lampu
ax = X - lx; bk = np.clip((ax - 4) / 92, 0, 1); lebar = 7 + ax * .17; dy = np.abs(Y - ly - ax * .015); L = np.where((ax > 2) & (dy < lebar), (1 - bk) ** .8 * np.clip(1 - (dy / np.maximum(lebar, 1)) ** 2, 0, 1) ** .6 * 1.05, 0)
for amb, c in ((.0, '#5a4a22'), (.30, '#a8873c'), (.62, '#f2cf72')): o[(L > amb + D * .30) & (L > .02)] = hx(c)
# sosok: satu lengan melambai terlalu panjang
sx = lx + 58; gelap = hx('#070605'); s = np.zeros((H, W), bool); g = lambda x0, y0, x1, y1: s.__setitem__((slice(y0, y1), slice(x0, x1)), True)
s |= np.hypot(X - sx, (Y - 7) * .9) < 2.6; g(sx - 1, 9, sx + 1, 11); s |= (np.abs(X - sx) < 3.4 - np.abs(Y - 13) * .16) & (Y >= 10) & (Y < 21); g(sx - 3, 20, sx - 1, 31); g(sx + 1, 20, sx + 3, 31)
for i in range(24): xx, yy = sx + 2.4 + i * .26, 13 - i * .52; s[max(0, int(yy)):max(0, int(yy)) + 2, int(xx):int(xx) + 2] = True
for i in range(19): s[11 + i, int(sx - 4 - i * .10)] = True; s[11 + i, int(sx - 5 - i * .06)] = True
o[s & (Y < 31)] = gelap
def huruf(m, warna, bayang, tebal, garis='#160403'):
    b = np.zeros_like(m)
    for i in range(1, tebal + 1): b |= np.roll(np.roll(m, i, 0), i, 1)
    t = m | b; p = t.copy()
    for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)): p |= np.roll(np.roll(t, a, 0), c, 1)
    o[p] = hx(garis); o[b] = hx(bayang); atas = m & ~np.roll(m, 1, 0); kiri = m & ~np.roll(m, 1, 1); ys = np.where(m.any(1))[0]; v = (Y - ys[0]) / max(1, ys[-1] - ys[0])
    o[m] = hx(warna[1]); o[m & (v > .40 + D * .55)] = hx(warna[2]); o[m & (atas | kiri) & (v < .8)] = hx(warna[0])
huruf(tt, ('#fffbe6', '#ece5c9', '#b9ad86'), '#3a2f22', 1)
# rel di bawah JEBRES, menyambung dari kait J
x0, x1 = 12, xj + 26; yr = 86; rel = (X >= x0) & (X < x1)
bantal = rel & (Y >= yr + 2) & (Y < yr + 5) & ((X - x0) % 9 < 5); o[bantal] = hx('#4a2f1c'); o[bantal & (Y == yr + 2)] = hx('#7a5230')
kr = rel & (Y >= yr + 5) & (Y < yr + 8) & (D < .55 - (Y - yr - 5) * .16); o[kr] = hx('#4d4a42')
o[rel & (Y == yr)] = hx('#cfd6d2'); o[rel & (Y == yr + 1)] = hx('#5d6b68')
for x in range(W):                      # ujung rel memudar
    q = min(x - x0, x1 - 1 - x)
    if 0 <= q < 22: m = (Y[:, x] >= yr) & (D[:, x] > (q + 2) / 22); o[m, x] = 0
huruf(jb, ('#ff8a63', '#d8412c', '#9c2217'), '#3a0906', 3)
# lampu = huruf O, bola matanya menyipit
d = np.hypot(X - lx, Y - ly); o[d < lr + 1.2] = hx('#160e06'); o[d < lr] = hx('#c79a3a'); o[(d < lr) & (X + Y < lx + ly - 5)] = hx('#f4d27a'); o[(d < lr) & (X + Y > lx + ly + 7)] = hx('#7a5416'); o[d < lr - 2] = hx('#fff0b4'); o[(d < lr - 2) & (d > lr - 4 + D * 1.6)] = hx('#ffd25e')
o[(np.abs(X - lx) < 1.7 * np.sqrt(np.clip(1 - ((Y - ly) / 5.4) ** 2, 0, 1)))] = hx('#1b0b06')
ys, xs = np.where(o[..., 3] > 0); L_ = o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; Image.fromarray(L_).save('../model/logo.png'); print('logo', L_.shape)
# ikon 32 x 32: lampu yang sama, lebih besar
I = np.zeros((32, 32, 4), 'u1'); y, x = np.mgrid[:32, :32]; q = np.hypot(x - 15.5, y - 15.5); e = BY[y % 4, x % 4]; I[q < 15.9] = hx('#160e06'); I[q < 14.8] = hx('#c79a3a'); I[(q < 14.8) & (x + y < 24)] = hx('#f4d27a'); I[(q < 14.8) & (x + y > 40)] = hx('#7a5416'); I[q < 11.6] = hx('#fff0b4'); I[(q < 11.6) & (q > 7.6 + e * 3.4)] = hx('#ffd25e'); I[np.abs(x - 15.5) < 2.9 * np.sqrt(np.clip(1 - ((y - 15.5) / 9.2) ** 2, 0, 1))] = hx('#1b0b06'); Image.fromarray(I).save('../model/ikon.png')
if os.environ.get('LIHAT'):
    z = Image.new('RGBA', (L_.shape[1] + 60, L_.shape[0] + 16), '#0b1014'); z.alpha_composite(Image.fromarray(L_), (8, 8)); z.alpha_composite(Image.fromarray(I), (L_.shape[1] + 18, 30)); z.convert('RGB').resize((z.width * 5, z.height * 5), 0).save(os.environ['LIHAT'])
