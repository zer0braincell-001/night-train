/* ================= daftar cutscene =================
   Untuk pemilik: ketuk judul di layar depan 5 kali. Sengaja tanpa tombol, karena keempat akhir terbongkar di sini. Simpanan dan daftar akhir pemain tidak disentuh. */
const TONTON = [['pembuka', 'Pembuka'], ['buku', 'Buku dinas'], ['wajah', 'Wajahmu'], ['runtuh', 'Jebres runtuh'], ...['pulang', 'tinggal', 'tertipu', 'jebres'].map((h) => ['akhir_' + h, AKHIR[h][0]])];
let tontonan = false, cobaan = null;
function akhiriCoba() { const q = cobaan; cobaan = null; for (const k in G) delete G[k]; Object.assign(G, JSON.parse(q.g0)); urutan = q.u0; S.bos = null; S.fly = null; S.amuk = null; S.listrik = true; setBrake(false); }
{
  const kc = $('ctn'), li = $('ctnL'); let n = 0, tt = 0;
  $('lgo').addEventListener('click', (e) => { if (S.mode !== 'intro' || !K) return; n = e.timeStamp - tt < 900 ? n + 1 : 1; tt = e.timeStamp; if (n >= 5) { n = 0; kc.hidden = false; } });
  const putarF = (L) => {
    audio(); const g0 = JSON.stringify(G), s0 = { ...S }, u0 = [...urutan], k0 = [K.yaw, K.tyaw, K.pitch, K.tpitch], b0 = $('blk').style.opacity; tontonan = true; kc.hidden = true; if (!G.ibu) { Object.assign(G, ceritaBaru()); urutan = [...G.urutan]; } G.ibuMati = false;
    const pulih = () => { tontonan = false; hush(); for (const k in G) delete G[k]; Object.assign(G, JSON.parse(g0)); urutan = u0; for (const k in S) delete S[k]; Object.assign(S, s0, { bid: 0 }); [K.yaw, K.tyaw, K.pitch, K.tpitch] = k0; $('blk').style.opacity = b0; bukaRumah(); kc.hidden = false; };
    const lanjut = () => { const nama = L.shift(); if (!nama) { pulih(); return; } S.pr = null; if (nama === 'buku' || nama === 'wajah') { G.leg = nama === 'buku' ? 2 : 6; if (nama === 'wajah') G.acara[3] = 'wajah'; mulaiPeron('', ''); } film(nama, lanjut); };
    lanjut();
  };
  /* Menu Coba: tombolnya hanya ada di halaman artifact (window.COBA, dari build.py coba). Main sungguhan dari titik mana pun; simpanan, buku, dan pencapaian tidak disentuh. */
  const mulaiC = (n, atur, usai) => { cobaan ??= { g0: JSON.stringify(G), u0: [...urutan] }; kc.hidden = true; siapMain(); Object.assign(G, ceritaBaru(), { leg: n, kenalL: 1 }); G.coal = Math.max(G.coal, 12); G.ammo = Math.max(G.ammo, 12); G.obat.perban = Math.max(G.obat.perban, 2); atur?.(G); urutan = [...G.urutan]; mulaiPeron('', ''); usai?.(S.pr); kunciMinta = 0; kunci(); };
  const kejadian = (n, a) => () => mulaiC(n, (q) => { if (n === 7) q.bos = 2; else if (n !== 2 && n !== 5) q.acara[{ 1: 0, 3: 1, 4: 2, 6: 3 }[n]] = a; }, () => bukaAcara());
  const diRel = (f, n = 3) => () => mulaiC(n - 1, (q) => { q.dinDi = []; q.acara[1] = 'kembar'; }, (P) => { P.mon = []; P.kl = []; P.npc.forEach((o) => { if (!o.monster) { o.st = 'naik'; P.naik.push(o); } }); f.naik?.(P); P.yakin = 1; berangkat(); S.v = 9; S.ev = []; S.trAt = 1e9; f(); });
  const satu = (buat) => () => mulaiC(3, (q) => { q.acara[1] = 'kembar'; window.ACARA = { 3: 'biasa' }; }, (P) => { delete window.ACARA; P.mon = []; P.kl = []; P.lagi = 1; P.npc = P.npc.filter((o) => !o.monster).slice(0, 1); P.id = ++prId; buat(P); });
  const mon = (j) => satu((P) => { const [x, z] = K.w.PR.STN[P.jenis].MUNCUL[0]; tambahMon(buatMon(x, z, j, 'kejar')); }), kel = (j) => satu(() => { munculKl(j); S.pr.kl.forEach((b) => { b.kantuk = 0; bangunKl(b); }); });
  const amukC = () => { S.selAt = S.dist + 60; }; amukC.naik = (P) => { const n = P.npc.find((o) => o.monster) || P.npc[0]; n.monster = true; n.st = 'naik'; if (!P.naik.includes(n)) P.naik.push(n); };
  const COBA = [
    ['Bos', [['Ferrox di kereta', diRel(() => mulaiBos1(), 7), 1], ['Ferrox di peron', () => mulaiC(7, (q) => { q.bos = 1; }), 1]]],
    ['Cutscene', [...TONTON.map(([k, t]) => [t, () => putarF([k])]), ['Putar semua', () => putarF(TONTON.map((q) => q[0])), 1]]],
    ['Stasiun', [['Listrik padam', kejadian(1, 'padam')], ['Tanpa penjual', kejadian(2, 'kosong')], ['Orang kembar', kejadian(3, 'kembar')], ['Monster tidur', kejadian(4, 'tidur')], ['Utang ditagih', kejadian(5, 'tagih')], ['Wajahmu', kejadian(6, 'wajah')], ['Ibu di Jebres', kejadian(7, 'ibu')]]],
    ['Di rel', [['Tharvok', diRel(() => { S.ev = [{ at: S.dist + 25, k: 'stand' }]; })], ['Vitracore', diRel(() => { S.ev = [{ at: S.dist + 25, k: 'fly' }]; })], ['Dinamo mati', diRel(() => { G.dinDi = [G.leg]; S.dinSudah = 0; S.dist = Math.max(S.dist, S.len * DN_.mulai); })], ['Gerbong mengamuk', diRel(amukC)]]],
    ['Monster', [['Devouris', mon('d')], ['Bashor', mon('s')], ['Voltex', kel('asam')], ['Ruptor', kel('tukik')], ['Resonix', kel('sonar')]]]
  ];
  const isiC = (i) => { li.textContent = ''; [...$('ctnT').children].forEach((b, j) => b.setAttribute('aria-pressed', i === j)); for (const [t, f, m] of COBA[i][1]) { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; if (m) b.className = 'go'; b.onclick = () => { audio(); if (K) f(); }; li.append(b); } };
  if (window.COBA) { $('ctnJ').textContent = 'Coba'; $('ctnT').hidden = $('keCb').hidden = false; COBA.forEach(([t], i) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.onclick = () => isiC(i); $('ctnT').append(b); }); $('keCb').onclick = () => { if (K) kc.hidden = false; }; isiC(0); } else isiC(1);
  Object.assign(window, { cobaUji: { COBA, mulaiC, get on() { return cobaan; } } });
  $('ctnX').onclick = () => { kc.hidden = true; };
}
