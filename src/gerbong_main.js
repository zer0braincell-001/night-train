/* ================= di dalam gerbong (aturannya) =================
   Dari kabin masinis bisa masuk gerbong selagi kereta jalan. Rel, api, dan jarak tetap dihitung (step di page.html), jadi meninggalkan kabin ada harganya.
   Aturan jalan, tendang, setrum, dan luka memakai mesin peron yang sama; bedanya S.pr.gerbong = true. Senapan tidak dipakai di sini.
   S.gb = isi gerbong selama satu jalur { npc, mon, tujuan }; S.amuk = ada monster mengamuk { t, next }. */
const GB_ = {
  amukAwal: 17, amukLagi: 14,        // detik sampai korban pertama dan berikutnya kalau masinis tidak datang
  cap: 3,                            // koin per karcis yang disahkan
  luntur: .22, aneh: .4              // peluang satu baris karcis orang asli tidak terbaca; peluang penyamar mengucapkan kalimat janggal
};
/* monster darat memilih mangsa: di peron hanya penumpang yang jauh lebih dekat daripada pemain, di gerbong siapa pun. Penyamar tidak pernah diserang. */
const MG_ = { incar: 8, selisih: 1, endus: 4.5, mulai: 20, cengkam: 3.4, makan: 2.8, marah: 4 };   // m, m, m (yang masih mengintai mencium penumpang), detik sejak tiba; detik untuk menyelamatkan, detik makan, detik mengejar pemain setelah dilukai
const XL = 6.35, orangHidup = (n) => !n.monster && !n.hilang && n.st !== 'mati', hitungPax = () => { if (S.gb) S.pax = S.gb.npc.filter(orangHidup).length; };
const BAWA = { koper: 'Koper', karung: 'Karung', kosong: 'Tidak ada' };
const pleset = (s) => { for (let k = 0; k < 20; k++) { const a = [...s], i = 1 + (Math.random() * (s.length - 3) | 0); [a[i], a[i + 1]] = [a[i + 1], a[i]]; const q = a.join(''); if (q !== s) return q; } return s + 'o'; };
function buatKarcis(n, no, ke) {
  const k = { ke, kursi: no, bawa: BAWA[n.bawa], pudar: '', sobek: Math.random() < .3 ? 1 + (Math.random() * 3 | 0) : 0, seri: 1000 + (Math.random() * 8999 | 0) };
  if (n.monster) { const q = sembarang(['ke', 'kursi', 'bawa']); if (q === 'ke') k.ke = Math.random() < .5 ? pleset(ke) : sembarang(KOTA.filter((v) => v !== ke)); if (q === 'kursi') k.kursi = sembarang([no + 1, no - 1, no + 10, no > 9 ? no - 9 : no + 3].filter((v) => v > 0 && v !== no)); if (q === 'bawa') k.bawa = sembarang(Object.values(BAWA).filter((v) => v !== k.bawa)); }
  else if (Math.random() < GB_.luntur) k.pudar = sembarang(['ke', 'kursi', 'bawa']); return k;
}
function isiGerbong(naik) {
  const kursi = kocok(K.w.PR.STN[3].KURSI), ke = KOTA[G.leg % KOTA.length], pilih = []; for (const q of kursi) if (pilih.length < naik.length && !pilih.some((p) => Math.abs(p.z - q.z) < 1.2)) pilih.push(q);
  naik.forEach((n, i) => { const q = pilih[i]; Object.assign(n, { x: q.x, z: q.z, ry: q.ry, duduk: 1, st: 'tunggu', t: 0, laju: 0, step: 0, omong: 0, hilang: false, rute: null, karung: 0, cap: 0, kursi: q.no, karcis: buatKarcis(n, q.no, ke), asal: null, balik: 0, lama: 0 }); });
  // kejadian kembar: karcis penyamar salinan persis milik kembarannya, jadi hanya nomor kursinya yang tidak cocok dengan tempat duduknya
  for (const n of naik) if (n.kembar) { const a = n.kembar, ada = naik.includes(a); if (ada && a.karcis.pudar === 'kursi') a.karcis.pudar = ''; n.karcis = { ...(ada ? a.karcis : { ...buatKarcis({ ...a, monster: false }, n.kursi > 8 ? n.kursi - 5 : n.kursi + 5, ke), pudar: '' }) }; } S.gb = { npc: naik, mon: [], ke }; S.amuk = null; S.hangus = 0; S.listrik = true; S.dinSudah = 0; S.din = null;
}
/* ---------- masuk dan keluar ---------- */
const bunyiGB = { pintu: () => { klik(620, .9); burst(300, .3, .5, 'bandpass', .8, .1); setTimeout(() => { burst(150, .16, .9, 'lowpass'); klik(900, .6); }, 260); }, cap: () => { burst(190, .09, 1.1, 'lowpass'); klik(1100, .8); }, angin: () => burst(700, .5, .5, 'bandpass', .5, .3) };
function keGerbong() {
  if (S.mode !== 'run' || S.dead || !S.gb || S.gelap > .4) return; if (S.stand?.on) { say('Ada yang di rel. Jangan ditinggal.', 3); return; } S.view = 'front'; S.lean = 0; if (K) K.tyaw = K.tpitch = 0;
  masukRuang(prGerbong(3, S.gb.npc, S.gb.mon, -7.05, Math.PI)); S.bid = 0; S.gun = { sj: G.sj, bat: G.bat, gn: -1, lw: 0, zm: 0, mag: G.mag, rl: -1, t0: 9, rc: 0, n: S.gun?.n || 0, ambil: 0 }; for (const m of S.pr.mon) if (hidupM(m)) { m.st = 'kejar'; m.t = 0; m.mangsa = null; m.x = XL; if (m.z < -3.6) m.z = -3.6; } sayT = 0; put('');
  if (S.amuk && !G.kenalA) { G.kenalA = 1; say('Tendang dia keluar pintu!', 4); } else if (S.amuk) say('Dia di sini.', 2.5);
}
function keKabin() {
  tutupDialog(); S.mode = 'run'; S.gelap = 1; $('blk').style.opacity = 1; bunyiGB.pintu(); P0lepas(); if (S.amuk) S.amuk.next = Math.max(S.amuk.next, S.amuk.t + 7); S.ev.forEach((e, i) => { e.at = Math.max(e.at, S.dist + 60 + i * 190); }); S.ev = S.ev.filter((e) => e.at < S.len - 300); sayT = 0; put('');
}
const P0lepas = () => { const P = S.pr; P.jx = P.jy = 0; P.st = null; P.str = null; P.tdg = null; };
/* ---------- mengamuk ---------- */
function mulaiAmuk() {
  const B = S.gb, di = S.mode === 'peron' && S.pr.jenis === 3; let ada = 0; for (const n of B.npc) if (n.monster && !n.hilang && n.st === 'tunggu') { ada++; if (di) { if (bicara >= 0) tutupDialog(); n.st = 'buka'; n.t = 0; arah(n.x, n.z, sfx.sobek, 26); } else { n.st = 'kulit'; n.t = 9; const m = { x: XL, z: n.z, jenis: 'd', ry: 0, st: 'kejar', t: 0, hp: hpM('d') * .85, step: 0, laju: 0, kena: 0, klik: 0, bunyi: 2, tx: XL, tz: n.z }; B.mon.push(m); } }
  S.selundup = 0; if (!ada) return; S.amuk ??= { t: 0, next: GB_.amukAwal, suara: 0 }; if (di) say('Dia bukan orang!', 3); else { S.shake = calm ? 0 : .5; roarFly(.45); for (let i = 0; i < 4; i++) setTimeout(() => manusia(.5, (Math.random() - .5) * .8, i % 2 ? 'tolong' : 'a', true), 300 + i * 260); say('Ada yang mengamuk di gerbong!', 6); }
}
function langkahAmuk(dt) {
  const B = S.gb; if (!B) return; if (S.selundup && S.dist > S.selAt && S.listrik !== false) mulaiAmuk(); const A = S.amuk; if (!A) return; const di = S.mode === 'peron' && S.pr.jenis === 3; if (!B.mon.some(hidupM) && !B.npc.some((n) => n.st === 'buka')) { S.amuk = null; hitungPax(); if (di) say('Gerbongnya aman.', 3); return; } if (di) return;
  A.t += dt; if ((A.suara -= dt) < 0) { A.suara = pick(3, 5.5); Math.random() < .5 ? roarFly(.22) : manusia(.35, (Math.random() - .5) * .8, 'tolong', true); }
  if (A.t > A.next) { A.next = A.t + GB_.amukLagi; const n = sembarang(B.npc.filter(orangHidup)); if (!n) return; Object.assign(n, { st: 'mati', t: 9, lama: 1, duduk: 0, x: XL, ry: Math.random() < .5 ? 0 : Math.PI }); hitungPax(); manusia(.6, 0, 'a', true); say(S.pax ? 'Satu orang dimakan.' : 'Gerbongnya sunyi.', 4); }
}
/* satu orang hilang karena masinisnya sendiri yang celaka (aturan lama) */
function hilangSatu() { const n = S.gb && sembarang(S.gb.npc.filter(orangHidup)); if (n) n.hilang = true; hitungPax(); }
function bangunG() { const gl = S.glass, co = S.coal; for (const q of Object.values(G.badan)) { q.l = Math.min(1, q.l); q.g = 0; } G.hp = 60; S.gb.mon.forEach((m) => { m.hilang = true; }); S.din?.mon.forEach((m) => { m.hilang = true; }); S.gb.npc.forEach((n) => { if (n.monster && n.st !== 'kulit') { n.hilang = n.st === 'buka'; } if (n.st === 'dicengkam' || n.st === 'takut') { n.st = 'tunggu'; if (n.asal) [n.x, n.z, n.ry] = n.asal; n.duduk = 1; } }); S.amuk = null; S.kalah = ''; lanjut(); S.glass = Math.max(1, gl); S.coal = co; S.gelap = 1; say('Dia sudah pergi.', 4); }
/* ---------- karcis ---------- */
const kcX = $('krc').getContext('2d');
function gambarKarcis(k) {
  const x = kcX, W = 232, H = 124; x.clearRect(0, 0, W, H); x.imageSmoothingEnabled = false; const kertas = ['#d8c79a', '#d2c396', '#dccda2'][k.seri % 3]; x.fillStyle = '#120a06'; x.fillRect(2, 4, W - 2, H - 4); x.fillStyle = kertas; x.fillRect(0, 0, W - 4, H - 4);
  let a = k.seri * 7919; const ac2 = () => (a = (a * 1103515245 + 12345) % 2147483648) / 2147483648; for (let i = 0; i < 150; i++) { x.fillStyle = ac2() < .5 ? 'rgba(110,80,40,.18)' : 'rgba(255,248,220,.35)'; x.fillRect(ac2() * 226 & ~1, ac2() * 118 & ~1, 2, 2); } x.fillStyle = 'rgba(90,60,26,.25)'; for (const y of [0, 116]) x.fillRect(0, y, W - 4, 4);
  x.fillStyle = '#7a2417'; x.fillRect(0, 0, W - 4, 22); x.fillStyle = '#f0e2b8'; x.font = "18px 'Jersey 15'"; x.textBaseline = 'middle'; x.textAlign = 'left'; x.fillText(tr('Karcis malam'), 9, 12); x.textAlign = 'right'; x.fillText(k.seri, W - 14, 12);
  const baris = [['Ke', k.ke, 'ke'], ['Kursi', k.kursi, 'kursi'], ['Bawaan', k.bawa, 'bawa']]; baris.forEach(([l, v, q], i) => { const y = 41 + i * 27; x.textAlign = 'left'; x.fillStyle = '#7b6436'; x.font = "17px 'Jersey 15'"; x.fillText(tr(l), 10, y); x.fillStyle = '#2a1c10'; x.font = "23px 'Jersey 15'"; x.fillText(tr(v), 72, y); x.fillStyle = 'rgba(90,60,26,.4)'; x.fillRect(10, y + 13, W - 26, 1); if (k.pudar === q) { for (let j = 0; j < 90; j++) { x.fillStyle = `rgba(${70 + ac2() * 50 | 0},${58 + ac2() * 30 | 0},${70},${.35 + ac2() * .4})`; x.fillRect(66 + ac2() * 112 & ~1, y - 12 + ac2() * 22 & ~1, 4 + ac2() * 12 & ~1, 4); } } });
  // lubang kondektur, dan pinggiran yang sobek
  x.globalCompositeOperation = 'destination-out'; x.beginPath(); x.arc(W - 24, 64, 7, 0, 7); x.fill(); for (let i = 0; i < k.sobek; i++) { const y = 40 + ac2() * 70; for (let j = 0; j < 5; j++) x.fillRect(W - 6 - j * 2, y - 8 + j * 2, 12, 16 - j * 4); } x.globalCompositeOperation = 'source-over';
}
function bukaKarcis(i) {
  bicara = i; const n = S.pr.npc[i]; gambarKarcis(n.karcis); $('krc').hidden = false; $('dlg').hidden = false; $('dlg').classList.add('krc'); ucap(n.monster && Math.random() < GB_.aneh ? sembarang(['Kertas ini tadi punya orang.', 'Itu yang kamu mau, kan?', 'Baunya masih manusia.', 'Saya baca sendiri. Semua hurufnya.']) : sembarang(['Ini karcis saya.', 'Sebentar. Ini.', 'Masih jauh, Mas?', 'Silakan diperiksa.', 'Tadi ada yang jalan di atap.']), n.monster); n.omong = 1.2; sayT = 0; put(`Kursi ${n.kursi}. Berikutnya ${S.gb.ke}.`); burst(3400, .1, .25, 'highpass');
}
$('sah').onclick = () => { const n = S.pr?.npc[bicara]; if (!n) return; n.cap = 1; G.coin += GB_.cap; bunyiGB.cap(); tutupDialog(); say(`+${GB_.cap} koin.`, 1.6); };
$('palsu').onclick = () => { const n = S.pr?.npc[bicara]; if (!n) return; tutupDialog(); if (n.monster) { catatB('karcis'); capai('karcis'); n.st = 'buka'; n.t = 0; sfx.sobek(); S.selundup = Math.max(0, S.selundup - 1); S.amuk ??= { t: 0, next: GB_.amukAwal, suara: 3 }; say(G.kenalA ? 'Mundur!' : 'Tendang dia keluar pintu!', 3.5); G.kenalA = 1; } else { capai('maaf'); n.cap = 1; S.hangus = (S.hangus || 0) + 1; say('Dia manusia. Ongkosnya hangus.', 4); arah(n.x, n.z, () => manusia(.35, 0, 'a')); } };
$('gbg').onclick = keGerbong;
function petunjukG() {
  if (!SET.petunjuk) return '';
  const P = S.pr, left = S.len - S.dist; if (left < 330 && left > -14 && !S.brake) return left > 185 ? 'Stasiun di depan. Balik ke kabin!' : 'Remnya belum ditarik!'; if (S.fly?.ph === 'on') return 'Kaca kabin digerogoti!'; if (S.F < .25) return 'Api mengecil. Balik ke kabin.'; if (tarung()) return ''; if (S.listrik === false) return P.jenis === 4 ? P.z < -2.2 ? P.t < 6 ? 'Ikuti kabelnya.' : '' : 'Putar engkol dinamonya.' : 'Dinamonya di ujung lorong belakang.'; if (P.jenis === 4) return S.amuk ? 'Ada yang mengamuk di depan!' : S.din?.putar ? 'Balik ke depan.' : ''; const s = P.npc.filter((n) => n.st === 'tunggu' && !n.cap).length; return s ? (P.t < 9 ? 'Cocokkan karcis dengan orangnya.' : '') : P.npc.some((n) => n.st === 'tunggu') ? 'Semua sudah diperiksa.' : '';
}
/* ---------- monster memangsa penumpang (peron dan gerbong) ---------- */
function pilihMangsa(m, d, dt) {
  const P = S.pr, gb = P.gerbong; if (m.kena > .25) m.marah = MG_.marah; else m.marah = Math.max(0, (m.marah || 0) - dt); if (m.st === 'intai' && !gb && P.t > MG_.mulai && (m.tc = (m.tc || 0) - dt) < 0) { m.tc = .5; if (P.npc.some((n) => orangHidup(n) && n.st === 'tunggu' && Math.hypot(n.x - m.x, n.z - m.z) < MG_.endus && lurus(m, n))) sadar(m); } if (m.st !== 'kejar') return; if (m.mangsa && !['tunggu', 'takut'].includes(m.mangsa.st)) m.mangsa = null; if ((m.tm = (m.tm || 0) - dt) > 0) return; m.tm = .35; m.mangsa = null; if (m.marah > 0 || d < (gb ? 1.7 : 2.4)) return; let best = gb ? 99 : MG_.incar;
  for (const n of P.npc) if (orangHidup(n) && ['tunggu', 'takut'].includes(n.st)) { const e = Math.hypot(n.x - m.x, n.z - m.z); if (e < best && (gb || (e + MG_.selisih < d && lurus(m, n)))) { best = e; m.mangsa = n; } } if (m.mangsa) { m.rute ??= new Int16Array(GX * GZ); peta(m.mangsa.x, m.mangsa.z, m.rute); }
}
/* mengejar, mencengkam, lalu makan. Mengembalikan laju; null berarti monster ini sedang tidak mengurusi penumpang. */
function langkahMangsa(m, dt) {
  const P = S.pr, gb = P.gerbong, n = m.mangsa; if (m.st === 'makan') { if (m.t > MG_.makan) { m.st = 'kejar'; m.t = 0; m.mangsa = null; } return 0; } if (!n) return null; const dx = n.x - m.x, dz = n.z - m.z, e = Math.hypot(dx, dz), ke = Math.atan2(dx, dz);
  if (m.st === 'kejar') { if (e < (gb ? 1.35 : 1.0) && (gb || !berdinding(m, n))) { m.st = 'cengkam'; m.t = 0; n.asal ??= [n.x, n.z, n.ry]; n.dudukA = n.duduk; n.duduk = 0; n.st = 'dicengkam'; n.t = 0; n.balik = 0; m.arahC = m.z < n.z ? -1 : 1; arah(n.x, n.z, () => manusia(.9, 0, 'tolong'), 30); arah(m.x, m.z, sfx.raung, 26); say('Dia menerkam penumpang!', 3); return 0; } m.ry = putar(m.ry, arahJalan(m, ke, m.rute, n) + (m.sisi || 0), dt * 8); return P_.lari * .85; }
  if (m.st === 'cengkam') { const k = Math.min(1, dt * 7); if (gb) { n.x += (XL - n.x) * k; m.x += (XL - m.x) * k; m.z += (n.z + m.arahC * .62 - m.z) * k; } else if (e > .01) { const s = (e - .62) * k; m.x += dx / e * s; m.z += dz / e * s; } m.ry = putar(m.ry, ke, dt * 10); n.ry = putar(n.ry, ke + Math.PI, dt * 9); if ((m.jr = (m.jr || 0) - dt) < 0) { m.jr = pick(.6, 1.0); arah(n.x, n.z, () => manusia(.7, 0, Math.random() < .5 ? 'tolong' : 'a'), 26); arah(m.x, m.z, sfx.gigi, 20); if (m.t > .6) K?.w.ciprat(n.x, .35, n.z, 7, .8); }
    if (m.t > MG_.cengkam) { n.st = 'mati'; n.t = 0; m.st = 'makan'; m.t = 0; K?.w.ciprat(n.x, .4, n.z, 40, 1.3); arah(n.x, n.z, sfx.gigit, 26); if (gb) hitungPax(); say('Satu orang dimakan.', 3.5); } return 0; }
  return null;
}
/* korban yang lepas kembali ke tempatnya */
function langkahKorban(n, dt) {
  if (n.st === 'dicengkam' && !S.pr.mon.some((m) => m.st === 'cengkam' && m.mangsa === n)) { n.st = 'takut'; n.t = 0; n.balik = 1; say('Dia selamat.', 2.5); }
  if (n.balik && n.asal) { const k = Math.min(1, dt * 5); n.x += (n.asal[0] - n.x) * k; n.z += (n.asal[1] - n.z) * k; n.ry = putar(n.ry, n.asal[2], k); if (Math.hypot(n.asal[0] - n.x, n.asal[1] - n.z) < .03) { n.balik = 0; n.duduk = n.dudukA; n.asal = null; } }
}
/* terpental lewat pintu samping */
function keluarPintu(m) { const D = ST().pintu; if (!S.pr.gerbong || !m.dor || m.x < D[0] - .34 || m.z < D[1] || m.z > D[2]) return; m.st = 'keluar'; m.t = 0; m.y = 0; m.dor = null; S.pr.bunuh = (S.pr.bunuh || 0) + 1; arah(m.x, m.z, sfx.raung, 30); bunyiGB.angin(); say('Dia jatuh ke rel.', 3); }
