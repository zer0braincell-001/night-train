#!/bin/bash
# u.sh skrip.js [keluar.png] [kolom] [baris] : jalankan satu skrip uji terhadap index.html, ringkas. Awali dengan CERITA=1 untuk uji cerita.
D="$(cd "$(dirname "$0")" && pwd)"; J="$(realpath "$1")"
timeout 580 python3 "$D/shot.py" "$D/../index.html" ${2:-/tmp/x.png} ${3:-2} "$J" 2>&1 | grep -av "^  File\|^    \|^Trace" | cut -c1-400 | tail -${4:-45}
