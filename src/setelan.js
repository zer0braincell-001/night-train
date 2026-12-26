/* ================= setelan: nilai =================
   Disisipkan paling depan supaya scene.js juga bisa membacanya. Layar setelannya ada di setelan_layar.js. Nilai bawaan harus sama persis dengan permainan tanpa setelan. */
const SET0 = { bidikPeka: 1, balik: 0, kidal: 0, tombol: 1, terang: 1, halus: 1, fov: 62, goyang: 1, fps: 0, hitung: 0, suara: 1, vol: 1, kereta: 1, orang: 1, seram: 1, musik: 1, sulit: 1, petunjuk: 1, bidikan: 0, teks: 0, getar: 1, bahasa: 0 };
const SET = { ...SET0 }; try { const d = JSON.parse(localStorage.getItem('ttj-setelan')) || {}; for (const k in SET0) if (Number.isFinite(d[k])) SET[k] = d[k]; } catch { }
const SULIT = { luka: [.6, 1, 1.4], hp: [.8, 1, 1.2] };
/* ================= bahasa =================
   Permainan ditulis dalam bahasa Indonesia; bahasa Inggris hanya lapisan di tempat tulisan ditampilkan. EN dirangkai build.py dari inggris.txt.
   textContent dipasangi penerjemah: yang disimpan dan dibaca kode tetap kalimat Indonesia, yang tampil bahasa pilihan, jadi pembanding teks di kode tidak berubah dan bahasa bisa diganti kapan saja. Teks yang diketik huruf demi huruf diterjemahkan lebih dulu lewat tr(), lalu ditulis dengan ketik(). */
const EN = /*EN*/{};
const kecil = (s) => s[0].toLowerCase() + s.slice(1), besar = (s) => s[0].toUpperCase() + s.slice(1);
const POLA = Object.keys(EN).filter((k) => k.includes('{}')).sort((a, b) => b.replace(/\{\}/g, '').length - a.replace(/\{\}/g, '').length).map((k) => [new RegExp('^' + k.split('{}').map((q) => q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join(/[.!?] ./.test(k) ? '(.+?)' : '((?:(?![.!?] ).)+?)') + '$'), EN[k]]);   // kalimat tunggal tidak boleh menelan kalimat berikutnya
const luputTr = new Set(), simpanTr = new Map();
function cariTr(s, dalam = 0) {
  if (s in EN) return EN[s]; const u = besar(s); if (u !== s && u in EN) return kecil(EN[u]);
  const p = s.split(/(?<=[.!?]) /); for (let k = p.length - 1; k > 0 && dalam < 4; k--) { const a = cariTr(p.slice(0, k).join(' '), 4), b = a && cariTr(p.slice(k).join(' '), 3); if (b) return a + ' ' + b; }
  for (const [r, en] of POLA) { const m = r.exec(s); if (m) { let i = 1; return en.replace(/\{\}/g, () => { const q = m[i++]; return dalam < 9 && /[a-z]{2}/i.test(q) ? cariTr(q, dalam + 1) ?? q : q; }); } }
  if (!dalam && p.length > 1) { const h = p.map((q) => cariTr(q, 4)); if (h.some((q) => q)) return h.map((q, i) => q ?? p[i]).join(' '); } return null;
}
function tr(v) {
  if (!SET.bahasa || typeof v !== 'string' || v.length > 260) return v; if (!/[A-Za-z]{2}/.test(v)) return v; let h = simpanTr.get(v); if (h !== undefined) return h;
  const s = v.trim(), q = cariTr(s); if (q === null) luputTr.add(s); h = q === null ? v : v.replace(s, () => q); if (simpanTr.size > 2000) simpanTr.clear(); simpanTr.set(v, h); return h;
}
const TC = Object.getOwnPropertyDescriptor(Node.prototype, 'textContent'), ketik = (e, s) => { e.__id = undefined; TC.set.call(e, s); };
Object.defineProperty(HTMLElement.prototype, 'textContent', { configurable: true, enumerable: true,
  get() { const n = TC.get.call(this); return this.__id !== undefined && n === this.__tl ? this.__id : n; },
  set(v) { const s = v == null ? '' : String(v), h = tr(s); this.__id = s; this.__tl = h; TC.set.call(this, h); } });
/* tulisan yang sudah ada di halaman, dan semuanya sekali lagi setiap bahasanya diganti */
const asliTr = new WeakMap();
function terapBahasa(akar = document.body) {
  document.documentElement.lang = SET.bahasa ? 'en' : 'id'; const W = document.createTreeWalker(akar, NodeFilter.SHOW_TEXT); let n; while ((n = W.nextNode())) { const p = n.parentNode; if (/^(SCRIPT|STYLE)$/.test(p.nodeName) || !n.nodeValue.trim()) continue; if (p.__id !== undefined && p.__tl === n.nodeValue && p.childNodes.length === 1) { p.__tl = n.nodeValue = tr(p.__id); continue; } const a = asliTr.get(n), id = a && a[1] === n.nodeValue ? a[0] : n.nodeValue, h = tr(id); asliTr.set(n, [id, h]); if (n.nodeValue !== h) n.nodeValue = h; }
  for (const e of akar.querySelectorAll('[aria-label]')) { const a = asliTr.get(e), v = e.getAttribute('aria-label'), id = a && a[1] === v ? a[0] : v, h = tr(id); asliTr.set(e, [id, h]); if (v !== h) e.setAttribute('aria-label', h); }
}
terapBahasa(); window.bahasaUji = { tr, luput: luputTr, EN };
