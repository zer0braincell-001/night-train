/* ================= latihan =================
   Permainan sungguhan dengan aturan yang sama, tapi urutannya diatur: satu kalimat, satu tugas. Tidak bisa mati, tidak menyentuh simpanan, dan tidak mengisi buku.
   Tahap: t = kalimat (ponsel, komputer), tj = tombol yang ditunjuk, mulai(), cek() */
let latih = null;
const dkt = (x, z) => Object.assign(S.pr, { x, z }), orangL = (o) => ({ duduk: 0, omong: 0, kepala: 0, warna: 1, bawa: 'koper', monster: false, tanda: '', ceroboh: false, jawab: ['Ke Jebres.', 'Koper ini saja.', 'Dari kemarin malam.'], ditanya: [], st: 'tunggu', t: 0, step: 0, laju: 0, tinggi: 1, ...o });
const TAHAP = [
  { t: ['Geser analog kiri untuk jalan.', 'Jalan dengan W A S D.'], tj: 'stick', mulai: (L) => { L.a = [S.pr.x, S.pr.z]; }, cek: (L) => Math.hypot(S.pr.x - L.a[0], S.pr.z - L.a[1]) > 2.2 },
  { t: ['Geser layar untuk menengok.', 'Gerakkan mouse untuk menengok.'], mulai: (L) => { L.y = S.pr.yaw; L.s = 0; }, cek: (L) => { L.s += Math.abs(putar(0, S.pr.yaw - L.y, 1)); L.y = S.pr.yaw; return L.s > 1.3; } },
  { t: ['Ambil karung batu bara itu.'], tj: 'aksi', mulai: () => { const P = S.pr, z = Math.min(14, P.z + 5); P.loot = [{ k: 'batu', x: 2.6, z, n: 3 }]; P.id = ++prId; }, tuju: () => S.pr.loot[0], cek: () => S.pr.loot[0].ambil },
  { t: ['Dekati orang itu, lalu tanyai.'], tj: 'aksi', mulai: () => { const P = S.pr; P.npc = [orangL({ x: 3.1, z: P.z + (P.z > 4 ? -6 : 6), ry: -1.4 })]; P.id = ++prId; }, tuju: () => S.pr.npc[0], cek: () => S.pr.npc[0].ditanya.length > 0 },
  { t: ['Jawabannya wajar. Pencet Naik.'], tj: 'naik', mulai: () => { }, tuju: () => S.pr.npc[0], cek: () => { const n = S.pr.npc[0]; if (n.st === 'pergi') { n.st = 'tunggu'; n.t = 0; say('', 0); } return n.st === 'naik'; } },
  { t: ['Yang ini lehernya miring. Buka kedoknya.'], tj: 'kedok', mulai: () => { const P = S.pr; P.npc.push(orangL({ x: 3.0, z: P.z + (P.z > 4 ? -6 : 6), ry: -1.4, kepala: 2, warna: 3, bawa: 'karung', monster: true, ceroboh: true, tanda: 'leher', jawab: ['Ke mana saja.', 'Ini berisi daging.', 'Selalu di sini.'] })); P.id = ++prId; }, tuju: () => S.pr.npc[1], cek: () => { const n = S.pr.npc[1]; if (n.st === 'naik') { n.st = 'tunggu'; n.t = 0; S.pr.naik = S.pr.naik.filter((q) => q !== n); } return !['tunggu', 'takut', 'naik'].includes(n.st); } },
  { t: ['Tembak! Tendang kalau dia menempel.', 'Klik untuk menembak, F untuk menendang.'], tj: 'fire', mulai: (L) => { G.ammo = Math.max(G.ammo, 8); L.w = 0; }, tuju: () => S.pr.mon.find(hidupM), cek: (L) => { G.ammo = Math.max(G.ammo, 4); L.w += .016; return L.w > 1 && S.pr.mon.length > 0 && !S.pr.mon.some(hidupM); } },
  { t: ['Isi lagi pelurumu.', 'Isi peluru dengan R.'], tj: 'isi', mulai: () => { G.sj = 'sg'; if (G.mag > 1) G.mag = 0; G.ammo = Math.max(G.ammo, 6); }, cek: () => G.mag >= 2 && S.gun.rl < 0 },
  { t: ['Naik ke lokomotif.'], tj: 'aksi', mulai: () => { }, tuju: () => ({ x: .4, z: -10.6 }), cek: () => S.mode === 'run' },
  { t: ['Apinya kecil. Pencet Ke tungku.', 'Apinya kecil. Pencet S.'], tj: 'back', mulai: () => { Object.assign(S, { ev: [], trAt: 1e9, len: 6000, F: .30, coal: Math.max(4, S.coal) }); }, cek: () => S.view === 'rear' && S.turn > .9 },
  { t: ['Lempar saat jarum di busur merah.', 'Tekan Spasi saat jarum di busur merah.'], tj: 'coal', mulai: () => { }, cek: () => { S.coal = Math.max(2, S.coal); return S.shOk && S.sh > .82; } },
  { t: ['Kembali ke depan.', 'Kembali ke depan dengan S.'], tj: 'back', mulai: () => { }, cek: () => S.view === 'front' && S.turn < .1 },
  { t: ['Ada yang menyeberang. Tarik rem!', 'Ada yang menyeberang. Tekan Spasi!'], tj: 'brake', mulai: () => { S.shOk = false; S.v = 10; S.ev = [{ k: 'stand', at: S.dist }]; }, cek: () => S.brake },
  { t: ['Tahan. Biarkan dia lewat.'], mulai: () => { }, cek: () => !S.stand?.on && S.ev.length === 0 },
  { t: ['Dia sudah lewat. Lepas remnya.', 'Dia sudah lewat. Lepas rem dengan Spasi.'], tj: 'brake', mulai: () => { }, cek: () => !S.brake },
  { t: ['Ada yang menempel di kaca. Pencet corong.', 'Ada yang menempel di kaca. Tekan F.'], tj: 'spk', mulai: () => { S.stand = null; S.spk = true; S.glass = 100; S.ev = [{ k: 'fly', at: S.dist }]; }, cek: () => S.view === 'spk' && S.fly?.ph === 'on' },
  { t: ['Samakan biru dengan merah, lalu keraskan.', 'A D menyamakan nada, W mengeraskan.'], bawah: 1, mulai: () => { }, cek: () => { if (S.fly) S.fly.n = 0; if (S.view !== 'spk' && S.fly?.ph === 'on') S.view = 'spk'; return !S.fly || S.fly.ph === 'out'; } },
  { t: ['Stasiun di depan. Rem sampai berhenti.', 'Stasiun di depan. Rem dengan Spasi.'], tj: 'brake', mulai: () => { S.view = 'front'; S.v = Math.max(S.v, 9); S.len = S.dist + S.v * S.v / (2 * T.brake) + 60; }, cek: () => { if (S.brake && S.v < .05 && S.len - S.dist >= 72) S.len = S.dist + 60; return false; } }
];
function mulaiLatihan() {
  if (!K) return; audio(); const g0 = JSON.stringify(G), u0 = [...urutan]; tutupRumah(); siapMain(); for (const k of ['ibu', 'acara', 'dinDi', 'st', 'urutan']) delete G[k]; latih = { i: -1, g0, u0, ok: 0, L: {} }; const pk = window.PAKSA; window.PAKSA = [0, 0, 0]; mulaiPeron('', ''); window.PAKSA = pk; const P = S.pr; Object.assign(P, { mon: [], kl: [], loot: [], npc: [], lagi: 1, dering: 1e9, padam: -1, kedip: -1, tutupToko: 1, sapa: 1, benda: [] }); dkt(1.9, -7.5); P.yaw = Math.PI; P.pitch = -.03; whistle(); tahapL(0); kunciMinta = 0; kunci();
}
function tahapL(i) { const q = latih; q.i = i; q.ok = 0; q.L = {}; q.t = 0; document.querySelectorAll('.tunjuk').forEach((e) => e.classList.remove('tunjuk')); TAHAP[i].mulai(q.L); }
function langkahLatihan(dt) {
  const q = latih, A = TAHAP[q.i]; q.t += dt; if (S.mode === 'peron') { G.hp = Math.max(48, G.hp); S.pr.lagi = 1; } else if (S.mode === 'run') { S.glass = Math.max(45, S.glass); S.F = Math.max(.28, S.F); S.P = Math.max(5.5, S.P); S.pax = Math.max(1, S.pax); if (S.amuk) S.amuk = null; if (S.coal < 1) S.coal = 2; }
  if (q.ok > 0) { if ((q.ok -= dt) <= 0) tahapL(q.i + 1); } else if (A.cek(q.L)) { q.ok = .7; klik(1700, .5); }
}
/* papan tugas di atas layar, tombol yang ditunjuk, dan penanda arah */
function uiLatihan() {
  const e = $('ltr'), on2 = !!latih && ['run', 'peron'].includes(S.mode); e.hidden = !on2; if (!on2) return; const q = latih, A = TAHAP[q.i], t = q.ok > 0 ? 'Bagus.' : A.t[pc && A.t[1] ? 1 : 0]; if ($('ltrT').textContent !== t) $('ltrT').textContent = t; e.classList.toggle('ok', q.ok > 0); const n = `${q.i + 1}/${TAHAP.length}`; if ($('ltrN').textContent !== n) $('ltrN').textContent = n;
  const b = q.i === 3 && bicara >= 0 ? document.querySelector('.tny') : A.tj && $(A.tj); if (b) b.classList.toggle('tunjuk', !(q.ok > 0) && !(A.tj === 'aksi' && $('aksi').hidden)); $('msg').hidden = true; $('top').hidden = true; $('gbg').hidden = true;
}
function selesaiLatihan() { capai('lulus'); keluarLatihan(); }
function keluarLatihan() { const q = latih; if (!q) return; latih = null; document.querySelectorAll('.tunjuk').forEach((e) => e.classList.remove('tunjuk')); $('ltr').hidden = true; tutupDialog(); if (panelB) tutupBadan(); for (const k in G) delete G[k]; Object.assign(G, JSON.parse(q.g0)); urutan = q.u0; setBrake(false); Object.assign(S, { stand: null, fly: null, view: 'front', turn: 0, lean: 0, shake: 0, flash: 0, gb: null, amuk: null, late: false }); document.exitPointerLock?.(); bukaRumah(); }
$('ltrX').onclick = keluarLatihan; Object.assign(window, { mulaiLatihan, keluarLatihan, latihUji: { get i() { return latih?.i; }, get l() { return latih; }, TAHAP } });
