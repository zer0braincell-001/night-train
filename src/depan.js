/* ================= layar pembuka dan layar depan =================
   Pembuka: ketuk sekali = layar penuh + suara, lalu layar depan. Layar depan memakai peron sungguhan sebagai latar (S.mode tetap 'intro', S.rumah = 1). */
const penuhOn = () => !!(document.fullscreenElement || document.webkitFullscreenElement), bisaPenuh = () => !!(document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen) && document.fullscreenEnabled !== false;
async function penuhF(v = true) { try { const d = document.documentElement; if (v && !penuhOn()) { await (d.requestFullscreen ? d.requestFullscreen({ navigationUI: 'hide' }) : d.webkitRequestFullscreen()); await screen.orientation?.lock?.('landscape'); } else if (!v && penuhOn()) await (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch { /* ditolak peramban (iPhone, atau di dalam bingkai): permainan tetap jalan */ } }
for (const e of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(e, () => { segarFs(); setTimeout(layout, 60); }); const segarFs = () => { $('fs').hidden = !bisaPenuh(); $('fs').textContent = penuhOn() ? 'Perkecil' : 'Layar penuh'; };
$('fs').onclick = () => penuhF(!penuhOn()); const segarSnd = () => { for (const i of ['snd', 'snd2']) { $(i).textContent = on ? 'Suara nyala' : 'Suara mati'; $(i).setAttribute('aria-pressed', on); } }; $('snd2').onclick = () => { $('snd').click(); segarSnd(); }; $('snd').addEventListener('click', segarSnd);
function siapMasuk() { window.MUAT = 0; persenMuat(100); $('pbk').classList.add('siap'); $('pbkT').textContent = 'Ketuk untuk masuk'; bukaRumah(); }
$('pbk').onclick = () => { const b = $('pbk'); if (!b.classList.contains('siap') || b.classList.contains('buka')) return; penuhF(); audio(); whistle(); b.classList.add('buka'); setTimeout(() => { b.hidden = true; }, calm ? 60 : 500); $('mulai').focus({ preventScroll: true }); };
/* ---------- latar ---------- */
const TK = [[3.2, -6.4], [2.6, -13.6], [3.9, 1.8]]; let rmT = 0, rmK = 0, rmU = 0;
function bukaRumah() {
  S.akhir = 0; S.kalah = ''; S.dead = null; S.gb = null; hush(); $('card').hidden = true; $('shop').hidden = true; S.mode = 'intro'; S.rumah = 1; rmT = 0; rmK = 0; $('rmh').hidden = false; segarRumah(); segarFs(); segarSnd(); if (!K) return;
  panggung(0, 'Kedungrejo', [orangF({ x: TK[0][0], z: TK[0][1], ry: Math.PI + .5, kepala: 2, warna: 3, tanda: 'tatap', bawa: 'koper' })], { senter: .45, x: 2.4, z: -20 }); S.pr.kam = lihat(3.15, 1.25, -20.4, .75, 2.2, -11); $('blk').style.opacity = 0; S.gelap = 0;
}
function tutupRumah() { if (!S.rumah) return; S.rumah = 0; S.pr = null; $('rmh').hidden = $('blj').hidden = true; }
function langkahRumah(dt) {
  const P = S.pr; if (!P) return; rmT += dt; P.t += dt; for (const n of P.npc) n.t += dt; const a = rmT * .23; P.kam = lihat(3.15 + Math.sin(a) * .10, 1.25 + Math.sin(a * 1.6) * .03, -20.4 + Math.cos(a) * .12, .75, 2.2 + Math.sin(a * .8) * .04, -11);
  if ((rmU -= dt) < 0) { rmU = 2.5; burst(420, .9, .10, 'lowpass', .7, .5); burst(3200, .5, .035, 'highpass'); } if (calm) return;       // desis ketel
  rmK += dt; P.gelap = rmK > 13 && rmK < 13.34 ? 1 : 0; if (rmK > 13.17 && !P.pnd) { P.pnd = 1; const [x, z] = TK[1 + (rmT / 13 | 0) % 2]; if (P.npc[0].x === TK[0][0]) Object.assign(P.npc[0], { x, z }); else [P.npc[0].x, P.npc[0].z] = TK[0]; klik(500, .5); } if (rmK > 14) { rmK = 0; P.pnd = 0; }   // lampu berkedip, orangnya sudah pindah
}
function segarRumah() { const d = simpanan(); $('mulai').textContent = d ? 'Lanjut: ' + KOTA[d.G.leg] : 'Mulai'; $('awal').hidden = !d; $('awal').textContent = 'Dari awal'; yakinB = 0; $('kePnd').lastChild.textContent = `${jmlB()}/${semuaB.length}`; $('keCp').lastChild.textContent = `${jmlC()}/${CAPAI.length}`; }
/* ---------- tombol ---------- */
const mulaiG = () => { audio(); K && (K.tyaw = K.tpitch = 0); const d = simpanan(); d ? muat(d) : mulaiBaru(); kunciMinta = 0; kunci(); };
$('mulai').onclick = () => { if (!K) return; if (!simpanan() && !cpS.lulus && !cpS.tawar) { cpS.tawar = 1; tulisS(KUNCI4, cpS); $('blj').hidden = false; $('ljY').focus({ preventScroll: true }); return; } mulaiG(); };
$('awal').onclick = () => { if (!yakinB) { yakinB = 1; $('awal').textContent = 'Hapus simpanan?'; return; } yakinB = 0; hapusSimpanan(); mulaiG(); };
$('ljY').onclick = () => { $('blj').hidden = true; mulaiLatihan(); }; $('ljT').onclick = () => { $('blj').hidden = true; mulaiG(); }; $('keLt').onclick = () => { if (K) bukaBab(); }; $('kePnd').onclick = () => bukaPnd(segarRumah); $('keCp').onclick = () => { halC = 0; bukaCp(); };
/* dari layar jeda */
let yakinK = 0; $('jdP').onclick = () => bukaPnd(null); $('jdK').onclick = () => { if (!yakinK && !latih) { yakinK = 1; $('jdK').textContent = 'Yakin keluar?'; return; } yakinK = 0; jeda(false); latih ? keluarLatihan() : keRumah(); };
function keRumah() { tutupDialog(); if (panelB) tutupBadan(); $('krc').hidden = $('jd').hidden = true; document.exitPointerLock?.(); if (cobaan) akhiriCoba(); bukaRumah(); }
Object.assign(window, { bukaRumah, keRumah, penuhF, siapMasuk });
/* ---------- setelan kepekaan: 0,2x sampai 3x, tengah = 1x. Layar sentuh dan mouse disimpan sendiri-sendiri ---------- */
var pekaS = 1; try { pekaS = +localStorage.getItem('ttj-geser') || 1; } catch { }
{ const keN = (v) => v <= 50 ? .2 + v / 50 * .8 : 1 + (v - 50) / 50 * 2, keV = (n) => Math.round(n <= 1 ? (n - .2) / .8 * 50 : 50 + (n - 1) / 2 * 50), tls = (n) => n.toFixed(1).replace('.', ',') + 'x', gbr = () => { for (const [i, n] of [['pkS', pekaS], ['pkM', peka]]) { $(i).value = keV(n); $(i + 'o').textContent = tls(n); } }, simp = () => { try { localStorage.setItem('ttj-geser', pekaS); localStorage.setItem('km-peka', peka); } catch { } };
  $('pkS').oninput = (e) => { pekaS = keN(+e.target.value); $('pkSo').textContent = tls(pekaS); simp(); }; $('pkM').oninput = (e) => { peka = keN(+e.target.value); $('pkMo').textContent = tls(peka); simp(); }; $('stlR').onclick = () => { pekaS = peka = 1; simp(); gbr(); }; $('stlX').onclick = () => { $('stl').hidden = true; };
  const buka = () => { gbr(); const sen = touch.matches || !pc; for (const [i, on2] of [['pkS', sen], ['pkM', pc || !touch.matches]]) { $(i).hidden = $(i + 'o').hidden = !on2; document.querySelector(`label[for=${i}]`).hidden = !on2; } $('stl').hidden = false; klik(900, .5); }; $('keSt').onclick = $('jdS').onclick = buka; }
