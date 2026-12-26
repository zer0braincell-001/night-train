"""lagu.py: tiga lagu Train To Jebres, dirakit dari nol (tanpa contoh suara). Jalankan: python3 musik/lagu.py  ->  model/lagu_{depan,baik,buruk}.mp3

Satu tema, tiga nasib. Temanya senandung ibu: delapan ruas, nada 3 5 6 | 5 3 2 | 1 2 3 | 2 .. lalu 3 5 6 1' | 6 5 3 | 2 3 2 1 | 1.
  depan : laras pelog, piano tua, gender, gong, dengung rendah; senandungnya jauh sekali. Berulang tanpa sambungan.
  baik  : mulai pelog dan sendirian, lalu tema yang sama pindah ke tangga nada mayor: petikan keroncong, gesek, suling, senandungnya dekat.
  buruk : pelog, lebih pelan, kotak musik; nada pulangnya tidak pernah sampai, akordnya bergeser setengah nada, pitanya berhenti."""
import numpy as np, subprocess, os, sys
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.ndimage import gaussian_filter1d
SR = 44100; R = np.random.default_rng(1900); TAU = 2 * np.pi; DI = os.path.dirname(os.path.abspath(__file__))
PELOG = {1: 0, 2: 125, 3: 275, 5: 675, 6: 795}      # sen; kira-kira pelog Jawa Tengah (pathet nem), bukan ukuran gamelan tertentu
MAYOR = {1: 0, 2: 200, 3: 400, 4: 500, 5: 700, 6: 900, 7: 1100}
AKAR = 246.94                                        # nada 1
def hz(n, laras, akar=AKAR):                         # n = (derajat, oktaf) atau derajat
    d, o = n if isinstance(n, tuple) else (n, 0); return akar * 2 ** (laras[d] / 1200 + o)
A = [[(3, 1.5), (5, .5), (6, 2)], [(5, 1), (3, 1), (2, 2)], [(1, 1.5), (2, .5), (3, 2)], [(2, 4)]]
B = [[(3, 1.5), (5, .5), (6, 1), ((1, 1), 1)], [(6, 1), (5, 1), (3, 2)], [(2, 1), (3, 1), (2, 1), (1, 1)], [(1, 4)]]
class Bus:
    def __init__(s, det): s.b = np.zeros((2, int(det * SR)))
    def add(s, t, x, g=1., pan=0.):
        i = int(t * SR); x = x * g; a = (pan + 1) * np.pi / 4
        if i < 0: x = x[-i:]; i = 0
        n = min(len(x), s.b.shape[1] - i)
        if n > 0: s.b[0, i:i+n] += x[:n] * np.cos(a) * 1.414; s.b[1, i:i+n] += x[:n] * np.sin(a) * 1.414
def saring(x, f, jenis='low', o=2): return sosfilt(butter(o, f, jenis, fs=SR, output='sos'), x)
def usap(x, a=.004, l=.02): n, m = int(a * SR), int(l * SR); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
# ---------- alat musik
def piano(f, d, v=.6, tua=1.):
    """piano tegak tua: senarnya sedikit melar (parsialnya melebar), dua senar per nada agak sumbang, palunya terdengar"""
    T = min(d + 1.6, 7.5); t = np.arange(int(T * SR)) / SR; x = np.zeros_like(t); BB = .00045 * (f / 260) ** 1.1
    for n in range(1, 22):
        fn = f * n * np.sqrt(1 + BB * n * n)
        if fn > 7000: break
        a = n ** -1.25 * np.exp(-n * (.27 - .16 * v)) * (1 - .55 * (n % 7 == 0)); k = .42 + .16 * n * (f / 260) ** .5
        for c in (-3.2 * tua, 2.6 * tua): x += a * np.sin(TAU * fn * 2 ** (c / 1200) * t + R.uniform(0, 6.28)) * (.72 * np.exp(-t * k * 2.1) + .28 * np.exp(-t * k * .5))
    m = int(.05 * SR); x[:m] += saring(R.normal(0, 1, m), 900) * np.exp(-np.arange(m) / SR * 90) * .5 * v
    lepas = np.where(t < d, 1, np.exp(-(t - d) * 5.5)); return usap(x * lepas * v, .0025, .05)
def gender(f, d, v=.5, redup=1.):
    """bilah perunggu dengan tabung gema: parsial tidak selaras, berombak pelan"""
    T = min(d + 3.5, 9); t = np.arange(int(T * SR)) / SR; x = np.zeros_like(t)
    for r, a, k in ((1, 1, .55), (2.0, .10, 1.2), (2.76, .20, 2.6), (5.40, .07, 6), (8.93, .025, 12)):
        for c in (0, .9): x += a * .5 * np.sin(TAU * (f * r + c * (r < 2)) * t) * np.exp(-t * k * redup)
    return usap(x * (1 + .10 * np.sin(TAU * 4.6 * t)) * v, .003, .3)
def kotak(f, d, v=.5):
    t = np.arange(int(3.2 * SR)) / SR; x = sum(a * np.sin(TAU * f * r * t + r) * np.exp(-t * k) for r, a, k in ((1, 1, 1.5), (3.02, .22, 4), (6.1, .10, 9), (9.7, .04, 16))); return usap(x * v, .0015, .3)
def petik(f, v=.5):
    """ukulele keroncong: senar pendek, cepat hilang"""
    t = np.arange(int(1.5 * SR)) / SR; x = np.zeros_like(t)
    for n in range(1, 15):
        if f * n > 8000: break
        x += np.sin(np.pi * n * .19) / n ** .95 * np.sin(TAU * f * n * (1 + .00008 * n * n) * t) * np.exp(-t * (3.0 + 1.0 * n))
    return usap(x * v, .0015, .2)
def gong(f=58, v=1., T=11):
    t = np.arange(int(T * SR)) / SR; x = np.zeros_like(t)
    for r, a, k in ((1, 1, .33), (1.008, .8, .36), (1.52, .30, .7), (2.02, .55, .5), (2.05, .4, .55), (2.74, .22, 1.1), (3.55, .12, 1.7), (4.4, .07, 2.4)): x += a * np.sin(TAU * f * r * t * (1 + .004 * np.exp(-t * 3)) + r * 9) * np.exp(-t * k)
    return usap(x * (1 - np.exp(-t * 26)) * v * .5, .004, 1.5)
def gesek(fs, d, v=.3, naik=1.6, turun=2.2, terang=1500):
    """gesek berlapis; tiap pemain sedikit sumbang dan bergetar sendiri"""
    T = d + turun; t = np.arange(int(T * SR)) / SR; x = np.zeros((2, len(t)))
    for f in fs:
        for p in range(4):
            c = R.normal(0, 5); vb = 1 + (.0022 * np.sin(TAU * R.uniform(4.6, 5.7) * t + R.uniform(0, 6)) + .0009 * np.sin(TAU * .31 * t + R.uniform(0, 6))) * np.clip((t - .4) / 1.2, 0, 1)
            ph = TAU * np.cumsum(f * 2 ** (c / 1200) * vb) / SR; s = np.zeros_like(t)
            for n in range(1, 16):
                fn = f * n
                if fn > 4600: break
                s += np.sin(n * ph + n * p) / n / (1 + (fn / terang) ** 2)
            pn = (p / 3 - .5) * 1.3; a = (pn + 1) * np.pi / 4; x[0] += s * np.cos(a); x[1] += s * np.sin(a)
    e = np.clip(t / naik, 0, 1) ** 1.4 * np.where(t < d, 1, np.clip(1 - (t - d) / turun, 0, 1) ** 1.6); return x * e * v / len(fs)
def garis(nada, bpm, laras, akar, luncur=.055, tahan=.94):
    """garis nada bersambung: tinggi nada dan keras lembutnya, untuk senandung dan suling. nada = [(derajat atau None, ketuk)]"""
    q = 60 / bpm; n = int((sum(k for _, k in nada) * q + 1.2) * SR); f = np.zeros(n); e = np.zeros(n); lama = np.zeros(n); i = 0; fl = None
    for d, k in nada:
        m = int(k * q * SR)
        if d is not None: fl = hz(d, laras, akar); f[i:i+m] = fl; j = int(m * tahan); e[i:i+j] = 1; lama[i:i+m] = np.arange(m) / SR
        else: f[i:i+m] = fl or akar
        i += m
    f[i:] = fl; g = f > 0; f[~g] = f[g][0]; f = 2 ** gaussian_filter1d(np.log2(f), luncur * SR); return f, gaussian_filter1d(e, .055 * SR), lama
def senandung(nada, bpm, laras, akar=AKAR, v=.3, tua=1., jatuh=None):
    """senandung mulut tertutup: getaran pita suara lewat rongga hidung"""
    f, e, lama = garis(nada, bpm, laras, akar, .07); n = len(f); t = np.arange(n) / SR
    vb = np.clip((lama - .45) / .9, 0, 1) * (.0075 * tua) * np.sin(TAU * 5.1 * t + .8 * np.sin(TAU * .23 * t)); goy = gaussian_filter1d(R.normal(0, 1, n), .03 * SR); goy = goy / goy.std() * .0022
    f = f * (1 + vb + goy); f = f * jatuh(t) if jatuh else f; ph = TAU * np.cumsum(f) / SR; x = np.zeros(n)
    for h in range(1, 15):
        fh = f * h; a = 1.0 * np.exp(-((fh - 280) / 210) ** 2) + .16 * np.exp(-((fh - 1050) / 260) ** 2) + .07 * np.exp(-((fh - 2300) / 420) ** 2) + .02; x += a * np.sin(h * ph + h * .7) / h ** .35 * (fh < 5000)
    nafas = saring(R.normal(0, 1, n), [350, 2600], 'band') * .022; return (x * .55 + nafas) * e * (1 + .07 * vb / .0075) * v
def suling(nada, bpm, laras, akar, v=.3):
    f, e, lama = garis(nada, bpm, laras, akar, .035, .9); n = len(f); t = np.arange(n) / SR; vb = np.clip((lama - .3) / .7, 0, 1); f = f * (1 + vb * .008 * np.sin(TAU * 5.4 * t)) * (1 - .018 * np.exp(-lama * 16)); ph = TAU * np.cumsum(f) / SR
    x = np.sin(ph) + .20 * np.sin(2 * ph + .4) + .10 * np.sin(3 * ph) + .03 * np.sin(4 * ph); w = R.normal(0, 1, n); hb = saring(w, [600, 3800], 'band') * (.10 + .30 * np.exp(-lama * 22)); return (x * (1 + .12 * vb * np.sin(TAU * 5.4 * t + 1)) + hb) * e * v
def dengung(d, f=61.7, v=.2):
    t = np.arange(int(d * SR)) / SR; x = np.zeros((2, len(t)))
    fz = R.uniform(0, 6, (2, 7))
    for c in (0, 1):
        for n, a in ((1, .8), (2, 1), (3, .42), (4, .26), (5, .12), (6, .08)): x[c] += a * np.sin(TAU * f * n * (1 + (c - .5) * .0016) * t + fz[0, n]) * (1 + .35 * np.sin(TAU * (.05 + .023 * n) * t + fz[1, n] + c * .8))
        x[c] += saring(R.normal(0, 1, len(t)), [90, 420], 'band') * .22 * (1 + .6 * np.sin(TAU * .071 * t + c))
    return x * v * .3
# ---------- ruang dan pita
def gema(det=3.6, awal=.028, gelap=1.):
    n = int((det + .3) * SR); t = np.arange(n) / SR; h = np.zeros((2, n))
    for c in (0, 1):
        w = R.normal(0, 1, n)
        for lo, hi, k in ((80, 400, 1.0), (400, 1500, 1.15), (1500, 4000, 1.7 * gelap), (4000, 9000, 3.2 * gelap)): h[c] += saring(w, [lo, hi], 'band') * np.exp(-6.9 * t * k / det)
        h[c] *= np.clip(t / .03, 0, 1); a = np.zeros(n)
        for _ in range(9): a[int(R.uniform(.006, .06) * SR)] += R.uniform(-.6, .6)
        h[c] += a * 1.2
    h = np.concatenate([np.zeros((2, int(awal * SR))), h], 1); return h / np.sqrt((h ** 2).sum(1).mean())
def ruang(x, h): return np.stack([fftconvolve(x[c], h[c])[:x.shape[1]] for c in (0, 1)])
def pita(x, wow=1., henti=None):
    """pita tua: kecepatannya sedikit goyah. henti = (detik mulai, lama) pitanya melambat sampai berhenti"""
    n = x.shape[1]; t = np.arange(n) / SR; laju = 1 + wow * (.0011 * np.sin(TAU * .55 * t + 1) + .0006 * np.sin(TAU * 1.13 * t) + .00022 * np.sin(TAU * 6.3 * t))
    if henti: laju = laju * np.where(t < henti[0], 1, np.clip(1 - (t - henti[0]) / henti[1], 0, 1) ** .8)
    p = np.cumsum(laju) - laju[0]; return np.stack([np.interp(p, np.arange(n), x[c], right=0) for c in (0, 1)])
def usang(n, desis=1., kretek=1.):
    x = np.stack([saring(R.normal(0, 1, n), [900, 6500], 'band') for _ in (0, 1)]) * .0016 * desis; k = np.zeros(n); i = (R.random(int(n / SR * 5)) * n).astype(int); k[i] = R.normal(0, 1, len(i)) * R.random(len(i)) ** 3; k = saring(k, [700, 5000], 'band') * .10 * kretek; return x + k
def jadikan(nama, x, keras=-18., mp3=True):
    # nada rendah di tengah (supaya tidak saling hapus di pengeras suara ponsel yang tunggal) dan dikurangi sedikit; nada tengah dan atas diangkat
    rendah = [saring(q, 190) for q in x]; tg = (rendah[0] + rendah[1]) / 2; x = np.stack([(x[c] - rendah[c]) * 1.12 + tg * .58 + saring(x[c], [900, 5200], 'band', 1) * .75 for c in (0, 1)])
    x = np.stack([saring(q, 38, 'high') for q in x]); x = x / np.sqrt((x ** 2).mean()) * .11; x = np.tanh(x * 1.15) / 1.15; tmp = f'/tmp/lagu_{nama}.wav'
    from scipy.io import wavfile
    def tulis(g): wavfile.write(tmp, SR, (np.clip(x * g, -1, 1).T * 32767).astype('<i2'))
    def ukur():
        o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', tmp, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[1]; w = o.split(); return float(w[w.index('I:') + 1]), float(w[w.index('Peak:') + 1])
    g = .5 / np.abs(x).max(); tulis(g); I, P = ukur(); g *= min(10 ** ((keras - I) / 20), 10 ** ((-1.5 - P) / 20)); tulis(g); print(nama, 'panjang %.2f dtk, keras %.1f LUFS, puncak %.1f dB' % ((x.shape[1] / SR,) + ukur()))
    out = os.path.join(DI, '..', 'model', f'lagu_{nama}.mp3'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ar', '32000', '-c:a', 'libmp3lame', '-b:a', '64k', '-map_metadata', '-1', out], check=True); print('  ', os.path.getsize(out) // 1024, 'KB')
def tema(bagian, bpm, t0, fn, laras, akar, goyang=.012, keras=(.62, .5)):
    q = 60 / bpm; t = t0
    for r in bagian:
        for j, (d, k) in enumerate(r): fn(t + R.normal(0, goyang), hz(d, laras, akar), k * q, keras[0 if j == 0 else 1] * R.uniform(.92, 1.06)); t += k * q
    return t
rata = lambda b: [x for r in b for x in r]
# ================= 1. layar depan =================
def depan():
    bpm = 60; q = 60 / bpm; ruas = 4 * q; N = 22; L = N * ruas; det = 2 * L + 1; K, E, J = Bus(det), Bus(det), Bus(det)   # kering, bergema, jauh
    P = PELOG
    for ulang in (0, 1):
        o = ulang * L
        # pembuka: gong, gender mencari nadanya
        for i, r in enumerate((0, 10, 18)): E.add(o + r * ruas, gong(61.7 if i != 1 else 61.7 * 2 ** (-405 / 1200) , .9), .55, -.1)
        for t, d in ((1.0, 6), (3.0, 5), (5.5, 3), (6.0, 2)): E.add(o + t * q, gender(hz(d, P), 2.4, .5), .26, .35)
        # putaran pertama: piano sendirian, kiri menahan akord
        t1 = o + 2 * ruas; tema(A + B, bpm, t1, lambda t, f, d, v: (K.add(t, piano(f, d, v), .50, -.12), E.add(t, piano(f, d, v), .24, .1)), P, AKAR)
        AK = [(1, -1, 3), (6, -2, 1), (1, -1, 3), (2, -1, 5), (6, -2, 1), (1, -1, 3), (2, -1, 5), (1, -1, 3)]; TR = {(1, 3): [(1, 0), (3, 0), (5, 0)], (6, 1): [(6, -1), (1, 0), (3, 0)], (2, 5): [(2, 0), (5, 0), (6, 0)]}
        for i, (d, ok, ke) in enumerate(AK * 1):
            t = t1 + i * ruas; f = hz((d, ok), P); K.add(t, piano(f, 3.6, .42), .42, -.3); tr = TR[(d, ke)]
            for j, nd in enumerate(tr): E.add(t + (j + 1) * q + R.normal(0, .012), piano(hz((nd[0], nd[1] - 1), P), 2.2, .26), .30, -.25 + j * .15)
        # sela dua ruas: akord menggantung 1 dan 2 bersamaan
        g = gesek([hz((1, -1), P), hz((2, -1), P), hz((5, -1), P)], 7.0, .30, 2.6, 3.2, 900); J.b[:, int((o + 10 * ruas) * SR):][:, :g.shape[1]] += g[:, :J.b.shape[1] - int((o + 10 * ruas) * SR)]
        for t, d in ((1.5, (2, 1)), (2.0, (1, 1)), (4.0, 6), (6.5, 5)): E.add(o + 10 * ruas + t * q, gender(hz(d, P), 2.4, .42), .24, .4)
        # putaran kedua: senandung ibu dari jauh, gender mengikuti, gesek tipis
        t2 = o + 12 * ruas; h = senandung(rata(A + B), bpm, P, AKAR, .42); J.add(t2, h, .62, .22)
        for i, (d, ok, ke) in enumerate(AK):
            t = t2 + i * ruas; K.add(t, piano(hz((d, ok), P), 3.6, .36), .34, -.3); g = gesek([hz((a, b - 1), P) for a, b in TR[(d, ke)]], 3.6, .17, 1.4, 2.0, 1000); i0 = int(t * SR); n = min(g.shape[1], E.b.shape[1] - i0); E.b[:, i0:i0+n] += g[:, :n]
            nd = TR[(d, ke)]
            for j, x in enumerate((2, 0, 1, 2)): E.add(t + (j + .5) * q + R.normal(0, .01), gender(hz((nd[x][0], nd[x][1]), P), 1.4, .30), .13, .45)
        # penutup: dua nada yang tidak selesai
        for t, d in ((.5, 3), (2.5, 2)): E.add(o + 20 * ruas + t * q, piano(hz(d, P), 4, .4), .4, .1)
        J.add(o + 21 * ruas, gender(hz((2, -1), P), 3, .5), .4, -.3)
    D = dengung(det, AKAR / 4, 1.); D = D[:, :K.b.shape[1]]; putar = np.arange(D.shape[1]) / SR
    x = K.b + E.b * .8 + J.b * .14 + ruang(K.b * .20 + E.b * .62 + J.b * 1.9, gema(4.2)) * .60 + D * .26; x = pita(x, 1.)[:, :int(2 * L * SR)]
    # sambungan: ambil putaran kedua (ekornya sudah berisi gema putaran pertama), tepinya dibaurkan
    n = int(L * SR); c = int(.35 * SR); y = x[:, n - c:2 * n].copy(); w = np.linspace(0, 1, c) ; loop = y[:, c:].copy(); loop[:, -c:] = loop[:, -c:] * (1 - w) + y[:, :c] * w
    loop += usang(n) ; ek = int(.25 * SR); jadikan('depan', np.concatenate([loop[:, -ek:], loop, loop[:, :ek]], 1), -19.); print('   putaran', ek / SR, (ek + n) / SR)
# ================= 2. akhir yang baik =================
def baik():
    det = 82; K, E, J = Bus(det), Bus(det), Bus(det); P, M = PELOG, MAYOR; b0 = 54; q0 = 60 / b0
    # ibu bersenandung sendirian, masih pelog
    J.add(.6, senandung(A[0] + A[1], b0, P, AKAR, .42), .85, .05); E.add(.3, gong(61.7, .6), .45); 
    for t, d in ((0, (1, -1)), (4, (6, -2)), (7.0, (5, -1))): E.add(.6 + t * q0, piano(hz(d, P), 4.5, .36), .45, -.2)
    # nada yang sama, sekarang mayor
    bpm = 66; q = 60 / bpm; ru = 4 * q; t0 = .6 + 8 * q0 + .5; C = {'I': [1, 3, 5], 'V': [5, 7, 2], 'vi': [6, 1, 3], 'IV': [4, 6, 1], 'ii': [2, 4, 6]}; ok = {1: 0, 2: 0, 3: 0, 4: 0, 5: -1, 6: -1, 7: -1}
    jalan = ['I', 'V', 'vi', 'V', 'IV', 'I', 'V', 'I']; bas = {'I': (1, -2), 'V': (5, -3), 'vi': (6, -3), 'IV': (4, -2), 'ii': (2, -2)}
    def iring(t1, kr, k_petik, k_gesek, k_piano):
        for i, c in enumerate(kr):
            t = t1 + i * ru; nd = [(d, ok[d]) for d in C[c]]; K.add(t, piano(hz(bas[c], M), 3.4, .46), .46 * k_piano, -.2); K.add(t + 2 * q, piano(hz((bas[c][0], bas[c][1] + 1), M), 1.8, .3), .30 * k_piano, -.2)
            for j in range(8):   # cak-cuk: petikan berselang, yang di ketukan lemah lebih tinggi
                d, o = nd[(0, 2, 1, 2, 0, 2, 1, 2)[j]]; K.add(t + j * q / 2 + (.018 if j % 2 else 0) + R.normal(0, .006), petik(hz((d, o + 1), M), .5 if j % 2 else .36), .30 * k_petik, .38)
            g = gesek([hz(x, M) for x in nd] + [hz((nd[0][0], nd[0][1] - 1), M)], ru * .96, .30, .9, 1.5, 1700); i0 = int(t * SR); n = min(g.shape[1], E.b.shape[1] - i0); E.b[:, i0:i0+n] += g[:, :n] * k_gesek
    iring(t0, jalan, .8, .45, 1.); tema(A + B, bpm, t0, lambda t, f, d, v: (K.add(t, piano(f, d, v, .6), .56, -.05), E.add(t, piano(f, d, v, .6), .20, .1)), M, AKAR, .010, (.66, .55))
    t1 = t0 + 8 * ru; iring(t1, ['IV', 'I', 'V', 'I'], 1., .85, .9); E.add(t1 - .02, gong(61.7, .8), .5)
    E.add(t1, suling(rata([[((3, 0), 1.5), ((5, 0), .5), ((6, 0), 1), ((1, 1), 1)], [((6, 0), 1), ((5, 0), 1), ((3, 0), 2)], [((2, 0), 1), ((3, 0), 1), ((2, 0), 1), ((1, 0), 1)], [((1, 0), 4)]]), bpm, M, AKAR * 2, .30), .42, -.35)
    J.add(t1, senandung(rata(B), bpm, M, AKAR, .42), 1.0, .08)
    # penutup: melambat, senandung mengulang tiga nada pertama, lalu pulang ke 1
    t2 = t1 + 4 * ru; b2 = 56; q2 = 60 / b2; J.add(t2, senandung([(3, 1.5), (5, .5), (6, 2), (5, 1), (3, 1), (2, 2), (1, 5)], b2, M, AKAR, .40), .95, .05)
    for i, (c, k) in enumerate((('IV', 4), ('V', 4), ('I', 6))):
        t = t2 + i * 4 * q2; nd = [(d, ok[d]) for d in C[c]]; K.add(t, piano(hz(bas[c], M), 4.5, .4), .44, -.2); g = gesek([hz(x, M) for x in nd], k * q2, .26, 1.2, 4., 1400); i0 = int(t * SR); n = min(g.shape[1], E.b.shape[1] - i0); E.b[:, i0:i0+n] += g[:, :n] * .7
        for j, x in enumerate(nd): K.add(t + (j + 1) * q2 * .5, piano(hz((x[0], x[1]), M), 3.5, .3), .3, .1 * j)
    for j, d in enumerate(((1, 0), (3, 0), (5, 0), (1, 1))): K.add(t2 + 9.5 * q2 + j * .42, piano(hz(d, M), 5.5, .32), .32, -.1 + .1 * j)
    akhir = t2 + 14 * q2 + 5.5; n = int(akhir * SR); x = K.b + E.b * .8 + J.b * .42 + ruang(K.b * .22 + E.b * .5 + J.b * .85, gema(3.2, gelap=.85)) * .46; x = pita(x, .6)[:, :n] + usang(n, .7, .6); x[:, -int(4 * SR):] *= np.linspace(1, 0, int(4 * SR)) ** 1.5; jadikan('baik', x, -17.5); print('   mayor mulai', round(t0, 2))
# ================= 3. akhir yang buruk =================
def buruk():
    det = 84; K, E, J = Bus(det), Bus(det), Bus(det); P = PELOG; bpm = 48; q = 60 / bpm; ru = 4 * q; t0 = 1.2
    E.add(.2, gong(58, 1.), .8); lepas = [[(3, 1.5), (5, .5), (6, 2)], [(5, 1), (3, 1), (2, 2)], [(1, 1.5), (2, .5), (3, 2)], [(2, 4)]]
    tema(lepas, bpm, t0, lambda t, f, d, v: (E.add(t, kotak(f * 2, d, v), .34, .2), K.add(t, kotak(f * 2, d, v), .16, .1)), P, AKAR, .02, (.6, .46))
    def akord(t, nd, d, v, geser=0, terang=800):
        g = gesek([hz(x, P) * 2 ** (geser / 1200) for x in nd], d, v, 2.2, 3., terang); i0 = int(t * SR); n = min(g.shape[1], E.b.shape[1] - i0); E.b[:, i0:i0+n] += g[:, :n]
    akord(t0, [(1, -1), (3, -1)], ru * 1.6, .22); akord(t0 + 2 * ru, [(6, -2), (1, -1), (3, -1)], ru * .9, .26); akord(t0 + 3 * ru, [(2, -1), (6, -2), (1, -1)], ru * 1.1, .30)
    for i, d in enumerate(((1, -1), (6, -2), (6, -2), (2, -1))): K.add(t0 + i * ru, piano(hz(d, P), 4.6, .44, 1.8), .5, -.25)
    # bagian kedua: senandung masuk, tapi piano di bawahnya bergeser setengah nada
    t1 = t0 + 4 * ru; E.add(t1, gong(58 * 2 ** (-100 / 1200), 1.), .8); hum = [(3, 1.5), (5, .5), (6, 1), ((1, 1), 1), (6, 1), (5, 1), (3, 2), (2, 1), (3, 1), (2, 2), (None, .5), (2, 5.5)]; T1 = 12 * q
    J.add(t1, senandung(hum, bpm, P, AKAR, .44, 1.5, lambda t: 2 ** (-np.clip((t - T1 - .5 * q - 1.6) / 4.2, 0, 1) ** 1.5 * 260 / 1200)), 1.0, -.05)
    for i, (d, g) in enumerate((((6, -2), 0), ((1, -1), -40), ((2, -1), -70), ((1, -1), -100))): K.add(t1 + i * ru, piano(hz(d, P) * 2 ** (g / 1200), 4.8, .5, 2.4), .52, -.25); K.add(t1 + i * ru + 2 * q, piano(hz((d[0], d[1] + 1), P) * 2 ** (g / 1200), 2.4, .3, 2.4), .3, .15)
    akord(t1, [(6, -2), (1, -1), (3, -1)], ru * .95, .24); akord(t1 + ru, [(1, -1), (3, -1), (5, -1)], ru * .95, .26, -30); akord(t1 + 2 * ru, [(1, -1), (2, -1), (6, -1)], ru * 1.0, .32, -60, 1000); akord(t1 + 3 * ru, [(1, -1), (2, -1), (3, -1), (5, -1)], ru * 1.5, .40, -100, 1300)
    # kotak musiknya mencoba sekali lagi, lalu pitanya berhenti
    t2 = t1 + 4 * ru + q; w = 0
    for d, k in ((3, 1.6), (5, .6), (6, 2.4), (5, 1.3), (3, 1.5), (2, 3)): E.add(t2 + w * q, kotak(hz(d, P) * 2, 2, .5), .40, .15); w += k
    E.add(t2, gong(55, .8), .7); henti = t2 + w * q - 1.2; akhir = henti + 5.5; n = int(akhir * SR); D = dengung(det, 58, 1.)[:, :K.b.shape[1]]; t = np.arange(D.shape[1]) / SR
    x = K.b + E.b * .8 + J.b * .26 + ruang(K.b * .26 + E.b * .6 + J.b * 1.2, gema(4.6, gelap=1.25)) * .58 + D * np.clip(t / 5, 0, 1) * (.20 + .22 * np.clip((t - t1) / 20, 0, 1)); x = pita(x, 1.8, (henti, 3.4))[:, :n] + usang(n, 1.1, 1.4); x[:, -int(1.6 * SR):] *= np.linspace(1, 0, int(1.6 * SR)); jadikan('buruk', x, -18.5)
for n in sys.argv[1:] or ('depan', 'baik', 'buruk'): {'depan': depan, 'baik': baik, 'buruk': buruk}[n]()
