/* ================= setelan: nilai =================
   Disisipkan paling depan supaya scene.js juga bisa membacanya. Layar setelannya ada di setelan_layar.js. Nilai bawaan harus sama persis dengan permainan tanpa setelan. */
const SET0 = { bidikPeka: 1, balik: 0, kidal: 0, tombol: 1, terang: 1, halus: 1, fov: 62, goyang: 1, fps: 0, hitung: 0, suara: 1, vol: 1, kereta: 1, orang: 1, seram: 1, sulit: 1, petunjuk: 1, bidikan: 0, teks: 0, getar: 1 };
const SET = { ...SET0 }; try { const d = JSON.parse(localStorage.getItem('ttj-setelan')) || {}; for (const k in SET0) if (Number.isFinite(d[k])) SET[k] = d[k]; } catch { }
const SULIT = { luka: [.6, 1, 1.4], hp: [.8, 1, 1.2] };
