/* ================= musik =================
   Tiga lagu buatan sendiri (musik/lagu.py): layar depan, akhir yang baik, akhir yang buruk. Di dalam permainan sengaja tidak ada musik.
   Lagunya dipilih dari keadaan, bukan dipanggil dari mana-mana, jadi tidak pernah tertinggal menyala. Jalurnya sendiri, tidak lewat kompresor suara permainan. */
const LAGU = /*LAGU*/{}, PUTAR = { depan: [.25, 88.25] }, BAIK = { pulang: 1, jebres: 1 };   // PUTAR = awal dan akhir putaran, detik
let musU = null, musK = null; const isiLagu = {};
const volMusik = () => { if (musU) musU.gain.setTargetAtTime(SET.suara ? SET.vol ** 1.5 * SET.musik ** 1.5 : 0, ac.currentTime, .03); };
function muatLagu(n) { return isiLagu[n] ??= (async () => { const s = atob(LAGU[n]), b = new Uint8Array(s.length); for (let i = 0; i < b.length; i++) b[i] = s.charCodeAt(i); return new Promise((ya, tidak) => { const p = ac.decodeAudioData(b.buffer, ya, tidak); p?.catch?.(() => {}); }); })().catch(() => null); }
const laguMau = () => { if (S.rumah && S.mode === 'intro' && !window.MUAT) return 'depan'; const f = S.mode === 'film' && S.film?.nama || '', a = f.startsWith('akhir_') ? f.slice(6) : S.akhir ? laguMau.h : ''; laguMau.h = a; return a ? BAIK[a] ? 'baik' : 'buruk' : ''; };
function langkahMusik() {
  if (!ac) return; const n = laguMau(); if ((musK?.n || '') === n) return; if (!musU) { musU = ac.createGain(); musU.gain.value = 0; musU.connect(ac.destination); volMusik(); }
  if (musK) { const q = musK, t = ac.currentTime; q.g.gain.cancelScheduledValues(t); q.g.gain.setValueAtTime(q.g.gain.value, t); q.g.gain.linearRampToValueAtTime(0, t + 1.6); q.s && q.s.stop(t + 1.7); musK = null; } if (!n) return;
  const q = musK = { n, g: ac.createGain(), s: null }; q.g.gain.value = 0; q.g.connect(musU);
  muatLagu(n).then((b) => { if (musK !== q || !b) return; const s = q.s = ac.createBufferSource(), p = PUTAR[n], t = ac.currentTime + .05; s.buffer = b; if (p) { s.loop = true; [s.loopStart, s.loopEnd] = p; } s.connect(q.g); q.g.gain.setValueAtTime(0, t); q.g.gain.linearRampToValueAtTime(1, t + (p ? 1.2 : .3)); s.start(t, p ? p[0] : 0); if (n !== 'depan') delete isiLagu[n]; });
}
window.musikUji = { get k() { return musK; }, get v() { return musU?.gain.value; }, laguMau };
