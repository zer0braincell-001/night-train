
/* ================= komputer: keyboard dan mouse =================
   `pc` mengikuti alat yang terakhir dipakai: mouse atau keyboard = komputer, sentuhan = ponsel. Di komputer tombol besar mengecil jadi petunjuk tuts.
   Peron dan gerbong: penunjuk dikunci di tengah layar (pointer lock). Kalau peramban menolak, mouse tetap menengok, dan tepi layar memutar badan.
   Kabin: penunjuk bebas, karena rem dan speaker dipencet langsung; kepala menoleh sedikit mengikuti penunjuk. */
const PC_ = { peka: .0021, tepi: .09, putar: 2.6 };   // rad per piksel, lebar tepi layar untuk memutar badan, rad/s di tepi
const pekaBd = (P) => 1 + (SET.bidikPeka - 1) * Math.min(1, S.gun?.zm || 0);   // hanya saat membidik dengan senapan panjang
let peka = 1, kunciGagal = 0, kunciMinta = 0, kunciLepas = 0, mx = .5, my = .5, rodaT = 0; try { peka = +localStorage.getItem('km-peka') || 1; } catch { }
const terkunci = () => document.pointerLockElement === cv, bisaKunci = () => kunciGagal < 2 && !!cv.requestPointerLock, mauKunci = () => pc && S.mode === 'peron' && !S.pr.mati && bicara < 0 && !panelB && !jedaOn;
function setPc(v) { if (pc === v) return; pc = v; g.classList.toggle('pc', v); if (!v && terkunci()) document.exitPointerLock(); scaleUI(); }
function kunci() { if (!mauKunci() || terkunci() || !bisaKunci() || performance.now() < kunciMinta) return; kunciMinta = performance.now() + 700; const gagal = () => { if (performance.now() - kunciLepas > 1600) kunciGagal++; }; try { const p = cv.requestPointerLock(); p?.catch?.(gagal); } catch { gagal(); } }
document.addEventListener('pointerlockchange', () => { if (terkunci()) { kunciGagal = 0; return; } kunciLepas = performance.now(); tuts0(); if (mauKunci()) jeda(true); });
/* dipanggil tiap bingkai: melepas kunci saat ada yang perlu dipencet, dan mengunci lagi sesudahnya */
function langkahPc(dt) {
  if (!pc) return; const mau = mauKunci(); if (!mau && terkunci()) { document.exitPointerLock(); return; } if (mau && !terkunci() && langkahPc.dulu === false) kunci(); langkahPc.dulu = mau;
  if (mau && !terkunci() && !bisaKunci()) { const P = S.pr, e = (v) => v < PC_.tepi ? 1 - v / PC_.tepi : v > 1 - PC_.tepi ? -(1 - (1 - v) / PC_.tepi) : 0; P.yaw += e(mx) * PC_.putar * dt; P.pitch = Math.max(-.75, Math.min(.65, P.pitch + e(my) * 1.2 * dt)); }
  if (S.mode === 'run' && !S.dead && K && S.view !== 'rear') { const f = (v) => { const u = (v - .5) * 2; return u * .22 + Math.sign(u) * Math.max(0, Math.abs(u) - .55) ** 1.5 * 2.6; }; if (S.view === 'front') { K.tyaw = -Math.max(-1.1, Math.min(1.1, f(mx))); K.tpitch = -(my - .5) * .22; } else K.tyaw = K.tpitch = 0; }
  if (S.mode === 'run' && S.view === 'spk' && S.spk) { const h = (id, d) => { if (!d) return; const el = $(id); h.s ??= {}; h.s[id] = (h.s[id] ?? +el.value) + d * dt; if (Math.abs(h.s[id] - el.value) > 3) h.s[id] = +el.value + d * dt; h.s[id] = Math.max(0, Math.min(100, h.s[id])); el.value = Math.round(h.s[id]); el.dispatchEvent(new Event('input')); }, a = (p, q, r, s) => (tuts[p] || tuts[q] ? 1 : 0) - (tuts[r] || tuts[s] ? 1 : 0); h('freq', a('d', 'arrowright', 'a', 'arrowleft') * 34); h('vol', a('w', 'arrowup', 's', 'arrowdown') * 60); }
}
addEventListener('pointermove', (e) => {
  if (e.pointerType !== 'mouse') return; if (e.movementX || e.movementY) setPc(true); mx = e.clientX / innerWidth; my = e.clientY / innerHeight; if (!mauKunci() || (!terkunci() && bisaKunci())) return;
  const P = S.pr, k = PC_.peka * peka * pekaBd(P) * Math.tan((P.fov || 62) * .00873) / .601, d = (v) => Math.max(-180, Math.min(180, v || 0)); P.yaw -= d(e.movementX) * k; P.pitch = Math.max(-.75, Math.min(.65, P.pitch - d(e.movementY) * k * .9 * (SET.balik ? -1 : 1)));
});
addEventListener('pointerdown', (e) => { setPc(e.pointerType === 'mouse'); }, true);
addEventListener('click', (e) => { if (pc && e.detail) { const b = e.target.closest?.('button'); if (b) b.blur(); } });
/* klik di kanvas: yang pertama mengunci penunjuk, berikutnya menembak; klik kanan menyetrum */
function mouseTurun(e) { if (!pc || jedaOn || S.mode !== 'peron') return; if (mauKunci() && !terkunci() && bisaKunci()) { kunci(); return; } if (!mauKunci()) { if (bicara >= 0) { if (izin('dlgX')) tutupDialog(); } else if (panelB) tutupPakai(); return; } if (e.button === 2) setrum(); else if (e.button === 0) S.pr.gerbong ? S.pr.aksi ? aksi() : tendang() : tembak(); }
cv.addEventListener('mousedown', mouseTurun); addEventListener('contextmenu', (e) => { if (pc && S.mode !== 'intro') e.preventDefault(); });
addEventListener('wheel', (e) => { if (!pc || jedaOn) return; const t = performance.now(); if (S.mode === 'peron' && mauKunci() && t > rodaT) { rodaT = t + 260; ganti(); } if (S.mode === 'run' && S.view === 'spk' && S.spk) { const el = $('freq'); el.value = +el.value + (e.deltaY > 0 ? -2 : 2); el.dispatchEvent(new Event('input')); } }, { passive: true });
const JALAN = { KeyW: 'w', KeyA: 'a', KeyS: 's', KeyD: 'd', ArrowUp: 'arrowup', ArrowDown: 'arrowdown', ArrowLeft: 'arrowleft', ArrowRight: 'arrowright', ShiftLeft: 'shift', ShiftRight: 'shift' }, pencet = (id) => { const b = $(id); if (!b.hidden && !b.disabled) b.click(); };
addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || e.key === 'Tab') return; const c = e.code, enter = c === 'Enter' || c === 'NumpadEnter', spasi = c === 'Space', n = /^(Digit|Numpad)[1-5]$/.test(c) ? +c.at(-1) : 0; if ((enter || spasi) && e.target.closest?.('button')?.matches(':focus-visible')) return;
  if (!$('stl').hidden) { if (c === 'Escape') { e.preventDefault(); $('stlX').click(); } return; }
  setPc(true); if (spasi || c.startsWith('Arrow')) e.preventDefault(); if (e.repeat) return; const esc = c === 'Escape';
  if (jedaOn) { if (esc || enter || c === 'KeyP') lanjutMain(); return; }
  { const tg = (id) => !$(id).hidden, tk = (id) => { e.preventDefault(); $(id).click(); }; if (tg('pbk')) { if (enter || spasi) tk('pbk'); return; } if (tg('pnd')) { if (esc) tk('pndX'); return; } if (tg('cpi')) { if (esc) tk('cpX'); if (c === 'ArrowRight') tk('cpP'); return; } if (tg('ctn')) { if (esc) tk('ctnX'); return; } if (tg('bab')) { if (enter) tk('babS'); if (esc) tk('babX'); return; } if (tg('blj')) { if (enter || spasi) tk('ljY'); if (esc) $('blj').hidden = true; return; } if (S.rumah && S.mode === 'intro') { if (enter || spasi) tk('mulai'); return; } }
  if (!$('card').hidden) { if ((enter || spasi || c === 'KeyE') && !$('go').disabled) $('go').click(); return; }
  if (S.mode === 'film') { if (spasi || enter || esc || c === 'KeyE') usaiFilm(); return; } if (S.mode === 'baca') { if (spasi || enter || esc || c === 'KeyE') tutupBaca(); return; }
  if (c === 'KeyP') { jeda(true); return; }
  if (S.mode === 'shop') { if (n && n < 4) picks[n - 1].click(); if (c === 'KeyE' || enter || spasi) pencet('buy'); if (c === 'KeyR') pencet('roll'); if (esc || c === 'KeyQ') pencet('dep'); return; }
  if (S.mode === 'peron') {
    if (bicara >= 0) { const L = [...document.querySelectorAll('#dlg div button')].filter((b) => b.offsetParent); if (n && L[n - 1]) { L[n - 1].click(); return; } if (esc || c === 'KeyE') { if (izin('dlgX')) tutupDialog(); return; } if (JALAN[c]) tuts[JALAN[c]] = 1; return; }
    if (panelB && (esc || c === 'KeyH')) { tutupPakai(); return; } if (panelB && n && n < 4) { document.querySelectorAll('.obt')[n - 1].click(); if (S.pr.rawat) tutupBadan(); return; } if (panelB && c === 'KeyE') tutupPakai();
    if (JALAN[c]) { tuts[JALAN[c]] = 1; return; } if (esc) { jeda(true); return; } if (c === 'KeyH') { panelB ? tutupPakai() : bukaBadan(); return; } if (panelB) return;
    if (c === 'KeyE' || enter) { const m0 = S.mode; aksi(); if (bicara >= 0 || S.mode !== m0) tuts0(); } if (c === 'KeyR') isi(); if (c === 'KeyQ' || c === 'KeyT') setrum(); if (c === 'KeyF') tendang(); if (spasi) S.pr.gerbong ? tendang() : tembak(); if (c === 'KeyX') ganti(); if (n && n < 3 && sisaSJ(URUT[n - 1])) ganti(URUT[n - 1]); return;
  }
  if (S.mode === 'run' && !S.dead) {
    if (S.view === 'spk') { if (JALAN[c]) { tuts[JALAN[c]] = 1; if (e.target.type === 'range') e.preventDefault(); return; } if ((esc || c === 'KeyF' || spasi) && izin('ampX')) { tuts0(); S.view = 'front'; if (spasi) $('brake').onclick(); } return; }
    if (esc) { jeda(true); return; } if (c === 'KeyE' || c === 'KeyG') { pencet('gbg'); return; } if (S.view === 'rear') { if (spasi || enter) shovel(); if ((c === 'KeyS' || c === 'KeyW' || c === 'ArrowUp' || c === 'ArrowDown') && izin('back')) S.view = 'front'; return; }
    if (spasi) $('brake').onclick(); if (c === 'KeyF') pencet('spk'); if ((c === 'KeyS' || c === 'ArrowDown') && izin('back')) S.view = 'rear';
  }
}, true);
addEventListener('keyup', (e) => { if (JALAN[e.code]) tuts[JALAN[e.code]] = 0; if (e.code === 'Space' && !e.target.closest?.('button')?.matches(':focus-visible')) e.preventDefault(); }, true); addEventListener('blur', () => tuts0());
function lanjutMain() { jeda(false); kunciMinta = 0; kunci(); } $('jdL').onclick = lanjutMain; $('go').addEventListener('click', () => { kunciMinta = 0; kunci(); });

for (const [id, k] of Object.entries({ brake: 'Spasi', krtX: 'E', flX: 'E', spk: 'F', gbg: 'E', coal: 'Spasi', aksi: 'E', tdg: 'F', str: 'Q', gnt: 'X', isi: 'R', hK: 'H', buy: 'E', roll: 'R', dep: 'Esc', back: 'S' })) $(id).dataset.tuts = k; document.querySelectorAll('#dlg .tny').forEach((b, i) => { b.dataset.tuts = i + 1; }); $('naik').dataset.tuts = 4; $('kedok').dataset.tuts = 5; $('sah').dataset.tuts = 1; $('palsu').dataset.tuts = 2; picks.forEach((b, i) => { b.dataset.tuts = i + 1; }); document.querySelectorAll('.obt').forEach((b, i) => { b.dataset.tuts = i + 1; });
{ const v = matchMedia('(hover:hover) and (pointer:fine)').matches; pc = !v; setPc(v); }
window.pcUji = { terkunci, bisaKunci, mauKunci, gagal: () => { kunciGagal = 9; }, get pc() { return pc; } };
