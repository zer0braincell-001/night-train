
/* ================= listrik kereta mati =================
   Dua kali per permainan (G.dinDi = nomor jalur, dari ceritaBaru). Lampu gerbong padam, lampu sorot redup, corong mati.
   Dinamonya di ujung lorong listrik, gerbong paling belakang (STN nomor 4, bagasi.js), dijaga satu monster. Lorongnya selalu bisa dimasuki; tanpa pemadaman tidak ada penjaganya. Tidak pernah bersamaan dengan amukan: amukan menunggu sampai listrik nyala. */
const DN_ = { mulai: .24, engkol: 4, jeda: .62, setelah: 130 };   // bagian jalur saat listrik padam, jumlah putaran engkol, detik per putaran, meter sampai penyamar boleh mengamuk setelah listrik nyala
const corong = () => S.spk && S.listrik !== false;
function langkahDinamo() {
  // begitu waktunya tiba, kejadian lain mengantre di belakangnya; kalau yang sedang berjalan belum selesai, stasiunnya menunggu. Tanpa ini, dua kejadian beruntun bisa menghabiskan jatahnya
  if (S.listrik !== false && !S.dinSudah && G.dinDi?.includes(G.leg) && S.gb && !S.dead && S.dist >= S.len * DN_.mulai) { const sisa = S.len - S.dist; S.ev.forEach((e, i) => { e.at = Math.max(e.at, S.dist + 30 + i * 160); }); S.selAt = Math.max(S.selAt, S.dist + 30); if (sisa < 431 && sisa > 415 && !(S.mode === 'peron' && S.pr.jenis === 4)) S.len = S.dist + 431; }
  if (S.listrik === false || S.dinSudah || !G.dinDi?.includes(G.leg) || !S.gb || S.dist < S.len * DN_.mulai || S.amuk || S.fly?.on || S.stand || S.len - S.dist < 430 || S.dead || (S.mode === 'peron' && S.pr.jenis === 4)) return;
  S.dinSudah = 1; S.listrik = false; S.din = { mon: [], putar: 0 }; for (const m of [sweep]) { m('sawtooth', [[0, 120], [1.2, 30]], 1.4, .3, 3, 500, .02, .2, .4); } klik(500, 1); S.ev.forEach((e, i) => { if (e.k === 'stand') e.at = Math.max(e.at, S.dist + 260 + i * 160); }); S.ev = S.ev.filter((e) => e.at < S.len - 300); say('Listrik mati. Cek dinamonya.', 6);
  if (S.view === 'spk') S.view = 'front'; if (S.mode === 'peron' && S.pr.gerbong) { S.pr.gelap = 1; if (bicara >= 0) tutupDialog(); }
}
function listrikNyala() { capai('dinamo'); S.listrik = true; if (S.selundup) S.selAt = Math.max(S.selAt, S.dist + DN_.setelah); if (S.pr) S.pr.gelap = 0; sweep('sawtooth', [[0, 40], [.9, 118], [1.6, 110]], 1.8, .3, 3, 600, .05, .8, .3); sfx.ambil(); say('Listrik nyala lagi.', 3); }
/* ruang bersama untuk dua gerbong */
const prGerbong = (jenis, npc, mon, z, yaw) => ({ id: ++prId, jenis, gerbong: true, nama: S.gb.ke, dering: 1e9, t: 0, x: XL, z, yaw, pitch: -.08, step: 0, laju: 0, jx: 0, jy: 0, npc, mon, loot: [], benda: [], guncang: 0, luka: 0, naik: [], kedip: 1, padam: -1, kl: [], son: [], gen: [], tamu: 0, lagi: 1, senter: .75, sapa: 1, gelap: S.listrik === false ? 1 : 0 });
function masukRuang(P) { tutup = null; K.w.PR.pakai(P.jenis); S.pr = P; S.mode = 'peron'; peta(); bicara = -1; $('blk').style.opacity = 1; S.gelap = 1; bunyiGB.pintu(); sayT = 0; put(''); }
function keBagasi() {
  const D = S.din ??= { mon: [], putar: 0 }; tutupDialog(); if (!D.mon.length && S.listrik === false) D.mon.push({ ...buatMon(XL, 2.2, 'd', 'intai'), hp: hpM('d') * .9, ry: Math.PI }); masukRuang(prGerbong(4, [], D.mon, -10.1, Math.PI)); S.pr.gebrak = S.listrik === false ? -6.6 : 99;
  S.pr.benda.push({ k: 'dinamo', x: 6.35, z: 4.75, ry: Math.PI, r: 2.1, label: () => D.putar ? `Putar lagi (${D.putar}/${DN_.engkol})` : 'Putar engkol', siap: () => S.listrik === false && !S.pr.engkol, pakai: () => { const P = S.pr; P.engkol = DN_.jeda; D.putar++; klik(480, 1); burst(260, .4, .7, 'bandpass', .8, .2); if (D.putar >= DN_.engkol) listrikNyala(); } });
}
const dariBagasi = () => { tutupDialog(); masukRuang(prGerbong(3, S.gb.npc, S.gb.mon, 6.9, 0)); for (const m of S.pr.mon) if (hidupM(m)) { m.st = 'kejar'; m.t = 0; m.mangsa = null; m.x = XL; m.z = Math.min(m.z, 3.4); } };
/* sekali saja, saat listrik mati: sesuatu menggebrak pintu bilik waktu pemain lewat */
function langkahLorong() { const P = S.pr; if (P.jenis !== 4 || P.gebrak > 50 || P.z < P.gebrak) return; P.gebrak = 99; arah(5.8, P.z + .6, () => { boom(.55); burst(240, .25, 1, 'lowpass', .8, .3); setTimeout(() => klik(620, .8), 160); }); if (!calm) P.guncang = Math.max(P.guncang, .35); }
Object.assign(window, { keBagasi, dariBagasi, langkahDinamo, listrikNyala });
