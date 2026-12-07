# Berkas kasus (dossier) — spesifikasi gaya (`"gaya": "dossier"`)

> Halaman-halaman berkas kasus cetakan lama di atas kertas arsip krem. Bayangan dibentuk titik halftone, judul
> tercetak sedikit meleset, cap karet menghantam, dan barang bukti dipaku lalu dihubungkan benang merah.

Idenya diilhami gaya "halftone-dossier" dari lemo-opuscar (CC BY-NC). Teks dan kode di sini ditulis sendiri.

## 1. Inti, dan yang bukan
- **Datar dan tercetak.** Semua benda adalah bidang tinta datar bergaris navy tebal. Gelap-terangnya berasal dari
  titik halftone, bukan dari gradasi cahaya.
- **Cap karet** sebagai tanda baca cerita. Satu cap untuk tiap fakta yang sudah pasti ("TANPA GEJALA", "AMAN").
- **Barang bukti bernomor**: kartu tebal yang dipaku, berlabel mono "BUKTI 01", dan dihubungkan benang merah.
- **Halaman per bab**: tiap shot adalah satu halaman berkas dengan HUD nomor berkas dan chip bab di kiri atas.
- Gaya ini bukan `komik-noir` (panel gelap, cahaya dramatis, perspektif 3D) dan bukan `datar` (motionkit, tanpa
  tekstur cetak). Bayangan nyata hanya muncul dari benda yang terangkat beberapa milimeter, yaitu kartu dan paku.

## 2. Bahan dan render
- Kamera **ortografis lurus ke bawah** di `RIG` (z = 6). Satuannya: 1 m dunia = 1000 px pada zoom 1, sehingga
  bingkai portrait berukuran 1,08 × 1,92 m. Tanpa perspektif, tidak ada benda yang saling tembus.
- Lapisan z dipisah tegas: `Z_PETA` 0,4 mm, `Z_CETAK` 1,2 mm, `Z_KARTU` 4 mm, `Z_ATAS` 9 mm, `Z_CAP` 30 mm. Jangan
  pernah menaruh dua bidang pada z yang sama, karena keduanya akan berkedip (z-fighting).
- Bahannya diffuse murni tanpa kilap (`M`). Halftone (`ht`) memakai koordinat objek, jadi titiknya ikut benda.
  Jarak titik minimal 14 mm agar tidak moire setelah video dikodekan.
- Kertas arsip (`kertas`): krem dengan noda lebar dan butir serat. Lapisan layar menempel di kamera: vinyet cokelat,
  debu cetak statis yang tipis (debu yang berganti tiap frame terasa bergetar), dan pelat kilat.
- View transform Standard dengan cahaya terkalibrasi (matahari 1,62 + dunia 0,5), sehingga warna hex terender
  persis. Render EEVEE ringan, sekitar 0,3 dtk per frame pada kualitas cepat.

## 3. Logika warna
- Kertas krem + **satu tinta gelap** (navy) untuk semua garis, teks, dan bar sensor + **tiga tinta datar**:
  kobalt (bayangan salah-cetak, hal yang aman/netral), kuning (sorot, angka), merah (cap, bahaya, kasus).
- Merah berarti alarm. Pakai untuk orang sakit, cap peringatan, dan benang bukti, bukan untuk hiasan.
- Warna lokal tokoh (kulit, rambut, gaun, jas) hanya dipakai pada tokoh.
- Contoh palet: kertas `#efe3c8`, navy `#1d2747`, kobalt `#3a6bc4`, kuning `#f2c230`, merah `#d23a2a`.

## 4. Huruf dan teks
- Judul dan angka memakai huruf bulat gemuk (Fredoka, `BULAT`), dicetak per huruf dengan bayangan salah-cetak
  kobalt atau merah. Ukuran judul 0,07–0,1 m. Angka raksasa (`angka`) berisi halftone kuning-merah.
- Label, nomor berkas, dan tahun memakai mono (`sn.MONO`) 0,026–0,032 m. Chip bab dan cap memakai DIN.
- Tulisan tangan (`TANGAN`) hanya untuk coretan pengganti, misalnya nama samaran di atas bar sensor.
- Kapsi narasi: kotak navy, teks krem, kata kunci kuning, maksimal 6 kata per potongan. Waktu tiap kata diselaraskan
  dengan kata yang diucapkan. Kapsi duduk di 21–34 % dari bawah layar, karena seperlima bawah tertutup nama akun,
  caption, dan tombol Reels/Shorts.
- Area tata letak: konten ditata di y −0,6 sampai 0,92 dari pusat kamera (seolah kapsi di bawah). `kamera()`
  otomatis memetakan rentang itu ke 35–98,5 % tinggi layar (`SKALA_AMAN`, `GESER_AMAN`). Logo ada di kanan atas.
- Bagian kedua halaman diletakkan ≥ 2,45 m di bawah bagian pertama, karena bingkai yang di-zoom-out melihat lebih
  jauh ke bawah.

## 5. Kualitas gerak
- Masuk dengan lontaran (BACK): `muncul` dari skala 0, `naik` dari bawah untuk kartu dan tokoh. Tidak ada yang
  memudar masuk.
- Cap: dari 2,6× dan terangkat 35 cm, mendarat dalam 0,09 dtk, lalu memantul kecil bersama guncang, kilat, dan bunyi.
- Tokoh hidup lewat **boil** (goyang bertangga 10 fps, ±0,5°) dan kedip. Jangan pernah membiarkan tokoh diam kaku.
- Yang tidak bergerak: kertas, HUD, dan lapisan layar.

## 6. Tata bahasa kamera

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Dorong pelan (`melayang`, zoom 1 → 1,04) | kamera selalu hidup | setiap halaman |
| Turun satu bingkai (y −2,45) | bagian kedua dari halaman yang sama | daftar, riwayat, akibat |
| Hentak masuk (EXPO, zoom 2,6) | "lihat ini" sebelum pindah skala | tangan, label, bukti |
| Potong + sapu titik | ganti bab | antarshot |

- Halaman berjajar 1,6 m di sumbu x. Bagian kedua halaman diletakkan 2,45 m di bawahnya supaya tidak bocor ke
  bingkai pertama.
- Transisi antarbab selalu `sapu` (layar tertutup titik krem; titik navy penuh terasa berkedip) bersamaan dengan `kamera(..., potong=True)` di waktu yang
  sama. Jangan menggeser kamera melintasi halaman lain.

## 7. Palet suara
- Suasana bawaan `ruang` (ruangan arsip). Musik bernuansa detektif atau jazz pelan.
- Efek: `cap` (dentum + klik), `jepret` (foto tersangka), `kertas` (kartu masuk), `ketik` (huruf judul, label),
  `whoosh` (sapu, angka). Bunyi huruf dijalankan selang-seling agar tidak riuh.
- Hening sebentar sebelum cap yang paling penting (`"hening": ["sXX"]`).

## 8. Jurus khas
- **Cap menghantam**: fakta kunci dicap di atas bukti atau tokoh. Cocok untuk vonis diagnosis, hasil uji
  laboratorium, status vaksinasi, atau kesimpulan audit.
- **Papan bukti + benang merah**: kartu bernomor dihubungkan tali yang tergambar. Cocok untuk penelusuran sumber
  wabah, rantai pasok obat palsu, atau investigasi data yang janggal.
- **Foto tersangka**: pengukur tinggi, plat nama, dan kilat dengan bunyi jepret. Cocok untuk memperkenalkan virus,
  nyamuk, atau zat (misalnya "tersangka: Aedes aegypti").
- **Sensor lalu tulis ulang**: bar navy menutup nama atau angka, lalu coretan merah menggantikannya. Cocok untuk
  data yang direvisi, istilah lama yang diganti, atau klaim yang dikoreksi.
- **Turus dan piktogram**: hitungan turus tergores satu per satu, atau ikon orang bermunculan. Cocok untuk lama
  waktu, jumlah kasus, dan proporsi.

## 9. Jebakan medium
- Bidang pada z yang sama akan berkedip. Pakai konstanta `Z_*` dan offset di dalam grup (0,5 mm per lapis).
- Benda yang terangkat tinggi (cap) meninggalkan bayangan "hantu", jadi cap tidak memberi bayangan.
- Bagian bawah halaman yang terlalu dekat (< 2,45 m) ikut terlihat di bawah kapsi pada bingkai pertama.
- Titik halftone yang terlalu rapat menjadi moire. Jaga jarak titik minimal 14 mm (12 mm untuk benda kecil).
- Garis 2 titik (`sn.garis`) di dalam kartu bisa hilang. Untuk batang pendek pakai `bentuk(kotak_bulat(...))`.
- Kata di `film.shot().word()` dicocokkan dengan teks ucapan (angka yang dieja), bukan kapsi.
- Lebar huruf serif (Georgia) diukur janggal per huruf, sehingga judul per huruf memakai `BULAT`.

## 10. Mesin
- `scripts/dossier.py` (`ds` di adegan.py): `setup`, `kamera`, `guncang`, `kilat`, `sapu`, `judul`, `angka`,
  `hud`, `cap`, `kartu`, `tali`, `redaksi`, `coret_tally`, `panah`, `bentuk`, `ht`, serta tokoh dan benda (`mary`,
  `penyelidik`, `orang`, `termometer`, `rumah`, `gelas`, `piring`, `bakteri`, `tangan_besar`, `plat_nama`,
  `pengukur_tinggi`).
- Naskah: `"gaya": "dossier"`, `"kualitas": "cepat"` (±11 menit untuk 72 detik), `"hening"`. Kapsi memakai gaya
  `GAYA_KAPSI['dossier']` di `sinema.py`.
- Contoh: `assets/contoh-dossier/` (Typhoid Mary, 7 shot, ±72 detik).

## 11. Ruang variasi
Diputuskan per video: tokoh dan benda bukti, jumlah halaman, warna cap per fakta (merah = bahaya, kobalt = aman),
dan kapan bab berganti.

- **Struktur**: (a) investigasi, dari gejala ke bukti ke tersangka lalu vonis; (b) arsip kronologis, satu halaman per
  tahun; (c) perbandingan dua berkas berdampingan (mitos vs fakta).
- **Pembuka**: (a) angka tahun raksasa dan judul tercetak; (b) cap "RAHASIA" yang lalu disobek; (c) foto tersangka
  dengan kilat sebelum kata pertama.
- **Penutup**: (a) map ditutup dengan label nama; (b) cap terakhir "KASUS DITUTUP" atau "MASIH TERBUKA"; (c) kembali
  ke halaman pertama dengan satu bukti baru.
