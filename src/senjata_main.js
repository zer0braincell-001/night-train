/* ================= tiga senjata (aturannya) =================
   Semuanya hanya di peron. sg = senapan dua laras (dekat), rf = senapan panjang (satu peluru, isi cepat, jauh), ts = alat kejut (melumpuhkan, bukan membunuh).
   Alat kejut tidak perlu dipilih: satu tombol sendiri, dicabut dengan tangan kiri, bisa kapan saja termasuk saat sedang mengisi peluru.
   Peluru dan baterainya terpisah. Kalau senapan yang dipegang kosong, tombol Tembak otomatis mengambil senapan lain yang masih berisi. */
const SJ_ = {
  sg: { isi: 2, jeda: .38, W: undefined },
  rf: { isi: 1, jeda: .30, lama: 1.25, luka: 9, dahi: .8, kl: 9, W: { n: 1, sebar: 0, bantu: .035, jauh: 45 } },              // luka sama di jarak berapa pun; menembus sebagian besar dahi penyeruduk
  ts: { jeda: 1.1, kapan: .18, lama: .84, tembak: .60, lumpuh: 5, kena: 2, luput: 1, isi: 6, tahan: 1.25, W: { n: 1, sebar: 0, bantu: .22, jauh: 6.5, listrik: 1 } },  // jeda antar setrum, detik menyala, detik tangan kiri sibuk, detik senapan boleh menembak lagi; detik lumpuh, baterai terpakai, isi satu baterai, luka saat lumpuh dikali ini
  ganti: .42, zum: 14                                                                                                        // detik menukar senjata; derajat pandangan menyempit saat diam memegang senapan panjang
};
const URUT = ['sg', 'rf'], sisaSJ = (k) => k === 'sg' ? G.mag + G.ammo : k === 'rf' ? G.rmag + G.rammo : G.bat, isiSJ = (k = G.sj) => k === 'sg' ? G.mag : k === 'rf' ? G.rmag : G.bat, cadSJ = (k = G.sj) => k === 'sg' ? G.ammo : k === 'rf' ? G.rammo : 0;
const berikutSJ = () => { const k = G.sj === 'sg' ? 'rf' : 'sg'; return sisaSJ(k) > 0 ? k : null; }, senjataKosong = () => URUT.every((k) => !sisaSJ(k));
function ganti(k = berikutSJ()) { if (!izin('ganti')) return; const g = S.gun, P = S.pr; if (S.mode !== 'peron' || P.gerbong || P.mati || P.rawat || bicara >= 0 || g.gn >= 0 || !k || k === G.sj) return; g.rl = -1; g.ambil = 0; g.gn = 0; g.ke = k; klik(700, .5); burst(240, .12, .3, 'lowpass'); }
/* tiap bingkai simulasi: menukar, dan menyempitkan pandangan saat pemain diam memegang senapan panjang */
function langkahSJ(dt) {
  const g = S.gun, P = S.pr; if (g.gn >= 0) { const a = g.gn; g.gn += dt / SJ_.ganti; if (a < .5 && g.gn >= .5) { G.sj = g.ke; g.t0 = 9; g.rc = 0; g.kj = null; klik(1100, .7); } if (g.gn >= 1) g.gn = -1; }
  if (P.str) { const a = P.str.t; P.str.t += dt; if (a < SJ_.ts.kapan && P.str.t >= SJ_.ts.kapan) lepasSetrum(); if (P.str.t > SJ_.ts.jeda) P.str = null; }
  { const fx = -Math.sin(P.yaw), fz = -Math.cos(P.yaw), kena = (x, z) => { const dx = x - P.x, dz = z - P.z, d = Math.hypot(dx, dz); return d < SJ_.ts.W.jauh && (dx * fx + dz * fz) / Math.max(.01, d) > .95; }; P.bisaS = G.bat > 0 && P.mon.some((m) => hidupM(m) && !['lumpuh', 'intai'].includes(m.st) && kena(m.x, m.z)); }
  g.sj = G.sj; g.bat = G.bat; g.lw = g.gn >= 0 ? 1 - Math.abs(2 * g.gn - 1) : 0; if (g.kj) { g.kj.t += dt; if (g.kj.t > 1) g.kj = null; }
  const dekat2 = P.gerbong || P.mon.some((m) => hidupM(m) && m.st !== 'lumpuh' && Math.hypot(m.x - P.x, m.z - P.z) < 3.5), diam = G.sj === 'rf' && g.gn < 0 && g.rl < 0 && !P.str && P.laju < .35 && bicara < 0 && !P.rawat && !dekat2 && S.bid > .8; g.dm = diam ? (g.dm || 0) + dt : 0; const tj = g.dm > .25 ? 1 : 0; g.zm = Math.max(0, Math.min(1, (g.zm || 0) + (tj ? dt / .45 : -dt / .22))); P.fov = P.gerbong ? 66 : 62 - (G.sj === 'rf' ? 4 : 0) * (1 - g.lw) - SJ_.zum * halus(g.zm);
}
const bunyiSJ = {
  /* senapan panjang: retakan tajam, lalu gema jauh yang turun */
  rf: () => { if (!ac) return; burst(5200, .05, .7, 'highpass', .7, .5); burst(1500, .16, .9, 'bandpass', .6, .7); burst(300, .5, 1.0, 'lowpass', .7, .6); sweep('sine', [[0, 230], [.05, 88], [.7, 36]], 1.0, .9, 3, 520, .004, .05, .5); setTimeout(() => burst(800, .9, .22, 'bandpass', .6, 1.4), 210); setTimeout(() => burst(500, 1.2, .14, 'lowpass', .7, 1.6), 520); },
  /* alat kejut: dengung lurus dengan letupan rapat */
  setrum: (kena) => { if (!ac) return; klik(2600, .9); const n = kena ? 16 : 6; for (let i = 0; i < n; i++) setTimeout(() => { burst(3600 + Math.random() * 1800, .022, .55 * (1 - i / n * .5), 'bandpass', 2.2, .1); burst(900, .02, .3, 'bandpass', 2); }, i * 29 + Math.random() * 8); sweep('square', [[0, 100], [kena ? .46 : .16, 100]], kena ? .5 : .2, .20, 3, 1700, .004, .05, .2); },
  hidup: () => sweep('sine', [[0, 420], [.5, 1900]], .55, .05, 1, 5000, .05, .15, 0), lumpuh: () => { for (let i = 0; i < 3; i++) setTimeout(() => burst(3800 + Math.random() * 1500, .02, .4, 'bandpass', 2.4, .1), i * 36); }
};
/* melumpuhkan: dipakai alat kejut. Yang lumpuh tidak mengejar, jadi pemain juga bisa kabur ke lokomotif. */
function lumpuhkan(m, lama) { m.st = 'lumpuh'; m.t = 0; m.lama2 = lama; m.laju = 0; m.gigit = 1; m.dor = null; m.seri = 0; m.klik = 0; m.kena = Math.max(m.kena, .6); arah(m.x, m.z, m.jenis === 's' ? sfx.dengus : sfx.sakit, 24); }
function setrum() { if (!izin('setrum')) return; const g = S.gun, P = S.pr; if (S.mode !== 'peron' || P.mati || P.rawat || bicara >= 0 || S.bid < .8 || P.str || (P.rebah || 0) > .25) return; if (!G.bat) { say('Baterai habis.', 2.5); klik(2400, .4); return; } if (g.rl >= 0) { g.rl = -1; g.ambil = 0; } P.str = { t: 0 }; bunyiSJ.hidup(); }
/* saat tombolnya benar-benar menyala: arah dihitung di sini, jadi pemain sempat memutar badan */
function lepasSetrum() { bosSetrum();
  const g = S.gun, P = S.pr, A = SJ_.ts; if (!G.bat) return; const h = K.w.tembak(S, A.W), i = h.mon.findIndex((v) => v), j = h.kl.findIndex((v) => v), n = h.npc.findIndex((v) => v), kena = i >= 0 || j >= 0 || n >= 0, kuat = G.bat >= A.kena || !kena ? 1 : .5;
  G.bat = Math.max(0, G.bat - (kena ? A.kena : A.luput)); g.kj = { t: 0, x: h.x, y: h.y, z: h.z, kena, o: i >= 0 ? P.mon[i] : j >= 0 ? P.kl[j] : null }; bunyiSJ.setrum(kena); if (!calm) P.guncang = Math.max(P.guncang, .12); if (kena) g.kena = 1;
  if (i >= 0) { const m = P.mon[i]; if (m.st === 'intai') sadar(m); lumpuhkan(m, A.lumpuh * kuat); if (!G.kenalT) { G.kenalT = 1; say('Dia lumpuh. Habisi atau kabur.', 3); } }
  if (j >= 0) { const b = P.kl[j]; if (b.jenis === 'asam') lukaiKl(j, 9); else { if (b.st === 'gantung') { b.kantuk = 0; b.rx = 0; } b.st = 'jatuh'; b.t = 0; b.lm = A.lumpuh * kuat; b.vx = b.vy = b.vz = 0; b.kena = 1; arah(b.x, b.z, bunyiKl.mati, 22); } }
  if (n >= 0) { const q = P.npc[n]; if (q.monster) { q.st = 'buka'; q.t = .2; q.luka = 2; if (P.gerbong) S.amuk ??= { t: 0, next: 17, suara: 3 }; sfx.sobek(); say('Itu bukan orang!', 3); } else if (P.gerbong) { q.st = 'takut'; q.t = 0; if (!q.cap) { q.cap = 1; S.hangus = (S.hangus || 0) + 1; } say('Dia manusia. Ongkosnya hangus.', 4); arah(q.x, q.z, () => manusia(.7, 0, 'a')); } else { q.st = 'pergi'; q.t = 0; say('Dia manusia. Sekarang dia kabur.', 4); arah(q.x, q.z, () => manusia(.7, 0, 'a')); } P.naik = P.naik.filter((v) => v !== q); }
}
