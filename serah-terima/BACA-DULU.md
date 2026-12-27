# Serah terima Train To Jebres (27 Desember 2026)

Untuk Claude yang melanjutkan di chat atau akun lain. **Urutan baca: berkas ini, lalu `CATATAN.md` sampai habis, lalu gambar di `serah-terima/tampilan/`.** `CATATAN.md` adalah aturan resminya; berkas ini berisi posisi terakhir dan hal yang tadinya hanya ada di percakapan.

## Posisi terakhir
- Game sudah bisa ditamatkan: 8 stasiun, bos dua fase, empat akhir. **Tidak ada pekerjaan yang menggantung.**
- Kode terakhir: commit `6de1395` di `main` (sesudahnya hanya berkas serah terima dan alat uji). Pada 27 Des 2026 `build.py` diperiksa menghasilkan `index.html` yang sama persis dengan isi repo, dan halaman artifact sama persis dengan hasil build versi Coba.
- Tayang: https://train-to-jebres.vercel.app (setiap push ke `main` langsung tayang ke umum).

## Yang berubah karena pindah akun Claude
- **Halaman artifact lama** (https://claude.ai/artifact/3YLhb963sWsZu133nGHsdB) privat milik akun lama. Akun baru tidak bisa membuka atau memperbaruinya. Aturan "jangan membuat halaman baru" jadi: buat SATU halaman baru dari `python3 build.py /folder/lain/index.html` (versi dengan menu Coba), catat alamatnya di `CATATAN.md`, lalu selalu perbarui halaman itu.
- **Simpanan, buku, dan pencapaian pemain** ada di peramban per alamat, jadi tidak ikut ke halaman baru. Di alamat Vercel tetap ada.
- **Sambungan yang dibutuhkan**: GitHub `zer0braincell-001` dan Vercel dengan akun GitHub yang sama. Konektor Vercel pernah nyangkut ke akun yang salah; cek nama akunnya dulu sebelum memasang apa pun.

## Mulai bekerja
```
git clone https://github.com/zer0braincell-001/night-train /home/claude/night-train
cd /home/claude/night-train
bash uji/siap.sh        # three.js dan huruf lokal untuk peramban uji
bash uji/cek.sh         # bangun index.html dan cek sintaks
bash uji/u.sh uji/aturan_senjata.js
CERITA=1 bash uji/u.sh uji/cerita.js
CERITA=1 bash uji/u.sh uji/tamat.js      # enam permainan utuh, beberapa menit
python3 uji/layar.py /tmp/hp             # alur di ponsel, menghasilkan gambar
python3 uji/depan.py /tmp/dp             # layar depan, buku, latihan
```
Foldernya harus `/home/claude/night-train` dan `/home/claude/kerja`, karena alat ujinya menyebut alamat itu.

Setiap selesai mengubah: `cek.sh` -> uji yang terkait -> `CATATAN.md` -> build versi Coba untuk artifact -> commit dan push ke `main` -> pastikan Vercel sudah tayang.

- Semua sumber digabung jadi satu modul. Nama variabel yang sama di dua berkas = game mati. `cek.sh` menangkapnya.
- Kalimat baru di layar wajib masuk `src/inggris.txt`. Langkah latihan baru wajib punya baris di `IZIN`.
- Ukuran layar yang selalu dicek: 780x360, 390x844 (ponsel tegak), 1280x720.
- Claude tidak bisa mendengar dan tidak bisa main di ponsel asli. Katakan apa adanya apa yang baru diuji bot.

## Arahan desain yang sudah tetap
Rinciannya di `CATATAN.md`. Mockup terpisah tidak ada: tampilan yang disetujui adalah game itu sendiri, terekam di `tampilan/`.

| Gambar | Isi |
|---|---|
| `1-alur-cerita.jpg` | layar pembuka, layar depan, cutscene, HUD ponsel, surat, kios, buku dinas, jeda, akhir |
| `2-kejadian-dan-menu-coba.jpg` | kabin, ketiga denah stasiun, monster kaca, menu Coba, Setelan |
| `3-latihan-buku-pencapaian.jpg` | semua langkah latihan, buku panduan, pencapaian |
| `4-makhluk-dan-barang.jpg` | gambar semua makhluk, tanda penyamar, dan barang |
| `5-logo.png` | logo |

- **Gaya**: horor PS1, malam, Jawa sekitar 1900. Model halus dan membulat dengan tekstur kasar, bukan kotak-kotak. Cahaya hangat dari lampu melawan biru malam.
- **Warna UI**: tulisan `#ece5c9`, redup `#a9b5a6`, merah tombol utama `#a3231a`, api `#e08a22`, aman `#6fe08d`, latar `#07090a`, panel hijau gelap `#16211f`/`#101917` berpola bintik, bingkai timbul `#8ea398`/`#26322f`. Sudut selalu siku.
- **Huruf**: Jersey 15 untuk semua kalimat. Huruf buatan sendiri "Jebres" hanya untuk judul dan nama.
- **Tata letak ponsel**: kiri atas uang, batu, darah/kaca. Kanan atas ganti senapan lalu jeda. Kiri bawah analog yang diam, setrum tepat di atasnya. Kanan bawah Tembak, Tendang, dan lingkaran panah isi peluru dengan angka.
- **Musik**: pemilik sangat suka ("kerasa jawa tapi a little bit off", "horror si thats good"). **Jangan diubah.**

## Permintaan pemilik dari awal sampai akhir
Semua sudah dikerjakan kecuali yang ditandai.

**Chat pertama (Kereta malam)**
1. Shotgun hanya untuk monster di peron, bukan di kereta. Jumpscare monster menyeberang lebih seram dan memenuhi layar.
2. Peron: jalan bebas, penumpang yang menyamar, monster berkeliaran saat mencari barang, satu bar darah.
3. Monster bertungkai panjang dan bergigi tajam (acuan Demons, Sons of the Forest; desain sendiri). Stasiun harus terasa stasiun, beberapa ruangan, tidak blocky. Orang jangan terlalu banyak. Animasi jangan kaku. Tulisan jangan besar dan jangan penuh.
4. Kaki orang menunduk jangan patah, kulit penyamar yang lepas harus bagus, efek darah saat darah rendah.
5. Barang di peron dikurangi. Tiga bentuk stasiun. Benda kecil harus bagus.
6. Monster menyeruduk yang pusing kalau kena tembok. Darah per anggota badan. Uang berlogo koin emas.
7. Tendangan supaya tidak tak berdaya saat peluru habis. Tangan luka mempersempit busur batu bara. Tiga kelelawar: sonar, asam, menukik.
8. Kelewatan peron tetap lanjut dengan bayaran mengecil. Tombol harus berlogo, jangan teks saja.
9. Senapan panjang dan alat kejut. Ganti senjata di atas, Suara diganti jeda, peluru pakai angka, tombol isi berbentuk panah, analog diam, setrum di kiri di atas analog.
10. Masinis masuk gerbong untuk memeriksa karcis; monster mengamuk; monster memangsa penumpang.
11. Pertanyaan di peron boleh mengecoh, karcis jadi bukti terakhir. Tekstur jangan berkedip.
12. Keyboard dan mouse. Jubah penjual sampai lantai.
13. Terasa berulang setelah 3 sampai 4 peron -> cerita utama, kejadian per peron, cutscene, ibu di stasiun terakhir, listrik kereta mati.

**Chat kedua (Train To Jebres)**
1. Judul Train To Jebres, latar 1900-an, stasiun terakhir Jebres, masinis masih muda.
2. Lokomotif cerobong di depan, caping duduk di kepala. Penyamar diperkenalkan di stasiun 2. Lorong listrik ke dinamo.
3. Yang tertabrak di pembuka sengaja ragu, orang atau monster. **Jangan pernah dijawab.** Orang yang menunggu harus terlihat di pembuka.
4. Bisa melihat semua cutscene. Dihosting di Vercel.
5. Latihan, layar depan, logo dan huruf sendiri, ketuk untuk layar penuh, buku panduan yang terbuka saat ditemukan, pencapaian.
6. Nama tujuh monster dari pemilik. Bos dua fase yang tidak bergantung pada senjata api, dan Jebres hancur. Setelan kepekaan.
7. Ferrox punya kaki dan tidak pincang, nomor kursi menempel, layar memuat dengan mata hidup dan persen.
8. Tidak ada orang atau benda yang saling menembus, orang duduk menyandar, pose tidur, hijab ibu tidak ditembus rambut.
9. Latihan diperpanjang jadi lima bagian dan dikunci per langkah. Setelan diperbanyak. Bahasa Indonesia dan Inggris. Tombol suara dibuang dari jeda. Musik layar depan dan dua lagu akhir.
10. Kaki tendangan diluruskan. Bangku peron tidak masuk dinding ("lumayan krusial").
11. **Belum, disimpan untuk nanti:** penumpang yang diselamatkan ikut sampai Jebres (akhir `CATATAN.md`). Jangan dikerjakan sebelum diminta.
12. **Belum:** respect, yaitu menyembuhkan orang dan diskon toko sampai 25%.

## Keputusan Claude yang belum pernah dikonfirmasi pemilik
Tidak menghalangi apa pun, tapi jangan disebut sebagai keputusan pemilik.
- Ibu asli atau penyamar diundi tiap permainan.
- Senapan dilarang di gerbong; hanya setrum dan tendangan.
- Ketiga senjata dimiliki sejak awal. Usul yang belum dijawab: senapan panjang dibeli di toko.
- Bantuan bidik untuk mouse masih sama dengan ponsel. Kalau di PC terlalu mudah, kecilkan bantuannya, bukan menambah darah monster.
- Tungku ada di belakang masinis walau ketel lokomotif di depan, supaya rel tetap terlihat.
- Yang ditabrak malam ini tidak mati, dan kesaksian penumpang soal itu bertentangan.

## Yang ditemukan saat serah terima, belum diperbaiki
- Pemberitahuan pencapaian menutupi judul di layar akhir pada ponsel mendatar (baris terakhir `1-alur-cerita.jpg`).
- `uji/pc.py` ketinggalan zaman: berhenti di tengah karena menganggap stasiun pertama punya penyamar. Pakai `uji/tuts.py` untuk uji keyboard.
- `aturan_gerbong.js` melaporkan kursi tak terjangkau. Itu susunan ujinya, bukan game-nya.

## Yang paling berguna berikutnya
Belum ada orang yang tercatat memainkannya sampai tamat di ponsel atau PC asli; semuanya bot. Minta 3 sampai 5 orang yang belum pernah melihatnya bermain tanpa dibantu, dan catat di mana mereka bingung atau berhenti. Jangan menambah mekanik dulu.
