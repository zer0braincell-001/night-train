# Train To Jebres (dulu "Kereta malam" / "Jalur Kemarin"): catatan serah terima

Game horor masinis, gaya PS1, landscape, satu halaman HTML dengan three.js r170.
Halaman yang sedang dipakai: https://claude.ai/artifact/3YLhb963sWsZu133nGHsdB
Perbarui halaman itu, jangan membuat halaman baru.
Pindah akun Claude: baca `serah-terima/BACA-DULU.md` dulu. Halaman di atas milik akun lama, jadi akun baru membuat satu halaman baru dan mencatat alamatnya di sini.

## Cara kerja berkas
- `src/scene.js`: dunia 3D, model, tangan, kereta lain, kios, pasca-proses.
- `src/stasiun.js` (alat bangun + stasiun besar), `src/halte.js`, `src/runtuh.js`: tiga stasiun. `src/rangka.js`, `src/peron.js`, `src/peron_main.js`: rangka badan, gambar peron, aturan peron. `src/luka.js`: luka per anggota badan, panel badan, mengobati. `src/gerbong.js` bangunan dalam gerbong, `src/gerbong_gambar.js` yang bergerak di sana, `src/gerbong_main.js` aturan gerbong dan monster memangsa penumpang. `src/kelelawar.js` gambar kelelawar, `src/kelelawar_main.js` aturan kelelawar dan tendangan. Urutan muat ada di build.py.
- `src/cerita.js` cerita, simpanan, kejadian per peron, kios gratis dan tagihan, akhir. `src/film.js` cutscene. `src/dinamo.js` listrik kereta mati. `src/bagasi.js` gerbong bagasi. `src/cerita_gambar.js` benda cerita (surat, buku, mesin, dinamo), topi, jarik, dan fajar. `src/sepur.js` lokomotif uap dan hiasan gerbong kayu.
- `src/page.html`: UI, simulasi kereta, suara. Angka yang boleh disetel ada di objek `T` dan `ITEMS`.
- `model/`: hasil Blender (geometri JSON + tekstur). `blender/`: skrip pembuatnya.
- `python3 build.py` menggabungkan semuanya jadi `index.html`, yang diterbitkan.
- Model dibuat ulang dengan `pip install bpy scikit-image`, lalu dari folder `blender/`:
  `python3 sculpt.py 256 palang` (juga `256 gumpal`, `384 toko`, `512 tangan`, `512 maut`, `512 darat`, `512 seruduk`, `512 orang`, `384 kelelawar`, `256 tungkai`), `python3 kabin.py`, `python3 kereta.py`, `python3 senapan.py`, `python3 senjata.py` (butuh senapan.py di folder yang sama), `python3 barang.py`. Salin hasilnya ke `model/`.
- `uji/uji.py`: uji cepat tanpa layar.

- `src/depan.html` (tampilan) dan `src/depan.js`: layar pembuka dan layar depan. `src/panduan.js`: buku panduan dan pencapaian. `src/latihan.js`: latihan. `blender/huruf.py`: huruf judul "Jebres" (dibuat sendiri). `blender/logo.py`: logo dan ikon. `blender/potret.py`: gambar buku, difoto dari model gim sendiri (bangun `index.html` dulu, jalankan, lalu bangun lagi).

## Aturan yang sudah diputuskan
- Selalu landscape. Ponsel tegak: layar diputar 90 derajat otomatis.
- Tanpa aset unduhan. Semua geometri, tekstur, dan suara dari kode atau skrip Blender.
- Tidak ada malam yang diulang. Ide hantu rekaman sudah ditinggalkan.
- UI bergaya PS1: font Jersey 15, bingkai timbul, pola bintik. Bilah atas hanya uang (logo koin emas), batu bara, kaca (di peron: darah). Jarak ada di dasbor, status speaker di alatnya.
- Tombol Tembak dan Tendang punya logo piksel di atas tulisannya (`src/ikon.css`, dibuat `blender/ikon.py` dari model senapan dan tungkai sendiri; jalankan ulang dengan `THREE_LOKAL=/folder/three python3 ikon.py`, lalu build). Saat tombol mati, logonya ikut abu-abu. Jangan kembali ke teks saja.
- Tombol Suara diganti tombol jeda (kanan atas, `jeda()` di page.html). Suara dinyalakan atau dimatikan di layar jeda. Keluar dari halaman saat bermain juga menjeda.
- Peluru dan baterai ditampilkan sebagai angka saja.
- Rem dan speaker dipencet langsung di kabin, dengan bingkai penanda.
- Senapan hanya untuk monster di peron. Di gerbong hanya alat kejut dan tendangan (keputusan Claude, belum ditanyakan). Lawan monster rel adalah rem, lawan monster kaca adalah speaker.
- Batu bara di belakang, minigame jarum di busur merah.
- Ukuran tangan sudah disetujui dan jadi patokan semua alat.
- Tulisan harus kecil, pendek, dan seimbang: pesan 21px paling panjang satu kalimat, tombol 18 sampai 23px. Jangan menambah kalimat penjelasan di layar.
- Permukaan yang ditempel di permukaan lain (kaca, papan, gambar, plat) harus sejajar dengan alasnya dan memakai `tempel(bahan)`; kalau tidak, berkedip saat kamera bergerak. Cek dengan `uji/kedip.js` (piksel merah muda = berkedip; garis tepi tipis itu wajar, bidang penuh berarti rusak).
- Bentuk jangan kotak-kotak: pakai lengkung, sudut tumpul, dan bayangan halus. Gerak jangan kaku.

## Layar depan, latihan, buku, pencapaian (permintaan pemilik, 25 Des 2026)
- **Alur**: pembuka (ketuk = layar penuh, kunci mendatar, suara) -> layar depan -> main. Layar penuh boleh ditolak peramban (iPhone tidak punya); permainan tetap jalan. Latar layar depan adalah peron sungguhan: `S.mode` tetap `intro`, `S.rumah = 1`. Lampunya berkedip tiap 13 detik dan orang di peron sudah pindah tempat.
- Huruf "Jebres" hanya untuk judul dan nama; kalimat tetap Jersey 15. Huruf O di logo = lampu lokomotif bermata. Sosok di cahayanya sengaja ragu, orang atau monster.
- **Buku panduan** (32 isi: makhluk, barang, tanda). Isi terbuka hanya kalau benar-benar ditemui: makhluk terlihat di depan mata, barang diambil atau dibeli, tanda saat kedoknya dibuka. Tambah isi di `BUKU`, gambarnya di `POTRET`, pencatatannya `catatB(id)`.
- **Pencapaian** (29, `CAPAI`, dicatat `capai(id)`). Yang membocorkan cerita bertanda rahasia. `G.st` menghitung kelewatan peron dan tembakan sepanjang satu cerita; simpanan lama tidak punya, jadi tiga pencapaian tamat tertentu butuh mulai dari awal.
- Buku (`ttj-buku`) dan pencapaian (`ttj-capai`) disimpan terpisah, jadi tidak hilang saat mulai dari awal.
- **Latihan** (`BAB` di `src/latihan.js`; 26 Des 2026, pemilik: 18 langkah terlalu sedikit): lima bagian, 44 langkah. Peron; Luka dan kios (perban, kotak obat, pinset, belanja, acak); Kereta (tungku, rem, corong, corong rusak dan pasang cadangan); Karcis (cocokkan, sahkan, kedok, tendang keluar pintu); Listrik mati (lorong, penjaga, engkol). Tombol Latihan membuka daftar bagian: pilih satu atau semua berurutan; yang selesai ditandai (`ttj-bab`). Pencapaian Lulus = kelimanya selesai. Permainan sungguhan yang urutannya diatur: tidak bisa mati, tidak menyimpan, tidak mengisi buku. Tiap bagian menyiapkan panggungnya sendiri. Langkah dirujuk lewat `id`, bukan nomor. `tuju()` = penanda segitiga kuning (`#pnh`). `bolehL()` mengunci pintu yang belum gilirannya.
- **Setelan** (26 Des 2026, pemilik: lebih banyak yang bisa diubah, terserah pengembang): empat bagian. Kontrol (kepekaan geser, mouse, membidik; balik atas bawah; ukuran tombol; letak analog), Gambar (kecerahan, kehalusan, lebar pandang, goyangan, batas 30 fps, penghitung fps), Suara (nyala, semua, kereta, jeritan orang, dengung tegang), Permainan (kesulitan, petunjuk, bidikan, teks, getar). Nilai di `src/setelan.js` (`SET`, disisipkan sebelum `scene.js`), layarnya di `src/setelan_layar.js` (`BARIS`; menambah setelan = satu baris). Tersimpan di `ttj-setelan`, terpisah dari simpanan permainan; nilai bawaan harus sama dengan permainan tanpa setelan. Kesulitan hanya mengubah sakitnya serangan (0,6 / 1 / 1,4) dan darah monster (0,8 / 1 / 1,2), tidak berlaku di latihan. Bagian Gambar tembus pandang supaya perubahannya langsung kelihatan. Tes: `uji/setelan.py folder [lebar tinggi]`.
- **Bahasa** (permintaan pemilik, 26 Des 2026): Indonesia dan Inggris, di Setelan > Permainan; bawaan Indonesia. Permainan tetap ditulis dalam bahasa Indonesia; Inggrisnya lapisan tampilan. Kamusnya `src/inggris.txt` (`Indonesia | Inggris`, `{}` = bagian yang berubah). **Setiap kalimat baru di layar harus ditambahkan ke sana**; yang terlewat bisa dilihat di `bahasaUji.luput`. Tulisan yang diketik huruf demi huruf: `tr()` dulu, lalu `ketik()`. Papan nama dan poster di dunia permainan sengaja tetap bahasa Indonesia. Cek: `BAHASA=en python3 uji/depan.py folder`.
- **Musik** (permintaan pemilik, 26 Des 2026): suara kereta di layar depan dibuang, diganti musik; lagu lain untuk akhir baik (`pulang`, `jebres`) dan buruk (`tertipu`, `tinggal`). Buatan sendiri: `python3 musik/lagu.py` menulis `model/lagu_*.mp3`; diputar oleh `src/musik.js` dari keadaan permainan. Satu tema (senandung ibu) di ketiganya: laras pelog di layar depan, pindah ke mayor di akhir baik, tidak pernah selesai di akhir buruk. Selama bermain tidak ada musik. Cek: `python3 uji/musik.py`.
- **Tombol suara tidak ada di layar jeda** (permintaan pemilik); ada di layar depan dan Setelan.
- **Latihan terkunci per langkah** (permintaan pemilik, 26 Des 2026: jangan ada yang bisa bikin pemain melenceng). `IZIN` di `src/latihan.js` menyebut kendali yang boleh di tiap langkah; sisanya disembunyikan atau redup dan tidak berfungsi, termasuk lewat keyboard. Jalan, menengok, jeda, dan Keluar selalu boleh. **Langkah baru wajib punya baris di `IZIN`.** Orang lain tidak bisa diajak bicara dan tidak bisa kena tembak atau tendang. Menendang keluar pintu lebih longgar di latihan (`kePintu`). `uji/depan.py` memencet semua tombol yang salah di setiap langkah (`bandel`).
- **Kaki tendangan** (laporan pemilik: kebalik): pergelangannya diluruskan waktu menendang (`tekukKaki` di `src/peron.js`), jadi ujung sepatu menunjuk ke depan.
- **Benda tidak boleh saling menembus** (laporan pemilik, 26 Des 2026: bangku peron masuk dinding; "lumayan krusial"). Bangku di dinding depan dimajukan (`xB` di `src/stasiun.js`), tempat duduk ikut (`POS`, `IBU_D`). Setiap menambah atau memindah benda di stasiun, jalankan `python3 uji/masuk.py 2` (ambang 2 cm; bisa ditambah nama, misalnya `bangku pot`). Yang wajar dibiarkan: sambungan dinding dan atap, puing yang menumpuk, akar, alang-alang.
- **Listrik mati pasti terjadi**: begitu jatuh tempo, kejadian lain mengantre di belakangnya dan stasiun menunggu kalau perlu (`langkahDinamo`). Sebelumnya sekitar 1 dari 100 jalur pendek terlewat.
- Uji: `uji/depan.py folder [lebar tinggi]`, `uji/buku.js` (pakai `CERITA=1`).

## Nama monster (dari pemilik, 25 Des 2026)
Di layar selalu pakai nama ini; id di kode tetap yang lama.
Devouris = `darat` (menggigit), Bashor = `seruduk`, Vitracore = `gumpal` (jendela), Voltex = `asam` (menabrakkan diri, racun), Ruptor = `tukik` (menukik lalu naik), Resonix = `sonar`, Tharvok = `palang` (harus direm). Di catatan ini nama lama masih dipakai untuk menunjuk kodenya.

## Bos: Ferrox (permintaan pemilik, 26 Des 2026)
Diminta: di ujung jalan sebelum Jebres, Jebres dihancurkan bos, dua fase (kereta dan peron), mekaniknya tidak bergantung senjata api. Nama "Ferrox" dan wujudnya (daging hangus di bangkai lokomotif, lampu bermata seperti logo) usulan Claude; pemilik bilang aman. Dia bukan makhluk yang tertabrak di pembuka; keraguan itu tetap dibiarkan.
- `src/bos_main.js` aturan dan suara (angka di `BO_`), `src/bos_gambar.js` rangka (`BOS`), uap dan api (`KABUT`), katup, gerak kedua fase. Model: `python3 sculpt.py 512 ferrox`. `G.bos`: 0 belum, 1 fase 1 lewat, 2 mati.
- **Fase 1, jalur 7** (`S.bos`, mulai di 30% jalur): matanya mengunci lalu melompat -> rem setelah aba-aba (rem yang sudah ditahan dari tadi tidak dihitung). Lalu meraung -> samakan corong. Pening -> dua lemparan batu bara tepat -> ditabrak. Tiga kali, makin cepat, nada raungnya makin bergeser. Tidak ada senjata sama sekali.
- **Cutscene `runtuh`**: Jebres utuh, lalu ditimpa bos. Setelah itu Jebres memakai denah runtuh (2), juga di keempat akhir. Pembuka tetap memakai Jebres utuh.
- **Fase 2, peron** (`S.pr.bos`, kejadian `bos`): cahaya matanya mengikuti lalu mengunci -> menghindar. Tangannya tersangkut di lantai; kalau dekat katup uap yang terisi, buka katupnya -> dia tersungkur -> empat tendangan ke inti. Tiga kali. Setelah inti pertama pecah dia menyembur api: berlindung di balik tembok, tiang, atau puing (2,3 detik aba-aba; tempat berlindung terjauh 4,6 m), atau lari menyamping. Senapan cuma melukai inti yang terbuka; alat kejut memperpanjang waktu.
- **Badan**: sejak 26 Des 2026 Ferrox punya kaki (`paha`, `betis`, `kaki`), diminta pemilik karena lompatannya aneh tanpa kaki. Fase 1 dia berlari merangkak mundur; tangan dan kaki menapak di tanah lewat `pasang({ g: 1 })` (titik tidak ikut membungkuk), jangan kembali ke titik ruang badan karena lengannya jadi terlipat. Kalah di kereta: kepalanya masuk ke kabin dan menelan kamera.
- **Sisi kiri = cermin**: lengan dan kaki kiri memakai `scale.x = -1` di pangkalnya. Hanya sendi di bawah pangkal yang putarannya dibalik (`cermin`). Dulu pangkalnya ikut dibalik, jadi tangan kiri meleset 76 cm dan kaki kiri 1,1 m, dan dia terlihat pincang.
- **Lari** (`ayun` di `rupaBos1`): tiap telapak diam di tanah selama 38% putaran, lalu diangkat. Panjang langkah `PJ` terikat ke jarak kereta, jadi tidak meluncur. Uji: `uji/ferrox.js` (ujung tepat kiri dan kanan, tidak bergeser, siku terbuka).
- Ferrox dipakai bersama oleh rel, peron, dan cutscene. `rupaBos1` dan `rupaBos2` menyembunyikannya di setiap bingkai yang bukan gilirannya; jangan hanya saat pertarungan selesai (dulu tertinggal di cutscene ibu).
- Kalah = ulang fase yang sama, nyawa bos tidak kembali. Setelah mati, ibu (atau penyamarnya) muncul di bangku.
- Seng kanopi utara Jebres disembunyikan (`mKrB`) supaya bos kelihatan dari peron.
- Uji: `CERITA=1`, `uji/bos.js`: menang tanpa satu peluru pun, kalah dan ulang di kedua fase.

## Orang di cutscene dan di kursi (pemilik, 26 Des 2026)
- **Tidak boleh saling menembus**: `CERITA=1`, `uji/tembus.js` mengukur setiap orang di pembuka dan keempat akhir terhadap segitiga model stasiun (bukan kotak tabrakan) dan jarak antarorang. Harus kosong. Jebres sudah runtuh, jadi jalur orang harus dicek ulang kalau puingnya berubah.
- **Duduk**: `n.x, n.z` tetap titik di depan bangku (untuk aturan berjalan); gambarnya mundur `mdr` di `peron.js` sampai punggung kena sandaran. Berlaku untuk semua penumpang di peron dan gerbong. Barang orang duduk ada di lantai di depan lututnya.
- **Tidur**: `n.tidur = 1` atau `-1` (arah kepala miring): menunduk, napas pelan, tanpa gerak kecil, kelopak mata tertutup. Dipakai ibu di akhir `pulang`.
- **Karung** digendong di punggung dengan tali (`R.tali`) saat berjalan; dulu melayang menembus pinggang. **Kerudung bahu ibu** ikut dada, bukan kepala.
- **Hijab ibu** (`I` di `cerita_gambar.js`) dihitung dari kepala dan sanggulnya sendiri: jari-jari terjauh di tiap arah ditambah tebal kain, jadi rambut tidak bisa menembus. Bukaan wajahnya diatur `HJ`. Kerudung bahunya mengikuti ukuran bahu yang diukur saat berdiri, berjalan, dan duduk. Diperiksa juga oleh `uji/tembus.js`. Jangan kembali ke bola dengan satu ukuran.

## Layar memuat (permintaan pemilik, 26 Des 2026)
Mata lampu membuka mengikuti persen, pupilnya melirik, dan berkedip (animasi CSS, tetap jalan walau skrip sibuk). Persennya sungguhan: 0-70 = bagian skrip yang sudah terunduh (`/*PANJANG*/` diisi `build.py`), 75-84 model, 84-100 gambar pertama. Dilaporkan lewat `persenMuat(n)`; `napas(n)` memberi layar kesempatan menggambar. `window.MUAT` mencegah jeda otomatis selama memuat. Gambarnya `model/mata.png` dan `model/pupil.png`, dari ikon. Uji: `uji/muat.py folder alamat`.

## Setelan dan menu Coba
- **Setelan** (layar depan dan jeda): kepekaan geser (`ttj-geser`) dan mouse (`km-peka`), 0,2x sampai 3x.
- **Menu Coba, hanya di halaman artifact** (permintaan pemilik): tombol untuk bos, tiap cutscene, kejadian stasiun, kejadian di rel, dan monster (`COBA` di `src/tonton.js`). Dibuat dengan `python3 build.py /folder/lain/index.html`; berkas itulah yang diunggah ke artifact. `index.html` di repo (Vercel) tidak punya tombolnya. Simpanan, buku, dan pencapaian tidak tersentuh. Uji: `BERKAS=... python3 uji/coba.py folder [lebar tinggi]`.
- **Plat nomor kursi** gerbong adalah anak sandaran (`sd` di `gerbong.js`), yang samping menempel di papan pipi. Dulu posisinya dihitung terpisah dan melayang.
- **Palang perlintasan** di rel sekarang melintang menutup jalan desa (dulu sejajar jalannya), dan pohon tidak lagi tumbuh di jalan itu.

## Yang sudah jalan
- **Palang** (monster rel): cuma menyeberang. Kilat + raungan, lalu berjalan. Rem supaya dia lewat; menyerang hanya kalau tertabrak. Dua kilat susulan (118 m dan 62 m) memperlihatkan dia makin dekat. Suara: bass lurus tanpa getaran, tanpa kresek. Raungan boleh keras.
- **Jumpscare Palang** (fungsi `jumpscare` di scene.js, `maut` di page.html), 2,45 detik: hantaman di kaca, lampu mati dan hening, wajahnya turun pelan, lalu menyambar pada detik 1,0. Tenggorokan bergigi dan tangan penumpang yang tertelan menutup seluruh layar, lalu pemain ditelan. Semua menempel ke kamera; kabin disembunyikan sejak detik 1,055. Suaranya memakai aturan nada lurus yang sama. Mode "kurangi gerakan" memperkecil guncangan.
- **Tiga stasiun** (permintaan pemilik). Pemberhentian pertama selalu besar, lalu halte, lalu terbengkalai; setelah itu acak, tidak pernah sama dua kali berturut-turut (`jenisDi` di peron_main.js). Stasiun berikutnya sudah terlihat dari kabin (`S.depan`). Dalam permainan bercerita urutannya disimpan di `G.urutan`, dan stasiun 8 selalu halte.
  - **0 besar**: gaya Hindia Belanda, banyak ruangan (sinyal, kantor, aula dengan loket, kios, gudang). Takutnya: siapa yang manusia.
  - **1 halte**: satu ruang tunggu, satu lampu emper yang sekarat, gerobak penjual berlentera. Selebihnya alang-alang setinggi dada yang bergoyang; barang dan monster ada di sana. Bunyi gesekan rumput memberi tahu arah monster (`semak`). Ada orang-orangan sawah. Telepon di ruang tunggu berdering sekali.
  - **2 terbengkalai**: atap ambruk, dinding bolong, beringin di aula, api drum di lapak penjual. Selalu ada satu monster sejak awal. Puing memotong jalan. Bangunan menggeretak.
  - Menambah stasiun: salin `halte.js`, isi datanya (`TEMPAT`, `POS`, `MUNCUL`, `toko`, `jauh`, dan lainnya, dijelaskan di awal stasiun.js), daftarkan di build.py, dan masukkan nomornya ke `jenisDi`. Semua benda memakai satu daftar tabrakan `KOT` per stasiun; pencarian jalan membacanya sendiri.
  - Untuk uji: `window.PAKSA = [1,1,1]` memaksa jenis stasiun.
- **Barang kecil** (`blender/barang.py`, model `barang`, 21 benda): telepon putar, lampu meja, mesin tik, telegraf, jam gantung, genta, lemari, stoples, botol, radio, pigura, buku, alat tulis, lentera, timbangan, ember, koper, cangkir, tuas sinyal, kendi. Dipasang dengan `brs(nama, x, y, z, putar, skala)`. Gambar di pigura adalah bidang terpisah di depan alasnya (`lukis2`); jangan sejajarkan dua bidang, nanti berkedip.
- **Rangka lentur** (`src/rangka.js`): kulit utuh dengan bobot otomatis, IK untuk kaki, telapak menapak sesuai laju. `gerakM` monster, `gerakO` penumpang. Semua target pose dilunakkan dengan fungsi `L`. Gerak baru cukup menambah target sudut.
- **Peron** (`src/peron.js` gambarnya, `src/peron_main.js` aturannya, angka di objek `P_`): kereta berhenti, pemain turun dan jalan bebas. Alurnya: cari barang, periksa penumpang, belanja di kios, naik lokomotif.
  - **Kontrol**: analog kiri DIAM di tempat (permintaan pemilik; `pusatStik`), sentuhan di luar sekitarnya menengok. Setrum tepat di atas analog (permintaan pemilik, supaya jempol kanan tetap membidik). Kanan bawah: Tembak, Tendang, dan tombol isi berbentuk panah memutar berisi angka peluru (di laras/cadangan). Kanan atas: ganti senapan, lalu jeda. Satu tombol aksi berganti sesuai yang di depan pemain. Komputer: lihat **Keyboard dan mouse**.
  - **Barang**: batu bara, koin, peluru, perban, medkit, pinset, lakban. Hanya 2 sampai 3 per stasiun (keputusan pemilik: jangan banyak): satu karung batu bara isi 3, satu kotak koin, dan kadang satu lagi. Kalau peluru tinggal di bawah 4, yang ketiga pasti peluru. Batu bara tidak lagi gratis saat tiba.
  - **Penumpang: 3 orang** (keputusan pemilik, tadinya 5), sebagian duduk. Tiga pertanyaan, lalu Naik atau Kedok. **Peron memberi curiga, karcis memberi bukti** (permintaan pemilik; angka di `TIPU`). Penyamar ceroboh menjawab satu hal yang jelas salah dan punya gerak yang salah: tatapan terus mengikuti, leher miring, badan tersentak, tidak bernapas, atau kaki terbalik. Penyamar licik (45% di pemberhentian kedua, naik sampai 65%) semua jawabannya wajar dan hanya 35% punya gerak yang salah. Orang asli 24% per jawaban mengucapkan sesuatu yang mencurigakan (`KECOH`, juga dipakai penyamar), dan 22% menatap atau tersentak karena gugup. Leher, napas, dan kaki terbalik tetap hanya milik penyamar. Pemberhentian pertama masih mudah. Menuduh orang asli membuatnya kabur. Penyamar yang lolos mengamuk di gerbong saat kereta jalan (lihat **Gerbong**).
  - **Monster darat**: kurus, lengan dan kaki panjang, bercakar, rusuk menonjol, mulut penuh gigi tajam (referensi pemilik: Demons di Sons of the Forest; desainnya sendiri, jangan meniru persis). Berjalan bungkuk saat mengintai, berlari merangkak saat mengejar, membentangkan lengan sebelum menerkam. Punya pencarian jalan. Muncul dari kedok yang dibuka (meninggalkan jas kempis dan kulit wajah) atau berkeliaran.
  - Monster yang terjepit benda lebih dari 2,5 detik dipindah ke petak bebas terdekat (`bebaskan`), supaya lokomotif tidak terkunci selamanya.
  - **Penyeruduk** (`seruduk`, angka di `Z_`, langkahnya `langkahS_`, geraknya `gerakS`): permintaan pemilik, menggantikan monster lama tanpa lengan. Dua kaki tebal, lengan tinggal puntung, dahinya gumpalan tengkorak korban. Buta: sadar dari langkah kaki (10 m), kalau pemain diam hanya 3 m. Mengais tanah dua kali, mengunci arah di akhir ancang-ancang, lalu melesat lurus 9,6 m/s. Kena pemain: terpental, rebah, dan dia terus lewat. Kena tembok, tiang, peti, atau kereta: pusing 3 detik. Dahinya hampir kebal (peluru x0,38); saat pusing peluru x1,6. Setelah tiga seruduk tanpa menabrak apa pun dia kehabisan napas 2,2 detik, jadi di tempat terbuka tetap ada celah. Saat tergelincir dahinya tidak kebal. Muncul sejak stasiun pertama (pemilik sempat tidak menemukannya), di halte selalu, di tempat lain 45%. Kedok yang dibuka tetap jadi monster darat.
  - **Peron kelewatan**: permainan tetap lanjut dan bayaran mengecil, bukan nol. Lewat 14 meter dari peron, rem menarik sendiri dan tidak bisa dilepas sampai berhenti (dulu bisa dilepas, lalu kereta jalan terus tanpa stasiun). Bayaran = penuh dikali (1 - lebih / `T.jauh` 240 m), paling kecil `T.sisa` 30%. Tanpa mengerem sama sekali kereta berhenti sekitar 180 m lewat: 22 koin, dibanding 71 kalau pas. Kabar bayaran tampil di ketiga stasiun; kalimat suasana halte dan stasiun terbengkalai (`SAPA`) menyusul sesudahnya.
  - **Tendang** (`tendang`, angka di `D_`): permintaan pemilik supaya tidak tak berdaya saat peluru habis. Tombol sendiri, selalu bisa (tombol F atau Q di komputer). Luka 2,1, mendorong dan membuat monster darat goyah; ditendang berulang dia makin cepat pulih. Bisa mengalahkan monster tanpa peluru, tapi darah terkuras. Dahi penyeruduk kebal tendangan. Kakinya model `tungkai`, geraknya `kakiTendang` di peron.js.
  - **Tiga kelelawar** (keputusan pemilik: tiga ini saja; angka di `KL_`). Tidur tergantung di `GANTUNG` tiap stasiun, bangun kalau pemain dekat atau ada tembakan. Tidak mengunci lokomotif. Selagi monster darat mengejar, mereka jauh lebih jarang menyerang.
    - **Sonar**: mulut corong bergigi, meniup gelombang lambat yang melebar. Kena: darah 5, pusing 3 detik. Empat tiupan lalu pulang tidur.
    - **Asam**: kantung penuh bisul, mendekat lalu meledak jadi genangan darah asam 9 detik (4 darah per detik, melukai kaki, juga melukai monster). Ditembak pun meledak. Ditendang: terpental dulu baru meledak.
    - **Tukik**: paruh tulang, membidik 0,8 detik lalu menukik lurus. Meleset = terkapar di lantai 1,9 detik, enak ditendang.
    - Jadwal: stasiun 2 tukik, stasiun 3 asam dan sonar, setelahnya acak 1 sampai 3.
  - **Luka per anggota badan** (`src/luka.js`, angka di `L_`): bar darah tetap satu (dibuka dengan memencetnya). Enam bagian, masing-masing sehat, ringan, atau berat, dan bisa ada gigi menancap (35% saat digigit).
    - Tangan yang luka juga mempersempit busur merah saat melempar batu bara, 15% per tingkat luka (disetujui pemilik).
    - Perban untuk ringan, medkit untuk berat, pinset untuk gigi (3 kali pakai, harus dicabut dulu sebelum dibalut).
    - Akibat: tangan kiri isi peluru lambat, tangan kanan bidikan goyang, kaki pincang, kepala pandangan kabur, badan darah tidak bisa penuh. Luka berat mengalirkan darah pelan sampai batas 15 (tidak membunuh sendiri).
    - Mengobati makan 1,7 sampai 3,4 detik, permainan tidak berhenti, dan batal kalau kena serang. Ada animasi tangannya (`mengobati` di peron.js). Darah dan balutan tetap terlihat di lengan saat memegang senapan.
    - Perban, medkit, dan pinset ada di toko (kios cenderung menjual yang sedang dibutuhkan) dan kadang ditemukan. Mulai dengan 1 perban. Luka terbawa ke stasiun berikutnya.
  - **Darah pemain**: menggantikan bar kaca selama di peron. Gigitan 18, seruduk 20. Pulih 35 tiap perjalanan, berkurang 12 per luka berat. Di bawah sekitar 60: warna memudar, darah meleleh di tepi layar, detak jantung (shader `luka` di scene.js). Kalah: 1 orang hilang, barang utuh, luka berat turun jadi ringan.
- **Shotgun dua laras**: HANYA di peron, dilarang dipakai di kereta (keputusan pemilik). Dimiliki sejak awal, peluru dari toko (isi 4) atau ditemukan. Sembilan butir dihitung satu per satu, kuat di bawah 4 m, lemah dari jauh. Bisa mengenai orang asli.
- **Tiga senjata peron** (aturan `src/senjata_main.js`, angka di `SJ_`; gambar `src/senjata.js`; model `blender/senjata.py`, memakai alat dan bahan dari senapan.py). Ketiganya dimiliki sejak awal, pelurunya terpisah. Senapan yang dipegang disimpan di `G.sj`: `sg` atau `rf`.
  - **Senapan panjang** (`rf`): satu peluru, isi 1,25 detik dengan kokang tangan kanan. Luka 9 sama rata di jarak berapa pun, menembus 80% dahi penyeruduk. Diam sebentar: pandangan menyempit (62 jadi 44 derajat); batal kalau berjalan atau ada monster di bawah 3,5 m. Mulai 1+3 butir, toko isi 4.
  - **Alat kejut** (`ts`): TIDAK perlu dipilih dulu (permintaan pemilik). Satu tombol, dicabut tangan kiri (`setrum` lalu `lepasSetrum` pada detik 0,18), senapan tetap di tangan kanan dan boleh menembak lagi setelah 0,6 detik. Bisa di tengah mengisi peluru; isinya batal tanpa kehilangan peluru. Tombolnya diberi bingkai kalau ada monster yang bisa kena (`P.bisaS`). Lumpuh 5 detik, kena pakai 2 baterai, luput pakai 1, isi 6. Jangkauan 6,5 m. Sisa 1 baterai: lumpuh setengahnya. Hampir tanpa luka; yang lumpuh menerima luka x1,25 dan dahinya tidak kebal. Keadaan `lumpuh` tidak dihitung bertarung, jadi pemain bisa kabur ke lokomotif. Menghentikan seruduk di tengah lari, menjatuhkan kelelawar sonar dan tukik, meledakkan kelelawar asam. Penyamar langsung terbuka, orang asli kabur. Gambarnya `kejutKiri` di senjata.js.
  - **Ganti**: tombol di kanan atas, sebelah jeda; gambarnya senapan satunya.  Mengganti di tengah mengisi tidak menghilangkan peluru. Menekan Tembak saat kosong otomatis mengambil senapan yang masih berisi.
  - Toko: `pelor` (peluru panjang) dan `baterai`; 70% toko dipastikan menjual salah satu amunisi, yang paling sedikit dulu. Bisa juga jadi barang ketiga di peron.
  - Uji: `uji/aturan_senjata.js`.
- **Keyboard dan mouse** (permintaan pemilik; `src/pc.js`). `pc` mengikuti alat terakhir: mouse atau keyboard = komputer, sentuhan = ponsel; keduanya bisa bergantian. Di komputer tombol besar mengecil dan diberi label tuts (`data-tuts`), analog dan tombol Tembak disembunyikan. Tampilan ponsel tidak berubah.
  - Peron dan gerbong: penunjuk dikunci (pointer lock), dilepas saat bicara, belanja, atau membuka panel badan, lalu dikunci lagi. Esc melepas kunci dan menjeda. Kalau peramban menolak kunci, mouse tetap menengok dan tepi layar memutar badan.
  - WASD jalan, klik tembak, klik kanan atau Q setrum, F tendang, R isi, roda atau X ganti (1 dan 2 memilih), E pakai, H badan, P atau Esc jeda, angka untuk pilihan. Di gerbong klik kiri = pakai, atau menendang kalau tidak ada yang bisa dipakai.
  - Kabin: penunjuk bebas, kepala mengikuti penunjuk. Spasi rem atau lempar, S tungku, F speaker (A D frekuensi, W S volume), E gerbong.
  - Kecepatan mouse disetel di layar jeda, disimpan di peramban. Uji: `uji/pc.py` (`tolak` = tanpa pointer lock).
- **Gerbong** (permintaan pemilik; angka di `GB_`): masinis bisa masuk gerbong selagi kereta jalan. Tombolnya di pandangan tungku; saat ada yang mengamuk juga muncul merah berkedip di pandangan depan. Rel, api, dan jarak tetap dihitung oleh `step`, jadi kelewatan stasiun atau api padam bisa terjadi. Palang ditunda sampai masinis kembali; monster kaca tetap bisa datang kalau tidak ada amukan.
  - Gerbong adalah bangunan nomor 3 di `STN` dan memakai mesin peron (`S.pr.gerbong = true`), tapi tidak masuk `jenisDi`. 16 kursi bernomor (`KURSI`), lorong di x = 6,35, pintu samping di tengah selalu terbuka. Isi gerbong selama satu jalur ada di `S.gb`.
  - **Karcis** (`buatKarcis`): tujuan, nomor kursi, bawaan. Karcis penyamar salah tepat di satu baris. Karcis orang asli selalu benar, tapi 22% punya satu baris luntur: tidak terbaca bukan berarti palsu. Sah: +3 koin, berlaku juga untuk penyamar supaya koinnya tidak membocorkan. Salah menuduh: ongkos orang itu hangus.
  - **Mengamuk**: penyamar yang belum ketahuan mulai mengamuk di 42 sampai 60% jalur, supaya sempat memeriksa tiga karcis. Kalau dibiarkan, korban pertama sekitar 17 detik, lalu tiap 14 detik. Masih hidup saat tiba: dia ikut turun ke peron.
  - Lawannya tendangan dan alat kejut. Ditendang ke arah pintu samping, dia jatuh ke rel dan langsung selesai (`keluarPintu`), berapa pun darahnya. Tangan kanan membawa lentera.
  - Mati di gerbong: aturan sama dengan peron, bangun di kabin.
- **Monster memangsa penumpang** (`MG_`, `pilihMangsa`, `langkahMangsa`): monster darat menerkam penumpang yang lebih dekat daripada pemain, di peron dan di gerbong. Korban meronta 3,4 detik; tembak, tendang, atau setrum monsternya dan korban kembali ke tempatnya. Monster yang dilukai mengejar pemain 4 detik. Monster tidak pernah menyerang penyamar, jadi itu juga petunjuk. Penyeruduk dan kelelawar belum menyerang penumpang.
  - Uji: `uji/aturan_gerbong.js`.
- **Monster merah** (tentakel di kaca): samakan frekuensi, volume minimal 60, tahan 0,9 detik. Speaker rusak setelahnya dan hanya bisa diganti saat kereta berhenti.
- **Kereta lain** di jalur kiri: malam, barang, mati, dan jebol (dijebol monster merah, penumpang menjerit).
- **Toko**: 3 barang dari 10 jenis, pencet barangnya lalu Beli. Acak naik 5% tiap kali, harga naik 25% per stasiun, maksimal 2 per barang. Penjual bertudung, tangannya tidak terlihat, lampu hanya menyorot barang. Jubahnya panjang sampai lantai (permintaan pemilik; tadinya badannya melayang tanpa kaki): bagian bawahnya model `jubah` dari sculpt.py, ukuran texture 256, dipasang di bawah `penjual` di peron.js.
- **Gagal**: kereta lanjut dari titik yang sama, uang utuh, 1 dari 3 penumpang hilang. Habis = mulai dari awal.
- **Tangan**: kelas `Hand` di scene.js, 16 tulang. `pose('rileks' | 'buka' | 'kepal' | 'tunjuk')`, `pinch()`, dan `grip({ r, p, a, trigger })` yang melilitkan jari ke gagang apa pun. Lengan memakai IK dua tulang (fungsi `hands`).

## Belum dikerjakan, dari permintaan pemilik
1. **Senjata**: ~~shotgun~~, ~~rifle~~ dan ~~taser~~ (selesai).
2. ~~Turun di stasiun~~ dan ~~memilah penumpang~~ (versi pertama selesai).
3. ~~Gigi menancap~~ (selesai).
4. ~~Tiga kelelawar~~ (selesai).
5. ~~Health per anggota tubuh~~ (selesai).
6. **Respect**: menyembuhkan NPC, diskon toko sampai 25%.
7. ~~Bossfight~~ (selesai, lihat bagian Ferrox).

## Cerita (diputuskan pemilik)
- **Judul: Train To Jebres. Latar: perjalanan ke Jebres, tahun 1900-an**, jadi semua bentuk harus kuno.
- **Alasannya (dari pemilik)**: sebelum Kedungrejo dia tidak sengaja menabrak sesuatu di rel, syok dan takut, lalu kabur dengan keretanya. **Sengaja dibuat ragu** (diputuskan pemilik; tadinya jelas monster): sosoknya hanya terlihat dalam dua kedipan lampu, dan masinis tidak turun untuk memastikan orang atau monster. Jangan pernah dijawab di dalam permainan; penumpang memberi kesaksian yang bertentangan. Tampil di cutscene pembuka dan di halaman kedua buku dinas (stasiun 3).
- Tambahan Claude supaya aturan permainan tidak bertentangan, belum dikonfirmasi: malam ini yang ditabrak tidak mati ("Kali ini dia tidak mati." di layar kalah), dan seorang penumpang kadang berkata mereka datang setelah ada yang mati di rel.
- Kemarin masinis melewati semua stasiun tanpa berhenti. Malam ini dia kembali menjemput yang tertinggal. **Tamat di stasiun 8, Jebres** (diputuskan pemilik 25 Des 2026; tadinya Kalipucang). Tetap satu malam, tidak ada malam yang diulang.
- Orang terakhir di Jebres adalah ibunya.
- **Masinis masih muda** (diputuskan pemilik; tadinya kakek berkumis): `kepala: 0` + topi masinis, juga untuk kembarannya di kejadian `wajah`. Penumpang memanggilnya "Mas", bukan "Pak".
- Ada cutscene.

### Yang dibangun dari usul (belum dikonfirmasi pemilik setelah dimainkan)
- **Ibu asli atau penyamar: diundi tiap permainan** (`G.ibu`, keputusan Claude karena pemilik belum menjawab). Tiga petunjuk adalah satu-satunya bukti: surat di stasiun 1 (panggilan), buku dinas di stasiun 3 (bawaan), titipan di stasiun 6 (pohon di depan rumah). Di Jebres dia menjawab tiga pertanyaan; penyamar salah tepat satu. "Lupa" tidak berarti palsu. Petunjuk yang sudah ditemukan tampil di layar jeda.
- **Jebres** = stasiun 8, selalu denah stasiun besar (`urutan[7] = 0`, simpanan lama ikut diubah saat dimuat). Ibu duduk di bangku tepi peron (`IBU_D`). Kereta tidak lanjut ke kota lain: semua akhir terjadi di Jebres saat fajar atau di gerbong dalam perjalanan pulang. Ejaannya "Jebres", karena salah eja di karcis adalah tanda palsu.
- **Empat akhir** (`AKHIR`, `hasilIbu`): pulang (asli, naik), tinggal (asli, dituduh atau ditinggal), tertipu (penyamar, naik), jebres (penyamar, dibuka atau ditinggal). Akhir yang sudah dilihat dihitung di peramban.
- **Kejadian per peron** (`acaraDi`): dikunci 1 `biasa`, 2 `padam`, 3 `kosong`, 6 `tagih`, 8 `ibu`. Stasiun 4, 5, 7 diacak dari sisa `ACARA0`.
  - **Penyamar mulai diperkenalkan di stasiun 2** (permintaan pemilik). Stasiun 1 tanpa penyamar. Di stasiun 2 (`P.kenal`) selalu ada tepat satu penyamar yang ceroboh: dua jawaban janggal dan leher yang miring. Seorang penumpang memperingatkan, telepon menyebut nama yang asli, lalu petunjuk menyuruh membuka kedok. Karena itu `padam` dikunci di sana (keputusan Claude); `kembar` dan `wajah` baru muncul mulai stasiun 4.
  - Semuanya bekerja di ketiga denah.
  - `padam`: gelap. Mesin listrik bisa dinyalakan dan dimatikan. Kalau menyala: terang, telepon berdering, dan 6 detik kemudian monster datang. Telepon menyebut nama orang asli; tiap penumpang menyebut namanya saat disapa. Ini pengecualian dari aturan "peron hanya memberi curiga", dibayar dengan risiko.
  - `kembar`: penyamar meniru rupa, jawaban, dan karcis satu orang asli (nomor seri pun sama). Yang membedakan hanya nomor kursinya.
  - `tidur`: penyeruduk tidur. Bilah Bising naik kalau berlari di dekatnya; tembakan dan membuka kedok langsung membangunkan. Komputer: Shift jalan pelan. Ponsel: geser analog sedikit. Posenya jongkok bernapas (`tdr` di `gerakS`), jangan rebah: dulu sama persis dengan pose mati dan terlihat seperti mayat.
  - `wajah`: masinis kembaran mendekat hanya saat tidak dilihat. Lewat 60 detik lampu padam dan dia mengejar.
  - `kosong` lalu `tagih`: barang gratis di Tegalombo dicatat di `G.utang` dan ditagih di Sumberwaru. Tidak mengambil apa-apa = titipan ibu gratis. Menolak dua kali = lampu mati, dua monster, petunjuk hilang.
- **Cutscene** (`FILM`): pembuka, buku dinas, wajahmu, akhir. Semua bisa dilewati (tombol Lewati, atau E).
  - **Daftar cutscene** (`src/tonton.js`, diminta pemilik): ketuk logo di layar depan 5 kali. Sengaja tanpa tombol, karena keempat akhir terbongkar. Tidak menyentuh simpanan (`tontonan`). Film baru didaftarkan di `TONTON`. Tes: `uji/tonton.py` (jalankan `python3 -m http.server 8123` dulu).
  - **Orang di peron pada pembuka** (diminta pemilik: tulisannya ada, orangnya tidak): tiga adegan melaju `lewatF` (Wanasari, Karangjati, Jebres) dari sisi kereta. Senter mengikuti orang yang dilewati. `lambai: 1` = melambai, pakai tangan kiri kalau membawa koper. Ibu membawa barang yang sama dengan `G.ibu.bawa`, jadi pembuka memberi petunjuk halus.
- **Simpanan** (`simpan`, localStorage `ttj-simpan`): ditulis tiap tiba di stasiun, satu tempat, per peramban. Semua penumpang hilang = mengulang dari stasiun itu, bukan dari awal. Kalau isi `G` berubah bentuk, naikkan `v`.
- **Listrik kereta mati** (`DN_`): dua kali per permainan: selalu setelah Wanasari (pemilik tidak menemukannya waktu masih di jalur 3 atau 4), lalu sekali lagi di jalur 5 atau 6. Corong mati, lampu redup. Lewat gerbong penumpang, lalu **lorong listrik** (`bagasi.js`): bilik tertutup di kiri kanan, kabel di dinding menuntun ke ruang dinamo. Satu monster darat menjaga; putar engkol empat kali. Pintu lorong selalu bisa dibuka, dan kosong kalau listrik nyala. Amukan menunggu sampai listrik nyala.

### Bentuk tahun 1900-an
- Pemilik sudah melihat bentuk barunya dan menyetujuinya, dengan dua koreksi (sudah dikerjakan): lokomotif harus maju dengan cerobong di depan, bukan kabin duluan; topi harus duduk di kepala, tidak melayang.
- Di dalam kabin, tungku dan ketel masih di belakang masinis dan kaca depannya terbuka, jadi tidak cocok dengan lokomotif dari luar. Sengaja dibiarkan supaya rel tetap terlihat; belum ditanyakan.
- Diganti: lokomotif diesel jadi lokomotif uap; gerbong dapat papan alur, bingkai kuningan, dan atap berundak; speaker jadi **corong** gramofon dengan layar kertas; telepon jadi telepon engkol; radio jadi gramofon; penumpang memakai jarik batik, lurik, caping, blangkon, sanggul; jendela kabin berbingkai kuningan.
- Nama barang: corong, kotak obat, dempul kaca, lampu karbit, blok rem, baterai basah. Kunci di kode tetap yang lama (`speaker`, `medkit`, `lakban`).
- Belum disesuaikan: model kedua senapan, peluru, dan alat kejut; kotak listrik di kabin; mesin tik dan lampu meja; ikon tombol gerbong.

## GitHub
https://github.com/zer0braincell-001/night-train (publik, branch `main`, isi folder ini). Setiap kali halaman diperbarui, unggah juga ke sana. Pekerjaan cerita (cabang `train-to-jebres`) sudah digabung ke `main`; lanjutkan dari `main`. index.html berdiri sendiri; dari luar hanya mengambil three.js (jsdelivr) dan huruf (Google Fonts).

## Usul Claude, belum disetujui
- Berikutnya: respect.
- Berhenti di kereta yang dijebol untuk menolong penumpangnya.
- Tanda menyeberang diganti lonceng dan langkah; raungan hanya saat ditabrak.

## Masih perlu dijawab pemilik
- Pesan tentang monster jendela terpotong di kata "Kayak".

## Uji cerita
Komputer kerja baru: `bash uji/siap.sh` dulu. Pembantu: `uji/cek.sh` (bangun dan cek sintaks), `uji/u.sh skrip.js` (jalankan satu uji), `uji/lembar.py` (gabungkan gambar).
`CERITA=1 python3 uji/shot.py index.html x.png 2 uji/cerita.js` (aturan) dan `uji/tamat.js` (enam permainan utuh). `uji/layar.py folder` ponsel, `uji/tuts.py folder` keyboard. Tanpa `CERITA=1`, `window.UJI` mematikan cerita supaya uji lama tetap berlaku. `aturan_gerbong.js` melaporkan 2 kursi tak terjangkau: itu sudah ada sebelum cerita, karena ujinya menaruh pemain tepat di samping monster.

## Vercel

Tayang di https://train-to-jebres.vercel.app (proyek `train-to-jebres`, akun Vercel zer0braincell-001, terpasang 25 Des 2026). Setiap push ke `main` langsung tayang ke umum. `index.html` sudah jadi, jadi tidak ada proses build di sana (`vercel.json`); `.vercelignore` menahan sumber dan catatan supaya jalan cerita tidak ikut terbuka. Selalu jalankan `build.py` sebelum push, karena yang ditayangkan adalah `index.html` di repo.

## Belum diperiksa
- Kesulitan Ferrox oleh orang sungguhan. Baru dimainkan bot: fase 1 sekitar satu menit, fase 2 sekitar 75 detik.
- **Mayat stasiun 1 masih ada di stasiun 2** (laporan pemilik, 25 Des 2026): tidak berhasil diulang lewat berangkat biasa, dari gerbong, mati lalu bangun, dan muat simpanan. `siapkan` di `peron.js` sekarang menyembunyikan semua badan lama secara tegas, dan pose tidur diganti. Kalau masih muncul, tanya makhluk apa dan di mana.
- Kesulitan seluruh delapan stasiun oleh orang sungguhan, terutama 60 detik di `wajah` dan bilah Bising dengan analog ponsel.
- Peron sekarang menggambar sekitar 13% lebih banyak segitiga daripada versi sebelumnya.
Kelancaran dan suara di ponsel asli, terutama jalan dan membidik dengan dua jempol. Pengembang hanya mengukur, tidak bisa mendengar.

## Ide untuk pembaruan berikutnya (disimpan pemilik 26 Des 2026, BELUM dikerjakan)
Pemilik: simpan dulu, untuk sekarang tidak perlu. Jangan dikerjakan sebelum diminta.
- **Masalahnya**: penumpang yang diselamatkan tidak berarti di akhir. Semua turun di stasiun berikutnya (`S.gb = null` di `mulaiPeron`), keempat akhir hanya ditentukan ibu (`hasilIbu`), orang lain cuma jadi angka (`G.antar` dari `G.total`).
- **Usul Claude**, tanpa mekanik baru:
  1. Satu orang per stasiun bertujuan Jebres dan tetap di kursinya sampai tamat.
  2. Kalau dimangsa atau ditinggal, kursinya kosong sampai tamat.
  3. Mereka terlihat di cutscene akhir. Akhirnya tetap empat; gerbongnya penuh atau kosong tergantung pemain.
- **Yang harus dicek saat mengerjakan**: bayaran per penumpang, 16 kursi (`KURSI`), tujuan di karcis, simpanan lama (naikkan `v`), orang tidak saling menembus (`uji/tembus.js`).
- **Saran lain**: jangan menambah mekanik dulu; minta 3 sampai 5 orang yang belum pernah melihat permainannya untuk main tanpa dibantu, catat di mana mereka bingung atau berhenti.
- **Permainan serupa** (dicari 26 Des 2026): Next Station is..., Semaphore, Going my way, Locomotive 115, Nowhere Train. Pembeda: Jawa 1900-an, cerita ibu, gabungan mekaniknya.
