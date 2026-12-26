
/* ================= cerita, simpanan, dan kejadian per peron =================
   Kemarin masinis melewati semua stasiun. Malam ini dia kembali menjemput yang tertinggal; berakhir di stasiun 8.
   Dikunci: 1 biasa, 2 padam (perkenalan penyamar), 3 kosong, 6 tagih, 8 ibu. Stasiun 4, 5, 7 mengambil sisa ACARA0 yang diacak tiap permainan (G.acara).
   G.ibu = kebenaran tentang ibu, diundi tiap permainan. Petunjuknya di stasiun 1 (panggilan), 3 (bawaan), 6 (pohon); yang sudah ditemukan ada di G.tahu.
   Menambah kejadian: beri nama di ACARA0, isi siapAcara (persiapan), langkahAcara (tiap bingkai), petunjukAcara (kalimat bantu).
   Uji: window.UJI = 1 mematikan cerita, film, dan simpanan; window.ACARA = ['padam', ...] memaksa kejadian per stasiun. */
const C_ = {
  batas: 60, incar: 1.7, incar2: 3.3,        // kejadian wajah: detik sampai harus berangkat; laju si kembar saat tidak dilihat, dan setelah waktunya habis
  panggil: 6, panggilLagi: 34,               // kejadian padam: detik sampai suara mesin memanggil monster, lalu jeda berikutnya
  bising: .75, redam: .16, dengar: 7.5, pelan: 1.9   // kejadian tidur: laju naik dan turunnya bising, jarak dengar, batas laju langkah yang dianggap pelan
};
const ACARA0 = ['padam', 'kembar', 'tidur', 'wajah'], ANEH_N = { bos: 0, biasa: 0, padam: 1, kembar: 1, tidur: 1 };
const PANGGIL = ['Nang', 'Tole', 'Gus'], POHON = ['sawo', 'mangga', 'jambu'], BAWA_I = { koper: 'satu koper', karung: 'satu karung', kosong: 'tangan kosong' };
const NAMA_L = ['Karto', 'Wagiyo', 'Sastro', 'Paimin', 'Darmo', 'Atmo', 'Sukir'], NAMA_P = ['Painem', 'Sarinah', 'Tukinem', 'Ngatmi', 'Marsiyah'];
function ceritaBaru() {
  const a = ['padam', ...kocok(ACARA0.slice(1))];   // stasiun 2 selalu padam: di sanalah penyamar diperkenalkan
  const u = [0, 1, 2]; while (u.length < 7) u.push(sembarang([0, 1, 2].filter((k) => k !== u.at(-1) && !(u.length === 6 && k === 0)))); u.push(0);   // stasiun 8, Jebres: stasiun besar
  return { acara: a, urutan: u, dinDi: [2, sembarang([5, 6])], st: { lewat: 0, tembak: 0 }, bos: 0, tahu: {}, utang: 0, ambilG: 0, antar: 0, total: 0,
    ibu: { asli: Math.random() < .5, panggil: sembarang(PANGGIL), bawa: sembarang(['koper', 'karung', 'kosong']), pohon: sembarang(POHON), ganjil: sembarang(['panggil', 'bawa', 'pohon']), lupa: Math.random() < .4 ? sembarang(['panggil', 'pohon']) : '' } };
}
const acaraDi = (n) => window.ACARA?.[n] ?? (G.ibu ? ['biasa', G.acara[0], 'kosong', G.acara[1], G.acara[2], 'tagih', G.acara[3], (G.bos || 0) < 2 ? 'bos' : 'ibu'][n] : '');
/* ---------- simpanan: ditulis setiap tiba di stasiun ---------- */
const KUNCI = 'ttj-simpan', KUNCI2 = 'ttj-akhir'; let simpanRam = null;
function simpan() { if (!G.ibu || tontonan || latih || cobaan) return; simpanRam = JSON.stringify({ v: 1, G }); try { localStorage.setItem(KUNCI, simpanRam); } catch { } }
function simpanan() { let s = simpanRam; try { s = localStorage.getItem(KUNCI) || s; } catch { } try { const d = JSON.parse(s); return d?.v === 1 && d.G?.ibu && d.G.urutan?.length === 8 && KOTA[d.G.leg] ? d : null; } catch { return null; } }
function hapusSimpanan() { if (cobaan) return; simpanRam = null; try { localStorage.removeItem(KUNCI); } catch { } }
function siapMain() { audio(); tutupRumah(); S.akhir = 0; $('baru').hidden = false; S.kalah = ''; S.dead = null; S.pr = null; S.gb = null; $('blk').style.opacity = 0; Object.assign(G, JSON.parse(AWAL)); }
function muat(d) { siapMain(); Object.assign(G, d.G); G.urutan[7] = 0; urutan = [...G.urutan]; whistle(); mulaiPeron('Stasiun ' + KOTA[G.leg] + '.', 'Kamu kembali ke sini.'); bukaAcara(); }
const bukaAcara = () => { if (S.pr.acara === 'wajah') film('wajah'); };   // cutscene saat tiba
function mulaiBaru() {
  siapMain(); if (window.UJI) { for (const k of ['ibu', 'acara', 'dinDi']) delete G[k]; whistle(); mulaiPeron('Stasiun ' + KOTA[0] + '.', 'Tiga orang menunggu.'); return; }
  Object.assign(G, ceritaBaru()); urutan = [...G.urutan]; mulaiPeron('Stasiun ' + KOTA[0] + '.', 'Tiga orang menunggu.'); film('pembuka');
}
let yakinB = 0;
$('baru').onclick = () => keRumah();
/* ---------- kertas: surat dan buku dinas ---------- */
const kX = $('krt').getContext('2d');
function kertas(seed = 3) { const x = kX, W = 300, H = 186; x.imageSmoothingEnabled = false; x.fillStyle = '#d8c79a'; x.fillRect(0, 0, W, H); let a = seed * 7919; const r = () => (a = (a * 1103515245 + 12345) % 2147483648) / 2147483648; for (let i = 0; i < 420; i++) { x.fillStyle = r() < .5 ? 'rgba(110,80,40,.16)' : 'rgba(255,248,220,.3)'; x.fillRect(r() * W & ~1, r() * H & ~1, 2, 2); } for (let i = 0; i < 26; i++) { x.fillStyle = 'rgba(70,40,14,.20)'; const q = r(); x.fillRect(q < .5 ? 0 : W - 4, r() * H & ~1, 4, 6 + r() * 14); } x.textBaseline = 'middle'; x.textAlign = 'left'; }
function gambarSurat(s) { s = s.map(tr); kertas(s.length); const x = kX; if (s.length % 2 === 0) { x.fillStyle = 'rgba(90,60,26,.25)'; x.fillRect(0, 92, 300, 2); } x.fillStyle = '#26305a'; let u = 25; do x.font = `${--u}px 'Jersey 15'`; while (u > 14 && Math.max(...s.map((l) => x.measureText(l).width)) > 250); const y0 = 93 - (s.length - 1) * 14; s.forEach((l, i) => x.fillText(l, 26, y0 + i * 28)); }
function gambarBuku(n, u = 1) {   // n baris sudah tertulis; baris terakhir sedang ditulis (u = 0..1)
  kertas(5); const x = kX; x.fillStyle = '#3a2418'; x.fillRect(0, 0, 300, 24); x.fillStyle = '#e8dcb4'; x.font = "19px 'Jersey 15'"; x.fillText(tr('Buku dinas masinis'), 12, 13); x.textAlign = 'right'; x.fillText(tr('kemarin'), 288, 13); x.textAlign = 'left';
  for (let i = 0; i < 8; i++) { const y = 35 + i * 16; x.fillStyle = 'rgba(90,60,26,.35)'; x.fillRect(10, y + 8, 280, 1); if (i > n) continue; x.fillStyle = '#4a3a22'; x.font = "17px 'Jersey 15'"; x.fillText(KOTA[i], 14, y); x.fillStyle = '#8f1f14'; const t = tr('lewat langsung'); x.fillText(i < n ? t : t.slice(0, Math.ceil(t.length * u)), 160, y); }
}
const halamanTakut = () => gambarSurat(['Sebelum Kedungrejo aku menabrak', 'sesuatu. Monster, atau orang.', 'Aku takut. Aku tidak berhenti.', `Jebres: ibu tua, ${BAWA_I[G.ibu?.bawa || 'koper']}.`, 'Dia melambai kepadaku.']);
let bacaUsai = null, bacaDari = 'peron';
function baca(gambar, usai, tombol = 'Simpan') { $('krtX').textContent = tombol; tuts0(); bacaDari = S.mode === 'film' ? 'peron' : S.mode; S.mode = 'baca'; gambar(); bacaUsai = usai; burst(3400, .1, .25, 'highpass'); }
function tutupBaca() { if (S.mode !== 'baca') return; S.mode = bacaDari; if (bacaDari === 'shop') $('shop').hidden = false; const f = bacaUsai; bacaUsai = null; burst(2600, .08, .2, 'highpass'); f?.(); }
$('krtX').onclick = tutupBaca;
const catatan = () => { const t = G.tahu || {}, b = G.ibu; return !b ? [] : [t.panggil && `Ibu memanggilku ${b.panggil}.`, t.bawa && `Ibu membawa ${BAWA_I[b.bawa]}.`, t.pohon && `Pohon ${b.pohon} di depan rumah.`, S.pr?.catat].filter(Boolean); };
/* ---------- persiapan kejadian ---------- */
const MEJA = [[10.12, .79, -6.95], [8.58, .79, 1.62], [10.02, .79, -6.78]], TELP = [[9.02, -7.10], [8.86, 1.95], [9.05, -6.70]], MESIN = [[12.15, 10.4, -Math.PI / 2], [6.15, -1.85, Math.PI / 2], [12.25, -5.5, -Math.PI / 2]], TIDUR = [[7.9, -.9, .9], [2.0, 1.4, .5], [3.0, -2.9, .5]], WAJAH = [[1.7, 21.5], [2.2, 21.5], [2.4, 21.5]];
const IBU_D = [4.44, -4.35, -Math.PI / 2];   // bangku ibu di Jebres, menghadap rel
const buatMon = (x, z, jenis, st) => ({ x, z, jenis, ry: 0, st, t: 0, hp: hpM(jenis), step: 0, laju: 0, kena: 0, klik: 0, bunyi: 3, tx: x, tz: z });
/* menambah monster walau tempatnya penuh oleh bangkai */
function tambahMon(m) { const M = S.pr.mon, i = M.length < 4 ? -1 : M.findIndex((q) => !hidupM(q)); i < 0 ? M.length < 4 && M.push(m) : M[i] = m; }
function siapAcara() {
  const P = S.pr, a = P.acara, j = P.jenis, manusiaN = P.npc.filter((n) => !n.monster), palsu = P.npc.find((n) => n.monster); P.benda = []; const surat = (k, pakai, label) => { const [x, y, z] = MEJA[j]; P.benda.push({ k, x, y, z, ry: .3, r: 2.1, label: () => label, siap: () => !P.sudahBaca, pakai: () => { P.sudahBaca = 1; pakai(); } }); };
  if (a === 'biasa') { P.npc[0].jawab[2] = 'Kemarin kereta ini tidak berhenti.'; surat('surat', () => { G.tahu.panggil = 1; baca(() => gambarSurat([G.ibu.panggil + ',', 'kemarin keretamu tidak berhenti.', 'Ibu masih di Jebres.', 'Ibu tunggu.']), () => say('Surat dari ibu.', 3)); }, 'Baca surat'); }
  if (a === 'padam') {
    P.gelap = 1; P.dering = 1e9; P.mon = P.mon.slice(0, 1); P.lagi = 1; const L = kocok(NAMA_L), W = kocok(NAMA_P); for (const n of P.npc) { n.nama = (n.kepala === 1 ? W : L).pop(); n.sapa = `Saya ${n.nama}.`; } if (P.kenal) manusiaN[0].sapa = `Saya ${manusiaN[0].nama}. Satu dari kami bukan orang.`; const [x, z, ry] = MESIN[j], [tx, tz] = TELP[j], g2 = P.gs = { on: 0, t: 0, b: 0, pang: C_.panggil, x, z };
    P.benda.push({ k: 'mesin', x, z, ry, r: 2.0, label: () => g2.on ? 'Matikan mesin' : 'Nyalakan mesin listrik', pakai: () => { g2.on = 1 - g2.on; g2.t = 0; g2.pang = C_.panggil; P.gelap = g2.on ? 0 : 1; klik(500, 1); arah(x, z, () => burst(180, .5, .9, 'lowpass', .8, .2)); say(g2.on ? 'Lampunya nyala. Suaranya keras.' : 'Gelap lagi. Sunyi.', 3); } });
    P.benda.push({ k: '', x: tx, z: tz, r: 2.0, label: () => 'Angkat telepon', siap: () => g2.on && g2.t > 3 && !P.angkat, pakai: () => { P.angkat = 1; klik(1200, .8); const s = manusiaN.map((n) => n.nama).join('. ') + '.'; P.urai = { t: 0, i: 0, s: ['Yang tertinggal di sini:', s, 'Yang satu lagi bukan orang.'] }; P.catat = `${P.nama}: ${s}`; } });
  }
  if (a === 'kembar' && palsu) { const h = manusiaN[0]; Object.assign(palsu, { kepala: h.kepala, warna: h.warna, bawa: h.bawa, tinggi: h.tinggi, jawab: [...h.jawab], tanda: '', ceroboh: false, kembar: h }); h.tanda = ''; }
  if (a === 'tidur') { const [x, z, ry] = TIDUR[j]; P.mon = [{ ...buatMon(x, z, 's', 'tidur'), ry }]; P.kl = []; P.lagi = 1; P.bising = 0; P.dengkur = 1; for (const n of P.npc) if (Math.hypot(n.x - x, n.z - z) < 1.7) { const q = B0().POS.find(([a2, b2]) => Math.hypot(a2 - x, b2 - z) > 2.5 && !P.npc.some((e) => Math.hypot(e.x - a2, e.z - b2) < 1)); if (q) [n.x, n.z, n.ry, n.duduk] = q; } }
  if (a === 'kosong') { P.gratis = 1; surat('buku', () => { G.tahu.bawa = 1; film('buku', () => baca(() => gambarBuku(8), () => baca(halamanTakut, () => say('Itu tulisan tanganku.', 3.5)), 'Balik')); }, 'Baca buku dinas'); }
  if (a === 'tagih') { P.tagih = 1; }
  if (a === 'wajah') { P.mon = []; P.kl = []; P.lagi = 1; P.batas = C_.batas; const [x, z] = WAJAH[j]; P.npc.push({ x, z, ry: 0, duduk: 0, omong: 0, kepala: 0, warna: 7, bawa: 'kosong', masinis: 1, monster: true, wajah: 1, tanda: 'tatap', jawab: ['', '', ''], ditanya: [], st: 'tunggu', t: 0, step: 0, laju: 0, tinggi: 1.02 }); }
  if (a === 'bos') { G.bos = 1; siapBos2(G.bosH || 3); }
  if (a === 'ibu') {
    const q = G.ibu, lain = (k, A) => sembarang(A.filter((v) => v !== q[k])), v = { panggil: q.panggil, bawa: q.bawa, pohon: q.pohon }; if (!q.asli) v[q.ganjil] = lain(q.ganjil, { panggil: PANGGIL, bawa: Object.keys(BAWA_I), pohon: POHON }[q.ganjil]); const lupa = q.lupa && (q.asli || q.lupa !== q.ganjil) ? q.lupa : '';
    P.mon = []; P.kl = []; P.lagi = 1; P.tutupToko = 1; P.dering = 1e9; P.loot = P.loot.filter((l) => l.k !== 'koin'); const [x, z, ry] = j ? B0().POS.find((q) => q[3]) : IBU_D;
    P.npc = [{ x, z, ry, duduk: 1, omong: 0, kepala: 1, warna: 8, ibu: 1, bawa: v.bawa, monster: !q.asli, tanda: '', ceroboh: false, sapa: 'Akhirnya kamu berhenti.', tanya: ['Ibu ingat aku?', 'Bawa apa?', 'Rumah kita?'], ditanya: [], st: 'tunggu', t: 0, step: 0, laju: 0, tinggi: .95,
      jawab: [lupa === 'panggil' ? 'Ibu lupa namanya. Tapi ibu ingat wajahmu.' : `${v.panggil}. Anak ibu.`, { koper: 'Koper ini saja. Dari dulu cuma ini.', karung: 'Karung ini. Ubi, kesukaanmu.', kosong: 'Tidak bawa apa-apa. Ibu cuma mau pulang.' }[v.bawa], lupa === 'pohon' ? 'Ibu lupa. Sudah lama sekali di sini.' : `Yang ada pohon ${v.pohon}-nya. Masih berbuah.`] }];
  }
}
const B0 = () => K.w.PR.STN[S.pr.jenis];
const SAPA_A = { padam: 'Listriknya padam.', kembar: 'Dua orang itu sama persis.', tidur: 'Ssst. Ada yang tidur.', kosong: 'Tidak ada penjualnya.', tagih: 'Penjualnya menunggumu.', bos: '', ibu: 'Cuma satu orang di sini.' };
function petunjukAcara() {
  const P = S.pr, a = P.acara, awal = P.t < 26; if (!a) return ''; if (a === 'bos') return tipBos2();
  if (a === 'biasa' && !P.sudahBaca && P.t > 10) return P.t < 40 || P.aksi?.k === 'lok' ? 'Ada surat untukmu di kantor.' : ''; if (a === 'kosong' && !P.sudahBaca) return awal || P.aksi?.k === 'lok' ? 'Buku dinasmu tertinggal di kantor.' : '';
  if (a === 'padam') return P.angkat && !P.urai && P.npc.some((n) => n.monster && ['tunggu', 'takut'].includes(n.st)) ? 'Buka kedok yang namanya tidak disebut.' : P.gs.on ? P.angkat ? '' : P.gs.t > 3 ? 'Teleponnya berdering.' : '' : !P.angkat && awal ? 'Cari mesin listriknya.' : '';
  if (a === 'tidur' && P.mon[0]?.st === 'tidur' && awal) return pc ? 'Jalan pelan. Tahan Shift.' : 'Jalan pelan. Geser sedikit saja.'; if (a === 'tagih' && P.tagih && (awal || P.aksi?.k === 'lok')) return 'Penjualnya menunggumu.'; if (a === 'ibu') return P.npc[0].st === 'tunggu' ? P.npc[0].ditanya.length ? '' : 'Tanyai dia dulu.' : 'Saatnya pulang.'; return '';
}
/* ---------- tiap bingkai ---------- */
const bangunkan = () => { const m = S.pr?.mon.find((q) => q.st === 'tidur'); if (!m) return; m.st = 'bangkit'; m.t = 0; S.pr.bising = 0; arah(m.x, m.z, sfx.lenguh, 34); say('Dia bangun!', 2.5); };
const deringTelp = (x, z) => arah(x, z, () => { for (let i = 0; i < 16; i++) setTimeout(() => sweep('triangle', [[0, i % 2 ? 1480 : 1240], [.05, i % 2 ? 1470 : 1230]], .07, .16, 1, 5200, .002, .02, .3), i * 58); }, 26);
function langkahAcara(dt) {
  const P = S.pr, a = P.acara; if (a === 'bos') { langkahBos2(dt); return; } if (P.urai) { const u = P.urai; if ((u.t -= dt) < 0) { if (u.i >= u.s.length) P.urai = null; else { say(u.s[u.i++], 3.4); u.t = 3; for (let i = 0; i < 9; i++) setTimeout(() => sweep('square', [[0, 210 + (i * 37) % 60], [.05, 180]], .07, .05, 3, 900, .002, .01, .3), i * 95); } } }
  if (a === 'padam' && P.gs.on) {
    const g2 = P.gs; g2.t += dt; if ((g2.b -= dt) < 0) { g2.b = .19; arah(g2.x, g2.z, () => { burst(115, .11, .8, 'lowpass', .8); burst(760, .03, .16); }, 34); } if (!P.angkat && g2.t > 3 && (P.drg = (P.drg || 0) - dt) < 0) { P.drg = 2.6; deringTelp(...TELP[P.jenis]); }
    if (g2.t > g2.pang) { g2.pang = g2.t + C_.panggilLagi; if (P.mon.filter(hidupM).length < 2) { const [x, z] = B0().MUNCUL.reduce((p, q) => Math.hypot(q[0] - P.x, q[1] - P.z) > Math.hypot(p[0] - P.x, p[1] - P.z) ? q : p); tambahMon(buatMon(x, z, 'd', 'kejar')); arah(x, z, sfx.raung, 60); say('Suara mesinnya didengar.', 3); } }
  }
  if (a === 'tidur') { const m = P.mon[0]; if (m?.st === 'tidur') { const d = Math.hypot(P.x - m.x, P.z - m.z), k = P.laju > C_.pelan ? Math.max(0, 1 - d / C_.dengar) * C_.bising : P.laju > .3 && d < 1.5 ? .22 : -C_.redam; P.bising = Math.max(0, Math.min(1, P.bising + k * dt)); if ((P.dengkur -= dt) < 0) { P.dengkur = 2.7 - P.bising; arah(m.x, m.z, () => { sweep('sawtooth', [[0, 52], [.5, 64], [1.1, 44]], 1.2, .42, 5, 420, .2, .5, .2); burst(300, .8, .22, 'bandpass', .8); }, 20); } if (P.bising > .55 && !P.ingat) { P.ingat = 1; say('Dia bergerak.', 2); } if (P.bising < .25) P.ingat = 0; if (P.bising >= 1) bangunkan(); } }
  if (a === 'wajah') {
    const n = P.npc.find((q) => q.wajah); if (!n || n.st !== 'tunggu') { P.batas = 0; return; } const dx = P.x - n.x, dz = P.z - n.z, d = Math.hypot(dx, dz), detik = Math.ceil(P.batas); P.batas -= dt; if (P.batas < 10 && Math.ceil(P.batas) !== detik && P.batas > 0) klik(900, .8);
    if (P.batas <= 0 && !P.telat) { P.telat = 1; P.gelap = 1; boom(1); say('Dia datang!', 3); } const c = d < .01 ? 1 : (-Math.sin(P.yaw) * -dx - Math.cos(P.yaw) * -dz) / d, dilihat = c > .72 && d < 24 && !berdinding(n);
    if ((P.tP = (P.tP || 0) - dt) < 0) { P.tP = .3; peta(); } const ke = Math.atan2(dx, dz); if (!dilihat || P.telat) { const w = arahJalan(n, ke), v = P.telat ? C_.incar2 : C_.incar; n.ry = putar(n.ry, w, dt * 9); n.x += Math.sin(n.ry) * v * dt; n.z += Math.cos(n.ry) * v * dt; tabrak(n, .27, false); n.laju = v; const b = Math.floor(n.step / Math.PI); n.step += dt * v * 6.2832 / langkahO(v); if (Math.floor(n.step / Math.PI) !== b) arah(n.x, n.z, sfx.kaki, 14); } else n.ry = putar(n.ry, ke, dt * 6);
    if (d < 1.25 && bicara < 0 || (d < 1.25 && P.batas > 0)) { if (bicara >= 0) tutupDialog(); n.st = 'buka'; n.t = 0; arah(n.x, n.z, sfx.sobek, 30); say('Itu bukan kamu!', 3); }
  }
}
/* ---------- kios: gratis di stasiun 3, ditagih di stasiun 6 ---------- */
const titipan = () => { G.tahu.pohon = 1; S.pr.tagih = 0; baca(() => gambarSurat(['Rumah kita, di balik foto:', `Pohon ${G.ibu.pohon} ini kutanam`, 'waktu kamu lahir.', 'Pulanglah.']), () => { talk('Titipan ibumu. Sekarang, mau beli apa?'); shop(); }); };
function bukaToko() {
  const P = S.pr; if (P.gratis) talk('Tidak ada orang. Barangnya masih di sini.'); else if (P.tagih && !G.utang) { talk('Di Tegalombo kamu tidak mengambil apa-apa. Ini untukmu.'); setTimeout(() => { if (S.mode === 'shop' && P.tagih) titipan(); }, 2600); } else talk(P.tagih ? 'Barang di Tegalombo milik mereka yang kamu tinggal. Bayar.' : 'Mau beli apa?');
}
const tagihan = () => S.mode === 'shop' && S.pr?.tagih ? 1 : 0;
function bayarTagihan() { const n = Math.min(G.coin, G.utang); G.coin -= n; G.utang = 0; capai('lunas'); sweep('square', [[0, 880], [.06, 1320]], .16, .12, 1, 4000, .002, .05, .3); titipan(); }
/* mengembalikan true kalau pemain jadi keluar dari kios */
function tolakTagihan() { const P = S.pr; if (!P.tagih || !G.utang) return true; if (!P.tolak) { P.tolak = 1; talk('Mereka menunggu semalaman. Yakin tidak mau bayar?'); return false; } P.tagih = 0; P.tutupToko = 1; P.gelap = 1; boom(1); for (const [x, z] of kocok(B0().MUNCUL).slice(0, 2)) tambahMon(buatMon(x, z, 'd', 'kejar')); say('Dia mematikan semua lampu.', 4); return true; }
/* ---------- akhir ---------- */
function hasilIbu() { const n = S.pr.npc[0], ikut = S.pr.naik.includes(n); return G.ibu.asli ? ikut ? 'pulang' : 'tinggal' : ikut ? 'tertipu' : 'jebres'; }
const AKHIR = { pulang: ['Pulang', 'Kamu berhenti. Ibu pulang.'], jebres: ['Ditunggu', 'Yang di bangku bukan ibu. Ibu menunggu di dalam.'], tertipu: ['Bukan ibu', 'Yang duduk di gerbong bukan ibumu.'], tinggal: ['Tertinggal', 'Itu ibumu. Kamu meninggalkannya lagi.'] };
function tamat() {
  const h = hasilIbu(); whistle(); film('akhir_' + h, () => {
    hapusSimpanan(); let A = {}; try { A = JSON.parse(localStorage.getItem(KUNCI2)) || {}; } catch { } if (!cobaan) A[h] = 1; try { localStorage.setItem(KUNCI2, JSON.stringify(A)); } catch { }
    S.mode = 'intro'; hush(); $('blk').style.opacity = 1; $('ct').textContent = AKHIR[h][0]; $('cp').textContent = `${AKHIR[h][1]} ${G.antar} dari ${G.total} orang lain sampai.`; $('cs').textContent = `Akhir yang sudah kamu lihat: ${Object.keys(A).length} dari 4.`; S.akhir = 1; tamatCapai(h); $('baru').hidden = true; $('go').textContent = 'Ke layar depan'; $('card').hidden = false; });
}
/* tampilan: penghitung waktu, bising, kertas, dan bilah film */
function uiCerita() {
  const P = S.pr, f = S.mode === 'film', m = S.mode === 'peron' && !P.mati, w = m && P.acara === 'wajah' && P.batas > 0, b = m && P.acara === 'tidur' && P.mon[0]?.st === 'tidur'; $('acr').hidden = !(w || b); if (w) { const t = 'Berangkat: ' + Math.ceil(P.batas); if ($('acrT').textContent !== t) $('acrT').textContent = t; $('acr').className = 'win' + (P.batas < 15 ? ' low' : ''); $('acrB').hidden = true; } if (b) { if ($('acrT').textContent !== 'Bising') $('acrT').textContent = 'Bising'; $('acr').className = 'win' + (P.bising > .55 ? ' low' : ''); $('acrB').hidden = false; $('acrB').firstChild.style.transform = `scaleX(${P.bising})`; }
  $('krt').hidden = !(S.mode === 'baca' || (f && S.film.kertas)); $('krtX').hidden = S.mode !== 'baca'; $('flm').hidden = !f; $('flm').classList.toggle('kertas', !!(f && S.film.kertas)); if (S.mode === 'baca') $('shop').hidden = true;
}
Object.assign(window, { mulaiBaru, muat, simpanan, simpan, hapusSimpanan, ceritaBaru, siapAcara, tutupBaca, tamat, bangunkan, acaraDi, bukaToko, catatan });
