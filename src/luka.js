/* ================= luka per anggota badan =================
   Bar darah tetap satu. Tiap bagian badan punya tingkat luka sendiri: 0 sehat, 1 ringan, 2 berat; dan bisa ada gigi yang menancap.
     ringan -> perban, berat -> medkit, gigi -> pinset dulu baru bisa dibalut.
   Mengobati makan waktu dan permainan tidak berhenti. Kena serang = batal, barangnya tidak hilang. */
const L_ = {
  lama: { perban: 2.1, medkit: 3.4, pinset: 1.7 }, darah: { perban: 12, medkit: 35, pinset: -3 },   // detik, dan darah yang kembali
  alir: .45, dasar: 15,                       // darah yang hilang per detik untuk tiap luka berat, dan batas berhentinya
  gigi: .35, pakaiPinset: 3,                  // peluang gigi tertinggal saat digigit; satu pinset cukup untuk tiga kali
  kaki: [0, .10, .22], isi: [1, 1.25, 1.6], oleng: [0, .45, 1], maks: [0, 15, 30], pulih: 12   // jalan melambat, isi peluru melambat, bidikan goyang, darah penuh berkurang, pulih di jalan berkurang per luka berat
};
const BAGIAN = { kepala: ['Kepala', 'Pandangan kabur.'], badan: ['Badan', 'Darah tidak bisa penuh.'], tanganL: ['Tangan kiri', 'Isi peluru lambat.'], tanganR: ['Tangan kanan', 'Bidikan goyang.'], kakiL: ['Kaki kiri', 'Jalan pincang.'], kakiR: ['Kaki kanan', 'Jalan pincang.'] };
const ALAT = { perban: 'Perban', medkit: 'Kotak obat', pinset: 'Pinset' };
const bdn = (b) => G.badan[b], maksDarah = () => 100 - L_.maks[bdn('badan').l], jmlBerat = () => Object.values(G.badan).filter((q) => q.l === 2).length, adaLuka = () => Object.values(G.badan).some((q) => q.l || q.g), perlu = (b) => { const q = bdn(b); return q.g ? 'pinset' : q.l === 2 ? 'medkit' : q.l === 1 ? 'perban' : ''; };
const lajuKaki = () => Math.max(.55, 1 - L_.kaki[bdn('kakiL').l] - L_.kaki[bdn('kakiR').l]);
const undi = (o) => { let r = Math.random() * Object.values(o).reduce((a, b) => a + b, 0); for (const k in o) if ((r -= o[k]) < 0) return k; return Object.keys(o)[0]; };
const parah = () => Object.keys(G.badan).filter((b) => perlu(b)).sort((a, b) => bdn(b).l + bdn(b).g * .5 - bdn(a).l - bdn(a).g * .5)[0];
const sulitL = () => latih ? 1 : SULIT.luka[SET.sulit];   // seberapa sakit serangan
let pilihB = 'badan', panelB = false;
/* serangan dari arah m; n = jumlah tingkat, gigi = peluang gigi tertinggal */
function lukai(m, dm, peluang, n = 1, gigi = 0) {
  const P = S.pr, b = undi(peluang), q = bdn(b); if (q.l === 2) dm *= 1.25; dm *= sulitL(); getar(70); q.l = Math.min(2, q.l + n); q.b = 0; if (Math.random() < gigi) q.g = 1; G.hp = Math.max(0, Math.min(maksDarah(), G.hp) - dm); pilihB = b; if (P.rawat) { P.rawat = null; }
  P.luka = 1; P.kaget = 1; setTimeout(() => { P.kaget = 0; }, 160); if (!calm) P.guncang = 1; if (bicara >= 0) tutupDialog(); return b;
}
const dariDepan = (m) => { const P = S.pr; return Math.cos(Math.atan2(-(m.x - P.x), -(m.z - P.z)) - P.yaw) > .1; };
function matiPeron(i) { const P = S.pr; P.mati = { t: 0, i }; tutupBadan(); hush(); P.mon[i]?.jenis === 's' ? sfx.lenguh() : sfx.raung(); setTimeout(() => { sfx.gigit(); boom(1); }, 640); put(''); }
function kabarLuka(b, awal) { const q = bdn(b); say(!G.kenalL ? `${BAGIAN[b][0]} luka. ${pc ? 'Tekan H.' : 'Pencet bar darah.'}` : q.g ? `Gigi menancap di ${BAGIAN[b][0].toLowerCase()}!` : `${awal} ${BAGIAN[b][0]} luka${q.l === 2 ? ' berat' : ''}.`, G.kenalL ? 2.4 : 4); G.kenalL = 1; }
function gigit(i) { const m = S.pr.mon[i], b = lukai(m, P_.gigit, dariDepan(m) ? { tanganL: 3, tanganR: 3, badan: 2, kepala: 1, kakiL: 1, kakiR: 1 } : { badan: 4, kakiL: 2, kakiR: 2, kepala: 1.5 }, 1, L_.gigi); sfx.gigit(); if (G.hp <= 0) matiPeron(i); else kabarLuka(b, 'Digigit!'); }
function seruduk(i) { const m = S.pr.mon[i], d = dariDepan(m), b = lukai(m, Z_.luka, d ? { badan: 4, kakiL: 2, kakiR: 2, tanganL: 1, tanganR: 1 } : { badan: 5, kepala: 2, kakiL: 2, kakiR: 2 }, d ? 1 : 2); S.pr.rebah = 1; arah(m.x, m.z, sfx.derap, 30); burst(130, .34, 1.4, 'lowpass', .9, .3); klik(640, .9); if (G.hp <= 0) matiPeron(i); else kabarLuka(b, 'Diseruduk!'); }
/* ---------- mengobati ---------- */
function obati(alat) { const P = S.pr, b = pilihB; if (S.mode !== 'peron' || P.mati || P.rawat || bicara >= 0 || perlu(b) !== alat || !G.obat[alat]) return; P.rawat = { b, alat, t: 0, T: L_.lama[alat], n: 0 }; }
const bunyiObat = { perban: () => { burst(1300 + Math.random() * 500, .16, .30, 'bandpass', 1); burst(3200, .10, .10, 'bandpass', 1.2); }, medkit: () => { klik(1600 + Math.random() * 500, .35); burst(2300, .12, .2, 'bandpass', 1.2); }, pinset: () => { burst(620 + Math.random() * 300, .12, .4, 'bandpass', 2.2); } };
function langkahObat(dt) {
  const P = S.pr, r = P.rawat, n = jmlBerat(); if (n && G.hp > L_.dasar) G.hp = Math.max(L_.dasar, G.hp - L_.alir * n * dt); S.rw = Math.max(0, Math.min(1, (S.rw || 0) + (r ? 1 : -1) * dt / .28)); if (!r) return; r.t += dt; if (r.t / r.T > (r.n + .5) / 5 && r.n < 5) { r.n++; bunyiObat[r.alat](); }
  if (r.t < r.T) return; const q = bdn(r.b); P.rawat = null; if (r.alat === 'pinset') { q.g = 0; q.l = Math.max(1, q.l); klik(1900, .7); sfx.gigit(); P.guncang = Math.max(P.guncang, calm ? 0 : .3); } else { q.l = 0; q.b = 1; sweep('square', [[0, 520], [.07, 780]], .13, .07, 1, 3000, .002, .04, .2); }
  G.obat[r.alat]--; G.hp = Math.max(1, Math.min(maksDarah(), G.hp + L_.darah[r.alat])); say(r.alat === 'pinset' ? 'Giginya tercabut. Sekarang balut.' : `${BAGIAN[r.b][0]} sudah diobati.`, 2.2); const s = parah(); if (!perlu(r.b) && s) pilihB = s;
}
/* ---------- gambar badan: dilihat dari belakang, jadi kiri tetap di kiri ---------- */
const PB = { kepala: [[8, 0, 6, 7], [9, 7, 4, 1]], badan: [[6, 8, 10, 6], [7, 14, 8, 6], [7, 20, 8, 3]], tanganL: [[2, 8, 4, 2], [2, 10, 3, 7], [1, 17, 3, 7], [1, 24, 3, 3]], kakiL: [[7, 23, 4, 8], [7, 31, 3, 8], [5, 39, 5, 2]] }, cr = (L) => L.map(([x, y, w, h]) => [22 - x - w, y, w, h]); PB.tanganR = cr(PB.tanganL); PB.kakiR = cr(PB.kakiL);
const PI = { kepala: [[3, 0, 3, 3]], badan: [[2, 4, 5, 5]], tanganL: [[0, 4, 1, 5]], tanganR: [[8, 4, 1, 5]], kakiL: [[2, 10, 2, 4]], kakiR: [[5, 10, 2, 4]] };
const WB = [['#7f9a8c', '#5b7466', '#a9c2b2'], ['#e0a53c', '#a87420', '#ffd98a'], ['#cf3a24', '#8c1c10', '#ff8a68'], ['#7d1a10', '#54100a', '#a8301f']];
function gambarBadan(c, k, peta, pilih, kedip) { c.clearRect(0, 0, 999, 999); for (const b in peta) { const q = bdn(b), w = WB[q.l === 2 && kedip ? 3 : q.l]; for (const [x, y, a, h] of peta[b]) { c.fillStyle = pilih === b ? '#ffe9a8' : '#050808'; c.fillRect((x - .5) * k, (y - .5) * k, (a + 1) * k, (h + 1) * k); } for (const [x, y, a, h] of peta[b]) { c.fillStyle = w[0]; c.fillRect(x * k, y * k, a * k, h * k); if (k > 2) { c.fillStyle = w[1]; c.fillRect((x + a - 1) * k, y * k, k, h * k); c.fillStyle = w[2]; c.fillRect(x * k, y * k, k * .5, h * k); } }
    if (k < 3) continue; const [x, y, a, h] = peta[b][1]; if (q.b) { c.fillStyle = '#e9e2cc'; for (let i = 0; i < 3; i++) c.fillRect(x * k, (y + .5 + i * 1.7) * k, a * k, k * .9); } if (q.g) { c.fillStyle = '#fff6dc'; for (let i = 0; i < 2; i++) { const X = (x + a / 2 - 1.4 + i * 1.7) * k, Y = (y + 1.2) * k; c.beginPath(); c.moveTo(X, Y); c.lineTo(X + 1.2 * k, Y); c.lineTo(X + .6 * k, Y + 2.6 * k); c.fill(); } } } }
const figC = $('fig').getContext('2d'), miniC = $('mini').getContext('2d'); let kunciB = '';
function bukaBadan() { if (!izin('badan') || S.mode !== 'peron' || S.pr.mati || bicara >= 0) return; panelB = true; const s = parah(); if (!perlu(pilihB) && s) pilihB = s; burst(900, .05, .25); } function tutupBadan() { panelB = false; }
const tutupPakai = () => { if (izin('bdX')) tutupBadan(); };
$('hK').onclick = () => { panelB ? tutupPakai() : bukaBadan(); }; $('bdX').onclick = tutupPakai;
$('fig').addEventListener('pointerdown', (e) => { e.preventDefault(); if (latih) return; const r = $('fig').getBoundingClientRect(); let x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height; if (rot) [x, y] = [y, 1 - x]; x *= 22; y *= 42; let best = 1e9; for (const b in PB) for (const [X, Y, w, h] of PB[b]) { const d = Math.hypot(Math.max(X - x, 0, x - X - w), Math.max(Y - y, 0, y - Y - h)); if (d < best) { best = d; pilihB = b; } } burst(1500, .04, .2); });
document.querySelectorAll('.obt').forEach((b) => { b.onclick = () => { if (izin(b.dataset.a)) obati(b.dataset.a); }; });
function uiBadan(on) {
  if (!on || bicara >= 0) panelB = false; $('bd').hidden = !panelB; $('hK').disabled = !on; const kd = S.pr && Math.floor(S.pr.t * 2.5) % 2, r = S.pr?.rawat, k = on ? JSON.stringify([G.badan, G.obat, pilihB, panelB, kd, !!r]) : 'x'; $('bdP').style.transform = `scaleX(${r ? Math.min(1, r.t / r.T) : 0})`; if (k === kunciB) return; kunciB = k; $('mini').hidden = !on; if (!on) return; gambarBadan(miniC, 2, PI, '', kd); if (!panelB) return;
  gambarBadan(figC, 4, PB, pilihB, kd); const q = bdn(pilihB), a = perlu(pilihB); $('bdN').textContent = BAGIAN[pilihB][0]; $('bdS').textContent = q.g ? 'Ada gigi menancap.' : ['Tidak luka.', 'Luka ringan.', 'Luka berat.'][q.l]; $('bdS').className = 'l' + (q.g ? 2 : q.l); $('bdE').textContent = q.l ? BAGIAN[pilihB][1] : ''; document.querySelectorAll('.obt').forEach((b) => { const n = b.dataset.a; b.lastChild.textContent = G.obat[n]; b.disabled = a !== n || !G.obat[n] || !!r; b.classList.toggle('pas', a === n && !!G.obat[n]); });
}
