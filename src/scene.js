import * as THREE from 'three';
import { mergeVertices, mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

/* Lokomotif uap berkabin depan, PS1 horor. Meter; depan = -z. Boiler dan batu bara di BELAKANG masinis. */
export const STYLE = {
  horor: { seg:16, rs:2, bev:1,   fat:1.1,  sun:.16, hemi:.3, env:0, post:'horor', shadow:0, ink:1.55, tick:0, flat:1 },
};
const PAL = {
  wall:'#7b8a78', ceil:'#8d8468', desk:'#4b4a42', panel:'#28312f', rubber:'#1c1e1f', steel:'#a3abaa',
  dark:'#33393a', brass:'#c4923c', red:'#c5321f', wood:'#8d5a31', cream:'#efe6cd', green:'#2f7d4e',
  amber:'#f0a324', black:'#151718', floor:'#5a4630', gagang:'#5f5a4c', coal:'#17181a', copper:'#b06a3c', white:'#f4f1e6'
};
const F = '"Barlow Condensed","Arial Narrow",sans-serif', HAND = '"Patrick Hand","Comic Sans MS",cursive';

let HQ = false;                                  // PS1 horor: tekstur instrumen lebih rapat dan menyala
/* ---------- model dari Blender: geometri terkuantisasi + satu tekstur 256px per berkas ---------- */
const MDL = {};
export async function loadModels(src) {
  const raw = (b, A) => new A(Uint8Array.from(atob(b), (c) => c.charCodeAt(0)).buffer);
  await Promise.all(Object.entries(src).map(async ([file, { parts, png }]) => {
    const im = new Image(); im.src = png; await im.decode(); const t = new THREE.Texture(im); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.flipY = false; t.needsUpdate = true; const g = {};
    for (const [k, q] of Object.entries(parts)) { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(raw(q.p, Int16Array), (v) => v / 32767 * q.s), 3)); b.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(raw(q.u, Uint16Array), (v, i) => i % 2 ? 1 - v / 65535 : v / 65535), 2)); b.setAttribute('normal', new THREE.BufferAttribute(raw(q.n, Int8Array), 3, true)); b.setIndex(new THREE.BufferAttribute(raw(q.i, Uint16Array), 1)); g[k] = b; }
    MDL[file] = { t, g }; window.persenMuat?.(75 + 9 * Object.keys(MDL).length / Object.keys(src).length);
  }));
}
/* ================================================================
   TANGAN: satu mesh berkulit (skinned) dari Blender dengan 16 tulang.
   Kanan: telapak ke -Y, jari ke -Z, jempol di -X, titik nol di pergelangan. Kiri = cermin.

     const h = new Hand('R', material);
     h.pose('tunjuk');                       // pose jadi: rileks, buka, kepal, tunjuk, cubit
     h.grip({ r: .016, p: [0, -.03, -.07], a: [1, 0, 0] });   // melilitkan jari ke gagang apa pun

   grip() menutup tiap jari dari pangkal ke ujung sampai ruasnya menyentuh silinder,
   jadi alat baru (senapan, medkit, perban) cukup memberi jari-jari dan letak gagangnya.
================================================================ */
const RK = {"mcp":[[-0.0275,0.0015,-0.088],[-0.0065,0.004,-0.0915],[0.014,0.0022,-0.085],[0.0325,-0.003,-0.0755]],"splay":[-7,-1,5.5,13],"L":[[0.041,0.025,0.0225],[0.0455,0.029,0.0235],[0.0425,0.028,0.0235],[0.0335,0.0205,0.0215]],"cmc":[-0.023,-0.009,-0.017],"tdir":[-0.66,-0.3,-0.69],"tL":[0.044,0.034,0.029],"tup":[-0.42,0.86,0.1]};
const V3 = (a) => new THREE.Vector3(...a);
const SKEL = (() => {
  const c = RK.mcp.map((q, i) => { const a = RK.splay[i] * Math.PI / 180, d = new THREE.Vector3(Math.sin(a), -.045, -Math.cos(a)).normalize(), p = [V3(q)]; RK.L[i].forEach((l) => p.push(p[p.length - 1].clone().addScaledVector(d, l))); return { p, d, up: new THREE.Vector3(0, 1, 0) }; });
  { const d = V3(RK.tdir).normalize(), p = [V3(RK.cmc)]; RK.tL.forEach((l) => p.push(p[p.length - 1].clone().addScaledVector(d, l))); c.push({ p, d, up: V3(RK.tup) }); }
  for (const f of c) { f.up.addScaledVector(f.d, -f.up.dot(f.d)).normalize(); const z = f.d.clone().negate(), x = new THREE.Vector3().crossVectors(f.up, z); f.q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, f.up, z)); f.len = f.p.slice(1).map((p, i) => p.distanceTo(f.p[i])); }
  return c;                                                    // 0 telunjuk, 1 tengah, 2 manis, 3 kelingking, 4 jempol
})();
const TEBAL = [.0092, .0095, .0090, .0081, .0118], BATAS = [88, 105, 72], sst = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
function skinWeights(g) {                                      // bobot kulit dihitung dari jarak ke tulang, halus di tiap sendi
  if (g.userData.skin) return; const p = g.attributes.position, I = new Uint16Array(p.count * 4), W = new Float32Array(p.count * 4), v = new THREE.Vector3(), q = new THREE.Vector3();
  for (let n = 0; n < p.count; n++) {
    v.fromBufferAttribute(p, n); let best = 9, bi = 0, bs = 0;
    SKEL.forEach((f, i) => { const s = q.copy(v).sub(f.p[0]).dot(f.d), L = f.len[0] + f.len[1] + f.len[2], c = Math.max(i === 4 ? 0 : -.006, Math.min(L, s)), d = q.copy(f.p[0]).addScaledVector(f.d, c).distanceTo(v) / (i === 4 ? 1.25 : 1); if (d < best) { best = d; bi = i; bs = s; } });
    const f = SKEL[bi], th = bi === 4, up = q.copy(v).sub(f.p[0]).dot(f.up), s = bs, a = f.len[0], b = a + f.len[1], w = th ? .013 : .0085, k0 = th ? sst(-.004, .026, s) * sst(.034, .014, best * 1.25) : sst(-w - (up > 0 ? .002 : -.004), w * .9, s) * sst(.024, .012, best), k1 = sst(a - .0075, a + .0065, s), k2 = sst(b - .0065, b + .0055, s);
    const o = [1 - k0, k0 * (1 - k1), k0 * k1 * (1 - k2), k0 * k1 * k2]; for (let j = 0; j < 4; j++) { I[n * 4 + j] = j ? bi * 3 + j : 0; W[n * 4 + j] = o[j]; }
  }
  g.setAttribute('skinIndex', new THREE.BufferAttribute(I, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(W, 4)); g.userData.skin = 1;
}
// pose: [buka samping, pangkal, tengah, ujung] derajat; jempol: [buka, putar ke telapak, pangkal, tengah, ujung]
const POSES = {
  buka: { f: [[2, 4, 6, 4], [0, 4, 6, 4], [-1, 5, 7, 5], [-3, 6, 8, 5]], t: [0, 0, 0, 4, 6] },
  rileks: { f: [[4, 24, 34, 18], [1, 30, 40, 22], [-3, 35, 44, 24], [-8, 38, 46, 25]], t: [8, 22, 14, 16, 18] },
  kepal: { f: [[5, 82, 98, 52], [1, 84, 100, 54], [-4, 85, 100, 54], [-10, 86, 98, 52]], t: [26, 58, 30, 38, 42] },
  tunjuk: { f: [[4, 14, 20, 10], [1, 74, 92, 48], [-4, 78, 95, 50], [-10, 80, 94, 50]], t: [22, 50, 26, 30, 22] },
  cubit: { f: [[2, 52, 50, 24], [1, 40, 44, 24], [-3, 30, 38, 20], [-8, 22, 30, 16]], t: [20, 62, 20, 16, 14] }
};
class Hand extends THREE.Group {
  constructor(side, mat) {
    super(); const g = MDL.tangan.g.tanganR; skinWeights(g); this.side = side; const root = new THREE.Bone(), all = [root]; this.f = SKEL.map((f) => { let pa = root; return f.p.slice(0, 3).map((p, i) => { const b = new THREE.Bone(); if (i) b.position.set(0, 0, -f.len[i - 1]); else { b.position.copy(p); b.quaternion.copy(f.q); } pa.add(b); all.push(b); pa = b; return b; }); });
    this.m = new THREE.SkinnedMesh(g, mat); this.m.frustumCulled = false; this.m.add(root); this.m.updateMatrixWorld(true); this.m.bind(new THREE.Skeleton(all)); if (side === 'L') this.m.scale.x = -1; this.add(this.m); this.cur = null; this.pose('rileks');
  }
  set(P) { this.cur = P; const D = Math.PI / 180, q = new THREE.Quaternion(), e = new THREE.Euler(); P.f.forEach((a, i) => { this.f[i][0].quaternion.copy(SKEL[i].q).multiply(q.setFromEuler(e.set(-a[1] * D, a[0] * D * -1, 0, 'YXZ'))); this.f[i][1].rotation.set(-a[2] * D, 0, 0); this.f[i][2].rotation.set(-a[3] * D, 0, 0); }); const t = P.t; this.f[4][0].quaternion.copy(SKEL[4].q).premultiply(q.setFromAxisAngle(new THREE.Vector3(.15, .1, 1).normalize(), t[1] * D)).multiply(q.setFromEuler(e.set(-t[2] * D, -t[0] * D, 0, 'YXZ'))); this.f[4][1].rotation.set(-t[3] * D, 0, 0); this.f[4][2].rotation.set(-t[4] * D, 0, 0); return this; }
  pose(n) { return this.set(POSES[n]); }
  mix(A, B, k) { const l = (x, y) => x.map((v, i) => Array.isArray(v) ? l(v, y[i]) : v + (y[i] - v) * k); return this.set({ f: l(A.f, B.f), t: l(A.t, B.t) }); }
  tip(i, j = 2, k = .8) { return new THREE.Vector3(0, 0, -SKEL[i].len[j] * k).applyMatrix4(this.f[i][j].matrixWorld); }
  /* jempol mencari sendiri: ujungnya mendekati jari ke-n (menutup genggaman atau mencubit) tanpa menembus gagang */
  jempol(P, n, jarak, gap) {
    const root = this.m.children[0]; let best = [1e9, P.t]; for (let o = 24; o <= 96; o += 8) for (let c = 0; c <= 40; c += 8) for (let m = 0; m <= 48; m += 12) for (let q = 0; q <= 60; q += 12) {
      P.t = [6, o, c, m, q]; this.set(P); root.updateMatrixWorld(true); const T = this.tip(4), a = n === null ? this.tip(0, 0, .5) : this.tip(n, 2, .55), b = n === null ? a : this.tip(Math.max(0, n - 1), 2, .55); let e = Math.abs(Math.min(T.distanceTo(a), T.distanceTo(b)) - jarak) * 1.0 + (c + m * .6 + q * .5 + Math.abs(o - 55) * .35) * .00006;
      if (gap) { const g1 = gap(4, 1), g2 = gap(4, 2); e += Math.max(0, -.0008 - Math.min(g1, g2)) * 9 + Math.max(0, g2) * .8; } if (e < best[0]) best = [e, P.t]; } P.t = best[1]; this.set(P); return P;
  }
  pinch(jarak = .013, n = 0) { const P = JSON.parse(JSON.stringify(POSES.cubit)), par = this.m.parent, sx = this.m.scale.x; this.m.scale.x = 1; if (par) par.remove(this.m); this.m.updateMatrixWorld(true); this.jempol(P, n, jarak, null); this.m.scale.x = sx; if (par) par.add(this.m); return P; }
  grip({ r, p, a, trigger = false, thumb = 1 }) {             // p = titik pada sumbu gagang, a = arah sumbu, dalam ruang tangan kanan
    const P = { f: [[5, 0, 0, 0], [1, 0, 0, 0], [-4, 0, 0, 0], [-9, 0, 0, 0]], t: [10, 48, 0, 0, 0] }, C = V3(p), A = V3(a).normalize(), x = new THREE.Vector3(), y = new THREE.Vector3(), z = new THREE.Vector3(), M = this.m.parent, keep = this.m.matrixWorld.clone(); const root = this.m.children[0];
    const gap = (i, j) => { root.updateMatrixWorld(true); const b = this.f[i][j]; let m = 9; for (let k = 1; k <= 6; k++) { x.set(0, 0, -SKEL[i].len[j] * k / 6 * (j === 2 ? .82 : .96)).applyMatrix4(b.matrixWorld); z.copy(x).sub(C); y.copy(A).multiplyScalar(z.dot(A)); m = Math.min(m, z.sub(y).length() - r - TEBAL[i] * (1 - j * .1)); } return m; };
    const par = this.m.parent, sx = this.m.scale.x; this.m.scale.x = 1; if (par) par.remove(this.m); this.m.updateMatrixWorld(true);
    for (let i = 0; i < 4; i++) { if (trigger && i === 0) { P.f[0] = [6, 22, 38, 18]; continue; } for (let j = 0; j < 3; j++) { let q = 0; const max = BATAS[j]; while (q < max) { P.f[i][j + 1] = q; this.set(P); if (gap(i, j) < .0004) break; q += 2; } } P.f[i][3] = Math.max(P.f[i][3], Math.min(60, P.f[i][2] * .35)); }
    if (thumb) this.jempol(P, thumb === 2 ? null : 1, .0165, gap);
    this.set(P); this.m.scale.x = sx; if (par) par.add(this.m); return P;
  }
}
/*RANGKA*/
/* ---------- utilitas ---------- */
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const rr = (a, b) => a + (b - a) * rnd();
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };

function boxUV(g, s = 2) {                       // proyeksi kotak: kerapatan tekstur seragam
  if (g.index) g = g.toNonIndexed();
  const p = g.attributes.position, uv = new Float32Array(p.count * 2);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  for (let i = 0; i < p.count; i += 3) {
    a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2);
    n.copy(b).sub(a).cross(c.clone().sub(a));
    const x = Math.abs(n.x), y = Math.abs(n.y), z = Math.abs(n.z);
    [a, b, c].forEach((v, k) => {
      const [u, w] = x > y && x > z ? [v.z, v.y] : y > z ? [v.x, v.z] : [v.x, v.y];
      uv[(i + k) * 2] = u * s; uv[(i + k) * 2 + 1] = w * s;
    });
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

/* ---------- tekstur permukaan ---------- */
function surface(kind, name) {
  const N = name === 'ps1' ? 64 : 512, [c, x] = canvas(N, N);
  x.fillStyle = '#fff'; x.fillRect(0, 0, N, N);
  const wrap = (f) => { for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) { x.save(); x.translate(dx, dy); f(); x.restore(); } };
  if (name === 'ps1') {
    const d = x.getImageData(0, 0, N, N);
    for (let i = 0; i < d.data.length; i += 4) { const v = 206 + Math.floor(rnd() * 4) * 12 - (rnd() < .04 ? 34 : 0); d.data[i] = v; d.data[i + 1] = v - 6; d.data[i + 2] = v - 14; }
    x.putImageData(d, 0, 0);
    if (HQ) for (let i = 0; i < 7; i++) { const px = rr(0, 62) | 0, py = rr(0, 30) | 0; for (let k = 0, l = rr(12, 34) | 0; k < l; k++) { x.fillStyle = `rgba(58,30,14,${.42 * (1 - k / l)})`; x.fillRect(px, py + k, rnd() < .4 ? 2 : 1, 1); } }
    x.fillStyle = 'rgba(40,30,20,.16)'; for (let i = 0; i < 9; i++) x.fillRect(rr(0, 64) | 0, rr(0, 64) | 0, rr(2, 9) | 0, rr(1, 14) | 0);
  } else if (name === 'lukis') {
    for (let i = 0; i < 420; i++) {
      const px = rr(0, N), py = rr(0, N), l = rr(40, 150), w = rr(8, 34), a = rr(-.5, .5) + (kind === 'wood' ? 0 : i % 3 ? .4 : -.9);
      const t = rnd(), col = t < .4 ? `rgba(120,110,150,${rr(.04, .12)})` : t < .75 ? `rgba(255,246,214,${rr(.1, .24)})` : `rgba(168,150,118,${rr(.05, .13)})`;
      wrap(() => { x.translate(px, py); x.rotate(a); x.strokeStyle = col; x.lineWidth = w; x.lineCap = 'round'; x.beginPath(); x.moveTo(-l / 2, 0); x.quadraticCurveTo(0, w * .5, l / 2, 0); x.stroke(); });
    }
  } else if (name === 'real') {
    const d = x.getImageData(0, 0, N, N);
    for (let i = 0; i < d.data.length; i += 4) { const v = 226 + rnd() * 22; d.data[i] = d.data[i + 1] = v; d.data[i + 2] = v - 3; }
    x.putImageData(d, 0, 0);
    for (let i = 0; i < 46; i++) {               // noda
      const px = rr(0, N), py = rr(0, N), r = rr(20, 90), a = rr(.03, .13);
      wrap(() => { const g = x.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, `rgba(70,52,32,${a})`); g.addColorStop(1, 'rgba(70,52,32,0)'); x.fillStyle = g; x.fillRect(px - r, py - r, r * 2, r * 2); });
    }
    for (let i = 0; i < 90; i++) {               // goresan
      const px = rr(0, N), py = rr(0, N), a = rr(0, 6.28), l = rr(8, 70);
      wrap(() => { x.strokeStyle = rnd() < .5 ? 'rgba(255,255,255,.35)' : 'rgba(50,42,34,.22)'; x.lineWidth = rr(.5, 1.3); x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); });
    }
    for (let i = 0; i < 26; i++) {               // cat terkelupas
      const px = rr(0, N), py = rr(0, N), r = rr(1.5, 5.5);
      wrap(() => { x.fillStyle = 'rgba(66,54,44,.75)'; x.beginPath(); for (let k = 0; k < 8; k++) { const q = r * rr(.5, 1.3); x.lineTo(px + Math.cos(k * .785) * q, py + Math.sin(k * .785) * q); } x.fill(); });
    }
  } else {                                       // kit: guratan kuas cat hobi, sangat tipis
    for (let i = 0; i < 260; i++) {
      const px = rr(0, N), py = rr(0, N), l = rr(60, 220);
      wrap(() => { x.strokeStyle = rnd() < .5 ? 'rgba(255,255,255,.3)' : 'rgba(110,110,110,.045)'; x.lineWidth = rr(2, 7); x.beginPath(); x.moveTo(px, py); x.lineTo(px + l, py + rr(-4, 4)); x.stroke(); });
    }
  }
  if (kind === 'wood' && name !== 'ps1') for (let i = 0; i < 40; i++) { const y = rr(0, N); wrap(() => { x.strokeStyle = `rgba(60,28,10,${rr(.1, .35)})`; x.lineWidth = rr(1, 5); x.beginPath(); x.moveTo(0, y); x.bezierCurveTo(N * .3, y + 12, N * .7, y - 12, N, y); x.stroke(); }); }
  return tex(c, name, true);
}
function tex(c, name, rep) {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (name === 'ps1') { t.magFilter = THREE.NearestFilter; t.minFilter = HQ ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter; t.generateMipmaps = HQ; }
  return t;
}

/* ---------- muka instrumen & kertas ---------- */
const A0 = -Math.PI * .75, SW = Math.PI * 1.5;
const faceAngle = (f) => A0 + SW * f;            // 0..1, 0 rad = arah jam 12, searah jarum jam
function dial(name, o) {
  const st = STYLE.horor, N = name === 'ps1' ? (HQ ? 224 : 96) : 768, [c, x] = canvas(N, N);
  x.scale(N / 200, N / 200); x.translate(100, 100);
  const dark = o.dark, bg = dark ? '#1a2023' : '#f3ecd6', fg = dark ? '#f3ecd6' : '#1b2224';
  x.fillStyle = bg; x.fillRect(-100, -100, 200, 200);
  if (name === 'real') { const g = x.createRadialGradient(0, 0, 20, 0, 0, 100); g.addColorStop(0, 'rgba(150,110,50,0)'); g.addColorStop(1, 'rgba(110,76,30,.3)'); x.fillStyle = g; x.fillRect(-100, -100, 200, 200); }
  if (name === 'lukis') for (let i = 0; i < 40; i++) { x.strokeStyle = rnd() < .5 ? 'rgba(255,240,200,.16)' : 'rgba(70,60,110,.12)'; x.lineWidth = rr(6, 18); x.globalAlpha = dark ? .3 : .8; x.beginPath(); x.moveTo(rr(-90, 90), rr(-90, 90)); x.lineTo(rr(-90, 90), rr(-90, 90)); x.stroke(); }
  x.globalAlpha = 1; const lw = st.ink; x.lineCap = 'butt';
  const line = (a, r0, r1, w, col) => { x.strokeStyle = col || fg; x.lineWidth = w; x.beginPath(); x.moveTo(Math.sin(a) * r0, -Math.cos(a) * r0); x.lineTo(Math.sin(a) * r1, -Math.cos(a) * r1); x.stroke(); };
  const text = (s, a, r, px, col, w = 700) => { x.fillStyle = col || fg; x.font = `${w} ${px}px ${F}`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(s, Math.sin(a) * r, -Math.cos(a) * r); };
  if (o.clock) {
    for (let i = 0; i < 60; i++) if (i % 5 === 0) line(i * Math.PI / 30, 74, 90, 4.2 * lw); else if (st.tick) line(i * Math.PI / 30, 84, 90, 1.5);
    for (let i = 1; i < 13; i++) if (st.tick || i % 3 === 0) text(i, i * Math.PI / 6, 58, st.tick ? 22 : 34);
  } else {
    if (o.zones) for (const [a, b, col] of o.zones) { x.strokeStyle = col; x.lineWidth = 9; x.beginPath(); x.arc(0, 0, 85, faceAngle(a) - Math.PI / 2, faceAngle(b) - Math.PI / 2); x.stroke(); }
    const n = o.max / o.step;
    for (let i = 0; i <= n; i++) {
      line(faceAngle(i / n), 74, 91, 3.6 * lw);
      if (i % (o.every || 1) === 0) text(o.fmt ? o.fmt(i * o.step) : i * o.step, faceAngle(i / n), 57, (o.px || 24) * (st.tick ? 1 : 1.12));
      if (st.tick && i < n) for (let k = 1; k < 5; k++) line(faceAngle((i + k / 5) / n), 83, 91, 1.4);
    }
    if (o.stop && (HQ || name !== 'ps1')) {              // cincin dalam: jarak berhenti, naik kuadrat
      x.strokeStyle = '#d9482f'; x.lineWidth = 1.6 * lw; x.beginPath(); x.arc(0, 0, 42, faceAngle(0) - Math.PI / 2, faceAngle(1) - Math.PI / 2); x.stroke();
      for (const v of st.tick ? [40, 60, 80, 100] : [40, 80]) { line(faceAngle(v / o.max), 38, 45, 2.6 * lw, '#d9482f'); text(v * v / 10, faceAngle(v / o.max), 29, HQ ? 19 : st.tick ? 12 : 15, HQ ? '#ff7a55' : '#e2583c'); }
    }
    text(o.unit, Math.PI, o.stop ? 60 : 50, o.stop ? 15 : 20, null, 600);
    if (o.stop && st.tick) text('merah = meter untuk berhenti', Math.PI, 76, 8.6, '#e2583c', 600);
    if (o.title) text(o.title, Math.PI, 72, 17, dark ? '#e9bd55' : '#a8321f');
  }
  return tex(c, name);
}
const JADWAL = [['Kedungrejo', '07.12', ''], ['Wanasari', '07.31', 'spr 2'], ['Tegalombo', '07.48', ''], ['Banyuurip', '08.05', 'spr 2'], ['Karangjati', '08.27', '']];
function paper(name, day) {
  const k = name === 'ps1' ? (HQ ? .8 : .22) : 1.5, [c, x] = canvas(400 * k | 0, 540 * k | 0); x.scale(k, k);
  x.fillStyle = '#f1e7ca'; x.fillRect(0, 0, 400, 540);
  x.fillStyle = '#23423a'; x.fillRect(0, 0, 400, 86);
  x.fillStyle = '#f1e7ca'; x.font = `700 50px ${F}`; x.textBaseline = 'middle'; x.fillText('JADWAL', 24, 46, 180);
  x.textAlign = 'right'; x.fillText('HARI ' + day, 376, 46, 150); x.textAlign = 'left';
  if (HQ) JADWAL.slice(1, 4).forEach(([s, t, sp], i) => {
    const y = 142 + i * 108; x.fillStyle = '#1d2524'; x.font = `700 52px ${F}`; x.fillText(s, 20, y, 210); x.font = `700 68px ${F}`; x.fillText(t.replace(/^0(\d)/, (_, h) => +h + 12), 238, y + 4, 145); x.fillStyle = '#b5311e'; x.font = `700 38px ${F}`; x.fillText(sp, 20, y + 42);
    x.fillStyle = 'rgba(30,40,38,.4)'; x.fillRect(20, y + 62, 360, 3);
  }); else JADWAL.forEach(([s, t, sp], i) => {
    const y = 134 + i * 66; x.fillStyle = '#1d2524'; x.font = `600 38px ${F}`; x.fillText(s, 24, y, 176);
    x.font = `700 40px ${F}`; x.fillText(t, 212, y, 86); x.fillStyle = '#b5311e'; x.font = `600 34px ${F}`; x.fillText(sp, 310, y, 74);
    x.strokeStyle = 'rgba(30,40,38,.35)'; x.lineWidth = 2; x.beginPath(); x.moveTo(20, y + 32); x.lineTo(380, y + 32); x.stroke();
  });
  x.fillStyle = '#a92a19'; x.font = `44px ${HAND}`; x.save(); x.translate(26, 492); x.rotate(-.04); x.fillText(day > 1 ? 'dia masih di sana.' : 'api jangan mati.', 0, 0, 345); x.restore();
  if (name === 'real') { x.fillStyle = 'rgba(120,80,30,.14)'; x.beginPath(); x.arc(320, 440, 62, 0, 7); x.arc(320, 440, 53, 0, 7, true); x.fill(); }
  return tex(c, name);
}
function note(name, lines, col) {
  const k = name === 'ps1' ? (HQ ? .7 : .25) : 1.2, [c, x] = canvas(200 * k | 0, 200 * k | 0); x.scale(k, k);
  x.fillStyle = col; x.fillRect(0, 0, 200, 200); x.fillStyle = 'rgba(0,0,0,.07)'; x.fillRect(0, 0, 200, 34);
  x.fillStyle = '#26304a'; lines.forEach((l, i) => { x.font = `62px ${HAND}`; x.fillText(l, 12, 66 + i * 56, 180); });
  return tex(c, name);
}
function plate(name, s, w, h, bg, fg, px) {
  const k = name === 'ps1' ? (HQ ? 1 : .4) : 2, [c, x] = canvas(w * k | 0, h * k | 0); x.scale(k, k);
  x.fillStyle = bg; x.fillRect(0, 0, w, h); x.fillStyle = fg; x.font = `700 ${px}px ${F}`; x.textAlign = 'center'; x.textBaseline = 'middle';
  s.forEach((t, i) => x.fillText(t, w * (i + .5) / s.length, h * .54, w / s.length * .84)); return tex(c, name);
}

/* ---------- langit ---------- */
function sky(name) {
  const W = name === 'ps1' ? 256 : 2048, H = W / 2, [c, x] = canvas(W, H); x.scale(W / 2048, W / 2048);
  const g = x.createLinearGradient(0, 330, 0, 520);
  const cs = { toon: ['#3fa3d8', '#bfe8ea'], poly: ['#6fb7d6', '#f6e3bd'], lukis: ['#4d8fc0', '#f7dcae'], ps1: HQ ? ['#04070c', '#111c24'] : ['#6d93ac', '#d7cfb4'], kit: ['#5aa9d2', '#f3e8cc'], real: ['#5e93c4', '#e9e4d6'] }[name];
  g.addColorStop(0, cs[0]); g.addColorStop(1, cs[1]); x.fillStyle = g; x.fillRect(0, 0, 2048, 1024);
  for (let i = 0; i < (name === 'poly' || HQ ? 0 : 26); i++) {
    const cx = rr(0, 2048), cy = rr(300, 470), s = rr(.4, 1.15) * (1.2 - (cy - 300) / 260) * (name === 'toon' ? .42 : .7);
    if (name === 'toon') {
      for (const [col, dy] of [['#9fd0dc', 9], ['#ffffff', 0]]) { x.fillStyle = col; x.beginPath(); for (let k = 0; k < 6; k++) { const px = cx + (k - 2.5) * 34 * s, r = (k % 5 ? 36 : 20) * s * (1 + .25 * Math.sin(k * 2.1)); x.moveTo(px + r, cy + dy); x.arc(px, cy + dy, r, 0, 7); } x.fill(); }
    } else if (name === 'kit' || name === 'lukis') {
      for (let k = 0; k < 46; k++) { x.strokeStyle = `rgba(255,${k % 3 ? 252 : 226},${k % 3 ? 240 : 196},${rr(.12, .4)})`; x.lineWidth = rr(6, 22) * s; x.lineCap = 'round'; const px = cx + rr(-110, 110) * s, py = cy + rr(-26, 18) * s; x.beginPath(); x.moveTo(px, py); x.lineTo(px + rr(16, 60) * s, py + rr(-6, 6)); x.stroke(); }
    } else for (let k = 0; k < 60; k++) { const r = rr(10, 48) * s, px = cx + rr(-130, 130) * s, py = cy + rr(-20, 14) * s; const q = x.createRadialGradient(px, py, 0, px, py, r); q.addColorStop(0, 'rgba(255,252,244,.13)'); q.addColorStop(1, 'rgba(255,252,244,0)'); x.fillStyle = q; x.fillRect(px - r, py - r, 2 * r, 2 * r); }
  }
  return tex(c, name);
}

/* ================================================================== */
export function build(name) {
  seed = 7;
  HQ = name === 'horor'; const horror = HQ, st = STYLE[name]; if (horror) name = 'ps1';
  const scene = new THREE.Scene(), cab = new THREE.Group(), out = new THREE.Group();
  scene.add(cab, out);
  const grad = (() => { const t = new THREE.DataTexture(new Uint8Array([105, 105, 190, 255]), 4, 1, THREE.RedFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
  const snap = { value: new THREE.Vector2(160, 120) };
  const T = {}; const T_ = (k) => T[k] ??= surface(k, name);

  /* ---------- pabrik material ---------- */
  const cache = {};
  function patch(m) {
    if (name === 'ps1') m.onBeforeCompile = (s) => {
      s.uniforms.uSnap = snap; s.vertexShader = 'uniform vec2 uSnap;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
        { vec4 q = gl_Position; q.xyz /= q.w; q.xy = floor(q.xy * uSnap + .5) / uSnap; q.xyz *= q.w; gl_Position = q; }`);
    };
    return m;
  }
  function make(o) {                              // o: color, r, m, map, e(missive), clear, tk
    const base = { color: o.color ?? '#fff', map: o.map || null }; if (horror && o.e && o.map) o.e = Math.min(.62, o.e * 2.4);
    if (o.e) { base.emissive = new THREE.Color(o.map ? '#fff' : o.color); base.emissiveIntensity = o.e; if (o.map) { base.emissiveMap = o.map; if (horror) base.emissive.set('#ffd39a'); } }
    if (name === 'toon') return new THREE.MeshToonMaterial({ ...base, gradientMap: grad });
    if (name === 'poly' || name === 'ps1') return patch(new THREE.MeshLambertMaterial({ ...base, flatShading: true }));
    if (name === 'lukis') return new THREE.MeshStandardMaterial({ ...base, roughness: 1, metalness: 0 });
    const tk = o.tk && T_(o.tk);
    if (name === 'kit') return new THREE.MeshPhysicalMaterial({ ...base, roughness: o.map && !tk ? .6 : .42, metalness: 0, clearcoat: o.clear ?? .45, clearcoatRoughness: .32, bumpMap: tk || null, bumpScale: .18 });
    return new THREE.MeshPhysicalMaterial({ ...base, roughness: o.r ?? .6, metalness: o.m ?? 0, clearcoat: o.clear ?? 0, clearcoatRoughness: .25, roughnessMap: tk || null, bumpMap: tk || null, bumpScale: .35 });
  }
  const R = { wall: [.55, 0], ceil: [.7, 0], desk: [.62, 0], panel: [.5, .1], rubber: [.88, 0], steel: [.36, .95], dark: [.55, .5], brass: [.34, 1], red: [.38, 0], wood: [.5, 0], black: [.42, 0], floor: [.9, 0], cream: [.6, 0], green: [.4, 0], amber: [.4, 0], white: [.5, 0], coal: [.8, 0], gagang: [.6, 0], copper: [.4, 0] };
  const M = (k) => cache[k] ??= (() => {
    let col = PAL[k]; const c = new THREE.Color(col), h = {}; c.getHSL(h);
    if (name === 'toon') c.setHSL(h.h, Math.min(1, h.s * 1.35), Math.min(.92, h.l * 1.1 + .02));
    if (name === 'kit') c.setHSL(h.h, Math.min(1, h.s * 1.2), Math.min(.9, h.l * 1.04 + .015));
    if (name === 'poly') c.setHSL(h.h, Math.min(1, h.s * 1.1), Math.min(.92, h.l * 1.12 + .03));
    if (name === 'ps1') c.setHSL(h.h, h.s * (horror ? .7 : .85), h.l * (horror ? .8 : .98));
    if (name === 'lukis') c.setHSL(h.h, Math.min(1, h.s * 1.25), Math.min(.9, h.l * 1.1 + .02));
    const tk = k === 'wood' ? 'wood' : 'paint', [r, m] = R[k];
    return make({ color: c, r, m, tk, map: name === 'toon' || name === 'poly' ? null : T_(tk) });
  })();
  const glassM = new THREE.MeshPhysicalMaterial({ color: '#dff', transparent: true, opacity: name === 'real' ? .1 : .07, roughness: .04, metalness: 0, depthWrite: false, envMapIntensity: name === 'real' ? 2.4 : 1.4, specularIntensity: 1 });
  const smear = (() => { const [c, x] = canvas(512, 256); for (let i = 0; i < 5; i++) { x.save(); x.translate(rr(40, 480), 128); x.rotate(.35); x.fillStyle = `rgba(255,250,235,${rr(.015, .05)})`; x.fillRect(-rr(10, 40), -300, rr(30, 110), 600); x.restore(); } for (let i = 0; i < 260; i++) { x.fillStyle = `rgba(240,225,190,${rr(.03, .16)})`; x.beginPath(); x.arc(rr(0, 512), 256 - Math.pow(rnd(), 2) * 256, rr(.4, 1.5), 0, 7); x.fill(); } return new THREE.MeshBasicMaterial({ map: tex(c, name), transparent: true, depthWrite: false }); })();
  const useGlass = name === 'real' || name === 'kit';

  /* ---------- pabrik geometri ---------- */
  const add = (g, m, p, x = 0, y = 0, z = 0) => {
    if (name === 'poly' && !g.userData.keep) g = jitter(g);
    const o = new THREE.Mesh(g, typeof m === 'string' ? M(m) : m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; (p || cab).add(o); return o;
  };
  const jm = {};
  function jitter(g) {                            // low poly: tiap bidang sedikit beda terang
    if (g.index) g = g.toNonIndexed(); g.computeVertexNormals(); return g;
  }
  const B = (w, h, d, r = .012) => boxUV(st.rs ? new RoundedBoxGeometry(w, h, d, st.rs, Math.min(r * st.bev, Math.min(w, h, d) * .48)) : new THREE.BoxGeometry(w, h, d, Math.ceil(w / .5), Math.ceil(h / .5), Math.ceil(d / .5)));
  function C(r, h, b = .006, r2 = r, seg = st.seg) { // silinder berdiri dari y=0, tepi tumpul
    if (st.flat && !st.rs) { const g = new THREE.CylinderGeometry(r2, r, h, seg); g.translate(0, h / 2, 0); return boxUV(g); }
    b = Math.min(b * st.bev, r * .45, r2 * .45, h * .45); const n = st.flat ? 1 : 4, e = b * .04, p = [[0, 0], [r - b - e, 0]];
    for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; p.push([r - b + Math.sin(a) * b, b - Math.cos(a) * b]); }
    p.push([r, b + e], [r2, h - b - e]);
    for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; p.push([r2 - b + Math.cos(a) * b, h - b + Math.sin(a) * b]); }
    p.push([r2 - b - e, h], [0, h]);
    return boxUV(new THREE.LatheGeometry(p.map(([a, c]) => new THREE.Vector2(Math.max(a, 0), c)), seg));
  }
  const ball = (r) => boxUV(st.flat ? new THREE.IcosahedronGeometry(r, 1) : new THREE.SphereGeometry(r, st.seg, st.seg / 2 | 0));
  const tube = (pts, r, n = 60) => boxUV(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), st.flat ? Math.min(n, 48) : n, r, st.flat ? 5 : 12));
  const rrect = (P, x, y, w, h, r) => { P.moveTo(x + r, y); P.lineTo(x + w - r, y); P.quadraticCurveTo(x + w, y, x + w, y + r); P.lineTo(x + w, y + h - r); P.quadraticCurveTo(x + w, y + h, x + w - r, y + h); P.lineTo(x + r, y + h); P.quadraticCurveTo(x, y + h, x, y + h - r); P.lineTo(x, y + r); P.quadraticCurveTo(x, y, x + r, y); return P; };
  const cr = name === 'ps1' ? .02 : .06;
  const ext = (s, d, bv) => boxUV(new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: !!(bv && st.bev), bevelThickness: bv * st.bev, bevelSize: bv * st.bev, bevelOffset: -bv * st.bev, bevelSegments: st.rs || 1, curveSegments: st.flat ? 2 : 8 }));

  /* ---------- cangkang kabin: satu mesh dari Blender, kotoran dan bayangannya dipanggang ---------- */
  const ZF = -1.18, shell = new THREE.Mesh(MDL.kabin.g.kabin, patch(new THREE.MeshLambertMaterial({ map: MDL.kabin.t, side: THREE.DoubleSide }))); cab.add(shell);
  /* ---------- belakang: boiler, tungku, batu bara ---------- */
  const bk = new THREE.Group(); bk.rotation.y = Math.PI; bk.position.z = .4; cab.add(bk);
  const BX = 0, BY = 1.12, BZ = -.74, FY = .92;
  { const b = add(C(.62, .4, .03, .62, 18), 'dark', bk, BX, BY, BZ - .4); b.rotation.x = Math.PI / 2; }
  for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283, r = add(C(.017, .014, .004, .012, 5), 'steel', bk, Math.cos(a) * .555, BY + Math.sin(a) * .555, BZ - .004); r.rotation.x = Math.PI / 2; }
  add(B(1.1, .6, .3), 'dark', bk, 0, .3, BZ - .17);
  { const q = new THREE.Shape(); q.absarc(0, 0, .3, 0, 6.2832); const h = new THREE.Path(); h.absarc(0, 0, .215, 0, 6.2832, true); q.holes.push(h); add(boxUV(new THREE.ExtrudeGeometry(q, { depth: .04, bevelEnabled: false, curveSegments: 7 })), 'steel', bk, 0, FY, BZ); }
  const [fc, fx] = canvas(48, 48), ft = tex(fc, name), fireM = new THREE.MeshBasicMaterial({ map: ft, fog: false }); let ftick = -1;
  { const f = new THREE.Mesh(new THREE.CircleGeometry(.22, 14), fireM); f.position.set(0, FY, BZ + .006); bk.add(f); }
  function fire(t, F) {
    const k = Math.floor(t * 9); if (k === ftick) return; ftick = k; fx.fillStyle = F > .12 ? '#5a1405' : '#1a0805'; fx.fillRect(0, 0, 48, 48);
    for (let x = 0; x < 48; x += 2) { const n = Math.sin(x * .45 + k * .9) * .5 + Math.sin(x * .21 - k * .6) * .5, h = (13 + n * 9 + Math.random() * 4) * (.35 + F * 1.25); [['#c23a0a', 1], ['#f08a1c', .68], ['#ffe08a', .34]].forEach(([c, q]) => { fx.fillStyle = c; fx.fillRect(x, 44 - h * q, 2, h * q); }); }
    for (let i = 0; i < 16; i++) { fx.fillStyle = i % 3 ? '#1b0d09' : '#e0571a'; fx.fillRect((i * 13) % 46, 41 + (i * 7) % 6, 5, 3); } ft.needsUpdate = true;
  }
  const doors = [-1, 1].map((d) => { const g = new THREE.Group(); g.position.set(d * .26, FY, BZ + .052); bk.add(g); const q = new THREE.Shape(); q.absarc(0, 0, .235, d < 0 ? Math.PI / 2 : -Math.PI / 2, d < 0 ? Math.PI * 1.5 : Math.PI / 2); add(boxUV(new THREE.ExtrudeGeometry(q, { depth: .028, bevelEnabled: false, curveSegments: 6 })), 'dark', g, -d * .253, 0, 0); add(B(.05, .3, .04), 'steel', g, 0, 0, .012); add(B(.03, .1, .03), 'brass', g, -d * .225, 0, .045); return g; });
  const lump = (r, k) => { const g = new THREE.IcosahedronGeometry(r, 0), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const q = 1 + .28 * Math.sin(p.getX(i) * 90 + p.getY(i) * 70 + p.getZ(i) * 110 + k); p.setXYZ(i, p.getX(i) * q, p.getY(i) * q, p.getZ(i) * q); } return boxUV(g); };
  add(B(.95, .3, .05), 'wood', bk, 0, .2, .2); for (const x of [-.48, .48]) add(B(.05, .3, .56), 'wood', bk, x, .2, -.06);
  const heap = []; for (let i = 0; i < 64; i++) { const a = rr(0, 6.28), d = Math.sqrt(rnd()); const c = add(lump(rr(.045, .085), i), 'coal', bk, Math.cos(a) * d * .4, .1 + (1.05 - d) * .36 * rr(.6, 1), -.06 + Math.sin(a) * d * .23); c.rotation.set(rr(0, 6), rr(0, 6), 0); heap.push(c); } heap.sort((a, b) => a.position.y - b.position.y);
  const sho = new THREE.Group(); bk.add(sho);
  { const w = add(C(.0142, .62, .003, .0142, 10), 'gagang', sho, 0, 0, .13); w.rotation.x = Math.PI / 2; const h = add(C(.0142, .15, .004, .0142, 10), 'gagang', sho, -.075, 0, .76); h.rotation.z = -Math.PI / 2; const f = add(C(.021, .09, .004, .017, 10), 'steel', sho, 0, 0, .1); f.rotation.x = Math.PI / 2; add(C(.019, .035, .004, .019, 10), 'steel', sho, 0, 0, .725).rotation.x = Math.PI / 2; add(B(.21, .012, .24), 'steel', sho, 0, -.012, 0); for (const x of [-.105, .105]) add(B(.012, .05, .24), 'steel', sho, x, .012, 0); add(B(.21, .05, .012), 'steel', sho, 0, .012, .12); }
  const load = new THREE.Group(); sho.add(load); for (let i = 0; i < 8; i++) add(lump(.04, i * 3), 'coal', load, rr(-.07, .07), rr(.015, .06), rr(-.08, .07));
  add(tube([[-.42, 1.6, BZ], [-.6, 1.95, -.8], [-.86, 2.02, -.7], [-.98, 1.9, -.6]], .02, 20), 'copper', bk); add(tube([[.42, 1.6, BZ], [.62, 1.95, -.8], [.86, 2.0, -.7], [.97, 1.2, -.6], [.98, .2, -.6]], .02, 24), 'copper', bk);
  { const v = add(boxUV(new THREE.TorusGeometry(.09, .012, 5, 12)), 'red', bk, .0, 1.55, BZ + .06); add(C(.012, .06), 'brass', bk, 0, 1.55, BZ).rotation.x = Math.PI / 2; for (const a of [0, 1.05, 2.1]) add(B(.17, .012, .012), 'red', bk, 0, 1.55, BZ + .06).rotation.z = a; }
  add(B(.05, .3, .03), 'brass', bk, -.36, 1.38, BZ + .01); const water = add(new THREE.BoxGeometry(.024, .13, .012), make({ color: '#8fc6d8', e: .35 }), bk, -.36, 1.33, BZ + .028);

  /* ---------- depan: papan instrumen ---------- */
  const pn = new THREE.Group(); pn.position.set(.06, 1.088, -.965); pn.rotation.x = -.441; pn.scale.setScalar(.93); cab.add(pn);
  const needles = {};
  function gauge(x, y, r, o) {
    const g = new THREE.Group(); g.position.set(x, y, 0); pn.add(g);
    const t = r * .13 * Math.sqrt(st.fat), d = .02 * st.fat, prof = [[r - .002, .002], [r - .002, d * .7], [r + t * .3, d], [r + t * .7, d], [r + t, d * .6], [r + t, 0]];
    const ring = add(boxUV(new THREE.LatheGeometry((st.flat ? [prof[0], prof[1], prof[3], prof[5]] : new THREE.SplineCurve(prof.map((p) => new THREE.Vector2(...p))).getPoints(18).map((p) => [p.x, p.y])).map((p) => new THREE.Vector2(...p)).reverse(), Math.max(st.seg, st.flat ? 14 : 0))), o.ring || 'steel', g);
    ring.rotation.x = Math.PI / 2; ring.material.side = THREE.DoubleSide;
    const fg = new THREE.CircleGeometry(r, st.flat ? 14 : 48); fg.userData.keep = 1;
    const f = add(fg, make({ map: dial(name, o), e: name === 'real' ? .1 : .22, r: .7 }), g, 0, 0, .004); f.castShadow = false;
    const mk = (len, w, col, z, tail = .22) => {
      const s = new THREE.Shape(); s.moveTo(-w, -len * tail); s.lineTo(w, -len * tail); s.lineTo(w * .55, len * .86); s.lineTo(0, len); s.lineTo(-w * .55, len * .86);
      const n = add(new THREE.ExtrudeGeometry(s, { depth: .0022, bevelEnabled: false }), make({ color: PAL[col] || col, r: .5, e: .12 }), g, 0, 0, z); n.receiveShadow = false; return n;
    };
    const hub = add(C(r * .1, .008 * st.fat, .003), o.dark ? 'steel' : 'black', g, 0, 0, .009); hub.rotation.x = Math.PI / 2;
    if (useGlass) { const gl = add(new THREE.CircleGeometry(r, 40), glassM, g, 0, 0, d * .72); gl.layers.set(1); gl.castShadow = false; }
    return mk;
  }
  { const mk = gauge(-.2, .03, .094, { max: 12, step: 2, unit: 'bar', title: 'UAP', px: 34, ring: 'copper', zones: [[0, .5, '#c5321f'], [.58, .9, '#2f7d4e']] }); needles.p = mk(.074, .005, 'black', .008); }
  { const mk = gauge(.055, .02, .112, { dark: 1, max: 80, step: 10, every: 2, unit: 'km/jam', px: 30, stop: 1, ring: 'brass' }); needles.v = mk(.092, .006, '#ff7a2e', .008); }
  const flat = (w, h, t, p, x, y, z, e = .12) => { const g = new THREE.PlaneGeometry(w, h); g.userData.keep = 1; const o = add(g, make({ map: t, e, r: .8, clear: .1 }), p, x, y, z); o.castShadow = false; return o; };
  // penghitung jarak: satu-satunya state permainan
  const [oc, ox] = canvas(name === 'ps1' ? (horror ? 160 : 64) : 320, name === 'ps1' ? (horror ? 45 : 18) : 90), ot = tex(oc, name); let last = '';
  function odo(m) {
    const s = String(Math.max(0, Math.round(m))).padStart(4, '0'); if (s === last) return; last = s; const W = oc.width, H = oc.height, w = W / 5;
    [...s].forEach((ch, i) => { const L = m < 320; ox.fillStyle = L ? '#c5321f' : '#15191a'; ox.fillRect(i * w, 0, w - W * .008, H); ox.fillStyle = '#f6efda'; ox.font = `700 ${H * .92}px ${F}`; ox.textAlign = 'center'; ox.textBaseline = 'middle'; ox.fillText(ch, (i + .48) * w, H * .55); });
    ox.fillStyle = '#c4923c'; ox.fillRect(4 * w, 0, w, H); ox.fillStyle = '#15191a'; ox.font = `700 ${H * .62}px ${F}`; ox.fillText('m', 4.5 * w, H * .55); ot.needsUpdate = true;
  }
  add(B(.28, .085, .016), 'brass', pn, .345, .042, .004); flat(.26, .073, ot, pn, .345, .042, .0135, .4); flat(.26, .034, plate(name, ['STASIUN BERIKUT'], 260, 34, '#28312f', '#efe6cd', 27), pn, .345, .112, .003, .4);
  /* rem: tuas sungguhan di meja */
  const brk = new THREE.Group(); brk.position.set(.5, .925, -.8); cab.add(brk); add(C(.075, .03), 'dark', brk); add(C(.05, .08, .01, .042), 'brass', brk, 0, .025, 0); add(C(.028, .04), 'steel', brk, 0, .102, 0);
  const bh = new THREE.Group(); bh.position.y = .125; brk.add(bh); add(B(.2, .026, .036), 'brass', bh, -.08, 0, 0); add(C(.026, .085, .01, .03), 'red', bh, -.17, .004, 0);
  /* penguat suara dengan layar gelombang */
  const amp = new THREE.Group(); amp.position.set(-.53, .925, -.93); amp.rotation.y = .16; cab.add(amp); add(B(.36, .19, .17), 'wood', amp, 0, .1, 0); add(B(.39, .022, .20), 'wood', amp, 0, .2, 0); add(B(.39, .022, .20), 'wood', amp, 0, .011, 0); for (const x of [-.172, .172]) add(B(.012, .17, .012), 'brass', amp, x, .1, .086);
  { const lt2 = (P, m, seg = 16) => add(boxUV(new THREE.LatheGeometry(P.map(([a, b]) => new THREE.Vector2(a, b)), seg)), m, amp), q = lt2([[.012, 0], [.018, .06], [.034, .13], [.066, .19], [.112, .225], [.122, .228]], 'brass'); q.material = q.material.clone(); q.material.side = THREE.DoubleSide; q.position.set(-.085, .30, -.02); q.rotation.set(-1.02, .35, 0, 'YXZ'); add(tube([[.06, .20, -.02], [.05, .26, -.02], [0, .30, 0], [-.085, .30, -.02]], .012, 16), 'brass', amp); add(C(.03, .012), 'brass', amp, .06, .21, -.02); }
  const [sc, sx] = canvas(96, 48), stx = tex(sc, name); add(B(.2, .115, .012), 'steel', amp, -.06, .115, .086); flat(.18, .095, stx, amp, -.06, .115, .0935, .5);
  const kn = [.105, .035].map((y, i) => { const k = add(C(.028, .025, .004, .024, 9), i ? 'red' : 'cream', amp, .115, .045 + y, .085); k.rotation.x = Math.PI / 2; return k; });
  const led = make({ color: '#7a5a28', e: 1 }); add(B(.022, .022, .01), led, amp, .03, .035, .086);
  function scope(t, S) {
    sx.fillStyle = S.listrik === false ? '#5a4c36' : '#cdbb8c'; sx.fillRect(0, 0, 96, 48); sx.fillStyle = 'rgba(90,60,26,.35)'; for (let k = (t * 9 | 0) % 12; k < 96; k += 12) sx.fillRect(95 - k, 0, 1, 48); if (S.listrik === false) { stx.needsUpdate = true; return; } const w = (f, a, c, ph) => { sx.fillStyle = c; for (let x = 0; x < 96; x++) sx.fillRect(x, 24 + Math.sin(x * (.08 + f * .0042) + ph) * a | 0, 1, 2); };
    if (S.fly?.on) w(S.fly.f, 15, '#a3231a', t * 6); if (S.spk) w(S.freq, 2 + S.vol * .13, '#1f4a63', t * 6); else { sx.fillStyle = '#a3231a'; sx.font = `700 22px ${F}`; sx.textAlign = 'center'; sx.fillText(tr('RUSAK'), 48, 31); } if (S.spare) { sx.font = `700 15px ${F}`; sx.textAlign = 'right'; sx.fillStyle = '#4a2716'; sx.fillText('+' + S.spare, 93, 14); } stx.needsUpdate = true;
  }
  // bingkai kuningan berpaku di atas karet jendela: jendela depan dan dua samping
  { const bk3 = (w, h, r) => { const s = rrect(new THREE.Shape(), -w / 2, -h / 2, w, h, r), i = rrect(new THREE.Path(), -w / 2 + .030, -h / 2 + .030, w - .06, h - .06, r - .02); s.holes.push(i); return boxUV(new THREE.ExtrudeGeometry(s, { depth: .012, bevelEnabled: false, curveSegments: 5 })); }, pasang2 = (w, h, r, x, y, z, ry) => { const q = new THREE.Group(); q.position.set(x, y, z); q.rotation.y = ry; cab.add(q); add(bk3(w, h, r), 'brass', q); const n = 2 * Math.round((w + h) / .13), pts = rrect(new THREE.Path(), -w / 2 + .015, -h / 2 + .015, w - .03, h - .03, r - .01).getSpacedPoints(n); for (const p of pts) add(C(.0075, .006, .002, .005, 6), 'copper', q, p.x, p.y, .012).rotation.x = Math.PI / 2; };
    pasang2(1.475, .855, .15, 0, 1.69, ZF + .056, 0); pasang2(.85, .59, .16, 1.04 - .046, 1.65, -.48, -Math.PI / 2); pasang2(.85, .59, .16, -1.04 + .046, 1.65, -.48, Math.PI / 2); }
  // lampu minyak, tali peluit
  const oil = new THREE.Group(); oil.position.set(-.76, 2.14, -1.0); cab.add(oil); add(C(.004, .16, .001, .004, 4), 'steel', oil, 0, -.16, 0); add(C(.05, .03), 'brass', oil, 0, -.36, 0); add(C(.045, .025), 'brass', oil, 0, -.19, 0); for (let i = 0; i < 4; i++) add(C(.004, .15, .001, .004, 4), 'brass', oil, Math.cos(i * 1.571 + .78) * .042, -.34, Math.sin(i * 1.571 + .78) * .042); const wick = add(C(.024, .1, .004, .012, 6), new THREE.MeshBasicMaterial({ color: '#ffc877', fog: false }), oil, 0, -.33, 0);
  { // jimat di jendela, catatan, pengukur air, sakelar: barang kecil yang mengisi sudut kosong
    const jm = new THREE.Group(); jm.name = 'jimat'; jm.position.set(.5, 2.12, -1.08); cab.add(jm); add(C(.0025, .2, .001, .0025, 4), 'cream', jm, 0, -.2, 0); add(B(.05, .066, .016, .006), 'red', jm, 0, -.235, 0); add(B(.03, .034, .018, .003), 'cream', jm, 0, -.232, .001); for (const x of [-.012, .012]) add(C(.004, .05, .001, .002, 4), 'amber', jm, x, -.315, 0);
    flat(.088, .088, note(name, ['lihat', 'REL!'], '#e8c14e'), cab, -.735, 1.955, ZF + .062, .1).rotation.z = .08; flat(.078, .078, note(name, ['jangan', 'nabrak'], '#cf8f7c'), cab, .745, 1.94, ZF + .062, .1).rotation.z = -.1;
    const pp = flat(.135, .18, paper(name, 3), cab, 1.02, 1.64, -1.0, .1); pp.rotation.y = -Math.PI / 2; pp.rotation.x = .02; const p2 = flat(.135, .135, note(name, ['penjual', 'itu orang', 'kan?'], '#c9c2a0'), cab, -1.02, 1.66, -1.0, .1); p2.rotation.y = Math.PI / 2;
    const g = gauge(.6, .055, .054, { max: 4, step: 1, unit: '', title: 'AIR', px: 40, ring: 'brass' }); needles.w = g(.04, .004, 'black', .006);
    for (let i = 0; i < 3; i++) { const l = add(ball(.0105), make({ color: ['#f0a324', '#c5321f', '#2f7d4e'][i], e: i === 1 ? .1 : .9 }), pn, .555 + i * .042, -.045, .006); l.scale.z = .7; } for (let i = 0; i < 9; i++) { const x = -.27 + i * .042, b = add(C(.0085, .008, .002), 'steel', pn, x, -.128, 0); b.rotation.x = Math.PI / 2; const h = add(C(.0032, .024, .001, .0045), i % 4 === 1 ? 'red' : 'cream', pn, x, -.128, .004); h.rotation.x = Math.PI / 2 + (i % 3 ? .42 : -.42); }
    flat(.13, .024, plate(name, ['BUKA', 'TUTUP'], 130, 24, '#a87c34', '#1b1e1e', 18), pn, .6, -.105, .003, .3);
  }
  /* kaca: retakan digambar ulang sesuai kesehatannya */
  const [kc, kx] = canvas(272, 148), kt = tex(kc, name), kaca = new THREE.Mesh(new THREE.PlaneGeometry(1.36, .74), new THREE.MeshBasicMaterial({ map: kt, transparent: true, depthWrite: false, fog: false, color: '#b9c4c4' })); kaca.position.set(0, 1.69, ZF - .025); cab.add(kaca); let kl = -1;
  function crack(h, dr) {
    const lv = h <= 0 ? 11 : Math.floor((100 - h) / 10); const kunciK = lv + (dr ? 100 : 0); if (kunciK === kl) return; kl = kunciK; kx.clearRect(0, 0, 272, 148); let q = 91; const r = () => (q = (q * 16807) % 2147483647) / 2147483647;
    if (lv > 10) { kx.strokeStyle = 'rgba(230,240,240,.9)'; for (let i = 0; i < 60; i++) { const a = r() * 6.28, x = 136 + Math.cos(a) * 190, y = 74 + Math.sin(a) * 110, l = 20 + r() * 40; kx.fillStyle = 'rgba(200,214,214,.4)'; kx.beginPath(); kx.moveTo(x, y); kx.lineTo(x - Math.cos(a) * l * 2, y - Math.sin(a) * l); kx.lineTo(x + r() * 30, y + r() * 26); kx.fill(); } }
    else for (let i = 0; i < lv * 5; i++) { let x = 130 + (r() - .5) * 130, y = 74 + (r() - .5) * 60, a = r() * 6.28; kx.strokeStyle = `rgba(235,244,244,${.45 + r() * .5})`; kx.lineWidth = r() < .3 ? 2 : 1; kx.beginPath(); kx.moveTo(x, y); for (let k = 0; k < 3 + lv * .6; k++) { a += (r() - .5) * 1.1; x += Math.cos(a) * 15; y += Math.sin(a) * 12; kx.lineTo(x, y); if (r() < .3) { kx.lineTo(x + (r() - .5) * 26, y + (r() - .5) * 26); kx.moveTo(x, y); } } kx.stroke(); }
    if (dr) { let b = 37; const e = () => (b = (b * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 70; i++) { const a = e() * 6.28, d = e() ** 1.6 * 118, x = 142 + Math.cos(a) * d * 1.15, y = 70 + Math.sin(a) * d * .55, q = 1.5 + (1 - d / 118) * 11 * e(); kx.fillStyle = `rgba(${70 + e() * 46 | 0},${6 + e() * 8 | 0},8,${.72 + e() * .25})`; kx.beginPath(); kx.ellipse(x, y, q * 1.2, q * .8, a, 0, 7); kx.fill(); if (e() < .42) kx.fillRect(x - 1, y, 1.5 + e() * 2, 10 + e() * 46); } }   // darah: hanya di cutscene pembuka
    kt.needsUpdate = true;
  }

  /* ================= luar ================= */
  const GY = -1.25, L = 160, horizon = { toon: '#bfe8ea', poly: '#f3dfb8', lukis: '#f0d6ab', ps1: horror ? '#070c11' : '#c9c3ab', kit: '#efe3c6', real: '#d9dad2' }[name];
  scene.fog = new THREE.Fog(horizon, horror ? 6 : name === 'ps1' ? 18 : 50, horror ? 92 : name === 'ps1' ? 120 : name === 'real' ? 330 : 420);
  scene.background = new THREE.Color(horizon);
  { const m = new THREE.MeshBasicMaterial({ map: sky(name), side: THREE.BackSide, fog: false, depthWrite: false }); const s = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 16), m); s.rotation.y = 1.2; s.renderOrder = -1; out.add(s); }
  const om = (c0, o = {}) => { const c = new THREE.Color(c0).multiplyScalar(o.k ?? .5); return name === 'toon' ? new THREE.MeshToonMaterial({ color: c, gradientMap: grad }) : name === 'poly' || name === 'ps1' ? patch(new THREE.MeshLambertMaterial({ color: c, flatShading: true, map: name === 'ps1' ? T_('paint') : null })) : new THREE.MeshStandardMaterial({ color: c, roughness: o.r ?? .95, metalness: o.m ?? 0, envMapIntensity: .5 }); };
  const ground = { kit: '#8fae4e', poly: '#a3bf63', ps1: '#80904f', toon: '#86c44f', lukis: '#94a94a', real: '#7b8a4c' }[name];
  function groundTex() {
    const N = name === 'ps1' ? 64 : 512, [c, x] = canvas(N, N); x.fillStyle = '#fff'; x.fillRect(0, 0, N, N);
    if (name !== 'toon' && name !== 'poly') for (let i = 0; i < (name === 'ps1' ? 900 : 9000); i++) { const v = rnd(); x.fillStyle = v < .5 ? `rgba(60,70,20,${rr(.08, .3)})` : `rgba(255,240,170,${rr(.08, .3)})`; const s = name === 'lukis' ? rr(4, 16) : name === 'ps1' ? 1 : rr(1, 3.4); x.fillRect(rr(0, N), rr(0, N), s, s * rr(1, 2.4)); }
    const t = tex(c, name, true); t.repeat.set(60, 60); return t;
  }
  { const m = om(ground); m.map = groundTex(); const g = new THREE.Mesh(new THREE.PlaneGeometry(900, 900, name === 'ps1' ? 40 : 1, name === 'ps1' ? 40 : 1), m); g.rotation.x = -Math.PI / 2; g.position.y = GY - .32; out.add(g); }
  // bukit berlapis
  [[260, 46, .6, .45], [190, 27, 1.7, .22], [130, 13, 3.1, .05]].forEach(([d, h, ph, mix], k) => {
    const n = st.flat ? 34 : 160, pos = [], hz = new THREE.Color(horizon), c = new THREE.Color({ kit: '#5f8f5a', poly: '#6fa06b', ps1: '#6d7c5c', toon: '#4fa267', lukis: '#5b8468', real: '#5c7355' }[name]).lerp(hz, mix + .12); if (horror) c.set(['#0c141a', '#080f14', '#05090c'][k]).multiplyScalar(3);
    const H = (t) => h * (.45 + .35 * Math.sin(t * 5 + ph) + .2 * Math.sin(t * 11 + ph * 2) + (st.flat ? .12 * Math.sin(t * 47) : .05 * Math.sin(t * 31))), P = (t, y, dd) => [Math.sin(t) * dd, GY - .4 + y, -Math.cos(t) * dd];
    for (let i = 0; i < n; i++) { const a = -1.9 + 3.8 * i / n, b = -1.9 + 3.8 * (i + 1) / n; const p = [P(a, 0, d - h * 1.6), P(b, 0, d - h * 1.6), P(b, Math.max(2, H(b)), d), P(a, Math.max(2, H(a)), d)]; pos.push(...p[0], ...p[1], ...p[2], ...p[0], ...p[2], ...p[3]); }
    let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); if (st.flat) { g = boxUV(g, .05); g.computeVertexNormals(); } else { g = mergeVertices(g, 1e-3); g.computeVertexNormals(); g = boxUV(g, .05); }
    const m = om(c, { k: .68 }); m.fog = false; m.side = THREE.DoubleSide; if (name === 'lukis') m.map = T_('paint'); out.add(new THREE.Mesh(g, m));
  });
  const world = new THREE.Group(); out.add(world);
  const chunk = new THREE.Group();
  const inst = (g, m, list) => { const I = new THREE.InstancedMesh(g, m, list.length), o = new THREE.Object3D(); list.forEach(([x, y, z, s = 1, r = 0, sy = s], i) => { o.position.set(x, y, z); o.scale.set(s, sy, s); o.rotation.y = r; o.updateMatrix(); I.setMatrixAt(i, o.matrix); }); I.frustumCulled = false; chunk.add(I); return I; };
  const box = (w, h, d, m, x, y, z) => { const b = new THREE.Mesh(boxUV(new THREE.BoxGeometry(w, h, d), .6), m); b.position.set(x, y, z); chunk.add(b); return b; };
  // dua sepur: jalur utama dan sepur simpan
  const rail = om('#8d8b86', { r: .3, m: name === 'real' ? .9 : 0 }), bal = om({ toon: '#b9ab95', poly: '#b8a88f' }[name] || '#8f8371'); if (!['toon', 'poly'].includes(name)) { bal.map = groundTex(); bal.map.repeat.set(1, 1); }
  for (const tx of [0, -4.6, -9.2]) {
    const s = new THREE.Shape(); s.moveTo(-2, 0); s.lineTo(2, 0); s.lineTo(1.45, .3); s.lineTo(-1.45, .3); const g = new THREE.Mesh(boxUV(new THREE.ExtrudeGeometry(s, { depth: L, bevelEnabled: false }), .5), bal); g.position.set(tx, GY - .34, -L); chunk.add(g);
    for (const x of [-.55, .55]) box(.075 * st.fat, .15, L, rail, tx + x, GY + .11, -L / 2);
    const tl = []; for (let z = 0; z < L; z += .64) tl.push([tx, GY - .01, -z]); inst(new THREE.BoxGeometry(2.1, .12, .24), om('#6a5645'), tl);
  }
  // petak sawah & semak
  { const cs = { toon: ['#a8d84e', '#e3cf57', '#6fbf52'], poly: ['#c4cf6a', '#dcc873', '#8fb861'] }[name] || ['#a9ad55', '#c7ac58', '#7f9648'];
    for (let i = 0; i < 26; i++) { const left = i % 2, w = rr(9, 20), d = rr(9, 17), x = left ? -rr(15, 60) - w / 2 : rr(18, 70) + w / 2, z = -rr(6, L - 8); const b = box(w, .1, d, om(cs[i % 3]), x, GY - .26, z); b.position.y += i * .003; for (const e of [-.5, .5]) box(w, .28, .35, om('#8a7a48'), x, GY - .2, z + d * e); }
    const l = []; for (let i = 0; i < 90; i++) { const q = rnd() < .5 ? -rr(12.5, 20) : rr(3, 13); l.push([q, GY - .2, tepiJalan(-rr(0, L)), rr(.18, .5), rr(0, 6)]); } const m = om({ toon: '#4fae4a', poly: '#6fa257' }[name] || '#667c3a'); inst(new THREE.IcosahedronGeometry(1, st.flat ? 0 : 2), m, l); }
  function tepiJalan(z) { return z < -65 && z > -75.5 ? z - 11 : z; }   // jangan ada yang tumbuh di jalan perlintasan
  // pohon
  const TC = { kit: ['#5d8f3c', '#7ea63f', '#4a7a3c'], poly: ['#5f9a58', '#86b35a', '#4b8560'], ps1: ['#55683a', '#6a7440', '#48583a'], toon: ['#3fa04f', '#74bd4a', '#2f8455'], lukis: ['#5d8a45', '#8c9a44', '#486f55'], real: ['#4d6634', '#5f7238', '#3f5732'] }[name];
  function blob(k) {
    if (name === 'poly' && k !== 1) { const g = new THREE.ConeGeometry(1, 2.4, 6); g.translate(0, .2, 0); return g; }
    let g = new THREE.IcosahedronGeometry(1, st.flat ? 1 : 9); if (!st.flat) { g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g, 1e-4); } const p = g.attributes.position, v = new THREE.Vector3();
    const am = { kit: .2, lukis: .2, toon: .15, real: .24, poly: .12, ps1: .15 }[name], f = name === 'real' ? 1.5 : 1;
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = Math.sin(v.x * 5 * f + k) * Math.sin(v.y * 6 * f + 2 * k) * Math.sin(v.z * 5 * f) + .5 * Math.sin(v.x * 13 * f) * Math.sin(v.y * 12 * f + k) * Math.sin(v.z * 14 * f); v.multiplyScalar(1 + am * n); p.setXYZ(i, v.x, v.y, v.z); }
    g.computeVertexNormals(); return boxUV(g, 1);
  }
  const trunks = [];
  TC.forEach((c, k) => {
    const l = []; for (let i = 0; i < 26; i++) { const side = rnd() < .5 ? -1 : 1, near = i < 7, x = side < 0 ? -rr(near ? 14 : 18, near ? 20 : 75) : rr(near ? 10 : 18, near ? 17 : 80), z = tepiJalan(-rr(0, L)), s = rr(1.3, 2.5); trunks.push([x, GY, z, 1, 0, s]); l.push([x, GY + s * 1.75, z, s, rr(0, 6), s * rr(.95, 1.35)]); if (k === 1 || name !== 'poly') for (let q = 0; q < (name === 'real' ? 4 : 1); q++) l.push([x + rr(-1.3, 1.3), GY + s * rr(1.2, 1.9), z + rr(-1, 1), s * .7, rr(0, 6)]); }
    const m = om(c); if (name === 'kit' || name === 'lukis' || name === 'real') { m.map = T_('leaf'); if (name !== 'lukis') { m.bumpMap = m.map; m.bumpScale = name === 'kit' ? 5 : 7; } } inst(blob(k), m, l);
  });
  inst(new THREE.CylinderGeometry(.14 * st.fat, .2 * st.fat, 2.2, st.flat ? 5 : 9), om('#6b4d35'), trunks);
  // tiang telegraf + kawat, sinyal, peron
  const pole = []; for (let z = 10; z < L; z += 32) pole.push([-12.2, GY + 2.6, -z]); inst(new THREE.CylinderGeometry(.07 * st.fat, .1 * st.fat, 6, 7), om('#5b4636'), pole); inst(new THREE.BoxGeometry(1.3, .1, .1), om('#5b4636'), pole.map(([x, y, z]) => [x, y + 2.6, z]));
  { // kawat telegraf
    const w = []; for (let z = 10; z < L; z += 32) for (const x of [-12.75, -11.65]) for (let k = 0; k < 6; k++) { const q = (u) => [x, GY + 5.35 - Math.sin(u * Math.PI) * .55, -(z + 32 * u)]; w.push(...q(k / 6), ...q((k + 1) / 6)); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(w, 3)); chunk.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#1b2226' }))); }
  const wl = [om('#b7a583'), om('#8f9a86'), om('#a0785a')], rfm = om('#6d3526'), wdm = om('#5a4230'), stm = om('#7c8180'), litM = new THREE.MeshBasicMaterial({ color: '#e0a050' }), dimM = new THREE.MeshBasicMaterial({ color: '#5c3a1c' }), glow = (() => { const [c, x] = canvas(32, 32), q = x.createRadialGradient(16, 16, 0, 16, 16, 16); q.addColorStop(0, 'rgba(255,255,255,.95)'); q.addColorStop(.25, 'rgba(255,255,255,.32)'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.fillRect(0, 0, 32, 32); return tex(c, 'x'); })();
  const halo = (p, col, x, y, z, r) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(r, r), new THREE.MeshBasicMaterial({ map: glow, color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); m.position.set(x, y, z); p.add(m); return m; };
  const props = [0, 1].map((v) => {
    const g = new THREE.Group(), b = (w, h, d, m, x, y, z, ry = 0) => { const o = new THREE.Mesh(boxUV(new THREE.BoxGeometry(w, h, d), .6), m); o.position.set(x, y, z); o.rotation.y = ry; g.add(o); return o; }, cy = (r, h, m, x, y, z, r2 = r, n = 7) => { const o = new THREE.Mesh(boxUV(new THREE.CylinderGeometry(r2, r, h, n), .6), m); o.position.set(x, y, z); g.add(o); return o; };
    const rumah = (x, z, m, lit, k = 1) => { const y = GY - .2; b(5 * k, 2.6, 4, m, x, y + 1.3, z); for (const s of [-1, 1]) { const o = b(5.6 * k, .12, 2.7, rfm, x, y + 3.25, z + s * 1.12); o.rotation.x = s * .62; } const f = x > 0 ? -1 : 1; for (const q of [-1.2, 1.1]) b(.06, .85, .8, q > 0 === lit > 1 || lit === 3 ? litM : dimM, x + f * 2.53 * k, y + 1.55, z + q); b(.06, 1.7, .75, wdm, x + f * 2.53 * k, y + .85, z - .05); if (lit > 1) halo(g, '#e0903c', x + f * 2.7 * k, y + 1.6, z + 1.1, 2.2); };
    const lampu = (x, z) => { cy(.05, 4.4, stm, x, GY + 2, z); b(.7, .06, .06, stm, x + (x > 0 ? -.3 : .3), GY + 4.15, z); const hx = x + (x > 0 ? -.6 : .6); b(.24, .1, .16, litM, hx, GY + 4.08, z); halo(g, '#ffb45c', hx, GY + 4.0, z + .1, 1.7); };
    if (v === 0) { rumah(11, -34, wl[0], 2); rumah(17, -47, wl[1], 0, .8); rumah(-20, -88, wl[2], 3); lampu(4.2, -26); lampu(4.2, -58);
      // perlintasan jalan desa: palang turun, lampu merah
      b(70, .06, 4.2, om('#5b554a'), 2, GY + .02, -70); for (const [x, sgn] of [[3.4, 1], [-12, -1]]) { cy(.07, 3, stm, x, GY + 1.4, -66.6); b(.75, .26, .1, om('#1c1f20'), x, GY + 2.7, -66.5); b(.16, .16, 5.9, om('#d8d0b8'), x + sgn * .16, GY + 1.05, -69.55); for (let i = 0; i < 5; i++) b(.18, .18, .55, om('#b52a1a'), x + sgn * .16, GY + 1.05, -67.5 - i * 1.12); b(.30, .42, .55, om('#1c1f20'), x + sgn * .16, GY + 1.0, -66.35); cy(.06, 1.2, stm, x + sgn * .16, GY + .5, -72.3); for (const o of [-.22, .22]) { const h = halo(g, '#ff2c18', x + o, GY + 2.7, -66.4, 1.0); h.name = o < 0 ? 'kedipA' : 'kedipB'; } }
      for (let i = 0; i < 16; i++) { b(.09, 1.0, .09, wdm, 6.6, GY + .2, -76 - i * 2.2); if (i) b(.05, .07, 2.2, wdm, 6.6, GY + .45, -74.9 - i * 2.2); } cy(1.1, 2.0, om('#a58b4e'), 9.5, GY + .6, -120, .15, 9); cy(1.3, 2.3, om('#a58b4e'), 12.5, GY + .7, -126, .2, 9); }
    else { // menara air, gudang, jembatan penyeberangan, orang-orangan sawah
      for (const [x, z] of [[6.2, -30], [8.2, -30], [6.2, -32], [8.2, -32]]) cy(.08, 4.6, stm, x, GY + 2, z); cy(1.6, 2.2, om('#6f4a34'), 7.2, GY + 5.3, -31, 1.6, 12); cy(1.75, .8, rfm, 7.2, GY + 6.8, -31, .1, 12); lampu(4.0, -34);
      b(7, 4, 13, om('#6c6f66'), -18, GY + 1.8, -62); b(7.6, .2, 13.6, rfm, -18, GY + 3.9, -62); for (const q of [-4, 0, 4]) b(.08, 1.0, 1.4, q ? dimM : litM, -14.46, GY + 2.6, -62 + q); lampu(-13, -50);
      b(.5, 5.4, .5, stm, 3.2, GY + 2.4, -100); b(.5, 5.4, .5, stm, -12.6, GY + 2.4, -100); b(16.6, .5, 1.6, wdm, -4.7, GY + 5.2, -100); for (const z of [-99.3, -100.7]) b(16.6, .7, .06, stm, -4.7, GY + 5.8, z); rumah(13, -128, wl[1], 2); rumah(20, -118, wl[0], 1);
      for (const [x, z] of [[8, -72], [-17, -118]]) { cy(.05, 2.2, wdm, x, GY + .9, z); b(1.5, .07, .07, wdm, x, GY + 1.6, z, .3); b(.55, .8, .22, om('#4d4238'), x, GY + 1.35, z, .3); const h = new THREE.Mesh(new THREE.IcosahedronGeometry(.17, 1), om('#b9a478')); h.position.set(x, GY + 2.0, z); g.add(h); cy(.3, .2, om('#6b5630'), x, GY + 2.2, z, .05); } }
    { const z = v ? -140 : -12, h = halo(g, v ? '#38ff88' : '#ffb030', -2.35, GY + 3.05, z + .1, .95); cy(.06, 3.4, stm, -2.35, GY + 1.6, z); b(.3, .62, .16, om('#15181a'), -2.35, GY + 3.1, z); }
    return g;
  });
  const kedip = []; for (let i = -1; i < 3; i++) { const c = chunk.clone(); c.position.z = -L * i; c.add(props[(i + 2) % 2].clone()); c.traverse((o) => { if (o.name.startsWith('kedip')) { o.material = o.material.clone(); kedip.push([o, o.name === 'kedipA' ? 0 : 1]); } }); world.add(c); }
  // lampu desa di kaki bukit
  { const p = []; for (let i = 0; i < 46; i++) { const a = rr(-1.5, 1.5), d = rr(105, 122); if (Math.abs(a) < .1) continue; p.push(Math.sin(a) * d, GY + rr(.8, 5), -Math.cos(a) * d); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); out.add(new THREE.Points(g, new THREE.PointsMaterial({ color: '#c98a45', size: 2, sizeAttenuation: false, fog: false }))); }

  out.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = false; });

  /* ================= cahaya ================= */
  const sun = new THREE.DirectionalLight(name === 'ps1' ? '#ffeccb' : name === 'real' ? '#ffe2b4' : '#ffe9c0', st.sun * 2.3); sun.position.set(3.1, 4.05, -1.15); sun.target.position.set(0, 1.05, -.8); scene.add(sun, sun.target);
  if (st.shadow) { sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const c = sun.shadow.camera; c.left = -2; c.right = 2; c.top = 2; c.bottom = -2; c.near = .5; c.far = 9; sun.shadow.bias = -.0004; sun.shadow.normalBias = .008; sun.shadow.radius = name === 'toon' || name === 'poly' ? 1 : 3.5; }
  const langit = new THREE.HemisphereLight(name === 'real' ? '#cfe0ee' : '#dbeaf0', name === 'lukis' ? '#8a6f86' : '#8b7a62', st.hemi * 1.3); scene.add(langit); const HM = langit.intensity;
  { const f = new THREE.PointLight('#ffeed2', { real: 1.5, kit: 1.9, ps1: 3.4, poly: 2.4, toon: 2.6, lukis: 2.5 }[name], 4, 1.5); f.position.set(-.1, 2.0, .3); scene.add(f); }

  let lampA; scene.traverse((o) => { if (o.isPointLight) lampA = o; }); lampA.color.set('#ffb469'); lampA.decay = 1.6; lampA.position.set(-.58, 1.8, -.72);
  const lampB = new THREE.PointLight('#ffc98a', .3, 1.7, 1.5); lampB.position.set(.3, 1.5, -.62); scene.add(lampB);
  const fl = new THREE.PointLight('#ff7a2a', 1, 4, 1.4); fl.position.set(0, FY + .05, .62); scene.add(fl);
  const hl = new THREE.SpotLight('#ffe3b0', 470, 100, .3, .8, 1.35); hl.position.set(0, .3, -1.7); hl.target.position.set(.2, -1.2, -40); scene.add(hl, hl.target);
  const pm = (c, e = 0, m = 'paint') => patch(new THREE.MeshLambertMaterial({ color: c, map: m ? T_(m) : null, flatShading: true, emissive: c, emissiveIntensity: e }));
  const part = (g, m, x, y, z, p) => { const o = new THREE.Mesh(boxUV(g), m); o.position.set(x, y, z); p.add(o); return o; };
  /* ---------- Palang: tubuh yang tumbuh dari rel, dadanya terbelah jadi mulut ---------- */
  const skinM = (f, e = .06) => patch(new THREE.MeshLambertMaterial({ map: MDL[f].t, emissive: '#fff', emissiveMap: MDL[f].t, emissiveIntensity: e, side: THREE.DoubleSide }));
  const put = (f, k, m, p, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(MDL[f].g[k], m); o.position.set(x, y, z); p.add(o); return o; };
  const man = new THREE.Group(); man.visible = false; out.add(man); const G0 = -1.0, pM = skinM('palang'); for (const k of ['torso', 'besi']) put('palang', k, pM, man);
  const piv = (x, y, z, ks) => { const g = new THREE.Group(); g.position.set(x, y, z); man.add(g); ks.forEach((k) => put('palang', k, pM, g, -x, -y, -z)); return g; };
  const kpl = piv(-.3, 2.62, -.05, ['kepala', 'gigi']), rL = piv(-.36, 1.5, .42, ['ribL']), rR = piv(.36, 1.5, .42, ['ribR']), aR = piv(.82, 2.08, -.05, ['armR']), aL = piv(-.86, 1.9, -.05, ['armL']), kL = piv(-.42, .86, -.08, ['kakiL']), kR = piv(.46, .86, -.08, ['kakiR']), kB = piv(.04, .88, -.36, ['kakiB']); man.rotation.order = 'YXZ';
  const pLight = new THREE.PointLight('#ffb890', 0, 4, 1.4); scene.add(pLight);
  /* ---------- monster jendela: gumpalan merah, tentakel, gigi ---------- */
  const mjd = new THREE.Group(); mjd.visible = false; out.add(mjd); const gM = skinM('gumpal', .16), badan = put('gumpal', 'badan', gM, mjd);
  const maw = new THREE.Group(); mjd.add(maw); const fang = [], bnM = patch(new THREE.MeshLambertMaterial({ color: '#efe2bd', flatShading: true, emissive: '#6b5a3c' })); [[15, .128, .118], [11, .112, .062]].forEach(([n, r, z], ring) => { for (let i = 0; i < n; i++) { const p = new THREE.Group(); p.rotation.z = i / n * 6.283 + ring * .2; maw.add(p); const f = put('gumpal', 'taring', bnM, p, 0, r, z); f.rotation.z = Math.PI; f.scale.set(.95, ring ? .52 : .66, .95); fang.push([f, r, ring]); } });
  // tentakel: satu mesh dari Blender, dibengkokkan sepanjang kurva tiap frame
  const TN = 9, TS = 14, src = MDL.gumpal.g.tentakel, sp = src.attributes.position.array, sn = src.attributes.normal.array, VC = sp.length / 3, tp3 = new Float32Array(VC * TN * 3), tn3 = new Float32Array(VC * TN * 3), tg = new THREE.BufferGeometry();
  { const uv = new Float32Array(VC * TN * 2), ix = src.index.array, id = new Uint16Array(ix.length * TN); for (let i = 0; i < TN; i++) { uv.set(src.attributes.uv.array, i * VC * 2); for (let k = 0; k < ix.length; k++) id[i * ix.length + k] = ix[k] + i * VC; } tg.setAttribute('position', new THREE.BufferAttribute(tp3, 3).setUsage(THREE.DynamicDrawUsage)); tg.setAttribute('normal', new THREE.BufferAttribute(tn3, 3).setUsage(THREE.DynamicDrawUsage)); tg.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); tg.setIndex(new THREE.BufferAttribute(id, 1)); }
  const ten = new THREE.Mesh(tg, gM); ten.frustumCulled = false; mjd.add(ten); const cv = new Float32Array((TS + 2) * 3);
  function bend(t) {
    for (let i = 0; i < TN; i++) {
      for (let j = 0; j <= TS + 1; j++) { const q = j / TS, a = i / TN * 6.283 + .25 + Math.sin(t * 1.25 + i * 2.1 + q * 3.2) * .55 * q, r = .15 + q * (.56 + .15 * Math.sin(i * 5)); cv[j * 3] = Math.cos(a) * r * 1.2; cv[j * 3 + 1] = Math.sin(a) * r * .82; cv[j * 3 + 2] = -.01 + Math.sin(q * 8 - t * 3 + i) * .035 * q; }
      const w = 1.25 + .25 * Math.sin(i * 3.3); for (let v = 0; v < VC; v++) {
        const b = v * 3, o = (i * VC + v) * 3, y = Math.max(0, Math.min(.999, sp[b + 1])) * TS, j = y | 0, f = y - j, c = j * 3; let tx = cv[c + 3] - cv[c], ty = cv[c + 4] - cv[c + 1], tz = cv[c + 5] - cv[c + 2]; const l = Math.hypot(tx, ty, tz) || 1; tx /= l; ty /= l; tz /= l;
        const h = Math.hypot(tx, ty) || 1, bx = ty / h, by = -tx / h, nx = by * tz, ny = -bx * tz, nz = bx * ty - by * tx, X = sp[b] * w, Z = -sp[b + 2] * w, S = nz < 0 ? 1 : -1;
        tp3[o] = cv[c] + (cv[c + 3] - cv[c]) * f + bx * X + nx * S * Z; tp3[o + 1] = cv[c + 1] + (cv[c + 4] - cv[c + 1]) * f + by * X + ny * S * Z; tp3[o + 2] = cv[c + 2] + (cv[c + 5] - cv[c + 2]) * f + nz * S * Z;
        const p = sn[b] / 127, q = sn[b + 1] / 127, u = -sn[b + 2] / 127; tn3[o] = bx * p + tx * q + nx * S * u; tn3[o + 1] = by * p + ty * q + ny * S * u; tn3[o + 2] = tz * q + nz * S * u;
      }
    }
    tg.attributes.position.needsUpdate = tg.attributes.normal.needsUpdate = true;
  }
  const bl = new THREE.PointLight('#ff2a18', 0, 2.6, 1.5); scene.add(bl);
  /* ---------- stasiun: peron, lampu, lima calon penumpang ---------- */
  const stn = new THREE.Group(); out.add(stn);
  const jimat = cab.getObjectByName('jimat'); const nz = (n, f) => { n.rotation.z = -faceAngle(f); };
  const ease = (x) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
  // [waktu, x, y, z, tukik, miring]; dihaluskan dengan kurva Hermite supaya tidak patah di tiap titik
  const keys = [[0, .15, .80, -.02, -.30, .12], [.15, .07, .74, .14, -.50, .04], [.29, 0, .36, .0, -.42, 0], [.39, 0, .42, -.12, -.10, 0], [.52, 0, .82, -.02, .02, 0], [.62, 0, .95, -.32, -.05, 0], [.69, 0, .945, -.62, -.16, .05], [.75, .01, .96, -.55, -.26, .34], [.87, .08, .86, -.12, -.26, .18], [1, .15, .80, -.02, -.30, .12]];
  const pose = (x, c) => { let k = 0; while (k < keys.length - 2 && x > keys[k + 1][0]) k++; const a = keys[k], b = keys[k + 1], p = keys[k - 1] || a, n = keys[k + 2] || b, h = b[0] - a[0], u = (x - a[0]) / h, u2 = u * u, u3 = u2 * u, m0 = k ? (b[c] - p[c]) / (b[0] - p[0]) : 0, m1 = keys[k + 2] ? (n[c] - a[c]) / (n[0] - a[0]) : 0; return (2 * u3 - 3 * u2 + 1) * a[c] + (u3 - 2 * u2 + u) * h * m0 + (3 * u2 - 2 * u3) * b[c] + (u3 - u2) * h * m1; };
  const hM = skinM('tangan', .05); hM.side = THREE.DoubleSide;
  /* sekop: tangan kiri di batang, telapak ke ATAS, jempol ke arah daun sekop. Tangan kanan di gagang melintang, telapak ke bawah.
     cen = titik gagang di dalam ruang tangan, ob = kemiringan gagang melintasi telapak (genggaman manusia tidak pernah tegak lurus) */
  const arms = [{ side: 'L', z: .40, r: .0145, ob: 26, E: [-.40, .84, 1.36] }, { side: 'R', z: .76, r: .0145, ob: 8, E: [.40, 1.02, 1.62] }].map((o) => {
    const g = new THREE.Group(), h = new Hand(o.side, hM), l = put('tangan', 'lengan', hM, bk); g.matrixAutoUpdate = l.matrixAutoUpdate = false; g.add(h); bk.add(g); const w = o.ob * Math.PI / 180, cen = [.004, -.0135 - o.r, -.066], a = [Math.cos(w), 0, Math.sin(w)];
    h.G = h.grip({ r: o.r, p: cen, a }); return { ...o, g, h, l, cen: V3(cen).multiply(new THREE.Vector3(o.side === 'L' ? -1 : 1, 1, 1)), w }; });
  for (const a of arms) { a.u = put('tangan', 'lengan', hM, bk); a.u.matrixAutoUpdate = false; }
  const HS = 1.4, vv = () => new THREE.Vector3(), aH = vv(), aX = vv(), aY = vv(), aZ = vv(), aW = vv(), aS = vv(), aE = vv(), aD = vv(), aP = vv(), aM = new THREE.Matrix4(), aR2 = new THREE.Matrix4(); sho.scale.setScalar(HS);
  const tulang = (m, A, B, k, ref) => { aZ.copy(B).sub(A); const N = aZ.length(); aZ.divideScalar(N); aX.copy(ref).addScaledVector(aZ, -ref.dot(aZ)).normalize(); aY.crossVectors(aZ, aX); m.matrix.makeBasis(aX.multiplyScalar(k), aY.multiplyScalar(k), aZ.multiplyScalar(N)).setPosition(A); m.matrixWorldNeedsUpdate = true; };
  /* pergelangan mengikuti gagang, bahu mengikuti kamera, siku dihitung dari keduanya (IK dua tulang) */
  function rangkai(a, sis, w, cen, vis) {        // masukan: aS bahu, aH titik gagang, aX arah gagang
    const s = sis; aE.copy(aS); aE.x += s * .22; aE.y -= .34; aZ.copy(aE).sub(aH); aZ.addScaledVector(aX, -aZ.dot(aX)).normalize(); aY.crossVectors(aZ, aX);
    aM.makeBasis(aX, aY, aZ).multiply(aR2.makeRotationY(s * w)); aW.copy(cen).transformDirection(aM).multiplyScalar(cen.length() * HS); aH.sub(aW); a.g.matrix.copy(aM).scale(aW.setScalar(HS)).setPosition(aH); a.g.matrixWorldNeedsUpdate = true;
    aP.setFromMatrixColumn(aM, 0).normalize(); aH.addScaledVector(aD.setFromMatrixColumn(aM, 2).normalize(), .03); aD.copy(aS).sub(aH); const D = aD.length(); aD.divideScalar(D); let l1 = .37, l2 = .38; const q = Math.max(1, D / ((l1 + l2) * .985)); l1 *= q; l2 *= q; const c = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, l1 * l1 - c * c));
    aW.set(s * .72, -.68, .12); aW.addScaledVector(aD, -aW.dot(aD)).normalize(); aE.copy(aH).addScaledVector(aD, c).addScaledVector(aW, h); tulang(a.l, aH, aE, 1.16, aP); aE.addScaledVector(aD.copy(aE).sub(aS).normalize(), .1); tulang(a.u, aE, aS, 1.62, aP); a.g.visible = a.l.visible = a.u.visible = vis;
  }
  function hands(cam) {
    sho.updateMatrix(); for (const a of arms) { const L = a.side === 'L', s = L ? -1 : 1; aS.set(-cam.x + s * .24, cam.y - .30, .4 - cam.z + .04); aH.set(0, 0, a.z).applyMatrix4(sho.matrix); aX.set(L ? 0 : 1, 0, L ? -1 : 0).transformDirection(sho.matrix); rangkai(a, s, a.w, a.cen, sho.visible); } }
  const tl = new THREE.PointLight('#ffdcb4', 0, 2.2, 1.3); tl.position.set(.25, 2.0, -.45); scene.add(tl);
  const cM = M('coal'), terb = Array.from({ length: 9 }, (_, i) => { const m = new THREE.Mesh(lump(.042, i * 3 + 1), cM); bk.add(m); return { m, dx: (i % 3 - 1) * .055 + (i % 2) * .02, dy: (i * 7 % 5) * .012, d: i * .008 }; });
  const EN = 46, ep = new Float32Array(EN * 3), ev = Array.from({ length: EN }, () => ({ t: 9, l: 1 })), eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.BufferAttribute(ep, 3)); const eM = new THREE.PointsMaterial({ color: '#ffb04a', size: .016, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), bara = new THREE.Points(eg, eM); bara.frustumCulled = false; bk.add(bara); let puff = 0, lastSh = -1;
  function spark(n, pw) { for (const e of ev) { if (n <= 0) break; if (e.t < e.l) continue; n--; e.t = 0; e.l = .4 + Math.random() * .8; e.x = (Math.random() - .5) * .26; e.y = FY - .06 + Math.random() * .16; e.z = BZ + .05; e.vx = (Math.random() - .5) * .9 * pw; e.vy = (.3 + Math.random() * 1.3) * pw; e.vz = (.3 + Math.random() * 1.2) * pw; } }
  /* ================= senapan dua laras =================
     Hanya dipakai di peron, tidak pernah di kereta. Digambar dalam ruang kamera (grup vm). vm diperkecil ke arah mata: tampilannya sama persis, tetapi laras tidak menembus dinding. */
  const nM = skinM('senapan', .045), VS2 = .5, vm = new THREE.Group(); vm.matrixAutoUpdate = false; vm.visible = false; const gn = new THREE.Group(); gn.scale.setScalar(HS); vm.add(gn);
  const rakit = (p, nM) => { const L = new THREE.Group(); p.add(L); put('senapan', 'laras', nM, L); put('senapan', 'badan', nM, p); const palu = [-.0165, .0165].map((x) => put('senapan', 'palu', nM, p, x, .031, .086)); return { L, palu }; };
  const sen = rakit(gn, nM), isiL = [-1, 1].map((x) => put('senapan', 'selongsong', nM, sen.L, x * .0148, .028, .0385)), bawa = [-1, 1].map(() => put('senapan', 'selongsong', nM, gn)), lempar = [-1, 1].map(() => ({ m: put('senapan', 'selongsong', nM, gn), t: 9 }));
  /* kanan: telapak di gagang, telunjuk di pelatuk. kiri: dari kayu depan turun ke saku, mengambil peluru, lalu kembali */
  const gA = [['L', .0265, 14], ['R', .0215, 24]].map(([side, rad, ob]) => { const g = new THREE.Group(), h = new Hand(side, hM), w = ob * Math.PI / 180, cen = [.004, -.0135 - rad, -.066]; g.matrixAutoUpdate = false; g.add(h); vm.add(g); const G = h.grip({ r: rad, p: cen, a: [Math.cos(w), 0, Math.sin(w)], trigger: side === 'R' }), s = side === 'L' ? -1 : 1, o = { side, s, g, h, w, G, C: POSES.cubit, l: put('tangan', 'lengan', hM, vm), u: put('tangan', 'lengan', hM, vm), cen: V3(cen).multiply(new THREE.Vector3(s, 1, 1)) }; o.l.matrixAutoUpdate = o.u.matrixAutoUpdate = false; return o; });
  const cubitC = new THREE.Vector3(.026, -.030, -.128), cA = vv(), pA = vv(), pB = vv(), GAG = new THREE.Vector3(0, -.030, .150), GAX = new THREE.Vector3(0, -.746, .666), camM = new THREE.Matrix4(), satu = new THREE.Vector3(1, 1, 1);
  const JL = [[0, 0], [.14, 0], [.30, 1], [.44, 2], [.56, 3], [.62, 3], [.76, 0], [1, 0]];           // lintasan tangan kiri: 0 kayu depan, 1 saku, 2 di atas lubang laras, 3 mendorong masuk
  const starT = (() => { const [c, x] = canvas(48, 48); x.translate(24, 24); for (const [n, r1, r2, col] of [[9, 23, 7, 'rgba(255,120,30,.75)'], [9, 17, 6, '#ffc85a'], [7, 10, 5, '#fffbe6']]) { x.fillStyle = col; x.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i / n * Math.PI, r = i % 2 ? r2 : r1 * (.7 + .3 * Math.abs(Math.sin(i * 2.3))); x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); } return tex(c, name); })();
  const api = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: starT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, side: THREE.DoubleSide })); m.visible = false; vm.add(m); return m; });
  const asap = Array.from({ length: 12 }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: glow, color: '#8d8a80', transparent: true, depthWrite: false, fog: false, opacity: 0 })); m.visible = false; vm.add(m); return { m, t: 9, l: 1, p: new THREE.Vector3(), v: new THREE.Vector3() }; });
  const DN = 54, dp = new Float32Array(DN * 3).fill(-99), dv = Array.from({ length: DN }, () => ({ t: 9 })), dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(dp, 3)); const darah = new THREE.Points(dg, new THREE.PointsMaterial({ color: '#8f1410', size: .05, fog: false })); darah.frustumCulled = false;
  function ciprat(x, y, z, n, sc) { for (const e of dv) { if (n <= 0) break; if (e.t < 1) continue; n--; Object.assign(e, { t: 0, x: x + (Math.random() - .5) * .3 * sc, y: y + (Math.random() - .5) * .3 * sc, z, vx: (Math.random() - .5) * 2.4 * sc, vy: (Math.random() * 1.6 + .2) * sc, vz: (Math.random() - .5) * 2 * sc }); } }
  let gN = 0, gLast = -1;
  function senapan(dt, t, S) {
    const g = S.gun, b = ease(S.bid || 0); vm.visible = !!g && b > .01 && !S.pr.mati; dv.forEach((e, i) => { e.t += dt; const on = e.t < 1; if (on) { e.vy -= 5 * dt; e.x += e.vx * dt; e.y += e.vy * dt; e.z += e.vz * dt; } dp[i * 3] = on ? e.x : -99; dp[i * 3 + 1] = on ? e.y : -99; dp[i * 3 + 2] = on ? e.z : -99; }); dg.attributes.position.needsUpdate = true;
    const ob = !vm.visible && (S.rw || 0) > .01 && !S.pr.mati; { const r = S.pr.rawat, tj = r ? (r.b.startsWith('kaki') ? .62 : r.b === 'badan' ? .34 : r.b === 'kepala' ? -.05 : .10) : 0; S.pr.nunduk = (S.pr.nunduk || 0) + (tj - (S.pr.nunduk || 0)) * Math.min(1, dt * 5); } if (ob) vm.visible = true; for (const n in pegang) pegang[n].visible = false; gulung.visible = cabut.visible = kakiO.l.visible = false; gn.visible = true;
    if (!vm.visible) { listrik(dt, t, S); return; } vm.matrix.compose(S.cam, S.camQ, aW.setScalar(VS2)); vm.matrixWorldNeedsUpdate = true; if (ob) { bg.visible = kg.visible = lentK.visible = false; mengobati(dt, t, S); listrik(dt, t, S); return; } rupaLengan(S); if (S.pr.gerbong) { bacaLentera(dt, t, S, b); return; }
    lentK.visible = false; bg.visible = g.sj === 'rf'; gn.visible = !bg.visible; if (bg.visible) { panjang(dt, t, S, b * (1 - ease(g.lw || 0))); kejutKiri(dt, t, S); nyala(dt, S, bg.matrix, b, listrik(dt, t, S)); return; } const st = angkatT(S);
    const x = g.rl < 0 ? 0 : g.rl, buka = ease((x - .03) / .13) * (1 - ease((x - .80) / .07)), k = g.rc, ka = k * k, mir = ease(x / .16) * (1 - ease((x - .84) / .16)), sw = 1 - b * (1 - ease(g.lw || 0));
    gn.position.set(.135 - mir * .075 + Math.sin(t * 1.3) * .004 + Math.cos(S.pr.step * .5) * .009 * Math.min(1, S.pr.laju / 2), -.180 - sw * .42 + ka * .035 + mir * .03 + Math.sin(t * 2.1) * .004 + Math.sin(S.pr.step) * .010 * Math.min(1, S.pr.laju / 2), -.575 + ka * .13 + mir * .05);
    { const q = S.pr.tdg, k3 = q && q.t < .62 ? ease(q.t / .16) * (1 - ease((q.t - .36) / .24)) : 0; gn.position.x += .10 * k3 + .075 * st; gn.position.y -= .15 * k3 + .055 * st; gn.position.z += .05 * k3; }
    gn.rotation.set(.055 + ka * .34 - sw * .9 + mir * .30 + st * .10, .085 + mir * .28 - st * .06, -.05 * ka + mir * .34 - st * .22); sen.L.rotation.x = -.66 * buka; gn.updateMatrix(); sen.L.updateMatrix();
    sen.palu.forEach((m, i) => { m.rotation.x = (g.mag > (i ? 0 : 1) || x > .5 ? .62 : 0); });
    // peluru: di laras, di tangan, atau terlempar
    const n = g.ambil || 0; isiL.forEach((m, i) => { const baru = i < 2 - g.mag; m.visible = x > .02 && (x < .13 ? true : baru ? x > .57 && (g.mag + n >= 2 || i === 1 - g.mag) : true); });
    if (x >= .13 && gLast < .13 && gLast >= 0) lempar.forEach((q, i) => { if (i < 2 - g.mag) { q.t = 0; q.x = (i ? 1 : -1) * .0148; q.y = .06; q.z = .05; q.a = i; } }); gLast = g.rl < 0 ? -1 : x;
    lempar.forEach((q, i) => { q.t += dt; q.m.visible = q.t < .7; if (q.m.visible) { const u = q.t; q.m.position.set(q.x + (i ? .34 : -.26) * u, q.y + .52 * u - 1.5 * u * u, q.z - .05 * u); q.m.rotation.set(.6 + u * 13, u * 5 + i, 0); } });
    // tangan
    for (const a of gA) {
      aS.set(a.s * .23, -.30, .10); if (a.side === 'R') { aH.copy(GAG).applyMatrix4(gn.matrix); aX.copy(GAX).transformDirection(gn.matrix); a.h.set(a.G); if (g.rc > .75) a.h.f[0][1].rotateX(-.35); rangkai(a, 1, a.w, a.cen, true); continue; }
      let i = 0; while (i < JL.length - 2 && x > JL[i + 1][0]) i++; const u = ease((x - JL[i][0]) / (JL[i + 1][0] - JL[i][0])), T = (n2, v) => n2 === 0 ? v.set(0, .009, -.125).applyMatrix4(sen.L.matrix) : n2 === 1 ? v.set(-.10, -.34, .20) : n2 === 2 ? v.set(-.006, .085, .098) : v.set(-.004, .066, .050); T(JL[i][1], pA); T(JL[i + 1][1], pB); aH.copy(pA).lerp(pB, u).applyMatrix4(gn.matrix);
      const lepas = JL[i][1] && JL[i + 1][1] ? 1 : JL[i][1] ? 1 - u : JL[i + 1][1] ? u : 0; pA.set(0, 0, -1).transformDirection(sen.L.matrix).transformDirection(gn.matrix); pB.set(.70, .05, .72).transformDirection(gn.matrix); aX.copy(pA).lerp(pB, lepas).normalize(); a.h.mix(a.G, a.C, lepas); cA.set(cubitC.x, cubitC.y, cubitC.z).lerp(a.cen, 1 - lepas); kiP.copy(aH); kiA.copy(aX); rangkai(a, -1, a.w * (1 - lepas), cA, true);
      const ada = x > .30 && x < .57; bawa.forEach((m, q) => { m.visible = ada && q < n; if (m.visible) { T(JL[i][1], pA); T(JL[i + 1][1], pB); pA.lerp(pB, u); m.position.set(pA.x + (n > 1 ? (q ? .0148 : -.0148) : -.0148) + .004, pA.y - .016, pA.z - .006); m.rotation.set(-.62, 0, 0); } }); }
    kejutKiri(dt, t, S); nyala(dt, S, gn.matrix, b, listrik(dt, t, S));
  }
  // nyala moncong, asap, dan cahaya di sekitar pemain
  function nyala(dt, S, M, b, petirN = 0) {
    const g = S.gun, rf = g.sj === 'rf', my = rf ? .030 : .032, mz = rf ? -.76 : -.50;
    if (g.n !== gN) { gN = g.n; asap.forEach((q, i) => { q.t = -i * .018; q.l = .8 + Math.random() * .9; q.p.set(.004, my, mz).applyMatrix4(M); q.v.set((Math.random() - .5) * .22, .05 + Math.random() * .16, (-.55 * Math.random() - .1) * (rf ? 1.8 : 1)); }); api.forEach((m) => { m.rotation.z = Math.random() * 6; }); }
    const ny = g.t0 < .075 ? 1 - g.t0 / .1 : 0; api.forEach((m, i) => { m.visible = ny > 0; m.position.set(rf ? 0 : .0148 * (g.mag ? -1 : 1), my, mz - i * .07).applyMatrix4(M); m.scale.setScalar((i ? .30 : .52) * (.6 + ny * .7) * (rf ? 1.25 : 1)); });
    asap.forEach((q) => { q.t += dt; const on = q.t > 0 && q.t < q.l; q.m.visible = on; if (!on) return; const u = q.t / q.l; q.p.addScaledVector(q.v, dt * (1 - u * .8)); q.m.position.copy(q.p); q.m.scale.setScalar(.07 + u * .42); q.m.material.opacity = .30 * (1 - u) * Math.min(1, u * 9); });
    const zt = g.kj && g.kj.t < .5 ? (S.tenang ? .4 : .5 + Math.random() * .5) : 0; PR.gl.position.set(-.16, .30, -.22).applyQuaternion(S.camQ).add(S.cam); PR.gl.color.set(ny ? '#ffb050' : zt ? '#8fc8ff' : '#ffdcb4'); PR.gl.intensity = .55 * b + ny * 20 + zt * 9; if (ny) PR.senter.intensity *= 1 + ny * 2.2;
  }
  /* sembilan butir timah menyebar dari titik bidik; dinding dan peti menahan butir. Bidikan yang nyaris tepat dibantu sedikit, karena layar sentuh. */
  function tembak(S, W = { n: 9, sebar: .075, bantu: .10, jauh: 26 }) {
    const P = S.pr, o = S.cam, d = new THREE.Vector3(), R = () => (Math.random() + Math.random() + Math.random() - 1.5) / 1.5, H = { mon: [0, 0, 0, 0], npc: [0, 0, 0, 0, 0], kl: [0, 0, 0, 0], jarak: 99, x: 0, y: 0, z: 0 }, q0 = S.camQ.clone(), T = []; P.mon.forEach((m, i) => { if (!m.hilang && m.st !== 'mati') T.push(['mon', i, m, m.jenis === 's' ? .44 : .34, m.jenis === 's' ? 1.62 : 1.9]); }); P.npc.forEach((m, i) => { if (!m.hilang && ['tunggu', 'takut', 'naik', 'pergi'].includes(m.st)) T.push(['npc', i, m, .27, 1.75]); });
    let best = W.bantu, tgt = null; for (const q of T) if (q[0] === 'mon') { if (Math.hypot(q[2].x - o.x, q[2].z - o.z) > W.jauh) continue; let ty = q[2].st === 'lumpuh' ? .75 : q[2].jenis === 's' ? 1.05 : 1.25; if (W.n === 1) { aD.set(0, 0, -1).applyQuaternion(q0); ty = Math.max(.4, Math.min(q[2].st === 'lumpuh' ? 1.0 : q[2].jenis === 's' ? 1.42 : 1.65, o.y + aD.y / Math.max(.2, Math.hypot(aD.x, aD.z)) * Math.hypot(q[2].x - o.x, q[2].z - o.z))); } d.set(q[2].x - o.x, ty - o.y, q[2].z - o.z).normalize(); aD.set(0, 0, -1).applyQuaternion(q0); const a = d.angleTo(aD) - (W.n === 1 ? Math.min(.05, .10 / Math.hypot(q[2].x - o.x, q[2].z - o.z)) : 0); if (a < best) { best = a; tgt = d.clone(); } } P.kl.forEach((b) => { if (b.hilang || b.st === 'mati') return; d.set(b.x - o.x, b.y - o.y, b.z - o.z); const l = d.length(); d.divideScalar(l); aD.set(0, 0, -1).applyQuaternion(q0); const a = d.angleTo(aD) * .62; if (a < best && l < Math.min(W.jauh, W.n > 1 ? 14 : 30)) { best = a; tgt = d.clone(); } }); if (tgt) q0.premultiply(new THREE.Quaternion().setFromUnitVectors(aD.set(0, 0, -1).applyQuaternion(q0), tgt));
    for (let i = 0; i < W.n; i++) { d.set(R() * W.sebar, R() * W.sebar, -1).applyQuaternion(q0).normalize(); const hz2 = Math.hypot(d.x, d.z); let k = Math.min(W.jauh, d.y < 0 ? -o.y / d.y : W.jauh), kena = null;
      for (const [x0, z0, x1, z1, h] of PR.KOT) { let a = 0, b = k; for (const [p, v, l, u] of [[o.x, d.x, x0, x1], [o.z, d.z, z0, z1]]) { if (Math.abs(v) < 1e-6) { if (p < l || p > u) b = -1; continue; } const t1 = (l - p) / v, t2 = (u - p) / v; a = Math.max(a, Math.min(t1, t2)); b = Math.min(b, Math.max(t1, t2)); } if (a < b && a > 0 && o.y + d.y * a < h) k = Math.min(k, a); }
      for (const [n, j, m, r2, h] of T) { const dx = m.x - o.x, dz = m.z - o.z, a = (dx * d.x + dz * d.z) / hz2 / hz2, e = Math.abs(dx * d.z - dz * d.x) / hz2, y = o.y + d.y * a; if (a > 0 && a < k && e < r2 && y > 0 && y < h) { k = a; kena = [n, j]; } }
      P.kl.forEach((b, j) => { if (b.hilang || b.st === 'mati') return; const bx = b.x - o.x, by = b.y - o.y, bz = b.z - o.z, a = bx * d.x + by * d.y + bz * d.z; if (a > 0 && a < k && Math.hypot(bx - d.x * a, by - d.y * a, bz - d.z * a) < .34) { k = a; kena = ['kl', j]; } });
      if (kena) { H[kena[0]][kena[1]]++; H.jarak = Math.min(H.jarak, k); if (!W.listrik) ciprat(o.x + d.x * k, o.y + d.y * k, o.z + d.z * k, W.n > 1 ? 5 : 16, W.n > 1 ? .8 : 1.1); } else if (k < W.jauh - .01 && W.n === 1 && !W.listrik) PR.debu(o.x + d.x * (k - .05), Math.max(.03, o.y + d.y * (k - .05)), o.z + d.z * (k - .05), 3, .45); H.x = o.x + d.x * k; H.y = o.y + d.y * k; H.z = o.z + d.z * k; }
    return H;
  }
  const debu = () => {};
  /* ================= jumpscare Palang =================
     Wajah, tenggorokan, gigi, dan tangan penumpang yang sudah tertelan. Semua menempel ke kamera, jadi layar selalu tertutup penuh. */
  const uM = skinM('maut', .05), tM = skinM('maut', .10), hP = skinM('tangan', .04); hP.emissiveIntensity = .16;
  { const im = MDL.tangan.t.image, [c, x] = canvas(im.width, im.height); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, c.width, c.height), a = d.data; for (let i = 0; i < a.length; i += 4) { const l = Math.min(255, (a[i] * .4 + a[i + 1] * .4 + a[i + 2] * .2) * 1.15 + 74); a[i] = l * .96; a[i + 1] = l * .95; a[i + 2] = l * .84; } x.putImageData(d, 0, 0); const T2 = tex(c, name); T2.flipY = false; hP.map = hP.emissiveMap = T2; }   // kulit mayat: tekstur tangan yang sama, darahnya hilang
  const maut = new THREE.Group(); maut.matrixAutoUpdate = false; maut.visible = false; scene.add(maut);
  const wj = new THREE.Group(), jw = new THREE.Group(), kr = new THREE.Group(); maut.add(kr, wj); put('maut', 'muka', uM, wj); jw.position.set(0, -.03, -.08); wj.add(jw); put('maut', 'rahang', uM, jw, 0, .03, .08); const bola = [-1, 1].map((x) => put('maut', 'bola', uM, wj, x * .057, .076, .070)), corong = put('maut', 'corong', tM, kr); corong.scale.setScalar(4); corong.rotation.z = 1.05;
  const gigi = (p, list) => { const I = new THREE.InstancedMesh(MDL.maut.g.gigi, uM, list.length), o = new THREE.Object3D(); o.rotation.order = 'ZYX'; list.forEach(([x, y, z, rx, ry, rz, sc, th = sc], i) => { o.position.set(x, y, z); o.rotation.set(rx, ry, rz); o.scale.set(th, sc, th); o.updateMatrix(); I.setMatrixAt(i, o.matrix); }); I.frustumCulled = false; p.add(I); return I; }, ac = (i) => Math.abs(Math.sin(i * 12.9898)) % 1;
  gigi(wj, Array.from({ length: 19 }, (_, i) => { const q = (i / 18 - .5) * 2.9; return [Math.sin(q) * .072, -.074, .046 + Math.cos(q) * .088, Math.PI - .1 + ac(i) * .2, q, 0, .30 + .30 * ac(i), .42]; })); gigi(jw, Array.from({ length: 17 }, (_, i) => { const q = (i / 16 - .5) * 2.7; return [Math.sin(q) * .076, -.172, .118 + Math.cos(q) * .104, .12 - ac(i + 5) * .25, q, 0, .26 + .32 * ac(i + 9), .42]; }));
  const cincin = [[1.20, .06, 30, 5.2], [.97, -.20, 26, 4.8], [.80, -.54, 22, 4.2], [.62, -.96, 18, 3.4], [.42, -1.38, 13, 2.6]].map(([R, z, n, sc], c) => { const g = new THREE.Group(); g.position.z = z; kr.add(g); gigi(g, Array.from({ length: n }, (_, i) => { const a = i / n * 6.2832 + ac(i + c) * .1; return [Math.cos(a) * R, Math.sin(a) * R * .96, 0, .55 + ac(i * 3 + c) * .35, 0, a + Math.PI / 2, sc * (.62 + .6 * ac(i * 7 + c)), sc * .62]; })); return g; });
  const pipi = [[-.105, -.03, .05, -.105, -.13, .06], [-.088, -.05, .095, -.090, -.150, .115], [.105, -.03, .05, .105, -.13, .06], [.088, -.05, .095, .090, -.150, .115], [-.115, -.02, 0, -.115, -.10, .01], [.115, -.02, 0, .115, -.10, .01]].map((q) => { const m = put('maut', 'urat', uM, wj); return { m, a: new THREE.Vector3(q[0], q[1], q[2]), b: new THREE.Vector3(q[3], q[4], q[5]) }; }), YA = new THREE.Vector3(0, 1, 0);
  const korban = [[-1.02, .34, 0], [-.92, -.36, 1], [1.0, .38, 1], [.96, -.30, 0], [-.42, -.56, 0], [.44, -.58, 1], [-.52, .58, 1], [.56, .56, 0]].map(([x, y, s], i) => { const g = new THREE.Group(), h = new Hand(s ? 'R' : 'L', hP), l = put('tangan', 'lengan', hP, maut); g.add(h); g.scale.setScalar(1.55); maut.add(g); l.matrixAutoUpdate = false; return { g, h, l, x, y, i, P: { f: [[7, 28, 42, 30], [2, 22, 48, 34], [-5, 26, 46, 32], [-13, 30, 40, 30]], t: [-6, 14, 6, 26, 34] } }; });
  const aktif = { t: -1 };
  function jumpscare(D, t, S) {
    maut.visible = D?.k === 'stand' && D.t > .36; langit.intensity = D?.k === 'stand' ? HM * (D.t < 1 ? 1 - .72 * ease(D.t / .35) : .8) : HM; cab.visible = out.visible = !(maut.visible && D.t > 1.055); kpl.visible = !(maut.visible && D.t < 2.4); if (!cab.visible) scene.background.set('#140303'); if (!maut.visible) return; const T = D.t, q = S.tenang ? .25 : 1, j = Math.floor(T * 24), J = (n) => (Math.sin(j * 12.9898 + n * 78.233) * 43758.5453 % 1) * q; maut.matrix.compose(S.cam, S.camQ, satu); maut.matrixWorldNeedsUpdate = true;
    const turun = ease((T - .38) / .52), rob = T < 1 ? 0 : 1 - Math.pow(1 - Math.min(1, (T - 1) / .13), 3), tahan = Math.min(1, Math.max(0, (T - 1.13) / .8)), telan = ease((T - 1.93) / .34), sj = rob * (1 - telan * .5);
    // wajah: turun pelan dari atas dengan kepala miring, lalu menyambar
    wj.position.set((1 - turun) * .10 + J(1) * .030 * sj, mix(mix(.62, .02, turun), .075, rob) + J(2) * .030 * sj + telan * .10, mix(-1.08, -.60, rob) + tahan * .045 + telan * .62); wj.rotation.set(mix(.42 * (1 - turun) + .10, -.12, rob) + J(3) * .09 * sj, J(4) * .16 * sj, mix(mix(1.25, .30, turun), 0, rob) + J(5) * .15 * sj + (T > .80 && T < 1 ? J(6) * .05 : 0)); wj.scale.setScalar(1 + rob * .10);
    const bk2 = rob * (1 + .10 * J(7)); jw.rotation.x = -.42 * (1 - bk2) + .34 * bk2; jw.position.set(J(8) * .010 * sj, -.03 + .075 * (1 - bk2) - .070 * bk2, -.08); jw.updateMatrix();
    for (const p of pipi) { pA.copy(p.b).sub(V3([0, -.03, -.08])).applyMatrix4(jw.matrix).sub(p.a); const L = pA.length(); p.m.position.copy(p.a); p.m.quaternion.setFromUnitVectors(YA, pA.normalize()); p.m.scale.set(1, L / .2, 1); p.m.visible = rob > .02; }
    bola.forEach((b, i) => { const lihat = ease((T - .62) / .10); b.rotation.set((1 - lihat) * -1.1 + J(10 + i) * .28 * rob, (1 - lihat) * (i ? .5 : -.2) + J(12 + i) * .34 * rob, 0); b.scale.setScalar(.92 + .16 * rob); });
    // tenggorokan: meledak dari belakang wajah sampai menutup semua sudut
    kr.visible = T > .99; kr.position.set(J(14) * .03 * sj, J(15) * .03 * sj, mix(-3.4, -.94, rob) + tahan * .22 + telan * 1.55); const den = 1 + Math.sin(T * 19) * .035 * q; kr.scale.set((.35 + .65 * rob) * den * 1.16, (.35 + .65 * rob) / den, 1); kr.rotation.z = Math.sin(T * 3) * .10;
    cincin.forEach((c, i) => { c.rotation.z = (i % 2 ? -1 : 1) * (T * (.7 + i * .22) + i); c.scale.setScalar((1 + Math.sin(T * 15 + i * 1.3) * .045 * q) * (1 - telan * .62)); });
    // tangan-tangan: mencakar dari dalam, menggapai ke arah pemain
    for (const k of korban) { const m = ease((T - 1.03 - k.i * .035) / .20) * (1 - telan * .9), w = T * (6.5 + k.i * .7) + k.i * 2.1, r1 = Math.sin(w), r2 = Math.cos(w * .8); k.g.visible = k.l.visible = m > .01; if (m <= .01) continue; pA.set(k.x * .52, k.y * .52, -2.1); pB.set(k.x * (.96 - .10 * r1), k.y * (.94 - .09 * r2), -.98 + .08 * r1); aH.copy(pA).lerp(pB, m); aZ.copy(pA).sub(aH).normalize(); aZ.x += k.x * .16; aZ.y += k.y * .16; aZ.normalize(); aY.set(k.x * .8, k.y, .5).addScaledVector(aZ, 0); aY.addScaledVector(aZ, -aY.dot(aZ)).normalize(); aX.crossVectors(aY, aZ); aM.makeBasis(aX, aY, aZ); k.g.quaternion.setFromRotationMatrix(aM); k.g.position.copy(aH); k.g.rotateZ(r2 * .25); k.h.mix(k.P, POSES.buka, .35 + .5 * r1 * r1); aP.copy(aX); aH.addScaledVector(aZ, .04); tulang(k.l, aH, pA, 1.35, aP); }
    // cahaya dari bawah dagu; padam saat ditelan
    pLight.position.set(.05, mix(-.42, -.30, rob), mix(-.50, -.12, rob)).applyQuaternion(S.camQ).add(S.cam); pLight.color.set(rob ? '#ffb48c' : '#ff9a6a'); pLight.intensity = (mix(.55 * turun, 3.1, rob) + J(20) * .5 * rob) * (1 - telan * .97);
  }
/*BOS*/
/*PERON*/
/*SENJATA*/
  /* stasiun berikutnya terlihat dari kabin: S.depan = { jenis, nama, id } */
  const jauhS = GD.STN.map((d) => { const q = d.g.clone(); q.visible = false; q.position.set(1.72, GY + .92, 0); stn.add(q); return q; }), jauhL = Array.from({ length: 4 }, () => { const l = new THREE.PointLight('#ffc070', 0, 13, 1.4), h = halo(stn, '#ffa850', 0, 0, 0, 1.6); stn.add(l); return { l, h }; }); let jauhN = -1;
  const pasangStn = (d) => { const n = d?.jenis || 0; if (d) GD.tulis(d.nama, d.id); if (n === jauhN) return; jauhN = n; jauhS.forEach((q, i) => { q.visible = i === n; }); GD.STN[n].jauh.forEach(([x, y, z, I], i) => { const { l, h } = jauhL[i]; l.position.set(x + 1.72, GY + .92 + y - .85, z); l.intensity = I; const b = I > 5; l.color.set(b ? '#ffc070' : '#9ab8cc'); h.visible = b && y < 4.3; h.position.set(x + 1.72, GY + .92 + y - .8, z); }); }; pasangStn(null);
  /* sosok di rel untuk cutscene pembuka: sengaja kabur antara orang dan monster. Berdiri seperti orang yang melambai minta berhenti, tapi lengannya kepanjangan. S.film.sosok = jarak (m) atau null */
  const sosok = (() => { const [c, x] = canvas(48, 80), k = ['#6b5c46', '#3a3228', '#1f1b17']; const kapsul = (x0, y0, x1, y1, w0, w1, c0) => { x.fillStyle = c0; for (let i = 0; i <= 24; i++) { const u = i / 24, w = w0 + (w1 - w0) * u; x.fillRect(Math.round(x0 + (x1 - x0) * u - w / 2), Math.round(y0 + (y1 - y0) * u - w / 2), Math.ceil(w), Math.ceil(w)); } }; x.clearRect(0, 0, 48, 80);
    kapsul(20, 46, 17, 78, 6, 4, k[2]); kapsul(25, 46, 27, 78, 6, 4, k[2]); kapsul(24, 25, 22, 50, 10, 11, k[1]); kapsul(22, 50, 22, 66, 12, 13, k[2]); kapsul(19, 25, 10, 38, 4, 4, k[1]); kapsul(10, 38, 7, 62, 4, 3, k[2]); kapsul(7, 62, 5, 68, 4, 2, k[2]); kapsul(28, 25, 38, 21, 4, 4, k[1]); kapsul(38, 21, 45, 5, 4, 3, k[1]); kapsul(27, 16, 24, 24, 4, 5, k[2]); x.fillStyle = k[1]; x.beginPath(); x.ellipse(29, 13, 4.6, 6.4, .55, 0, 7); x.fill();
    x.fillStyle = k[0]; for (const [a, b2, w, h] of [[26, 26, 2, 14], [30, 9, 2, 7], [43, 4, 3, 4], [24, 42, 2, 8], [36, 20, 5, 2]]) x.fillRect(a, b2, w, h); x.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 12; i++) x.fillRect(15 + i * 1.3, 66 + (i * 7) % 6, 1.4, 12); x.globalCompositeOperation = 'source-over'; kapsul(18, 60, 17, 78, 4, 4, k[2]); kapsul(26, 60, 27, 78, 4, 4, k[2]);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.45, 2.42), new THREE.MeshBasicMaterial({ map: tex(c, name), alphaTest: .5, side: THREE.DoubleSide })); m.visible = false; out.add(m); return m; })();
  const FOG = scene.fog.color.clone(), HOT = new THREE.Color('#5b6a78');
  function update(dt, t, S) {
    world.position.z = S.dist % (2 * L); kedip.forEach(([o, k]) => { o.visible = Math.floor(t * 1.7) % 2 === k; }); nz(needles.v, S.v * 3.6 / 80); nz(needles.p, S.P / 12); nz(needles.w, .62 + Math.sin(t * .7) * .02); jimat.rotation.z = Math.sin(t * 2.1) * .09 * (.3 + S.v / 11.5) + S.shake * .5 * Math.sin(t * 8); odo(S.len - S.dist); fire(t, S.F); scope(t, S); crack(S.glass, S.mode === 'film' && S.film.darah); { const q = S.mode === 'film' ? S.film.sosok : null; sosok.visible = q != null && S.lamp > .5; if (sosok.visible) sosok.position.set(.10, GY + .30 + 1.21, -q - 2.6); }
    kn[0].rotation.y = -S.freq * .05; kn[1].rotation.y = -S.vol * .05; led.emissive.set(S.listrik === false ? '#000' : S.spk ? '#ffb040' : '#ff2a18');
    const open = Math.max(.04, ease(S.turn * 1.6 - .5)); doors[0].rotation.y = -open * 2.0; doors[1].rotation.y = open * 2.0; fl.intensity = (.15 + open * 3.4) * (.22 + S.F) * (1 + Math.sin(t * 5.1) * .07 + Math.sin(t * 7.7) * .06);
    const vis = Math.min(1, .25 + S.coal / 9) * heap.length; heap.forEach((h, i) => { h.visible = S.coal > 0 ? i < vis : i < 5; });
    { const x = S.sh < 0 ? 0 : S.sh, idle = S.sh < 0 ? 1 : 0; sho.position.set(pose(x, 1) + Math.sin(t * 1.1) * .006 * idle, pose(x, 2) + Math.sin(t * 1.7) * .009 * idle, pose(x, 3)); sho.rotation.set(pose(x, 4) + Math.sin(t * 1.7) * .012 * idle, 0, pose(x, 5)); sho.visible = S.turn > .35; load.visible = x > .31 && x < (S.shOk ? .7 : .6); hands(S.cam || { x: 0, y: 1.72, z: -.82 }); tl.position.set(.25, 2.0, -.45); tl.color.set('#ffdcb4'); tl.intensity = 1.5 * Math.max(0, S.turn - .4) / .6;
      const go = S.shOk ? .7 : .6, T1 = S.shOk ? .13 : .2; for (const q of terb) { const u = (x - go - q.d) / T1; q.m.visible = S.sh >= 0 && u > 0 && u < (S.shOk ? 1 : 1.9); if (!q.m.visible) continue; const v = Math.min(u, 1); if (S.shOk) q.m.position.set(q.dx * (1 - v * .4), .985 + q.dy + Math.sin(v * Math.PI) * .07 - v * .1, -.62 - v * .34); else q.m.position.set(q.dx * (1 + v * 3), .97 + q.dy + Math.sin(v * 2.2) * .05 - v * v * .9, -.3 - v * .12 + q.dx * v); q.m.rotation.set(v * 6 + q.d * 90, v * 5, 0); }
      if (S.shOk && lastSh < .79 && x >= .79 && S.sh >= 0) { puff = 1; spark(34, 1.15); } lastSh = S.sh < 0 ? -1 : x; if (S.turn > .5 && Math.random() < dt * 5 * S.F) spark(1, .6); puff = Math.max(0, puff - dt * 1.5); fl.intensity *= 1 + puff * 1.5;
      ev.forEach((e, i) => { e.t += dt; const on = e.t < e.l; if (on) { e.vy -= dt * 1.5; e.x += e.vx * dt + Math.sin(t * 9 + i) * dt * .12; e.y += e.vy * dt; e.z += e.vz * dt; if (e.y < .04) e.t = 9; } ep[i * 3] = on ? e.x : 0; ep[i * 3 + 1] = on ? e.y : -9; ep[i * 3 + 2] = on ? e.z : 0; }); eg.attributes.position.needsUpdate = true; }
    const low = S.lamp; lampA.intensity = .62 * low * (1 + Math.sin(t * 2.3) * Math.sin(t * 3.9) * .07); lampB.intensity = .3 * low; const LS2 = S.listrik === false; hl.intensity = 470 * low * (S.far ? 1.9 : 1) * (LS2 ? .22 : 1); if (LS2) lampA.intensity *= .45; scene.fog.far = (S.far ? 135 : 92) + S.flash * 95; wick.visible = low > .15; oil.rotation.z = Math.sin(t * 1.9) * .05 * (S.v / 11.5) + S.shake * .3 * Math.sin(t * 9);
    sun.intensity = .28 + S.flash * 5; scene.fog.color.copy(FOG).lerp(HOT, S.flash); scene.background.copy(scene.fog.color);
    bh.rotation.y += ((S.brake ? 1.45 : .32) - bh.rotation.y) * Math.min(1, dt * 9 + (dt ? 0 : 1)); water.scale.y = .8 + .2 * Math.sin(t * .4);
    stn.position.z = -(S.len - S.dist) - 2; stn.visible = S.len - S.dist < 150; if (stn.visible) pasangStn(S.depan);
    // berdiri
    const m = S.stand, D = S.dead; man.visible = !!(m && m.walk) || D?.k === 'stand'; pLight.intensity = 0; let ro = .12 + .1 * Math.sin(t * 1.6);
    kL.rotation.x = kR.rotation.x = kB.rotation.x = 0; if (D?.k === 'stand') { man.rotation.set(0, (D.dir || 0) * 1.2 * (1 - ease(D.t / .16)), 0); const q = ease(D.t / .16); ro = -.2 - .9 * q; man.scale.setScalar(.98); man.position.set(-.02, .16 + Math.sin(D.t * 38) * .012 * (D.t < .5 ? 1 : 0), mix(-2.7, -1.92, q)); kpl.rotation.set(.1, Math.sin(D.t * 27) * .1, Math.sin(D.t * 33) * .12); aL.rotation.set(-1.0 * q, .5 * q, 0); aR.rotation.set(-1.1 * q, -.5 * q, 0); pLight.position.set(.1, 1.75, -.15); pLight.color.set('#ffb890'); pLight.intensity = 1.8 * Math.max(0, 1 - D.t / .34); hl.intensity *= Math.max(0, 1 - D.t / .25); if (D.t > .36) man.visible = D.t < 1.05; }
    else if (m?.walk) {                             // cuma lewat: jalan bertumpu tangan, menoleh kalau kereta berhenti di dekatnya
      const d = m.pos - S.dist, p = m.step, w = 1 - m.look, a = Math.sin(p), b = Math.cos(p), j = Math.floor(t * 8); man.scale.setScalar(1.22); man.position.set(m.x, G0 + Math.abs(b) * .07 * w, -d - 2.7); if (Math.abs(m.x) < 7) hl.intensity *= Math.max(.2, Math.min(1, d / 30));
      man.rotation.set(.05 * Math.sin(p * 2) * w, m.dir * (1.28 - .3 * m.look) + a * .05 * w, a * .045 * w); aR.rotation.set(-.08 + .5 * a * w, 0, .06 * b * w); aL.rotation.set(-.08 - .5 * a * w, 0, .06 * b * w); kL.rotation.x = .52 * a * w; kR.rotation.x = -.52 * a * w; kB.rotation.x = .4 * b * w;
      kpl.rotation.set(.06 * Math.sin(p * 2) * w, -m.dir * 1.0 * m.look + Math.sin(j * 3.1) * .05 * m.look, .14 * Math.sin(p + .8) * w + Math.sin(j * 1.7) * .07 * m.look); ro = .1 + .06 * Math.sin(t * 1.3) - .22 * m.look; }
    rL.rotation.y = ro; rR.rotation.y = -ro;
    const tr = TRN.update(t, dt, S.tr, S); if (tr && !(S.fly && S.fly.on) && D?.k !== 'fly') bend(t * 1.5);
    jumpscare(D, t, S);
    // jendela
    rupaBos1(S, t, dt); const f = S.fly?.bos ? null : S.fly; mjd.visible = !!(f && f.on) || D?.k === 'fly'; if (mjd.visible) {
      const e = D?.k === 'fly' ? 0 : f.ph === 'in' ? 1 - ease(f.p) : f.ph === 'out' ? ease(f.p) : 0, g = D?.k === 'fly' ? ease(D.t / .6) : 0, fx0 = f?.x || 0; mjd.position.set(fx0 * (1 - g) + e * (f?.ph === 'out' ? -14 : 9), 1.68 + e * 7 - g * .1, -1.36 - e * 34 + g * .95); mjd.scale.setScalar(1.12 + g * .35); mjd.rotation.z = Math.sin(t * .9) * .12 + e * 3;
      const mad = f?.stress || 0, bite = Math.abs(Math.sin(t * (2.4 + mad * 7))); fang.forEach(([k, r, o]) => { k.position.y = r + .012 - (o ? 1 - bite : bite) * .035; }); maw.rotation.z = Math.sin(t * .8) * .3; badan.scale.set(1 + bite * .03, 1 + (1 - bite) * .03, 1 + mad * Math.sin(t * 40) * .06); bend(t * (1 + mad * 1.4));
      bl.position.set(mjd.position.x + .1, 1.85, -.9); bl.color.set(D?.k === 'fly' ? '#ffb0a0' : '#ff4a34'); bl.intensity = (1 - e) * (.9 + .25 * Math.sin(t * 4)); } else bl.intensity = 0;
  }
  /* ================= kereta di jalur sebelah =================
     malam = penumpang biasa, barang = gerbong muatan, mati = mogok dan gelap, jebol = sedang dibongkar monster merah */
  const TRN = (() => {
    const g = new THREE.Group(); g.visible = false; out.add(g); const kM = patch(new THREE.MeshLambertMaterial({ map: MDL.kereta.t, emissive: '#fff', emissiveMap: MDL.kereta.t, emissiveIntensity: .05 })), WZ = [-4, -2.4, -.8, .8, 2.4, 4], wg = new THREE.PlaneGeometry(1.08, .76);
    const orang = (x, cx, h, lean, up, wide = 1) => { x.beginPath(); x.ellipse(cx + lean, 64 - h, 6.2 * wide, 7.6, 0, 0, 7); x.fill(); x.beginPath(); x.moveTo(cx - 14 * wide, 72); x.quadraticCurveTo(cx - 13 * wide, 64 - h + 10, cx, 64 - h + 7); x.quadraticCurveTo(cx + 13 * wide, 64 - h + 10, cx + 14 * wide, 72); x.fill(); if (up) { x.lineWidth = 5; x.lineCap = 'round'; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(cx + s * 10, 60 - h + 14); x.lineTo(cx + s * 17, 44 - h + up); x.stroke(); x.beginPath(); x.arc(cx + s * 17, 41 - h + up, 4, 0, 7); x.fill(); for (let f = -1; f < 2; f++) { x.lineWidth = 2; x.beginPath(); x.moveTo(cx + s * 17, 41 - h + up); x.lineTo(cx + s * 17 + f * 4, 33 - h + up); x.stroke(); } x.lineWidth = 5; } } };
    const win = (bg, ink, fn, gl = 1) => { const [c, x] = canvas(96, 64), q = x.createLinearGradient(0, 0, 0, 64); q.addColorStop(0, bg[0]); q.addColorStop(1, bg[1]); x.fillStyle = q; x.fillRect(0, 0, 96, 64); x.fillStyle = x.strokeStyle = ink; fn(x); x.fillStyle = 'rgba(0,0,0,.35)'; x.fillRect(47, 0, 2, 64); return new THREE.MeshBasicMaterial({ map: tex(c, name) }); }, W = ['#f3cf8c', '#b87a36'], D = ['#1a2226', '#0c1113'], P = ['#cf4d24', '#4f120a'];
    const calm = [win(W, '#22140c', (x) => { orang(x, 28, 26, 1, 0); orang(x, 70, 22, -2, 0); }), win(W, '#22140c', (x) => { orang(x, 62, 25, 3, 0, 1.1); }), win(W, '#22140c', () => {}), win(W, '#22140c', (x) => { orang(x, 24, 20, 0, 0, .85); orang(x, 48, 30, 0, 0); orang(x, 76, 24, 2, 0); })];
    const dead = [win(D, '#000', () => {}), win(D, '#030404', (x) => { orang(x, 50, 34, 0, 0); x.fillStyle = '#cfd6c8'; x.fillRect(47, 29, 2, 2); x.fillRect(52, 29, 2, 2); }), win(D, '#000', (x) => { x.strokeStyle = 'rgba(190,210,210,.5)'; x.lineWidth = 1; for (let i = 0; i < 9; i++) { x.beginPath(); x.moveTo(60, 24); x.lineTo(60 + Math.cos(i * .7) * 40, 24 + Math.sin(i * .7) * 34); x.stroke(); } })];
    const panik = [win(P, '#150504', (x) => { orang(x, 26, 28, 2, 6); orang(x, 72, 30, -3, 2); }), win(P, '#150504', (x) => { orang(x, 48, 32, 0, 3, 1.15); }), win(P, '#150504', (x) => { orang(x, 20, 24, 5, 5); orang(x, 50, 30, -4, 1); orang(x, 80, 22, 0, 8); })];
    const lampu = halo(g, '#fff0c8', 0, 0, 0, 3), lampu2 = halo(g, '#fff0c8', 0, 0, 0, 3); const pl = new THREE.PointLight('#ffb870', 0, 15, 1.4); out.add(pl);
    const cars = new THREE.Group(); g.add(cars); let cur = null, panes = [], beasts = [];
    const beast = () => { const b = new THREE.Group(); put('gumpal', 'badan', gM, b); maw.children.forEach((c) => b.add(c.clone(true))); const t2 = new THREE.Mesh(tg, gM); t2.frustumCulled = false; b.add(t2); return b; };
    const lokT = GD.lokMaju(4.9, 2.35), hiasT = GD.hiasGerbong(); const car = (kind, z, flip, set, n) => { const c = new THREE.Group(); c.position.z = z; if (flip) c.rotation.y = Math.PI; c.add(kind === 'lok' ? lokT.clone() : new THREE.Mesh(MDL.kereta.g[kind], kM)); if (kind === 'gerbong') c.add(hiasT.clone()); if (kind === 'gerbong' || kind === 'jebol') for (const s of [-1, 1]) WZ.forEach((q, i) => { if (kind === 'jebol' && (i === 2 || i === 3)) return; const w = new THREE.Mesh(wg, set[(i * 7 + n * 3 + (s > 0 ? 1 : 0)) % set.length]); w.position.set(s * 1.349, 2.15, q); w.rotation.set(.0333, s * Math.PI / 2, 0, 'YXZ'); c.add(w); panes.push(w); }); cars.add(c); return c; };
    function build(T) {
      cars.traverse((o) => { if (o.geometry?.type === 'CircleGeometry') o.geometry.dispose(); }); cars.clear(); panes = []; beasts = []; const k = T.k, opp = T.v < 0, list = { malam: ['lok', 'gerbong', 'gerbong', 'gerbong', 'gerbong'], barang: ['barang', 'tangki', 'tangki', 'barang', 'barang', 'lok'], mati: ['lok', 'gerbong', 'gerbong', 'barang'], jebol: ['gerbong', 'jebol', 'gerbong', 'lok'] }[k], set = { malam: calm, barang: dead, mati: dead, jebol: panik }[k];
      list.forEach((q, i) => { const c = car(q, -6 - i * 12.1, !(opp || k === 'mati'), k === 'jebol' && i === 2 ? calm : set, i); if (k === 'mati' && i === 2) { c.rotation.z = .1; c.position.x = -.35; }
        if (q === 'jebol') { const h = new THREE.Mesh(new THREE.CircleGeometry(.95, 14), panik[1]); h.scale.set(1.25, .52, 1); h.position.set(1.385, 2.02, 0); h.rotation.y = Math.PI / 2; const H = new THREE.Group(); H.position.z = c.position.z; H.add(h); cars.add(H); const a = beast(); a.scale.setScalar(2.5); a.position.set(1.95, 2.35, .35); a.rotation.set(0, -Math.PI / 2 + .75, 0); H.add(a); const b = beast(); b.scale.setScalar(1.9); b.position.set(.7, 3.75, 3.1); b.rotation.set(-.5, .7, .4); H.add(b); beasts.push([a, 0], [b, 2.1]); } });
      T.len = list.length * 12.1; cur = T.id;
    }
    return { len: (k) => ({ malam: 5, barang: 6, mati: 4, jebol: 4 })[k] * 12.1, update(t, dt, T, S) {
      g.visible = !!T; if (!T) { pl.intensity = 0; return false; } if (cur !== T.id) build(T); const z = -(T.s - S.dist) - 1.5; g.position.set(T.x, GY + .18, z); const k = T.k, j = Math.sin(t * 13) * .012 * Math.min(1, Math.abs(T.v) / 8); cars.position.y = j;
      const fl = k === 'jebol' ? (Math.sin(t * 17) + Math.sin(t * 7.3) > -.5 ? 1 : .22) : 1; if (k === 'jebol') { for (const m of panik) m.color.setScalar(fl); beasts.forEach(([b, o]) => { b.position.x += Math.sin(t * 9 + o) * .004; b.rotation.z = Math.sin(t * 3.1 + o) * .16; const q = 1 + Math.max(0, Math.sin(t * 5 + o)) * .05; b.scale.setScalar((o ? 1.9 : 2.5) * q); }); }
      const on = k === 'malam', back = k === 'mati' && Math.sin(t * 2.3) * Math.sin(t * 5.1) > .15; lampu.visible = lampu2.visible = on || back; for (const [l, x] of [[lampu, -.85], [lampu2, .85]]) l.position.set(x, 1.45, .1); lampu.material.color.set(on ? '#fff0c8' : '#7a4a20'); lampu2.material.color.copy(lampu.material.color); if (back) lampu2.visible = false;
      const mid = Math.max(z - T.len, Math.min(z, -2)); pl.position.set(T.x + 2.3, GY + 2.6, mid); pl.color.set(k === 'jebol' ? '#ff4a26' : k === 'malam' ? '#ffbe78' : '#6f8f9c'); pl.intensity = k === 'malam' ? 13 : k === 'jebol' ? 17 * fl : 4; return k === 'jebol'; } };
  })();
  /* ================= kios stasiun: ruang 3D sendiri ================= */
  const kios = (() => {
    const s = new THREE.Scene(); s.background = new THREE.Color('#05070a'); s.fog = new THREE.Fog('#05070a', 2.2, 6); const g = new THREE.Group(); s.add(g); const wd = pm('#6a4a30', 0, 'wood'), dk2 = pm('#3a3a34'), st2 = pm('#7f8886'), A = (geo, m, x, y, z, p = g) => part(geo, m, x, y, z, p), X = (w, h, d) => new THREE.BoxGeometry(w, h, d);
    A(X(4.4, .09, .8), wd, 0, .955, .1); for (let i = 0; i < 11; i++) A(X(.38, .95, .05), wd, -2 + i * .4, .46, .46); A(X(5, 3, .1), dk2, 0, 1.5, -1.3); A(X(.14, 2.6, .16), wd, -1.75, 1.3, .3); A(X(.14, 2.6, .16), wd, 1.75, 1.3, .3); A(X(4, .3, .2), wd, 0, 2.28, .3);
    for (const y of [1.35, 1.85]) { A(X(3.6, .04, .3), wd, 0, y, -1.1); for (let i = 0; i < 13; i++) { const h = rr(.1, .3); if (Math.abs(-1.6 + i * .27) < .32) continue; A(i % 3 ? X(rr(.09, .17), h, .14) : new THREE.CylinderGeometry(.05, .06, h, 6), [st2, wd, pm('#7a3a2a'), pm('#44584c')][i % 4], -1.6 + i * .27, y + .02 + h / 2, -1.05); } }
    const tm = skinM('toko', .1), pj = new THREE.Group(); pj.position.set(0, .93, -.62); g.add(pj); put('toko', 'penjual', tm, pj);  const mt = put('toko', 'mata', new THREE.MeshBasicMaterial({ color: '#ffe9a0', fog: false }), pj);
    const lamps2 = [-.84, 0, .84].map((x) => { const lp = new THREE.Group(); lp.position.set(x, 2.5, .3); g.add(lp); A(new THREE.CylinderGeometry(.005, .005, .5, 4), dk2, 0, -.2, 0, lp); A(new THREE.CylinderGeometry(.03, .13, .1, 10, 1, true), pm('#2b3a33'), 0, -.46, 0, lp).material.side = THREE.DoubleSide; const bb = new THREE.Mesh(new THREE.IcosahedronGeometry(.032, 1), new THREE.MeshBasicMaterial({ color: '#ffdf9f', fog: false })); bb.position.y = -.49; lp.add(bb);
      const cone = new THREE.Mesh(new THREE.CylinderGeometry(.07, .36, 1.0, 14, 1, true), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vertexShader: 'varying float h; void main(){ h = uv.y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying float h; void main(){ gl_FragColor = vec4(vec3(1., .72, .38) * h * h * ' + (x ? '.045' : '.01') + ', 1.); }' })); cone.position.y = -1.0; lp.add(cone);
      const sl = new THREE.SpotLight('#ffc27a', 8.5, 2.6, .25, .75, 1.3); sl.position.set(x * .94, 2.05, 1.05); sl.target.position.set(x, 1.12, .26); s.add(sl, sl.target); return [lp, sl]; });
    const l1 = new THREE.PointLight('#8fa8b0', .11, 2.2, 1.4); l1.position.set(-.35, 2.0, .35); s.add(l1); const l2 = new THREE.PointLight('#ffb070', .2, .95, 1.5); l2.position.set(0, 1.42, .42); s.add(l2, new THREE.HemisphereLight('#3a4a52', '#0c0806', .1));
    // tiga barang dagangan
    const it = {}; { const q = it.speaker = new THREE.Group(); A(X(.3, .2, .18), pm('#39433f'), 0, .1, -.06, q); A(new THREE.CylinderGeometry(.17, .045, .24, 10, 1, true), pm('#a8412c'), 0, .3, .08, q).rotation.x = 1.35; q.children[1].material.side = THREE.DoubleSide; A(new THREE.CylinderGeometry(.045, .045, .1, 8), st2, 0, .27, -.07, q).rotation.x = 1.35; for (const x of [-.08, .08]) A(new THREE.CylinderGeometry(.022, .022, .03, 7), pm('#e6dcc0'), x, .1, .04, q).rotation.x = 1.571; }
    { const q = it.kaca = new THREE.Group(); for (const y of [.02, .4]) A(X(.58, .035, .04), pm('#2b2f2e'), 0, y, 0, q); for (const x of [-.275, .275]) A(X(.035, .4, .04), pm('#2b2f2e'), x, .21, 0, q); const gl = new THREE.Mesh(new THREE.PlaneGeometry(.54, .37), new THREE.MeshBasicMaterial({ color: '#9cc4cc', transparent: true, opacity: .3, side: THREE.DoubleSide, depthWrite: false })); gl.position.y = .21; q.add(gl); for (const [x, w] of [[-.1, .05], [0, .02]]) { const k = new THREE.Mesh(new THREE.PlaneGeometry(w, .36), new THREE.MeshBasicMaterial({ color: '#e8f6f6', transparent: true, opacity: .5, side: THREE.DoubleSide, depthWrite: false })); k.position.set(x, .21, .004); k.rotation.z = -.35; k.scale.y = .92; q.add(k); } }
    { const q = it.batu = new THREE.Group(); put('toko', 'karung', tm, q).scale.setScalar(1.25); for (let i = 0; i < 7; i++) A(lump(.055, i * 5), pm('#26282b'), Math.cos(i * 1.1) * .07, .37 + (i % 2) * .025, Math.sin(i * 1.1) * .07, q); for (let i = 0; i < 3; i++) A(lump(.045, i * 9), pm('#26282b'), -.24 + i * .06, .035, .2 - i * .03, q); }
    { const q = it.lakban = new THREE.Group(); for (const [y, r, c] of [[.06, 0, '#8d9490'], [.17, .5, '#7c8783']]) { const o = A(new THREE.TorusGeometry(.13, .05, 8, 18), pm(c, .08, null), 0, y, 0, q); o.rotation.x = Math.PI / 2; o.scale.z = 1.05; } A(new THREE.CylinderGeometry(.085, .085, .19, 16, 1, true), pm('#a07a48'), 0, .115, 0, q).material.side = THREE.DoubleSide; A(X(.012, .09, .16), pm('#a8b0ac'), .18, .13, .09, q).rotation.y = .5; }
    { const q = it.kampas = new THREE.Group(); for (const s of [-1, 1]) { const o = A(new THREE.TorusGeometry(.17, .045, 6, 12, 2.1), pm(s < 0 ? '#4a4038' : '#5a3a28'), s * .03, .17, 0, q); o.rotation.set(0, 0, s > 0 ? -1.05 : 2.09); o.scale.z = 1.6; } A(new THREE.CylinderGeometry(.03, .03, .2, 8), st2, 0, .17, 0, q).rotation.x = Math.PI / 2; A(X(.26, .03, .16), pm('#7a2a1a'), 0, .015, 0, q); }
    { const q = it.lampu = new THREE.Group(); const o = A(new THREE.CylinderGeometry(.15, .09, .17, 14, 1, true), st2, 0, .2, .02, q); o.rotation.x = Math.PI / 2; o.material.side = THREE.DoubleSide; const l = new THREE.Mesh(new THREE.CircleGeometry(.14, 16), new THREE.MeshBasicMaterial({ color: '#ffe7b0' })); l.position.set(0, .2, .09); q.add(l); A(new THREE.TorusGeometry(.15, .016, 6, 16), pm('#a8803c'), 0, .2, .105, q); A(X(.05, .1, .05), pm('#33393a'), 0, .04, 0, q); A(X(.22, .025, .14), pm('#33393a'), 0, .012, 0, q); }
    { const q = it.peluru = new THREE.Group(), nM = skinM('senapan', .07); A(X(.30, .13, .17), pm('#7a2a1c'), 0, .065, -.02, q); A(X(.31, .035, .18), pm('#c9a45a'), 0, .10, -.02, q); for (let i = 0; i < 8; i++) { const o = put('senapan', 'selongsong', nM, q, -.105 + (i % 4) * .07, .125, -.055 + (i >> 2) * .07); o.rotation.x = Math.PI / 2 * -1 + Math.PI; o.scale.setScalar(2.5); } { const o = put('senapan', 'selongsong', nM, q, .10, .03, .13); o.scale.setScalar(2.5); o.rotation.y = 1.2; } }
    { const q = it.pelor = new THREE.Group(), jm = skinM('senjata', .08); A(X(.30, .10, .17), pm('#3f4a35'), 0, .05, -.02, q); A(X(.31, .022, .18), pm('#8f8a62'), 0, .092, -.02, q); for (let i = 0; i < 8; i++) { const o = put('senjata', 'pelor', jm, q, -.105 + (i % 4) * .07, .085, -.055 + (i >> 2) * .07); o.rotation.x = Math.PI / 2; o.scale.setScalar(2.5); } for (const [x, w] of [[.08, 1.25], [-.02, 1.7]]) { const o = put('senjata', 'pelor', jm, q, x, .02, .13); o.scale.setScalar(2.5); o.rotation.y = w; } }
    { const q = it.baterai = new THREE.Group(), jm = skinM('senjata', .08); for (const [x, z, w, sc] of [[-.085, 0, .4, 2.5], [.09, .02, 2.2, 2.5]]) { const o = put('senjata', 'baterai', jm, q, x, 0, z); o.scale.setScalar(sc); o.rotation.y = w; } }
    for (const [k, sc, y] of [['perban', 2.9, 0], ['medkit', 1.45, 0], ['pinset', 3.3, 0]]) { const q = it[k] = new THREE.Group(), a = GD.obatM[k](); a.scale.setScalar(sc); q.add(a); if (k === 'perban') { const b = GD.obatM.perban(); b.scale.setScalar(2.4); b.position.set(-.14, .115, .13); b.rotation.set(Math.PI / 2 - .15, 0, .6); q.add(b); } if (k === 'medkit') { a.rotation.x = .0; } if (k === 'pinset') { a.position.set(0, .06, .02); a.rotation.set(-.55, 0, 0); a.position.y = .14; A(X(.20, .10, .24), pm('#3a2a20'), 0, .05, -.04, q); } }
    for (const q of Object.values(it)) { q.visible = false; g.add(q); }
    const cam = new THREE.PerspectiveCamera(42, 2, .05, 20), base = new THREE.Vector3(0, 1.58, 2.12);
    return { s, cam, it, pj, spot(i, y = 1.24) { const v = new THREE.Vector3((i - 1) * .84, y, .32).project(cam); return [(v.x + 1) / 2, (1 - v.y) / 2]; }, update(t, S, shop) { cam.position.set(Math.sin(t * .5) * .03, base.y + Math.sin(t * .8) * .01, base.z); cam.lookAt(0, 1.13, 0); lamps2.forEach(([lp, sl], i) => { const a = Math.sin(t * 1.1 + i * 1.7) * .035; lp.rotation.z = a; sl.target.position.x = sl.position.x + a * 1.2; sl.intensity = (S.sel < 0 || S.sel === undefined ? 8 : S.sel === i ? 12 : 2.6) * (1 + Math.sin(t * 9 + i * 4) * Math.sin(t * 2.7) * .06); }); pj.visible = !S.pr?.gratis; const b = t % 4.6 > 4.45; mt.scale.set(1, b ? .05 : 1, 1); mt.position.y = b ? .62 : 0; pj.rotation.y = Math.sin(t * .4) * .1; pj.position.y = .93 + Math.sin(t * 1.3) * .008; for (const k in it) { const i = shop.indexOf(k), q = it[k]; q.visible = i >= 0; if (i >= 0) { const on = S.sel === i ? 1 : 0; q.userData.a = (q.userData.a || 0) + (on - (q.userData.a || 0)) * .16; q.scale.setScalar(1.04 + q.userData.a * .08); q.position.set((i - 1) * .84, 1.02 + q.userData.a * .07 + Math.sin(t * 1.4 + i) * .006, .28 + q.userData.a * .04); q.rotation.y = t * (on ? 1.1 : .45) + i * 2; } } } };
  })();
  function dispose() { scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); if (o.material) { for (const v of Object.values(o.material)) if (v?.isTexture) v.dispose(); o.material.dispose(); } }); sun.dispose(); }
  return { scene, out, man, mjd, bos: BOS, kabut: KABUT, bosKatup: KTP, kios, PR, TRN, arms, gA, Hand, tembak, ciprat, update, dispose, st, snap, name, horror };
}

/* ================================================================== */
/* Pasca-proses: satu jalur ringkas, shader berbeda per gaya           */
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const COMMON = `
 precision highp float; varying vec2 vUv; uniform sampler2D tC, tD, tN, tA; uniform vec2 res; uniform mat4 iP; uniform float px, t, lk, dt2, tr;
 float lin(vec2 u){ float d = texture2D(tD,u).x; vec4 v = iP * vec4(u*2.-1., d*2.-1., 1.); return -v.z/v.w; }
 vec3 col(vec2 u){ return texture2D(tC,u).rgb; }
 vec3 s(vec3 c){ c = clamp(c,0.,1.); return mix(c*12.92, 1.055*pow(c,vec3(1./2.4))-.055, step(.0031308,c)); }
 vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
 vec3 sat(vec3 c, float k){ return mix(vec3(dot(c,vec3(.2126,.7152,.0722))), c, k); }
 float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
 float ao(){ float d = lin(vUv), a = 0., w = 0.; for(int y=-2;y<=2;y++) for(int x=-2;x<=2;x++){ vec2 u = vUv + vec2(x,y)*2./res; float g = exp(-abs(lin(u)-d)*18.)+.001; a += texture2D(tA,u).r*g; w += g; } return a/w; }
`;
const POST = {
  horor: `float b4(vec2 p){ p = mod(floor(p),4.); vec4 m = p.y<1.?vec4(0,8,2,10):p.y<2.?vec4(12,4,14,6):p.y<3.?vec4(3,11,1,9):vec4(15,7,13,5); return ((p.x<1.?m.x:p.x<2.?m.y:p.x<3.?m.z:m.w)+.5)/16.-.5; }
    float h1(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); } float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
    /* luka: warna memudar, tepi layar tertutup percikan dan lelehan darah yang berdenyut mengikuti jantung (dt2) */
    vec3 luka(vec3 c){ if(lk < .01) return c; vec2 p = vUv*vec2(res.x/res.y,1.); float k = lk + dt2*.10*lk; c = mix(vec3(dot(c,vec3(.3,.59,.11)))*vec3(1.06,.92,.90), c, 1.-k*.55); vec2 q = abs(vUv-.5)*2.; float e = pow(pow(q.x,2.6)+pow(q.y,2.6),1./2.6), n = vn(p*7.)*.55+vn(p*17.)*.30+vn(p*41.)*.15; float v = smoothstep(1.08-k*.30, 1.24-k*.25, e+(n-.5)*.58);
      float cx = floor(p.x*34.), r = h1(vec2(cx,3.)); if(r > .62){ float l = (r-.62)*2.6*k*(.45+.9*abs(vUv.x-.5)*2.), w = abs(fract(p.x*34.)-.5), y = 1.-vUv.y; v = max(v, step(y, l)*step(w, .34*(1.-y/max(l,.01)*.55))*.95); v = max(v, 1.-smoothstep(.30,.42,length(vec2(fract(p.x*34.)-.5,(y-l)*34.*.55)))); }
      vec2 g = p*9.; vec2 i = floor(g); float a = h1(i+7.); vec2 o = vec2(h1(i),h1(i+3.))*.6+.2; v = max(v, step(1.-k*.30*smoothstep(.35,1.,e), a)*(1.-smoothstep(.10+.16*h1(i+9.),.16+.18*h1(i+9.),length(fract(g)-o)))); return mix(c, vec3(.045,.002,.002)+vec3(.085,.004,.003)*n*(.6+.9*dt2), clamp(v,0.,1.)*(.84+.14*k)); }
    void main(){ vec3 c = luka(col(vUv)*1.15); c = c/(1.+max(0.,max(c.r,max(c.g,c.b))-.7)*.7); vec2 q = vUv-.5; c *= 1.-dot(q,q)*.75; c = s(sat(c,.92)); c += vec3(.004,.012,.018); c = pow(clamp(c,0.,1.), vec3(tr)); c = floor(c*31.+b4(gl_FragCoord.xy)*.95+.5)/31.; gl_FragColor = vec4(clamp(c,0.,1.),1.); }`,
};
const AO = `void main(){ vec4 h = iP*vec4(vUv*2.-1., texture2D(tD,vUv).x*2.-1., 1.); vec3 p = h.xyz/h.w; if(-p.z > 5.){ gl_FragColor = vec4(1.); return; }
  vec3 n = normalize(cross(dFdx(p),dFdy(p))); float a = 0., g = ign(gl_FragCoord.xy), R = .11;
  for(int i=0;i<14;i++){ float f = (float(i)+g)/14., th = float(i)*2.39996+g*6.283; vec2 u = vUv + vec2(cos(th),sin(th))*f*R*vec2(px,t)/(-p.z); vec4 k = iP*vec4(u*2.-1., texture2D(tD,u).x*2.-1., 1.); vec3 v = k.xyz/k.w-p; float l = length(v)+1e-5; a += max(0., dot(n,v)/l-.12)*smoothstep(R*1.6,R*.3,l); }
  gl_FragColor = vec4(vec3(clamp(1.-a/14.*2.1,0.,1.)),1.); }`;

export class Cabin {
  constructor(cv) {
    this.r = new THREE.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance' });
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFSoftShadowMap; this.r.shadowMap.autoUpdate = false; this.r.autoClear = true;
    this.cam = new THREE.PerspectiveCamera(60, 1, .05, 900); this.cam.rotation.order = 'YXZ'; this.yaw = this.pitch = 0; this.tyaw = this.tpitch = 0;
    this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.q); this.qc = new THREE.Camera();
    this.u = { tC: { value: null }, tD: { value: null }, tN: { value: null }, tA: { value: null }, res: { value: new THREE.Vector2() }, iP: { value: new THREE.Matrix4() }, px: { value: 1 }, t: { value: 0 }, lk: { value: 0 }, dt2: { value: 0 }, tr: { value: 1 } };
    const sm = (f) => new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: VS, fragmentShader: COMMON + f, depthTest: false, depthWrite: false });
    this.pm = Object.fromEntries(Object.entries(POST).map(([k, f]) => [k, sm(f)])); this.am = sm(AO); this.am.uniforms = { ...this.u, px: { value: 1 }, t: { value: 1 } };
    this.nm = new THREE.MeshNormalMaterial(); this.scale = 1; this.clock = 0;
  }
  env() {                                       // pantulan studio: ruang gelap, jendela terang
    if (this.envT) return this.envT; const s = new THREE.Scene(), b = (w, h, d, c, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide })); m.position.set(x, y, z); s.add(m); };
    b(10, 6, 10, '#6d6a60', 0, 0, 0); const W = (c, k) => new THREE.Color(c).multiplyScalar(k); b(6.5, 2.4, .1, W('#e6f1f6', 5), 0, 1, -4.8); b(.1, 2.4, 4, W('#fff0d0', 7), 4.8, 1.1, -1.5); b(.1, 2, 4, W('#dbe9f0', 2.5), -4.8, 1, -1.5); b(2, .1, 2, W('#fff2d8', 3), 0, 2.9, 1);
    const p = new THREE.PMREMGenerator(this.r); this.envT = p.fromScene(s, .02).texture; p.dispose(); return this.envT;
  }
  set(name) {
    if (this.w) this.w.dispose(); this.w = build(name); const st = this.w.st;
    if (st.env) { this.w.scene.environment = this.env(); this.w.scene.environmentIntensity = st.env; }
    this.r.shadowMap.needsUpdate = true; this.size(this.W, this.H, this.dpr);
  }
  size(W, H, dpr) {
    this.W = W; this.H = H; this.dpr = dpr; if (!W || !this.w) return;
    this.r.setPixelRatio(1); const ps = this.w.name === 'ps1'; let w = Math.round(W * dpr * this.scale), h = Math.round(H * dpr * this.scale);
    if (ps) { const hz = this.w.horror, k = (hz ? [290, 430, 640][SET.halus] : 270) / Math.min(W, H * 1.2); w = Math.round(W * k); h = Math.round(H * k); this.w.snap.value.set(w / (hz ? 1.3 : 2), h / (hz ? 1.3 : 2)); }
    this.r.setSize(w, h, false); this.r.domElement.style.imageRendering = ps ? 'pixelated' : 'auto';
    for (const k of ['rt', 'nt', 'at']) this[k]?.dispose();
    this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: ps ? 0 : 4 }); this.rt.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    this.nt = new THREE.WebGLRenderTarget(w, h, { samples: ps ? 0 : 2 }); this.at = new THREE.WebGLRenderTarget(w >> 1, h >> 1);
    this.u.res.value.set(w, h); this.u.px.value = h / (H < 520 ? 620 : 780) * (W < 520 ? .85 : 1);
    const a = W / H, hf = a < 1.15 ? 62 : 0; this.cam.aspect = a; this.cam.fov = this.fov0 = hf ? 2 * Math.atan(Math.tan(hf * Math.PI / 360) / a) * 180 / Math.PI : 55; this.cam.updateProjectionMatrix();
    this.base = a < 1.15 ? -.2 : -.2;
  }
  spot(x, y, z) { const v = (this._v ??= new THREE.Vector3()).set(x, y, z).project(this.cam); return [(v.x + 1) / 2 * this.W, (1 - v.y) / 2 * this.H, v.z < 1]; }
  frame(dt, S) {
    if (!this.w || !this.W) return; this.clock += dt; this.u.tr.value = 2 - SET.terang; const c = this.cam, t = this.clock, k = Math.min(1, dt * 7 + (dt ? 0 : 1));
    this.yaw += (this.tyaw - this.yaw) * k; this.pitch += (this.tpitch - this.pitch) * k;
const e = (x) => x * x * (3 - 2 * x), f = e(S.turn), n0 = S.lean * (1 - f), go = S.v / 11.5, bw = S.sh < 0 ? 0 : Math.exp(-(((S.sh - .31) / .13) ** 2)) * f, bt = S.sh < 0 ? 0 : Math.exp(-(((S.sh - .69) / .13) ** 2)) * f, m = (a, b) => a + (b - a) * f, sk = S.shake * SET.goyang, tall = c.aspect < 1.15;
    c.position.set(Math.sin(t * 1.7) * .004 * go, m(1.62, tall ? 1.56 : 1.72) - bw * .13 - bt * .05 + Math.sin(t * 6.1) * .003 * go + sk * .05 * Math.sin(t * 41), m(.1, tall ? -.62 : -.82) + bw * .13 + bt * .34); c.rotation.set(m(this.base + this.pitch + (S.dead?.k === 'stand' ? Math.min(1, S.dead.t * 3) * .14 : 0), tall ? -.44 : -.6) - n0 * (tall ? .2 : -.02) - bw * .06 + bt * .10, m(this.yaw - n0 * (tall ? 0 : .42), Math.PI), Math.sin(t * 1.3) * .004 * go + sk * .05 * Math.sin(t * 33)); { const T = S.dead?.k === 'stand' ? S.dead.t : 0, w = T > 1 ? 19 * Math.exp(-(T - 1) * 2.6) + Math.max(0, T - 1.93) * 55 : T ? -7 * Math.min(1, T / .9) : 0; if (w !== this.kick) { this.kick = w; c.fov = this.fov0 + w; c.updateProjectionMatrix(); } } c.updateMatrixWorld(); S.cam = c.position; S.camQ = c.quaternion;
    if (S.mode === 'shop') { const z = this.w.kios, r = this.r, u = this.u; u.lk.value = 0; z.cam.aspect = this.W / this.H; z.cam.updateProjectionMatrix(); z.update(t, S, S.pr?.tagih ? [] : S.stock || []); r.setRenderTarget(this.rt); r.render(z.s, z.cam); u.tC.value = this.rt.texture; u.tD.value = this.rt.depthTexture; u.t.value = t % 10; this.q.material = this.pm[this.w.st.post]; r.setRenderTarget(null); r.render(this.qs, this.qc); return; }
    if ((S.mode === 'peron' || S.mode === 'baca' || (S.mode === 'film' && S.film?.di === 'peron') || (S.mode === 'intro' && S.rumah)) && S.pr) { const z = this.w.PR, r = this.r, u = this.u; z.cam.aspect = this.W / this.H; z.cam.fov = (S.pr.fov || 62) + (S.mode === 'peron' && !S.pr.kam ? (SET.fov - 62) * (1 - .8 * (S.gun?.zm || 0)) : 0) - (S.gun?.rc || 0) * 2 + (S.pr.mati ? 10 * Math.min(1, S.pr.mati.t * 2) : 0); z.cam.updateProjectionMatrix(); z.update(dt, t, S); u.lk.value = S.lk || 0; u.dt2.value = S.denyut || 0; r.setRenderTarget(this.rt); r.render(z.s, z.cam); u.lk.value = S.lk || 0; u.tC.value = this.rt.texture; u.tD.value = this.rt.depthTexture; u.t.value = t % 10; this.q.material = this.pm[this.w.st.post]; r.setRenderTarget(null); r.render(this.qs, this.qc); return; }
    this.u.lk.value = 0; this.w.update(dt, t, S); const r = this.r, u = this.u, n = this.w.name; r.shadowMap.enabled = !!this.w.st.shadow;
    c.layers.enable(1); r.setRenderTarget(this.rt); r.render(this.w.scene, c); c.layers.disable(1);
    u.tC.value = this.rt.texture; u.tD.value = this.rt.depthTexture; u.iP.value.copy(c.projectionMatrixInverse); u.t.value = t % 10;
    if (n === 'toon' || n === 'lukis') { const s = this.w.scene, b = s.background; s.background = null; s.overrideMaterial = this.nm; r.setClearColor(0x8080ff, 1); r.setRenderTarget(this.nt); r.render(s, c); s.overrideMaterial = null; s.background = b; u.tN.value = this.nt.texture; }
    if (n !== 'ps1' && n !== 'toon') { const p = c.projectionMatrix.elements; this.am.uniforms.px.value = p[0] * .5; this.am.uniforms.t.value = p[5] * .5; this.q.material = this.am; r.setRenderTarget(this.at); r.render(this.qs, this.qc); u.tA.value = this.at.texture; }
    this.q.material = this.pm[this.w.st.post]; r.setRenderTarget(null); r.render(this.qs, this.qc);
  }
}
