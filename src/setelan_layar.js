/* ================= setelan: layar =================
   Empat bagian. Tiap baris: k = nama nilai, n = tulisan, a = [terkecil, terbesar] untuk geseran, o = pilihan, ada() = tampil atau tidak, pakai() = langsung diterapkan. */
var pekaS = 1; try { pekaS = +localStorage.getItem('ttj-geser') || 1; } catch { }
const sentuhS = () => touch.matches || !pc, tikusS = () => pc || !touch.matches, persenS = (v) => Math.round(v * 100) + '%', kaliS = (v) => v.toFixed(1).replace('.', ',') + 'x';
const gambarUlang = () => { if (!K) return; K.size(g.clientWidth, g.clientHeight, 1); K.frame(0, S); }, volS = () => { if (outU) outU.gain.value = SET.suara ? SET.vol ** 1.5 : 0; volMusik(); }, kelasS = () => { g.classList.toggle('kidal', !!SET.kidal); g.classList.toggle('bT', SET.bidikan === 1); g.classList.toggle('bM', SET.bidikan === 2); $('fps').hidden = !SET.hitung; layout(); };
/* kepekaan: 0,2x sampai 3x, tengah = 1x */
const pekaN = (v) => v <= 50 ? .2 + v / 50 * .8 : 1 + (v - 50) / 50 * 2, pekaV = (n) => Math.round(n <= 1 ? (n - .2) / .8 * 50 : 50 + (n - 1) / 2 * 50), MATI = ['Mati', 'Nyala'];
function gantiBahasa() { terapBahasa(); if (S.rumah) segarRumah(); if (S.mode === 'shop') shop(); if (bicara >= 0) tutupDialog(); isiSetelan(); }
const BARIS = [
  ['Kontrol', [
    { id: 'pkS', n: 'Kepekaan geser', ada: sentuhS, dari: pekaN, ke: pekaV, teks: kaliS, baca: () => pekaS, tulis: (v) => { pekaS = v; localStorage.setItem('ttj-geser', v); }, awal: 1 },
    { id: 'pkM', n: 'Kepekaan mouse', ada: tikusS, dari: pekaN, ke: pekaV, teks: kaliS, baca: () => peka, tulis: (v) => { peka = v; localStorage.setItem('km-peka', v); }, awal: 1 },
    { k: 'bidikPeka', n: 'Kepekaan membidik', a: [.3, 1.7], teks: kaliS },
    { k: 'balik', n: 'Balik atas bawah', o: MATI },
    { k: 'tombol', n: 'Ukuran tombol', ada: sentuhS, a: [.75, 1.25], teks: persenS, pakai: kelasS },
    { k: 'kidal', n: 'Letak analog', ada: sentuhS, o: ['Kiri', 'Kanan'], pakai: kelasS }]],
  ['Gambar', [
    { k: 'terang', n: 'Kecerahan', a: [.7, 1.3], teks: persenS, pakai: gambarUlang },
    { k: 'halus', n: 'Kehalusan', o: ['Kasar', 'Biasa', 'Halus'], pakai: gambarUlang },
    { k: 'fov', n: 'Lebar pandang', a: [52, 82], teks: (v) => Math.round(v) + '°', bulat: 1, pakai: gambarUlang },
    { k: 'goyang', n: 'Goyangan kamera', a: [0, 1], teks: persenS },
    { k: 'fps', n: 'Batas gambar', o: ['Bebas', '30 fps'] },
    { k: 'hitung', n: 'Penghitung fps', o: MATI, pakai: kelasS }]],
  ['Suara', [
    { k: 'suara', n: 'Suara', o: MATI, pakai: () => { on = !!SET.suara; volS(); segarSnd(); } },
    { k: 'vol', n: 'Semua', a: [0, 1], teks: persenS, pakai: volS },
    { k: 'musik', n: 'Musik', a: [0, 1], teks: persenS, pakai: volS },
    { k: 'kereta', n: 'Kereta', a: [0, 1], teks: persenS, pakai: () => { if (outK) outK.gain.value = SET.kereta; } },
    { k: 'orang', n: 'Jeritan orang', a: [0, 1], teks: persenS },
    { k: 'seram', n: 'Dengung tegang', a: [0, 1], teks: persenS }]],
  ['Permainan', [
    { k: 'bahasa', n: 'Bahasa / Language', o: ['Indonesia', 'English'], pakai: gantiBahasa },
    { k: 'sulit', n: 'Kesulitan', o: ['Santai', 'Biasa', 'Sulit'] },
    { k: 'petunjuk', n: 'Petunjuk', o: MATI },
    { k: 'bidikan', n: 'Bidikan', o: ['Silang', 'Titik', 'Mati'], pakai: kelasS },
    { k: 'teks', n: 'Teks', o: ['Diketik', 'Langsung'] },
    { k: 'getar', n: 'Getar', ada: () => !!navigator.vibrate && touch.matches, o: MATI, pakai: () => getar(60) }]]
];
let babSt = 0;
const simpanS = () => { try { localStorage.setItem('ttj-setelan', JSON.stringify(SET)); } catch { } };
const bacaS = (b) => b.k ? SET[b.k] : b.baca(), tulisSt = (b, v) => { if (b.k) { SET[b.k] = v; simpanS(); } else try { b.tulis(v); } catch { } b.pakai?.(); };
function isiSetelan() {
  const T1 = $('stlT'), L = $('stlL'); T1.textContent = L.textContent = ''; g.classList.toggle('intip', babSt === 1 && !$('stl').hidden);
  BARIS.forEach(([n], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', i === babSt); b.onclick = () => { babSt = i; klik(900, .5); isiSetelan(); T1.children[i].focus({ preventScroll: true }); }; T1.append(b); });
  for (const b of BARIS[babSt][1]) {
    if (b.ada && !b.ada()) continue; const r = document.createElement('div'), id = b.id || 'st_' + b.k, l = document.createElement(b.o ? 'span' : 'label'); r.className = 'brs'; l.textContent = b.n; r.append(l);
    if (b.o) { l.id = id + '_n'; const p = document.createElement('div'); p.className = 'pil'; p.id = id; p.setAttribute('role', 'radiogroup'); p.setAttribute('aria-labelledby', l.id); b.o.forEach((t, i) => { const q = document.createElement('button'); q.type = 'button'; q.textContent = t; q.setAttribute('role', 'radio'); const seg = () => [...p.children].forEach((c, j) => c.setAttribute('aria-checked', j === bacaS(b))); q.onclick = () => { tulisSt(b, i); klik(900, .5); seg(); }; p.append(q); if (i === b.o.length - 1) seg(); }); r.append(p); }
    else { const [lo, hi] = b.a || [], dr = b.dari || ((v) => { const x = lo + v / 100 * (hi - lo); return b.bulat ? Math.round(x) : Math.round(x * 100) / 100; }), ke = b.ke || ((x) => (x - lo) / (hi - lo) * 100), e = document.createElement('input'), o = document.createElement('output'); e.type = 'range'; e.min = 0; e.max = 100; e.step = 'any'; e.id = l.htmlFor = id; o.id = id + 'o'; o.htmlFor = id; const seg = () => { const t = b.teks(bacaS(b)); o.textContent = t; e.setAttribute('aria-valuetext', t); }; e.value = ke(bacaS(b)); seg(); e.oninput = () => { tulisSt(b, dr(+e.value)); seg(); }; r.append(e, o); pasangGeser(e); }
    L.append(r);
  }
}
$('stlR').onclick = () => { for (const b of BARIS[babSt][1]) if (b.k !== 'bahasa' && (b.k !== 'getar' || SET.getar !== 1)) tulisSt(b, b.k ? SET0[b.k] : b.awal); isiSetelan(); };
$('stlX').onclick = () => { $('stl').hidden = true; g.classList.remove('intip'); };
$('keSt').onclick = $('jdS').onclick = () => { $('stl').hidden = false; isiSetelan(); $('stlT').children[babSt].focus({ preventScroll: true }); klik(900, .5); };
/* getar ponsel: hanya di layar sentuh yang mendukung */
function getar(ms) { if (SET.getar && !pc && touch.matches) try { navigator.vibrate?.(ms); } catch { } }
let fpsN = 0, fpsT = 0; function hitungFps(t) { if (!SET.hitung) return; fpsN++; if (t - fpsT > 500) { $('fps').textContent = Math.round(fpsN * 1000 / (t - fpsT)) + ' fps'; fpsN = 0; fpsT = t; } }
kelasS(); Object.assign(window, { SET, SET0, setelUji: { BARIS, getar, audio, whistle } });
