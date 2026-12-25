
/* ================= cutscene =================
   Satu film = daftar potongan. Potongan: d (detik), di ('peron' atau 'kabin'), a dan b (kamera awal dan akhir, dari `lihat`), teks [[detik, kalimat]], mulai(), tiap(dt, t).
   Semuanya memakai dunia permainan, tanpa gambar tambahan. Bisa dilewati kapan saja; `selesai` tetap dijalankan. */
const lihat = (x, y, z, tx, ty, tz) => [x, y, z, Math.atan2(-(tx - x), -(tz - z)), Math.atan2(ty - y, Math.hypot(tx - x, tz - z))];
const orangF = (o) => ({ duduk: 0, omong: 0, kepala: 0, warna: 0, bawa: 'kosong', monster: false, tanda: '', jawab: ['', '', ''], ditanya: [], st: 'tunggu', t: 0, step: 0, laju: 0, tinggi: 1, ...o });
const masinisF = (x, z, ry) => orangF({ x, z, ry, kepala: 0, warna: 7, masinis: 1, tinggi: 1.02 }), ibuF = (x, z, ry, o = {}) => orangF({ x, z, ry, kepala: 1, warna: 8, ibu: 1, tinggi: .95, bawa: G.ibu?.bawa || 'koper', ...o });
/* panggung sendiri: dunia peron dengan isi yang diatur film */
function panggung(jenis, nama, npc, o = {}) { K.w.PR.pakai(jenis); S.bid = 0; S.gun = { sj: G.sj, bat: 0, gn: -1, lw: 0, zm: 0, mag: 0, rl: -1, t0: 9, rc: 0, n: S.gun?.n || 0, ambil: 0 }; S.lk = 0; S.lemah = 0; S.denyut = 0; S.pr = { id: ++prId, jenis, gerbong: jenis > 2, nama, t: 0, x: 1, z: 0, yaw: 0, pitch: 0, step: 0, laju: 0, jx: 0, jy: 0, npc, mon: [], loot: [], benda: [], naik: [], guncang: 0, luka: 0, kedip: -1, padam: -1, kl: [], son: [], gen: [], senter: 0, tutupToko: 1, sepur: 0, ...o }; }
const derap = (f, dt, v = 1) => { if ((f.cf = (f.cf || 0) - dt) < 0) { f.cf = .21; burst(430, .18, .4 * v, 'bandpass', .7, .1); burst(95, .16, .6 * v, 'lowpass'); } };
const jalanF = (n, tx, tz, v, dt) => { const dx = tx - n.x, dz = tz - n.z, d = Math.hypot(dx, dz); if (d < .05) { n.laju = 0; return; } n.ry = putar(n.ry, Math.atan2(dx, dz), dt * 6); n.x += dx / d * Math.min(d, v * dt); n.z += dz / d * Math.min(d, v * dt); n.laju = v; n.step += dt * v * 6.2832 / langkahO(v); };
const KJ = -11.4;   // pintu lokomotif
const jebres = (npc, teks, o = {}) => ({ d: o.d || 7, di: 'peron', a: o.a || lihat(4.4, 1.65, -2.9, 2.0, 1.25, 2.6), b: o.b || lihat(4.0, 1.5, -2.0, 2.0, 1.25, 2.4), teks, mulai() { panggung(0, 'Jebres', npc(), { fajar: 1, ...o.p }); o.mulai?.(this); }, tiap: o.tiap });
const kabinF = () => { S.pr = null; Object.assign(S, { len: 1000, dist: 900, v: 11.5, F: .7, P: 8, glass: 100, stand: null, fly: null, tr: null, trAt: 1e9, ev: [], turn: 0, lean: 0, flash: 0, shake: 0, lamp: 1, dead: null, sh: -1, brake: false, listrik: true, depan: { jenis: 0, nama: 'Jebres', id: 7 } }); K.yaw = K.tyaw = -.05; K.pitch = K.tpitch = 0; };
/* melaju melewati peron, dilihat dari sisi kereta: kamera bergerak rata dari z0 ke z1, semua orang menoleh mengikutinya */
const lewatF = (jenis, nama, d, z0, z1, teks, npc) => ({ d, di: 'peron', rata: 1, cepat: .16, a: [-.25, 1.62, z0, -Math.PI / 2 + .42, -.05], b: [-.25, 1.62, z1, -Math.PI / 2 - .30, -.05], teks, mulai() { panggung(jenis, nama, npc().map((n) => ({ ...n, ry: -Math.PI / 2, tanda: 'tatap' })), { sepur: 300, senter: 2.4, z: z0, x: -.25 }); if (nama === 'Jebres') whistle(); }, tiap(dt, t) { S.pr.z = z0 + (z1 - z0) * t / d; S.pr.x = -.25; S.pr.sorot = S.pr.npc.reduce((p, q) => Math.abs(q.z + 1.2 - S.pr.z) < Math.abs(p.z + 1.2 - S.pr.z) ? q : p); for (const n of S.pr.npc) n.ry = putar(n.ry, -Math.PI / 2 + Math.max(-.7, Math.min(.7, -(S.pr.z - n.z) * .16)), dt * 2); derap(S.film, dt * 1.2); } });
const FILM = {
  pembuka: [
    // kemarin: menabrak sesuatu di rel, orang atau monster (pemilik: dibuat ragu). Lampu sorot rusak, sosoknya hanya terlihat dalam dua kedipan
    { d: 8.6, di: 'kabin', teks: [[.6, 'Kemarin malam.'], [4.2, 'Kamu menabrak sesuatu.'], [6.4, 'Kamu tidak turun untuk melihat.']], mulai() { kabinF(); Object.assign(S, { len: 4000, dist: 300 }); whistle(); },
      tiap(dt, t) { const f = S.film, kena = 3.7, n = Math.max(0, t - kena); S.v = !f.kena ? 11.5 : t < 6.4 ? Math.max(3, 11.5 - n * 4.5) : Math.min(13, 3 + (t - 6.4) * 6); S.dist += S.v * dt; S.t += dt; derap(f, dt * (t > 6.4 ? 1.35 : f.kena ? .55 : 1), f.kena && t < 6.4 ? .5 : 1); S.shake = Math.max(0, S.shake - dt * 1.1); f.hitam = Math.max(0, (f.hitam || 0) - dt * 1.7);
        const kd = [[2.05, 2.30], [2.95, 3.16]].findIndex(([a, b]) => t > a && t < b); S.lamp = f.kena ? .55 + .2 * Math.sin(t * 23) * Math.max(0, 1 - n) : t < 1.5 ? 1 : kd >= 0 ? 1 : .12; f.sosok = kd >= 0 ? (kena - t) * 11.5 + .6 : null; if (kd >= 0 && f.kd !== kd) { f.kd = kd; klik(1900, .5); } if (t > 2.3 && !f.rem) { f.rem = 1; burst(3800, 1.3, .35, 'highpass'); }
        if (t >= kena && !f.kena) { f.kena = 1; f.darah = 1; f.hitam = 1; S.glass = 62; S.shake = calm ? 0 : 1; boom(1.3); burst(240, .4, 1.1, 'lowpass', .8, .4); shatter(); }
        if (f.kena && (f.jt = (f.jt || .7) - dt) < 0) { f.jt = .62; sweep('sine', [[0, 74], [.05, 48], [.16, 34]], .2, .9, 1.6, 170, .008, .03, 0); } } },
    { d: 5.8, di: 'peron', a: lihat(4.5, 1.75, 8.2, 1.0, 1.35, -3), b: lihat(4.2, 1.6, 6.6, .9, 1.35, -3), teks: [[.4, 'Kamu ketakutan.'], [2.2, 'Kamu tidak berani berhenti.']], mulai() { panggung(0, 'Kedungrejo', [orangF({ x: 2.5, z: 3.4, ry: -1.5, kepala: 0, warna: 1, bawa: 'karung' }), orangF({ x: 2.7, z: .9, ry: -1.4, kepala: 1, warna: 2 }), orangF({ x: 2.6, z: -2.0, ry: -1.6, kepala: 2, warna: 4, bawa: 'koper' })], { sepur: 70, senter: .25 }); whistle(); },
      tiap(dt, t) { const P = S.pr; P.sepur = 70 - t * 23; derap(S.film, dt, 1.2); if (t > 1.6) P.npc.forEach((n, i) => { if (t < 2.6 + i * .2) jalanF(n, 1.35, n.z - .1, 1.1, dt); else { n.laju = 0; n.ry = putar(n.ry, Math.PI + .35, dt * 2.5); } }); } },
    lewatF(1, 'Wanasari', 2.5, 8, -9, [[.2, 'Delapan stasiun kamu lewati.']], () => [orangF({ x: 1.7, z: 5.2, kepala: 0, warna: 1, lambai: 1 }), orangF({ x: 1.35, z: 1.2, kepala: 2, warna: 3, bawa: 'karung' }), orangF({ x: 1.6, z: -4.6, kepala: 1, warna: 2, bawa: 'koper' })]),
    lewatF(2, 'Karangjati', 2.3, 7, -11, [[0, 'Di tiap peron ada yang menunggu.']], () => [orangF({ x: 1.4, z: 3.0, kepala: 1, warna: 5, lambai: 1 }), orangF({ x: 1.7, z: -1.6, kepala: 0, warna: 6, bawa: 'koper' }), orangF({ x: 1.35, z: -5.8, kepala: 2, warna: 0, lambai: 1 })]),
    lewatF(0, 'Jebres', 4.4, 6.5, -7.5, [[.7, 'Yang terakhir melambai kepadamu.']], () => [ibuF(1.7, -1.2, 0, { lambai: 1 })]),
    { d: 5.2, di: 'peron', a: lihat(3.3, 1.15, -7.6, 1.2, 1.35, -10.6), b: lihat(2.7, 1.45, -8.5, 1.2, 1.55, -10.6), teks: [[.4, 'Malam ini kamu kembali.'], [2.7, 'Kali ini, berhenti.']], mulai() { panggung(0, 'Kedungrejo', [masinisF(1.2, -10.6, -1.5)], { senter: .5 }); }, tiap(dt, t) { const n = S.pr.npc[0]; if (t > .8) n.ry = putar(n.ry, .75, dt * 1.6); } },
    { d: 3.6, di: 'peron', judul: 1, a: lihat(2.6, 1.3, -20.6, -1.2, 2.7, -11), b: lihat(2.2, 1.2, -19.4, -1.2, 2.8, -11), teks: [[.6, 'Sampai di Jebres sebelum pagi.']], mulai() { panggung(0, 'Kedungrejo', [], { senter: .2 }); burst(420, 1.4, .3, 'lowpass', .7, .8); } }
  ],
  buku: [{ d: 8.4, di: 'peron', kertas: 1, a: null, teks: [[.3, 'Buku dinasmu.'], [5.4, 'Semuanya lewat langsung.'], [7.0, 'Itu tulisan tanganmu.']], mulai() { const P = S.pr, [x, y, z] = MEJA[P.jenis]; this.a = lihat(P.x, 1.6, P.z, x, y, z); this.b = lihat((P.x + x) / 2, 1.45, (P.z + z) / 2, x, y, z); }, tiap(dt, t) { const u = Math.max(0, t - .5) / .55, n = Math.min(8, Math.floor(u)); if (n !== S.film.n && n < 8) burst(2600, .3, .16, 'highpass'); S.film.n = n; gambarBuku(n, u % 1); } }],
  wajah: [
    { d: 3.4, di: 'peron', a: null, teks: [[.4, 'Ada masinis lain di peron ini.']], mulai() { const P = S.pr, n = P.npc.find((q) => q.wajah); n.ry = 0; n.tanda = ''; this.a = lihat(n.x + .4, 1.6, n.z - 9.5, n.x, 1.35, n.z); this.b = lihat(n.x + .3, 1.6, n.z - 6.8, n.x, 1.4, n.z); burst(420, 1.2, .3, 'lowpass', .7, .8); } },
    { d: 3.6, di: 'peron', a: null, teks: [[1.1, 'Dia memakai wajahmu.']], mulai() { const n = S.pr.npc.find((q) => q.wajah); this.a = lihat(n.x + .5, 1.62, n.z - 2.2, n.x, 1.52, n.z); this.b = lihat(n.x + .2, 1.6, n.z - 1.25, n.x, 1.56, n.z); }, tiap(dt, t) { const n = S.pr.npc.find((q) => q.wajah); if (t > .5) n.ry = putar(n.ry, Math.PI, dt * 3.4); if (t > 1.0 && !S.film.dor) { S.film.dor = 1; boom(1); sweep('sine', [[0, 110], [2, 104]], 2.4, .5, 2, 500, .02, 1.4, .6); } } }
  ],
  akhir_pulang: [
    jebres(() => [ibuF(1.75, 4.6, Math.PI, { bawa: 'kosong' }), Object.assign(masinisF(1.05, 4.7, Math.PI), { bawa: G.ibu?.bawa || 'kosong' })], [[.6, 'Fajar di Jebres.'], [3.0, 'Ibu ikut denganmu.']], { tiap(dt) { const [i, m] = S.pr.npc; jalanF(i, 2.0, .9, .55, dt); jalanF(m, 1.3, 1.0, .55, dt); } }),
    { d: 6.8, di: 'peron', a: lihat(6.6, 1.5, -.9, 5.4, 1.0, 1.6), b: lihat(6.5, 1.35, -.2, 5.4, 1.0, 1.6), teks: [[.5, 'Ibu tertidur di kursi depan.'], [3.6, 'Kalian pulang.']], mulai() { tempatIbu(); }, tiap: laju }
  ],
  akhir_jebres: [
    { d: 5, di: 'peron', a: lihat(2.0, 1.6, -1.6, 4.5, .7, -4.35), b: lihat(2.5, 1.5, -2.5, 4.5, .6, -4.35), teks: [[.5, 'Yang duduk di sini bukan ibu.'], [2.8, 'Lalu ibu di mana?']], mulai() { panggung(0, 'Jebres', [], { senter: .5 }); } },
    jebres(() => [ibuF(5.9, 1.2, -Math.PI / 2), masinisF(1.0, -1.6, 0)], [[.6, 'Fajar di Jebres.'], [2.4, 'Ibu keluar dari ruang tunggu.'], [5.0, 'Dia menunggu semalaman.']], { d: 8, tiap(dt, t) { const [i, m] = S.pr.npc; if (t > 1) jalanF(i, 2.9, 1.6, .75, dt); if (t > 2.4) jalanF(m, 1.95, 1.5, .8, dt); for (const [n, q] of [[i, m], [m, i]]) if (t > 2.4 && !n.laju) n.ry = putar(n.ry, Math.atan2(q.x - n.x, q.z - n.z), dt * 4); } })
  ],
  akhir_tertipu: [
    { d: 6.2, di: 'peron', a: lihat(6.6, 1.5, -.9, 5.4, 1.0, 1.6), b: lihat(6.35, 1.3, .4, 5.4, 1.1, 1.6), teks: [[.5, 'Ibu tidak bertanya apa-apa.'], [3.2, 'Ibu tidak bernapas.']], mulai() { tempatIbu(0); S.pr.npc[0].tanda = 'leher'; S.pr.npc[0].monster = true; }, tiap(dt, t) { laju(dt); S.pr.gelap = t > 4.6 ? 1 : 0; if (t > 4.6 && !S.film.r) { S.film.r = 1; boom(1); S.pr.npc[0].tanda = 'tatap'; } if (t > 5.4 && !S.film.r2) { S.film.r2 = 1; sfx.raung(); } } },
    jebres(() => [ibuF(5.9, 1.2, -Math.PI / 2)], [[.6, 'Fajar di Jebres.'], [2.6, 'Ibumu baru keluar dari ruang tunggu.'], [5.4, 'Keretamu sudah pergi.']], { d: 8.4, p: { sepur: 300 }, tiap(dt, t) { if (t > 1) jalanF(S.pr.npc[0], 1.9, 1.6, .8, dt); } })
  ],
  akhir_tinggal: [
    { d: 6.4, di: 'peron', a: lihat(2.2, 1.6, -.4, 3.3, 1.1, -4.35), b: lihat(1.6, 1.8, 1.6, 3.0, 1.1, -4.35), teks: [[.5, 'Dia benar-benar ibumu.'], [3.4, 'Sekali lagi, keretamu pergi.']], mulai() { panggung(0, 'Jebres', G.ibuMati ? [] : [ibuF(3.0, -4.2, -1.5)], { senter: .3 }); whistle(); }, tiap(dt, t) { S.pr.sepur = -1.6 * Math.max(0, t - 1) ** 2; derap(S.film, dt, .8); } },
    { d: 6.4, di: 'peron', a: lihat(6.6, 1.5, -.9, 5.4, 1.0, 1.6), b: lihat(6.5, 1.35, -.2, 5.4, 1.0, 1.6), teks: [[.5, 'Di luar mulai terang.'], [3.2, 'Kursi depan tetap kosong.']], mulai() { tempatIbu(); S.pr.npc = []; }, tiap: laju }
  ]
};
function laju(dt) { S.dist += 8 * dt; S.v = 8; derap(S.film, dt, .45); }
function tempatIbu(fajar = 1) { const q = K.w.PR.STN[3].KURSI.find((k) => k.x < 6.35 && k.z > 1.2 && k.ry > 1); panggung(3, 'Jebres', [ibuF(q.x, q.z, q.ry, { duduk: 1 })], { fajar, senter: 0 }); S.v = 8; S.brake = false; const f = S.film.p; const [x, z] = [q.x, q.z]; f.a = lihat(6.75, 1.55, z - 2.6, x, 1.0, z); f.b = lihat(6.55, 1.45, z - 1.7, x, 1.02, z); }
function film(nama, selesai) {
  if (window.UJI && !window.UJIFILM) { selesai?.(); return; } tutupDialog(); tuts0(); hush(); const asal = nama.startsWith('akhir') ? null : { pr: S.pr, npc: S.pr && JSON.stringify(S.pr.npc.map((n) => [n.x, n.z, n.ry, n.laju, n.tanda])) };
  S.film = { nama, L: FILM[nama], i: -1, t: 0, selesai, asal, di: 'peron' }; S.mode = 'film'; $('card').hidden = true; $('shop').hidden = true; potongan();
}
function potongan() {
  const f = S.film, p = f.p = f.L[++f.i]; if (!p) { usaiFilm(); return; } f.t = 0; f.di = p.di; f.kertas = 0; f.kt = ''; $('flT').textContent = ''; p.mulai?.(); $('flJ').hidden = !p.judul; if (p.di === 'peron') { S.bid = 0; S.pr.kam = [...p.a]; }
}
function langkahFilm(dt) {
  const f = S.film, p = f.p; f.t += dt; const t = f.t, u = p.rata ? Math.min(1, t / p.d) : halus(t / p.d), cp = p.cepat || .6; p.tiap?.(dt, t); if (S.pr && p.di === 'peron') { S.pr.t += dt; S.pr.kam = p.a.map((v, i) => v + (p.b[i] - v) * u); for (const n of S.pr.npc) n.t += dt; } f.kertas = p.kertas && t > .5;
  const k = p.teks.filter(([q]) => t >= q).at(-1)?.[1] || ''; if (k !== f.kt) { f.kt = k; $('flT').textContent = k; } $('blk').style.opacity = p.kertas ? 0 : Math.max(0, 1 - t / cp, (t - p.d + cp * .66) / (cp * .66), f.hitam || 0); if (t >= p.d) potongan();
}
function usaiFilm() {
  const f = S.film; S.film = null; S.stand = null; S.shake = 0; hush(); if (f.asal?.pr) { const P = S.pr = f.asal.pr; K.w.PR.pakai(P.jenis); P.id = ++prId; P.kam = null; JSON.parse(f.asal.npc).forEach((q, i) => { const n = P.npc[i]; if (n) [n.x, n.z, n.ry, n.laju, n.tanda] = q; }); S.mode = 'peron'; S.bid = 0; if (f.nama !== 'buku') { S.gelap = 1; $('blk').style.opacity = 1; } if (P.t < 3) { P.t = 0; sayT = 6; } } f.selesai?.();
}
$('flX').onclick = () => { if (S.mode === 'film') usaiFilm(); }; Object.assign(window, { film, usaiFilm });
