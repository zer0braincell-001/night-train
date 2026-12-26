/* ================= latihan =================
   Permainan sungguhan dengan aturan yang sama, tapi urutannya diatur: satu kalimat, satu tugas. Tidak bisa mati, tidak menyentuh simpanan, dan tidak mengisi buku.
   Tahap: t = kalimat (ponsel, komputer), tj = tombol yang ditunjuk (nama, atau fungsi), atas = tampilkan bar atas, mulai(), tuju() = penanda arah, cek() */
let latih = null;
const dkt = (x, z) => Object.assign(S.pr, { x, z }), orangL = (o) => ({ duduk: 0, omong: 0, kepala: 0, warna: 1, bawa: 'koper', monster: false, tanda: '', ceroboh: false, jawab: ['Ke Jebres.', 'Koper ini saja.', 'Dari kemarin malam.'], ditanya: [], st: 'tunggu', t: 0, step: 0, laju: 0, tinggi: 1, ...o });
/* lima bagian, masing-masing menyiapkan panggungnya sendiri; bisa dipilih satu-satu atau dijalankan berurutan */
const KUNCI5 = 'ttj-bab', babS = (() => { try { return JSON.parse(localStorage.getItem(KUNCI5)) || {}; } catch { return {}; } })();
/* di peron, sendirian */
function diPeron(x = 1.9, z = -7.5) { const pk = window.PAKSA; window.PAKSA = [0, 0, 0]; mulaiPeron('', ''); window.PAKSA = pk; Object.assign(S.pr, { mon: [], kl: [], loot: [], npc: [], lagi: 1, dering: 1e9, padam: -1, kedip: -1, tutupToko: 1, sapa: 1, benda: [] }); dkt(x, z); S.pr.yaw = Math.PI; S.pr.pitch = -.03; }
/* di kabin, kereta jalan, penumpang duduk di kursi yang ditentukan */
function diKereta(orang) { diPeron(); const P = S.pr; P.npc = orang.map((o) => orangL({ ...o, st: 'naik' })); P.naik = [...P.npc]; P.yakin = 1; P.id = ++prId; berangkat(); Object.assign(S, { ev: [], trAt: 1e9, len: 6000, selAt: 1e9, selundup: 0, F: .7, coal: Math.max(4, S.coal), spk: true, glass: 100, v: 9 }); G.spare = 0; const pakai = [];
  S.gb.npc.forEach((n, i) => { const q = K.w.PR.STN[3].KURSI.filter((k) => !pakai.includes(k)).sort((a, b) => Math.abs(a.z - orang[i].dz) - Math.abs(b.z - orang[i].dz))[0]; pakai.push(q); Object.assign(n, { x: q.x, z: q.z, ry: q.ry, kursi: q.no, karcis: { ke: S.gb.ke, kursi: q.no, bawa: BAWA[n.bawa], pudar: '', sobek: 0, seri: 2401 + i * 316 } }); if (n.monster) n.karcis.kursi = q.no > 8 ? q.no - 5 : q.no + 5; }); }
const diGb = (j) => S.mode === 'peron' && S.pr.jenis === j, palsuL = () => S.gb.npc.find((n) => n.monster), asliL = () => S.gb.npc.find((n) => !n.monster && !n.cap);
const lukaL = (o) => { for (const b in o) Object.assign(bdn(b), { l: 0, g: 0, b: 0 }, o[b]); pilihB = Object.keys(o)[0]; }, obt = (a) => () => panelB ? document.querySelector(`.obt[data-a=${a}]`) : $('hK'), adaObat = (a) => { G.obat[a] = Math.max(1, G.obat[a]); };
const BAB = [
 ['Peron', () => diPeron(), [
  { id: 'jalan', t: ['Geser analog untuk jalan.', 'Jalan dengan W A S D.'], tj: 'stick', mulai: (L) => { L.a = [S.pr.x, S.pr.z]; }, cek: (L) => Math.hypot(S.pr.x - L.a[0], S.pr.z - L.a[1]) > 2.2 },
  { id: 'tengok', t: ['Geser layar untuk menengok.', 'Gerakkan mouse untuk menengok.'], mulai: (L) => { L.y = S.pr.yaw; L.s = 0; }, cek: (L) => { L.s += Math.abs(putar(0, S.pr.yaw - L.y, 1)); L.y = S.pr.yaw; return L.s > 1.3; } },
  { id: 'ambil', t: ['Ambil karung batu bara itu.'], tj: 'aksi', mulai: () => { const P = S.pr, z = Math.min(14, P.z + 5); P.loot = [{ k: 'batu', x: 2.6, z, n: 3 }]; P.id = ++prId; }, tuju: () => S.pr.loot[0], cek: () => S.pr.loot[0].ambil },
  { id: 'tanya', t: ['Dekati orang itu, lalu tanyai.'], tj: 'aksi', mulai: () => { const P = S.pr; P.npc = [orangL({ x: 3.1, z: P.z + (P.z > 4 ? -6 : 6), ry: -1.4 })]; P.id = ++prId; }, tuju: () => S.pr.npc[0], cek: () => S.pr.npc[0].ditanya.length > 0 },
  { id: 'naik', t: ['Jawabannya wajar. Pencet Naik.'], tj: 'naik', mulai: () => { }, tuju: () => S.pr.npc[0], cek: () => { const n = S.pr.npc[0]; if (n.st === 'pergi') { n.st = 'tunggu'; n.t = 0; say('', 0); } return n.st === 'naik'; } },
  { id: 'kedok', t: ['Yang ini lehernya miring. Buka kedoknya.'], tj: 'kedok', mulai: () => { const P = S.pr; P.npc.push(orangL({ x: 3.0, z: P.z + (P.z > 4 ? -6 : 6), ry: -1.4, kepala: 2, warna: 3, bawa: 'karung', monster: true, ceroboh: true, tanda: 'leher', jawab: ['Ke mana saja.', 'Ini berisi daging.', 'Selalu di sini.'] })); P.id = ++prId; }, tuju: () => S.pr.npc[1], cek: () => { const n = S.pr.npc[1]; if (n.st === 'naik') { n.st = 'tunggu'; n.t = 0; S.pr.naik = S.pr.naik.filter((q) => q !== n); } return !['tunggu', 'takut', 'naik'].includes(n.st); } },
  { id: 'tembak', t: ['Tembak! Tendang kalau dia menempel.', 'Klik untuk menembak, F untuk menendang.'], tj: 'fire', mulai: (L) => { G.ammo = Math.max(G.ammo, 8); L.w = 0; }, tuju: () => S.pr.mon.find(hidupM), cek: (L) => { G.ammo = Math.max(G.ammo, 4); L.w += .016; return L.w > 1 && S.pr.mon.length > 0 && !S.pr.mon.some(hidupM); } },
  { id: 'isi', t: ['Isi lagi pelurumu.', 'Isi peluru dengan R.'], tj: 'isi', mulai: () => { G.sj = 'sg'; S.gun.rl = -1; S.gun.ambil = 0; G.mag = 1; G.ammo = Math.max(G.ammo, 6); }, cek: () => G.mag >= 2 && S.gun.rl < 0 },
  { id: 'loko', t: ['Naik ke lokomotif.'], tj: 'aksi', mulai: () => { }, tuju: () => ({ x: .4, z: -10.6 }), cek: () => S.mode === 'run' }
 ]],
 ['Luka dan kios', () => { diPeron(2.6, 1.5); G.hp = 62; G.coin = 120; G.up = 1; G.rolls = 0; G.spk = true; G.spare = 0; G.bought = {}; G.glass = 80; G.shop = ['speaker', 'perban', 'peluru']; G.kenalL = 1; for (const a of ['perban', 'medkit', 'pinset']) adaObat(a); }, [
  { id: 'badan', atas: 1, t: ['Kakimu luka. Pencet bar darah.', 'Kakimu luka. Tekan H.'], tj: 'hK', mulai: () => lukaL({ kakiL: { l: 1 } }), cek: () => panelB },
  { id: 'perban', atas: 1, t: ['Luka ringan: perban.', 'Luka ringan: perban. Tekan 1.'], tj: obt('perban'), mulai: () => adaObat('perban'), cek: () => !bdn('kakiL').l },
  { id: 'medkit', atas: 1, t: ['Luka berat: kotak obat.', 'Luka berat: kotak obat. Tekan 2.'], tj: obt('medkit'), mulai: () => { lukaL({ tanganR: { l: 2 } }); adaObat('medkit'); panelB = true; }, cek: () => !bdn('tanganR').l },
  { id: 'pinset', atas: 1, t: ['Ada gigi menancap. Cabut dengan pinset.', 'Ada gigi menancap: pinset. Tekan 3.'], tj: obt('pinset'), mulai: () => { lukaL({ kakiR: { l: 1, g: 1 } }); adaObat('pinset'); panelB = true; }, cek: () => !bdn('kakiR').g },
  { id: 'balut', atas: 1, t: ['Lukanya belum tertutup. Balut.', 'Lukanya belum tertutup. Tekan 1.'], tj: obt('perban'), mulai: () => { adaObat('perban'); pilihB = 'kakiR'; panelB = true; }, cek: () => !adaLuka() },
  { id: 'kios', t: ['Tutup, lalu datangi kios.'], tj: () => panelB ? $('bdX') : $('aksi'), mulai: () => { S.pr.tutupToko = 0; S.pr.id = ++prId; }, tuju: () => ({ x: ST().toko.titik[0], z: ST().toko.titik[1] }), cek: () => S.mode === 'shop' },
  { id: 'pilih', toko: 1, t: ['Pencet corong cadangan.', 'Pilih corong cadangan. Tekan 1.'], tj: () => S.mode === 'shop' ? picks[G.shop.indexOf('speaker')] : $('aksi'), mulai: () => { }, cek: () => G.shop[S.sel] === 'speaker' },
  { id: 'beli', toko: 1, t: ['Bayarnya pakai koin. Beli.', 'Bayarnya pakai koin. Tekan E.'], tj: () => S.mode !== 'shop' ? $('aksi') : G.shop[S.sel] === 'speaker' ? $('buy') : picks[G.shop.indexOf('speaker')], mulai: () => { G.coin = Math.max(G.coin, 60); shop(); }, cek: () => G.spare > 0 },
  { id: 'acak', toko: 1, t: ['Tidak cocok? Acak, makin sering makin mahal.', 'Tidak cocok? Acak dengan R, makin mahal.'], tj: () => S.mode === 'shop' ? $('roll') : $('aksi'), mulai: (L) => { L.r = G.rolls; G.coin = Math.max(G.coin, rollCost() + 5); shop(); }, cek: (L) => G.rolls > L.r },
  { id: 'pergi', t: ['Kembali ke peron.', 'Kembali dengan Q.'], tj: 'dep', mulai: () => { }, cek: () => S.mode === 'peron' }
 ]],
 ['Kereta', () => diKereta([{ kepala: 1, dz: -4 }]), [
  { id: 'tungku', t: ['Apinya kecil. Pencet Ke tungku.', 'Apinya kecil. Pencet S.'], tj: 'back', mulai: () => { Object.assign(S, { ev: [], trAt: 1e9, len: 6000, F: .30, coal: Math.max(4, S.coal) }); }, cek: () => S.view === 'rear' && S.turn > .9 },
  { id: 'lempar', t: ['Lempar saat jarum di busur merah.', 'Tekan Spasi saat jarum di busur merah.'], tj: 'coal', mulai: () => { }, cek: () => { S.coal = Math.max(2, S.coal); return S.shOk && S.sh > .82; } },
  { id: 'depan', t: ['Kembali ke depan.', 'Kembali ke depan dengan S.'], tj: 'back', mulai: () => { }, cek: () => S.view === 'front' && S.turn < .1 },
  { id: 'palang', t: ['Ada yang menyeberang. Tarik rem!', 'Ada yang menyeberang. Tekan Spasi!'], tj: 'brake', mulai: () => { S.shOk = false; S.v = 10; S.ev = [{ k: 'stand', at: S.dist }]; }, cek: () => S.brake },
  { id: 'tahan', t: ['Tahan. Biarkan dia lewat.'], mulai: () => { }, cek: () => !S.stand?.on && S.ev.length === 0 },
  { id: 'lepas', t: ['Dia sudah lewat. Lepas remnya.', 'Dia sudah lewat. Lepas rem dengan Spasi.'], tj: 'brake', mulai: () => { }, cek: () => !S.brake },
  { id: 'kaca', t: ['Ada yang menempel di kaca. Pencet corong.', 'Ada yang menempel di kaca. Tekan F.'], tj: 'spk', mulai: () => { S.stand = null; S.spk = true; S.glass = 100; S.ev = [{ k: 'fly', at: S.dist }]; }, cek: () => S.view === 'spk' && S.fly?.ph === 'on' },
  { id: 'nada', t: ['Samakan biru dengan merah, lalu keraskan.', 'A D menyamakan nada, W mengeraskan.'], bawah: 1, mulai: () => { }, cek: () => { if (S.fly) S.fly.n = 0; if (S.view !== 'spk' && S.fly?.ph === 'on') S.view = 'spk'; return !S.fly || S.fly.ph === 'out'; } },
  { id: 'hancur', t: ['Corongnya hancur sekali pakai. Rem sampai berhenti.', 'Corongnya hancur sekali pakai. Rem dengan Spasi.'], tj: 'brake', mulai: () => { Object.assign(S, { fly: null, view: 'front', spk: false }); G.spare = 1; }, cek: () => { S.spk = false; return S.v < .05; } },
  { id: 'pasang', t: ['Pencet corong. Cadangannya terpasang sendiri.', 'Tekan F. Cadangannya terpasang sendiri.'], tj: 'spk', mulai: () => { }, cek: () => { if (!S.spk) G.spare = Math.max(1, G.spare); return S.spk && S.view === 'spk'; } },
  { id: 'lanjut', t: ['Corong siap. Lepas rem.', 'Corong siap. Lepas rem dengan Spasi.'], tj: 'brake', mulai: () => { S.view = 'front'; }, cek: () => !S.brake },
  { id: 'stasiun', t: ['Stasiun di depan. Rem sampai berhenti.', 'Stasiun di depan. Rem dengan Spasi.'], tj: 'brake', mulai: () => { S.view = 'front'; S.v = Math.max(S.v, 9); S.len = S.dist + S.v * S.v / (2 * T.brake) + 60; }, cek: () => { if (S.brake && S.v < .05 && S.len - S.dist >= 72) S.len = S.dist + 60; return false; } }
 ]],
 ['Karcis', () => diKereta([{ kepala: 1, bawa: 'karung', dz: -5 }, { kepala: 2, warna: 3, bawa: 'koper', monster: true, ceroboh: true, dz: -1.5 }]), [
  { id: 'gerbong', t: ['Karcis ada di gerbong. Lewat tungku.', 'Karcis ada di gerbong. S, lalu E.'], tj: () => S.view === 'rear' ? $('gbg') : $('back'), mulai: () => { }, cek: () => diGb(3) },
  { id: 'dekati', t: ['Dekati penumpang, minta karcisnya.', 'Dekati penumpang, minta karcisnya dengan E.'], tj: 'aksi', mulai: () => { }, tuju: () => asliL(), cek: () => bicara >= 0 && !S.pr.npc[bicara].monster },
  { id: 'cocok', t: ['Cocokkan tujuan, kursi, dan bawaannya.'], mulai: () => { }, tuju: () => bicara < 0 && asliL(), cek: (L) => { const n = S.gb.npc.find((q) => !q.monster); if (n.cap && S.hangus) { n.cap = 0; S.hangus = 0; } return n.cap || (bicara >= 0 && latih.t > 4.5); } },
  { id: 'sah', atas: 1, t: ['Semua cocok. Sahkan, dapat 3 koin.'], tj: () => bicara >= 0 ? $('sah') : $('aksi'), mulai: () => { }, tuju: () => bicara < 0 && asliL(), cek: () => { const n = S.gb.npc.find((q) => !q.monster); if (n.cap && S.hangus) { n.cap = 0; S.hangus = 0; } return !!n.cap; } },
  { id: 'palsu', t: ['Nomor kursinya tidak cocok. Pencet Kedok.'], tj: () => bicara >= 0 ? $('palsu') : $('aksi'), mulai: () => { }, tuju: () => bicara < 0 && palsuL(), cek: () => { const n = palsuL(); if (n?.cap) { n.cap = 0; G.coin -= GB_.cap; } return n?.st !== 'tunggu'; } },
  { id: 'usir', t: ['Berdiri di seberang pintu, tendang dia keluar!', 'Berdiri di seberang pintu, tendang dengan F!'], tj: 'tdg', mulai: () => { }, tuju: () => Math.hypot(S.pr.x - 5.35, S.pr.z) > .6 ? { x: 5.35, z: 0 } : S.pr.mon?.find(hidupM), cek: () => { if (S.amuk) S.amuk.next = 1e9; return palsuL()?.st !== 'buka' && !S.gb.mon.some(hidupM); } },
  { id: 'pulang', t: ['Penumpang selamat = koin. Balik ke kabin.'], tj: 'aksi', mulai: () => { }, tuju: () => ({ x: XL, z: -8.1 }), cek: () => S.mode === 'run' }
 ]],
 ['Listrik mati', () => diKereta([{ kepala: 1, bawa: 'karung', dz: -5 }]), [
  { id: 'padam', t: ['Listrik mati. Lampu dan corong ikut mati.'], mulai: () => { S.dinSudah = 1; S.listrik = false; S.din = { mon: [], putar: 0 }; sweep('sawtooth', [[0, 120], [1.2, 30]], 1.4, .3, 3, 500, .02, .2, .4); klik(500, 1); }, cek: () => latih.t > 3.6 || diGb(3) },
  { id: 'masuk', t: ['Pencet Ke gerbong.', 'Masuk gerbong dengan E.'], tj: 'gbg', mulai: () => { }, cek: () => S.mode === 'peron' },
  { id: 'belakang', t: ['Dinamonya di ujung belakang. Buka pintunya.'], tj: 'aksi', mulai: () => { }, tuju: () => ({ x: XL, z: 8.1 }), cek: () => diGb(4) },
  { id: 'penjaga', t: ['Selalu ada yang menjaga. Tendang dia.', 'Selalu ada yang menjaga. Tendang dengan F.'], tj: 'tdg', mulai: () => { S.din.mon.forEach((m) => { m.hp = Math.min(m.hp, 2); }); }, tuju: () => S.pr.mon?.find(hidupM), cek: () => diGb(4) && !S.din.mon.some(hidupM) },
  { id: 'engkol', t: ['Putar engkolnya empat kali.'], tj: 'aksi', mulai: () => { }, tuju: () => diGb(4) ? S.pr.benda[0] : { x: XL, z: 8.1 }, cek: () => S.listrik !== false },
  { id: 'kabin', t: ['Listrik nyala lagi. Balik ke kabin.'], tj: 'aksi', mulai: () => { }, tuju: () => ({ x: XL, z: diGb(4) ? -11.1 : -8.1 }), cek: () => S.mode === 'run' }
 ]]
], tahapKe = (id) => BAB[latih.b][2].findIndex((q) => q.id === id), jmlBab = () => BAB.filter((q) => babS[q[0]]).length;
/* satu = nomor bagian; tanpa nomor: semuanya berurutan */
function mulaiLatihan(satu) {
  if (!K) return; audio(); const g0 = JSON.stringify(G), u0 = [...urutan]; tutupRumah(); latih = { i: -1, g0, u0, ok: 0, L: {}, sisa: satu === undefined ? BAB.map((_, i) => i) : [satu] }; whistle(); mulaiBab(latih.sisa.shift());
}
function mulaiBab(b) {
  bersihL(); latih.b = b; siapMain(); for (const k of ['ibu', 'acara', 'dinDi', 'st', 'urutan', 'bos']) delete G[k]; BAB[b][1](); S.gelap = 1; $('blk').style.opacity = 1; tahapL(0); kunciMinta = 0; kunci();
}
function bersihL() { lepasKunci(); document.querySelectorAll('.tunjuk').forEach((e) => e.classList.remove('tunjuk')); tutupDialog(); if (panelB) tutupBadan(); $('shop').hidden = true; clearInterval(tk); setBrake(false); Object.assign(S, { stand: null, fly: null, view: 'front', turn: 0, lean: 0, shake: 0, flash: 0, gb: null, amuk: null, late: false, listrik: true, din: null, dinSudah: 0 }); }
function tahapL(i) { const q = latih; if (i >= BAB[q.b][2].length) { selesaiBab(); return; } q.i = i; q.ok = 0; q.L = {}; q.t = 0; document.querySelectorAll('.tunjuk').forEach((e) => e.classList.remove('tunjuk')); BAB[q.b][2][i].mulai(q.L); }
function langkahLatihan(dt) {
  const q = latih, A = BAB[q.b][2][q.i]; q.t += dt; if (S.mode === 'peron') { G.hp = Math.max(48, G.hp); S.pr.lagi = 1; } if (S.mode === 'run' || S.gb) { S.glass = Math.max(45, S.glass); S.F = Math.max(.28, S.F); S.P = Math.max(5.5, S.P); S.pax = Math.max(1, S.pax); if (S.amuk && BAB[q.b][0] !== 'Karcis') S.amuk = null; if (S.coal < 1) S.coal = 2; if (S.len - S.dist < 2000 && A.id !== 'stasiun') S.len += 1000; }
  if (q.b === 3 && S.gb) for (const n of S.gb.npc) if (!n.monster && !['tunggu', 'takut'].includes(n.st)) { n.st = 'tunggu'; n.hilang = false; n.t = 0; }
  if (q.b === 3 && S.gb) S.gb.mon.forEach((m) => { m.marah = 5; if (m.st === 'pulih' || m.st === 'siap') m.t -= dt * .62; });   // setelah menerkam dia lama terdiam: ada waktu untuk menendang
  if (A.toko) { G.coin = Math.max(G.coin, 60); if (S.mode === 'shop' && !G.spare && !G.shop.includes('speaker')) { G.shop[0] = 'speaker'; shop(); } }
  if (q.ok > 0) { if ((q.ok -= dt) <= 0) tahapL(q.i + 1); } else if (A.cek(q.L)) { q.ok = .7; klik(1700, .5); }
}
/* yang boleh dipakai di tiap langkah (permintaan pemilik: fokus ke yang dilatih). Yang tidak disebut terkunci, dan selama "Bagus." semuanya terkunci. Jalan, menengok, jeda, dan Keluar selalu boleh. */
const IZIN = { jalan: '', tengok: '', ambil: 'aksi', tanya: 'aksi tny', naik: 'aksi naik', kedok: 'aksi kedok', tembak: 'tembak tendang isi', isi: 'isi', loko: 'aksi',
  badan: 'badan', perban: 'badan perban', medkit: 'badan medkit', pinset: 'badan pinset', balut: 'badan perban', kios: 'bdX aksi', pilih: 'aksi pick', beli: 'aksi pick buy', acak: 'aksi roll', pergi: 'dep',
  tungku: 'back', lempar: 'coal', depan: 'back', palang: 'rem', tahan: '', lepas: 'rem', kaca: 'spk', nada: 'amp', hancur: 'rem', pasang: 'spk', lanjut: 'rem', stasiun: 'rem',
  gerbong: 'back gbg', dekati: 'aksi', cocok: 'aksi', sah: 'aksi sah', palsu: 'aksi palsu', usir: 'tendang', pulang: 'aksi', padam: '', masuk: 'gbg', belakang: 'aksi', penjaga: 'tendang', engkol: 'aksi', kabin: 'aksi' };
for (const k in IZIN) IZIN[k] = IZIN[k].split(' ');
function izin(k) {
  if (!latih) return true; const A = BAB[latih.b][2][latih.i]; if (!A || latih.ok > 0 || !IZIN[A.id].includes(k)) return false;
  if (k === 'rem') return S.brake === ['lepas', 'lanjut'].includes(A.id); if (k === 'back') return A.id !== 'gerbong' || S.view === 'front'; return true;
}
const sasaranL = (n) => { if (!latih) return true; const o = BAB[latih.b][2][latih.i]?.tuju?.(); return !o || o === n; };   // orang lain tidak bisa diajak bicara dulu
const kunciT = (b, v) => { if (v) { b.dataset.lk = 1; b.disabled = true; } else if (b.dataset.lk) { delete b.dataset.lk; b.disabled = false; return true; } };
function kunciLatihan() {
  if (!latih) return; for (const [i, k] of [['fire', 'tembak'], ['tdg', 'tendang'], ['isi', 'isi'], ['str', 'setrum'], ['gnt', 'ganti'], ['gbg', 'gbg']]) if (!izin(k)) $(i).hidden = true; if (!izin('tembak') && !S.pr?.gerbong) $('aim').hidden = true;
  for (const [i, k] of [['naik', 'naik'], ['kedok', 'kedok'], ['sah', 'sah'], ['palsu', 'palsu'], ['dlgX', 'dlgX'], ['bdX', 'bdX'], ['brake', 'rem'], ['spk', 'spk'], ['ampX', 'ampX'], ['back', 'back'], ['coal', 'coal']]) kunciT($(i), !izin(k)); if (!izin('badan') || panelB) $('hK').disabled = true;
  document.querySelectorAll('.tny').forEach((b) => kunciT(b, !izin('tny'))); document.querySelectorAll('.obt').forEach((b) => { if (!izin(b.dataset.a)) b.disabled = true; });
  if (S.mode === 'shop') { let u = 0; picks.forEach((b, i) => { u |= kunciT(b, !izin('pick') || G.shop[i] !== 'speaker' || S.sel === i); }); for (const i of ['buy', 'roll', 'dep']) u |= kunciT($(i), !izin(i)); if (u) shop(); }
}
function lepasKunci() { document.querySelectorAll('[data-lk]').forEach((b) => kunciT(b, false)); }
/* pintu yang belum gilirannya tidak bisa dibuka, supaya tidak ada yang tersesat di tengah pelajaran */
const bolehL = (k) => !latih || (({ lok: ['loko'], kabin: ['pulang', 'kabin'], belakang: ['belakang', 'penjaga', 'engkol'] })[k].includes(BAB[latih.b][2][latih.i]?.id));
/* papan tugas di atas layar, tombol yang ditunjuk, dan penanda arah */
function uiLatihan() {
  const e = $('ltr'), on2 = !!latih && ['run', 'peron', 'shop'].includes(S.mode); e.hidden = !on2; if (!on2) { $('pnh').hidden = true; return; } const q = latih, T1 = BAB[q.b][2], A = T1[q.i], t = q.ok > 0 ? 'Bagus.' : A.t[pc && A.t[1] ? 1 : 0]; if ($('ltrT').textContent !== t) $('ltrT').textContent = t; e.classList.toggle('ok', q.ok > 0); const n = `${q.i + 1}/${T1.length}`; if ($('ltrN').textContent !== n) $('ltrN').textContent = n; e.classList.toggle('turun', S.mode !== 'shop' && !!A.atas);
  const b = A.id === 'tanya' && bicara >= 0 ? document.querySelector('.tny') : typeof A.tj === 'function' ? A.tj() : A.tj && $(A.tj); document.querySelectorAll('.tunjuk').forEach((x) => { if (x !== b) x.classList.remove('tunjuk'); }); if (b) b.classList.toggle('tunjuk', !(q.ok > 0) && !(b === $('aksi') && $('aksi').hidden)); $('msg').hidden = true; $('top').hidden = !A.atas; penandaL(!(q.ok > 0) && S.mode === 'peron' && bicara < 0 && !panelB && (A.toko ? { x: ST().toko.titik[0], z: ST().toko.titik[1] } : A.tuju?.()));
}
/* segitiga kuning: di atas tujuan kalau kelihatan, di samping layar kalau harus menengok dulu */
const vPn = new THREE.Vector3();
function penandaL(o) {
  const e = $('pnh'), c = K.w.PR.cam; e.hidden = !o; if (!o) return; const tinggi = o.st === 'kejar' || o.jawab ? (o.duduk || o.kursi ? 1.75 : 2.05) : o.k === 'batu' ? .75 : 1.5; vPn.set(o.x, tinggi, o.z).applyMatrix4(c.matrixWorldInverse); const kanan = vPn.x > 0, dpn = vPn.z < -.3; let x = 0, y = 0; if (dpn) { vPn.applyMatrix4(c.projectionMatrix); x = vPn.x; y = vPn.y; }
  const sisi = !dpn || Math.abs(x) > .8; e.className = sisi ? kanan ? 'kn' : 'kr' : ''; e.style.left = (sisi ? kanan ? 72 : 28 : 50 + x * 50) + '%'; e.style.top = (sisi ? 45 : Math.max(24, Math.min(72, 50 - y * 50))) + '%';
}
function selesaiBab() { const q = latih; babS[BAB[q.b][0]] = 1; try { localStorage.setItem(KUNCI5, JSON.stringify(babS)); } catch { } if (jmlBab() === BAB.length) capai('lulus'); q.sisa.length ? mulaiBab(q.sisa.shift()) : keluarLatihan(); }
function keluarLatihan() { const q = latih; if (!q) return; bersihL(); latih = null; $('ltr').hidden = $('pnh').hidden = true; for (const k in G) delete G[k]; Object.assign(G, JSON.parse(q.g0)); urutan = q.u0; document.exitPointerLock?.(); bukaRumah(); }
/* daftar bagian di layar depan */
function bukaBab() { const li = $('babL'); li.textContent = ''; BAB.forEach(([n, , T1], i) => { const b = document.createElement('button'), s = document.createElement('small'); b.type = 'button'; b.textContent = n; s.textContent = babS[n] ? 'Selesai' : `${T1.length} langkah`; b.append(s); b.classList.toggle('sudah', !!babS[n]); b.onclick = () => { $('bab').hidden = true; mulaiLatihan(i); }; li.append(b); }); $('bab').hidden = false; $('babS').focus({ preventScroll: true }); klik(900, .5); }
$('babS').onclick = () => { $('bab').hidden = true; mulaiLatihan(); }; $('babX').onclick = () => { $('bab').hidden = true; };
$('ltrX').onclick = keluarLatihan; Object.assign(window, { mulaiLatihan, keluarLatihan, latihUji: { get i() { return latih?.i; }, get id() { return latih && BAB[latih.b][2][latih.i].id; }, ST, hidupM, XL, get l() { return latih; }, BAB, babS, IZIN } });
