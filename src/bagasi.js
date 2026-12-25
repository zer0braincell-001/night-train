    /* ================= 4: gerbong bagasi =================
       Gerbong paling belakang, hanya untuk mencapai dinamo (dinamo.js). Dinding papan, peti, dan pintu geser terbuka di tengah supaya monster bisa ditendang keluar.
       Ukurannya sama dengan gerbong penumpang, lebih pendek: z -6 (ke depan) sampai 6. Dinamonya digambar cerita_gambar.js. */
    { const X0 = 4.9, X1 = 7.8, XC = 6.35, Z = 6, HW = 2.2, HT = 2.55, mPn = hl(T_('wood'), '#5e4630', 0, { dua: 1 }), mPn2 = hl(T_('wood'), '#3f2c1e'), mAt = hl(T_('wood'), '#4b3a2a', 0, { dua: 1 });
      bangun({
        jenis: 'bagasi', hemi: .34, kabut: [4, 20], kedip: [1], padam: [-1], peluang: 0, lama: 1e9, mulai: [XC, -5.1], buntu: [[X1 - .12, -9, 13.5, 9], [0, -9, X0 + .1, 9], [X0, Z, X1, 27], [X0, -27, X1, -Z]], pintu: [X1, -.95, .95],
        toko: { titik: [0, -90], jual: [0, -60, 0, 0] }, TEMPAT: [], POS: [], GANTUNG: [], MUNCUL: [[XC, 3]], jauh: []
      }, () => {
        lantai(X0, -Z, X1, Z, hl(T_('wood'), '#4a3a2b'), .7, 0);
        for (const [x, s] of [[X0, 1], [X1, -1]]) for (const [a, b] of s > 0 ? [[-Z, Z]] : [[-Z, -.95], [.95, Z]]) {
          for (let y = .13; y < HW; y += .262) add2(RB(.05, .25, b - a, .015, 1), mPn, x - s * .02, y, (a + b) / 2); for (let z = a + .04; z <= b; z += (b - a) / Math.round((b - a) / 1.4)) add2(RB(.08, HW, .09, .02, 1), mPn2, x + s * .03, HW / 2, z); add2(RB(.09, .1, b - a, .03, 1), mPn2, x + s * .02, HW, (a + b) / 2); add2(RB(.03, HW + .1, b - a, .01, 1), mPn2, x - s * .055, HW / 2, (a + b) / 2); KOT.push([s > 0 ? x - .2 : x - .02, a, s > 0 ? x + .06 : x + .2, b, 3]); }
        // atap papan melengkung
        for (let i = 0; i < 9; i++) { const u = (i + .5) / 9 * 2 - 1, y = HW + (HT - HW) * (1 - u * u), o = add2(RB(.41, .04, Z * 2 + .1, .01, 1), mAt, XC + u * 1.45, y, 0); o.rotation.z = -u * .46; } for (let z = -Z + .1; z <= Z; z += 1.95) add2(TB(Array.from({ length: 9 }, (_, i) => { const u = i / 4 - 1; return [XC + u * 1.45, HW - .05 + (HT - HW) * (1 - u * u), z]; }), .035, 14, 6), mPn2);
        // dinding ujung; pintunya di depan saja
        for (const [z, s] of [[-Z, 1], [Z, -1]]) { for (let i = 0; i < 11; i++) { const x = X0 + .13 + i * .264; if (s > 0 && Math.abs(x - XC) < .42) { add2(RB(.25, .5, .05, .015, 1), mPn, x, 2.24, z); continue; } add2(RB(.25, HT - .05, .05, .015, 1), mPn, x, HT / 2, z); } KOT.push([X0 - .2, s > 0 ? z - .3 : z - .03, X1 + .2, s > 0 ? z + .03 : z + .3, 3]); }
        { const q = new THREE.Shape(); q.moveTo(-.4, .02); q.lineTo(.4, .02); q.lineTo(.4, 1.98); q.lineTo(-.4, 1.98); add2(U(new THREE.ExtrudeGeometry(q, { depth: .05, bevelEnabled: false }), .8), hl(T_('wood'), '#6a4228'), XC, 0, -Z - .02); for (const y of [.3, 1.6]) add2(RB(.74, .09, .03, .01, 1), mPn2, XC, y, -Z + .045); add2(LT([[0, 0], [.028, .006], [.034, .03], [.022, .055], [0, .06]], 10), mKn, XC + .31, .98, -Z + .03).rotation.x = Math.PI / 2; } teks2(['GERBONG 1'], 200, 40, 30, '#17302c', '#e8dfc2', XC, 2.13, -Z + .04, 0, .55);
        // pintu geser: rel di atas, daunnya terdorong ke belakang, garis bahaya di lantai
        add2(RB(.05, .06, 4.2, .015, 1), mBs, X1 - .06, 2.12, 1.0); for (let i = 0; i < 6; i++) add2(RB(.05, .30, 1.7, .012, 1), hl(T_('wood'), '#6e3a26'), X1 - .10, .20 + i * .31, 1.85); balok([X1 - .14, .1, 1.05], [X1 - .14, 1.86, 2.65], .03, .1, mPn2); for (let i = 0; i < 9; i++) add2(RB(.20, .008, .13, .003, 1), i % 2 ? mGl : mKn, X1 - .14, .008, -.84 + i * .21);
        // peti, karung, dan barang mereka yang tertinggal
        const pt = (x, z, w, h, r = 0) => { add2(RB(w, h, w, .035, 1), mKy, x, h / 2, z, r); for (const y of [.07, h - .07]) add2(RB(w + .04, .07, w + .04, .02, 1), mKy2, x, y, z, r); KOT.push([x - w / 2 - .03, z - w / 2 - .03, x + w / 2 + .03, z + w / 2 + .03, h]); };
        pt(X0 + .42, -4.6, .7, .7, .06); pt(X0 + .40, -3.75, .62, .55, -.08); pt(X1 - .45, -3.2, .74, .8, .05); pt(X0 + .42, 1.3, .7, .62, .1); pt(X0 + .40, 2.1, .6, .9, -.05); pt(X1 - .42, 3.6, .66, .6, .04); brs('koper', X0 + .42, .70, -4.6, .4, .9); brs('koper', X1 - .45, .80, -3.2, 1.7, .85); brs('koper', X0 + .42, .62, 1.3, -.3, 1); brs('koper', X0 + .3, 0, -1.6, Math.PI / 2, 1); brs('koper', X0 + .3, 0, -.9, Math.PI / 2 + .2, .85); brs('ember', X1 - .3, 0, -4.9, .4); brs('kendi', X0 + .4, .55, -3.75, 1); brs('lentera', X1 - .42, .60, 3.6, .3);
        lampu(XC, 2.18, -3.6, 4.6, 6, '#ffc47c', 'telanjang', { L: .14 }); lampu(XC, 2.18, 2.7, 5.2, 7, '#ffc47c', 'telanjang', { L: .14 }); lampu(X1 - .42, .725, 3.6, 2.6, 4.6, '#ffb050', 'lentera'); lampu(X1 + 1.3, 1.7, 0, 3.4, 5.5, '#8fb4cc', 'bulan');
      });
    }
