#!/bin/bash
# Bangun index.html dan periksa sintaksnya. Kosong setelah "index.html ... byte" = aman.
cd "$(dirname "$0")/.." && python3 build.py && python3 - <<'P'
h=open('index.html').read(); i=h.index('<script type="module">')+22; j=h.index('</script></body>'); s=h[i:j]
k=s.index('const MODELS = '); e=s.index('\n',k); open('/tmp/c.mjs','w').write(s[:k]+'const MODELS = {};'+s[e:])
P
node --check /tmp/c.mjs 2>&1 | cut -c1-300 | head -8
