#!/bin/bash
# Siapkan alat uji di komputer kerja baru: bash uji/siap.sh
# Hasil: /home/claude/kerja berisi three.js r170 dan huruf Jersey 15 lokal, karena peramban uji tidak bisa membuka CDN.
set -e
K=/home/claude/kerja; mkdir -p $K/font $K/lihat; cd $K
[ -d package ] || { npm pack three@0.170.0 --silent >/dev/null; tar xzf three-0.170.0.tgz; }
[ -d font/package ] || { npm pack @fontsource/jersey-15 --silent >/dev/null; tar xzf fontsource-jersey-15-*.tgz -C font; }
python3 -c "import playwright, PIL" 2>/dev/null || pip install -q --break-system-packages playwright pillow
ls package/build/three.module.js font/package/files/jersey-15-latin-400-normal.woff2
echo siap
