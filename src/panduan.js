/* ================= buku panduan dan pencapaian =================
   Isi buku terbuka saat benar-benar ditemui (`catatB`). Disimpan terpisah dari simpanan cerita, jadi tetap ada walau mulai dari awal. Gambarnya POTRET (blender/potret.py). */
const POTRET = /*POTRET*/{};
const BUKU = {
  makhluk: ['Makhluk', [
    ['palang', 'Tharvok', 'Menyeberangi rel di depan kereta.', 'Rem sampai dia lewat.'], ['gumpal', 'Vitracore', 'Menempel di kaca dan menggerogotinya.', 'Samakan nada corong, lalu keraskan.'],
    ['darat', 'Devouris', 'Keluar dari kulit penyamar, lalu merangkak mengejar.', 'Tembak dari dekat, tendang kalau menempel.'], ['seruduk', 'Bashor', 'Buta. Dia mendengar langkahmu.', 'Biarkan dia menabrak tembok, lalu tembak.'],
    ['sonar', 'Resonix', 'Suaranya membuat kepalamu pusing.', 'Menyingkir dari gelombangnya.'], ['asam', 'Voltex', 'Menabrakkan diri dan menyebar racun.', 'Tembak selagi jauh.'], ['tukik', 'Ruptor', 'Menukik ke bawah, lalu naik lagi.', 'Hindari, lalu tendang waktu dia terkapar.'],
    ['penyamar', 'Penyamar', 'Memakai kulit orang dan ikut mengantre.', 'Tanyai di peron, cek karcisnya di gerbong.'], ['kembar', 'Masinis lain', 'Memakai wajahmu.', 'Dia diam selama kamu melihatnya.'], ['penjual', 'Penjual', 'Tangannya tidak pernah terlihat.', 'Jangan berutang kepadanya.'], ['ferrox', 'Ferrox', 'Memakan rel, kereta, dan stasiun.', 'Uap panas membuka dadanya.']]],
  barang: ['Barang', [...['sg', 'rf', 'ts'].map((k, i) => [k, ['Senapan', 'Senapan panjang', 'Alat kejut'][i], ['Dua laras, kuat dari dekat.', 'Satu peluru, tembus dari jauh.', 'Melumpuhkan sebentar.'][i], ['Dari jauh hampir tidak terasa.', 'Diam dulu supaya bidikannya tepat.', 'Hemat. Baterainya sedikit.'][i]]), ...Object.keys(ITEMS).map((k) => [k, { batu: 'Batu bara', speaker: 'Corong' }[k] || ITEMS[k][0], ITEMS[k][1], ITEMS[k][3]])]],
  tanda: ['Tanda', [
    ['leher', 'Leher miring', 'Kepalanya terkulai ke satu sisi.', 'Orang tidak bisa begitu.'], ['tatap', 'Tatapan', 'Matanya terus mengikutimu.', 'Orang yang cemas juga bisa begini.'], ['getar', 'Tersentak', 'Badannya bergerak sendiri.', 'Orang yang kedinginan juga bisa begini.'],
    ['diam', 'Tidak bernapas', 'Dadanya tidak naik turun.', 'Lihat agak lama.'], ['kaki', 'Kaki terbalik', 'Tumitnya ada di depan.', 'Intip di bawah jariknya.'], ['karcis', 'Karcis salah', 'Satu barisnya tidak cocok.', 'Luntur belum tentu palsu.']]]
};
const CAPAI = [   // id, nama, syarat, rahasia
  ['lulus', 'Lulus', 'Selesaikan latihan.'], ['jemput', 'Kali ini berhenti', 'Naikkan penumpang pertama.'], ['kedok', 'Bukan orang', 'Buka kedok satu penyamar.'], ['tajam', 'Mata tajam', 'Buka sepuluh kedok.'], ['karcis', 'Karcis!', 'Temukan satu karcis palsu.'], ['maaf', 'Maaf, ya', 'Tuduh orang yang salah.', 1],
  ['palang', 'Silakan lewat', 'Rem sampai Tharvok lewat.'], ['sumbang', 'Nada sumbang', 'Usir Vitracore dengan corong.'], ['tabrak', 'Salah tabrak', 'Buat Bashor menabrak tembok.'], ['sepatu', 'Sepatu dinas', 'Habisi monster dengan tendangan.'], ['pintu', 'Turun di jalan', 'Tendang monster keluar gerbong.'], ['langit', 'Langit bersih', 'Habisi ketiga jenis kelelawar.'],
  ['dinamo', 'Terang lagi', 'Nyalakan dinamo yang mati.'], ['ssst', 'Ssst', 'Berangkat tanpa membangunkannya.', 1], ['bersih', 'Tangan bersih', 'Jangan ambil barang di kios kosong.', 1], ['lunas', 'Lunas', 'Bayar utangmu ke penjual.', 1], ['wajah', 'Bukan aku', 'Lolos dari masinis lain.', 1], ['kantong', 'Kantong berat', 'Pegang 500 koin.'],
  ['teladan', 'Masinis teladan', 'Tamat tanpa kelewatan peron.'], ['utuh', 'Semua sampai', 'Tamat, semua orang selamat.'], ['sunyi', 'Tanpa peluru', 'Tamat tanpa menembak.'], ['pulang', 'Pulang', 'Ibu pulang bersamamu.', 1], ['jebres', 'Ditunggu', 'Kamu tahu siapa yang bukan ibu.', 1], ['tertipu', 'Bukan ibu', 'Kamu salah menjemput.', 1],
  ['tinggal', 'Tertinggal', 'Kamu pergi lagi.', 1], ['empat', 'Empat malam', 'Lihat keempat akhir.'], ['buku', 'Buku penuh', 'Lengkapi buku panduan.'], ['ferrox', 'Lampu padam', 'Kalahkan Ferrox.', 1], ['tangan', 'Tangan kosong', 'Kalahkan Ferrox tanpa menembak.', 1]];
const KUNCI3 = 'ttj-buku', KUNCI4 = 'ttj-capai'; let bk = {}, cpS = {}; { const m = (k) => { try { return JSON.parse(localStorage.getItem(k)) || {}; } catch { return {}; } }; bk = m(KUNCI3); cpS = m(KUNCI4); }
const tulisS = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { } }, semuaB = Object.values(BUKU).flatMap((q) => q[1]), namaB = Object.fromEntries(semuaB.map((q) => [q[0], q[1]]));
const abaikan = () => !!latih || tontonan || !!cobaan || !!window.UJI, jmlB = () => semuaB.filter((q) => bk[q[0]]).length, jmlC = () => CAPAI.filter((q) => cpS[q[0]]).length;
/* bk[id] = { n: berapa kali, b: belum dibaca } */
function catatB(id) { if (!namaB[id] || abaikan()) return; const q = bk[id]; if (q) { q.n++; tulisS(KUNCI3, bk); return; } bk[id] = { n: 1, b: 1 }; tulisS(KUNCI3, bk); kabar.push(['Dicatat di buku', namaB[id], '']); if (jmlB() === semuaB.length) capai('buku'); }
function capai(id) { if (cpS[id] || (abaikan() && id !== 'lulus')) return; const c = CAPAI.find((q) => q[0] === id); if (!c) return; cpS[id] = 1; tulisS(KUNCI4, cpS); kabar.push(['Pencapaian', c[1], 'cp2']); if (['pulang', 'jebres', 'tertipu', 'tinggal'].every((k) => cpS[k])) capai('empat'); }
/* kabar kecil di atas layar, satu per satu; menunggu selama ada panel yang tertutup olehnya */
const kabar = []; let kbT = 0;
function langkahKabar(dt) { const e = $('kbr'); if (!$('pnd').hidden || !$('cpi').hidden || !$('blj').hidden) return; if (kbT > 0) { if ((kbT -= dt) <= 0) e.hidden = true; return; } if (!kabar.length || S.mode === 'film' || S.mode === 'baca' || S.view === 'spk' || bicara >= 0 || S.dead || S.pr?.mati || !['run', 'peron', 'shop', 'intro'].includes(S.mode)) return; const [a, b, c] = kabar.shift(); e.className = c; e.querySelector('small').textContent = a; e.querySelector('b').textContent = b; e.hidden = false; kbT = 2.6; klik(c ? 1500 : 900, .5); if (c) setTimeout(() => klik(2000, .4), 110); }
/* melihat keadaan permainan empat kali sedetik; peristiwa sesaat dicatat di tempat kejadiannya */
let amT = 0;
function amati(dt) {
  langkahKabar(dt); if ((amT -= dt) > 0 || abaikan()) return; amT = .25; const P = S.pr, sekali = (o, id) => { if (!o.dcatat) { o.dcatat = 1; catatB(id); } };
  if (S.mode === 'run') { if (S.stand?.on && S.stand.pos - S.dist < 75) sekali(S.stand, 'palang'); if (S.fly?.ph === 'on') sekali(S.fly, 'gumpal'); }
  if (S.mode === 'peron' && P && !P.mati) {
    const tampak = (o, r) => { const dx = o.x - P.x, dz = o.z - P.z, d = Math.hypot(dx, dz); return d < r && (d < 1.5 || (-Math.sin(P.yaw) * dx - Math.cos(P.yaw) * dz) / d > .74) && !berdinding(o); };
    for (const m of P.mon) if (!m.hilang && m.st !== 'mati' && !m.dcatat && tampak(m, 12)) sekali(m, m.jenis === 's' ? 'seruduk' : 'darat'); for (const b of P.kl) if (aktifKl(b) && !b.dcatat && tampak(b, 12)) sekali(b, b.jenis);
    for (const n of P.npc) { if (n.wajah && n.st === 'tunggu' && !n.dcatat && tampak(n, 16)) sekali(n, 'kembar'); if (n.monster && n.st === 'buka' && !n.dbuka) { n.dbuka = 1; if (!n.wajah) catatB('penyamar'); if (n.tanda && !n.wajah) catatB(n.tanda); capai('kedok'); cpS.nK = (cpS.nK || 0) + 1; tulisS(KUNCI4, cpS); if (cpS.nK >= 10) capai('tajam'); } }
    for (const m of P.mon) if (m.st === 'keluar') capai('pintu'); for (const b of P.kl) if (b.hp <= 0 && !b.dmati) { b.dmati = 1; cpS['k_' + b.jenis] = 1; tulisS(KUNCI4, cpS); if (cpS.k_sonar && cpS.k_asam && cpS.k_tukik) capai('langit'); }
    if (S.gun?.t0 < .6 && S.gun.n) { if (bk[G.sj]?.g !== G.leg) { catatB(G.sj); if (bk[G.sj]) bk[G.sj].g = G.leg; } } if (P.str && !P.strC) { P.strC = 1; catatB('ts'); }
  }
  if (S.mode === 'shop' && P && !P.gratis && !P.dcatatT) { P.dcatatT = 1; catatB('penjual'); } if (G.coin >= 500) capai('kantong');
}
function tamatCapai(h) { capai(h); const s = G.st; if (!s) return; if (!s.lewat) capai('teladan'); if (!s.tembak) capai('sunyi'); if (G.total > 0 && G.antar >= G.total) capai('utuh'); }
/* ---------- tampilan buku ---------- */
let tabB = 'makhluk', pilB = {}, halC = 0, pndBalik = null;
for (const k in BUKU) { const b = document.createElement('button'); b.type = 'button'; b.role = 'tab'; b.textContent = BUKU[k][0]; b.dataset.k = k; b.onclick = () => { tabB = k; burst(2600, .1, .2, 'highpass'); gambarPnd(); }; $('tbs').append(b); }
function gambarPnd() {
  const L = BUKU[tabB][1]; pilB[tabB] ??= Math.max(0, L.findIndex((q) => bk[q[0]])); const i = pilB[tabB]; document.querySelectorAll('#tbs button').forEach((b) => b.setAttribute('aria-selected', b.dataset.k === tabB)); const d = $('dft'); d.innerHTML = '';
  const q = L[i], tahu = bk[q[0]]; if (tahu?.b) { tahu.b = 0; tulisS(KUNCI3, bk); }
  L.forEach((r, j) => { const b = document.createElement('button'), v = bk[r[0]]; b.type = 'button'; b.textContent = v ? r[1] : '? ? ?'; b.className = v ? v.b ? 'br' : '' : 'kc'; b.setAttribute('aria-current', j === i); b.onclick = () => { pilB[tabB] = j; burst(2600, .06, .15, 'highpass'); gambarPnd(); }; d.append(b); });
  const g2 = $('gbr'); g2.innerHTML = ''; const src = POTRET[q[0]] || POTRET['b_' + q[0]]; if (!tahu) g2.append(Object.assign(document.createElement('b'), { textContent: '?' })); else if (['sg', 'rf', 'ts'].includes(q[0])) g2.append(Object.assign(document.createElement('i'), { className: q[0] })); else if (src) g2.append(Object.assign(new Image(), { src: 'data:image/png;base64,' + src, alt: q[1] }));
  $('pnJ').textContent = tahu ? q[1] : 'Belum ditemui'; $('pnA').textContent = tahu ? q[2] : ''; $('pnB').textContent = tahu ? q[3] : ''; $('pnB').hidden = $('pnA').hidden = !tahu; $('pnC').textContent = tahu && tabB === 'makhluk' ? `Ditemui ${tahu.n} kali` : ''; $('pnN').textContent = `${jmlB()} dari ${semuaB.length} tercatat`;
}
function bukaPnd(balik) { pndBalik = balik; gambarPnd(); $('pnd').hidden = false; burst(1800, .16, .3, 'highpass'); } $('pndX').onclick = () => { $('pnd').hidden = true; pndBalik?.(); };
function gambarCp() { const N = 9, hal = Math.ceil(CAPAI.length / N), W2 = ['#a3231a', '#1f4a63', '#3f6b3a']; halC %= hal; const d = $('cpL'); d.innerHTML = ''; CAPAI.slice(halC * N, halC * N + N).forEach((c, i) => { const p = cpS[c[0]], e = document.createElement('div'), b = document.createElement('b'), s = document.createElement('span'); e.className = 'kcs' + (p ? '' : ' kc'); e.style.setProperty('--wk', W2[i % 3]); b.textContent = !p && c[3] ? 'Rahasia' : c[1]; s.textContent = !p && c[3] ? 'Terbuka sendiri nanti.' : c[2]; e.append(b, s); d.append(e); }); $('cpN').textContent = `${jmlC()} dari ${CAPAI.length}`; $('cpP').textContent = `Lembar ${halC + 1}/${hal}`; }
function bukaCp() { gambarCp(); $('cpi').hidden = false; klik(900, .5); } $('cpP').onclick = () => { halC++; gambarCp(); klik(900, .5); }; $('cpX').onclick = () => { $('cpi').hidden = true; segarRumah(); };
Object.assign(window, { catatB, capai, bukuUji: { get bk() { return bk; }, get cp() { return cpS; }, semuaB, CAPAI, amati, kosong: () => { bk = {}; cpS = {}; pilB = {}; } } });
