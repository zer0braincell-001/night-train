/* ================= daftar cutscene =================
   Untuk pemilik: ketuk judul di layar depan 5 kali. Sengaja tanpa tombol, karena keempat akhir terbongkar di sini. Simpanan dan daftar akhir pemain tidak disentuh. */
const TONTON = [['pembuka', 'Pembuka'], ['buku', 'Buku dinas'], ['wajah', 'Wajahmu'], ...['pulang', 'tinggal', 'tertipu', 'jebres'].map((h) => ['akhir_' + h, AKHIR[h][0]])];
let tontonan = false;
{
  const kc = $('ctn'), li = $('ctnL'); let n = 0, tt = 0;
  $('ct').addEventListener('click', (e) => { if (S.mode !== 'intro' || $('go').disabled) return; n = e.timeStamp - tt < 900 ? n + 1 : 1; tt = e.timeStamp; if (n >= 5) { n = 0; $('card').hidden = true; kc.hidden = false; } });
  const putarF = (L) => {
    audio(); const g0 = JSON.stringify(G), s0 = { ...S }, u0 = [...urutan], k0 = [K.yaw, K.tyaw, K.pitch, K.tpitch], b0 = $('blk').style.opacity; tontonan = true; kc.hidden = true; if (!G.ibu) { Object.assign(G, ceritaBaru()); urutan = [...G.urutan]; } G.ibuMati = false;
    const pulih = () => { tontonan = false; hush(); for (const k in G) delete G[k]; Object.assign(G, JSON.parse(g0)); urutan = u0; for (const k in S) delete S[k]; Object.assign(S, s0, { bid: 0 }); [K.yaw, K.tyaw, K.pitch, K.tpitch] = k0; $('blk').style.opacity = b0; kc.hidden = false; };
    const lanjut = () => { const nama = L.shift(); if (!nama) { pulih(); return; } S.pr = null; if (nama === 'buku' || nama === 'wajah') { G.leg = nama === 'buku' ? 2 : 6; if (nama === 'wajah') G.acara[3] = 'wajah'; mulaiPeron('', ''); } film(nama, lanjut); };
    lanjut();
  };
  for (const [k, t] of [...TONTON, ['', 'Putar semua']]) { const b = document.createElement('button'); b.type = 'button'; b.textContent = t; if (!k) b.className = 'go'; b.onclick = () => putarF(k ? [k] : TONTON.map((q) => q[0])); li.append(b); }
  $('ctnX').onclick = () => { kc.hidden = true; $('card').hidden = false; };
}
