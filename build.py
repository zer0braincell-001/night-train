"""Gabungkan src/ + model/ menjadi satu berkas index.html. Jalankan dari folder ini: python3 build.py"""
import json, base64, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
JPG = ('kabin', 'kereta', 'senapan', 'senjata', 'barang')
def gambar(n):
    e = 'jpg' if n in JPG else 'png'
    return f"data:image/{'jpeg' if e == 'jpg' else 'png'};base64," + base64.b64encode(open(f'model/{n}.{e}', 'rb').read()).decode()
s = open('src/scene.js').read().replace('/*RANGKA*/', open('src/rangka.js').read()).replace('/*PERON*/', open('src/stasiun.js').read().replace('/*HALTE*/', open('src/halte.js').read()).replace('/*RUNTUH*/', open('src/runtuh.js').read() + open('src/gerbong.js').read() + open('src/bagasi.js').read() + open('src/sepur.js').read()) + open('src/kelelawar.js').read() + open('src/peron.js').read()).replace('/*BOS*/', open('src/bos_gambar.js').read()).replace('/*GERBONG_GAMBAR*/', open('src/gerbong_gambar.js').read()).replace('/*CERITA_GAMBAR*/', open('src/cerita_gambar.js').read()).replace('/*SENJATA*/', open('src/senjata.js').read())
for a in ('export const', 'export async function', 'export function', 'export class'): s = s.replace(a, a[7:])
EN = dict(tuple(q.strip() for q in l.split(' | ', 1)) for l in open('src/inggris.txt').read().split('\n') if ' | ' in l and l[0] != '#')
M = {n: {'parts': json.load(open(f'model/{n}.json')), 'png': gambar(n)} for n in ('palang', 'gumpal', 'toko', 'kabin', 'tangan', 'kereta', 'senapan', 'senjata', 'maut', 'darat', 'seruduk', 'orang', 'barang', 'kelelawar', 'tungkai', 'jubah', 'ferrox')}
h = open('src/page.html').read().replace('/*IKON*/', open('src/ikon.css').read()).replace('/*SETELAN*/', open('src/setelan.js').read().replace('/*EN*/{}', json.dumps(EN, ensure_ascii=False))).replace('/*SCENE*/', s).replace('/*PERON_MAIN*/', open('src/luka.js').read() + open('src/kelelawar_main.js').read() + open('src/senjata_main.js').read() + open('src/gerbong_main.js').read() + open('src/peron_main.js').read() + ''.join(open(f'src/{n}.js').read() for n in ('cerita', 'dinamo', 'bos_main', 'film', 'tonton', 'panduan', 'depan', 'latihan', 'pc', 'musik', 'setelan_layar'))).replace('/*MODELS*/{}', json.dumps(M))
b64 = lambda f, j: f'data:{j};base64,' + base64.b64encode(open(f, 'rb').read()).decode()
h = h.replace('/*LAGU*/{}', json.dumps({n: base64.b64encode(open(f'model/lagu_{n}.mp3', 'rb').read()).decode() for n in ('depan', 'baik', 'buruk')}))
h = h.replace('/*DEPAN*/', open('src/depan.html').read()).replace('/*HURUF*/', b64('model/jebres.woff2', 'font/woff2')).replace('/*LOGO*/', b64('model/logo.png', 'image/png')).replace('/*IKON2*/', b64('model/ikon.png', 'image/png')).replace('/*MATA*/', b64('model/mata.png', 'image/png')).replace('/*PUPIL*/', b64('model/pupil.png', 'image/png')).replace('/*POTRET*/{}', open('model/potret.json').read())
i = h.index('<script type="module">') + 22; h = h.replace('/*PANJANG*/1', str(h.index('</script>', i) - i)); open('index.html', 'w').write(h); print('index.html', len(h), 'byte')
import sys
if len(sys.argv) > 1: open(sys.argv[1], 'w').write(h.replace('<script type="module">', '<script>window.COBA = 1</script><script type="module">', 1))   # halaman artifact: sama, ditambah tombol Coba di layar depan
