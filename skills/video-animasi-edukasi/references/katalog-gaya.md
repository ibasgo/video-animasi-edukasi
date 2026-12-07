# Katalog gaya visual (dari 25 Shorts Motionformat, Des 2026)

Gambar acuan tiap gaya ada di `references/contoh-gaya/<nama>.jpg` (7 frame dari awal ke
akhir). Baca gambar itu sebelum membangun adegan bergaya tersebut. Gambar ini tidak ikut di repo publik (berhak cipta milik pihak lain); bila folder kosong, pakai deskripsi di tabel saja. Ini acuan GAYA, bukan
untuk ditiru persis: jangan salin tokoh, logo, atau komposisi spesifik.

Status: **siap** = sudah ada alatnya di skill · **sebagian** = bisa dengan alat yang ada,
perlu sedikit tambahan · **belum** = perlu modul baru dulu.
Render = perkiraan untuk 100 detik, 1080×1920, Mac M4, mode cepat.

## Pola yang sama di hampir semua gaya
- Satu dunia/set yang terus berubah; jarang ganti layar keras.
- Kamera atau isi layar SELALU bergerak (dolly, zoom pelan, paralaks).
- Teks narasi kata demi kata dengan 1–2 kata kunci berwarna (emas/kuning/oranye).
- Label penunjuk tipis (garis + titik + teks kecil) dan angka besar untuk fakta.
- Penutup: kamera menjauh memperlihatkan semuanya, atau kembali ke gambar pembuka.

## Gaya 3D (Blender, modul `sinema.py`)

| Nama | Ciri | Cocok untuk | Status | Render |
|---|---|---|---|---|
| `diorama-meja` | benda miniatur di meja kayu, cahaya hangat, DOF kuat, teks serif kiri atas | sejarah, sains umum, "bagaimana X bekerja" | **siap** | 40–50 mnt |
| `makro-sinematik` (lihat juga `makro-es`, `buku-tua-sinematik`) | satu benda sehari-hari dari sangat dekat, cahaya dramatis/kontras, latar gelap buram, partikel | fisika benda sehari-hari, misteri, barang antik | **sebagian** (perlu bahan kaca/es, partikel debu) | 40–60 mnt |
| `epik-gelap` (lihat `rekonstruksi-sejarah`, `lanskap-planet`) | lanskap/bangunan besar, langit dramatis, kabut, kutipan serif di tengah | kisah agama, sejarah besar, luar angkasa | **sebagian** (perlu langit/kabut volumetrik) | 60–90 mnt |
| `isometrik-teknis` (lihat `isometrik-turbin`) | latar biru tua polos, mesin dibongkar (exploded view) dengan label garis tipis berhuruf kapital kecil, indikator perbesaran "×15", sisipan lingkaran posisi | mesin, alat, proses teknik | **siap** (`"gaya": "isometrik"`, contoh `assets/contoh-isometrik/`) | 15–25 mnt |
| `potongan-lapisan` (lihat `rumah-dibongkar`) | potongan melintang tanah/bangunan di siang cerah, lapisan muncul satu per satu, label tebal | konstruksi, geologi, "apa di bawah/di dalam" | **sebagian** | 30–45 mnt |
| `voxel` | dunia kubus (blok), rumput hijau, orang kotak-kotak, kamera menjauh untuk skala | skala, jumlah, luas wilayah | **belum** (perlu pembuat voxel + instancing) | 15–25 mnt |
| `pov-3d` | kamera orang pertama ("POV kamu adalah paket"), lorong/jalan, papan tanda | perjalanan, rantai proses | **belum** (perlu set lingkungan) | 45–70 mnt |
| `timelapse-alam` | rumput/tanaman tumbuh, waktu berganti, kamera rendah | pertumbuhan, musim | **belum** (perlu hair/partikel tanaman) | 60+ mnt |
| `denah-jadi-rumah` | gambar garis 2D di kertas lalu naik jadi bangunan 3D | arsitektur, peta → nyata | **siap** (pakai `prisma` + `tumbuh sumbu='z'`) | 40 mnt |

## Gaya "rekaman alat" (3D + lapisan HUD)

| Nama | Ciri | Cocok untuk | Status | Render |
|---|---|---|---|---|
| `kamera-termal` | warna palet besi (ungu→oranye→kuning), skala suhu di kiri, titik bidik dengan angka °C, derau sensor | panas/suhu, bangunan, tubuh, skrining | **siap** (`"gaya": "termal"`, spesifikasi `references/gaya/termal.md`) | 15–20 mnt |
| `trail-cam` | hitam-putih kehijauan inframerah, teks mono, cap waktu CAM 04 di bawah, gerakan hewan | satwa liar, malam hari | **belum** (perlu model hewan, sulit) | 30 mnt |

## Gaya data

| Nama | Ciri | Cocok untuk | Status | Render |
|---|---|---|---|---|
| `dataviz` (grafik bercerita) | grafik data nyata digambar pensil merah-biru 3D di kertas krem, catatan tulisan tangan, titik bernada | tren kesehatan, statistik, capaian program | **siap** (`"gaya": "dataviz"`, spesifikasi `references/gaya/dataviz.md`, contoh `assets/contoh-dataviz/`) | ±10–15 mnt (perkiraan) |
| `data-fisik` (angka menjadi benda) | keping seukuran membentuk tinggi yang bisa dibandingkan pada satu skala nol | selisih antarkategori, kapasitas, kemajuan menuju target | **siap** sebagai resep [data-fisik](gaya/data-fisik.md) dengan `"gaya": "sinema"` dan [contoh portrait](../assets/contoh-data-fisik/) | ukur dari gambar cek |
| `dossier` (berkas kasus) | halaman berkas kasus cetak retro di kertas arsip, bayangan titik halftone, cap karet menghantam, bukti bernomor dan benang merah, kamera ortografis datar | sejarah wabah, investigasi sumber penyakit, kasus kesehatan | **siap** (`"gaya": "dossier"`, spesifikasi `references/gaya/dossier.md`, contoh `assets/contoh-dossier/`) | ±11 mnt untuk 72 dtk |

## Gaya 2D (Blender, `motionkit.py`, render sangat cepat 5–15 mnt)

| Nama | Ciri | Cocok untuk | Status |
|---|---|---|---|
| `kartun-datar` | tokoh vektor sederhana, warna lembut, satu kata besar tebal di bawah tengah | kebiasaan sehari-hari, tubuh manusia | **siap** (palet stiker/malam) |
| `peta-kartun` | peta cerah biru-hijau, awan kecil, bendera, label "stiker" kuning bergaris tebal | geografi, negara, pulau | **sebagian** (perlu data garis pantai sederhana) |
| `peta-antik-tokoh` | peta perkamen + tokoh kartun bulat berkostum, tahun besar serif | sejarah wilayah, perjanjian | **sebagian** (perlu tekstur perkamen, tokoh bulat) |
| `komik-noir` | halaman komik bergulir multi-panel di kertas krem, 3D toon screentone + garis tinta, aksen kuning, kotak narasi krem bergaris kuning, balon dialog, efek bunyi (UHUK!, WABAH!) | kasus kesehatan, cerita kejadian, kisah detektif | **siap** (`"gaya": "komik"`, contoh `assets/contoh-komik/`, render ±20–30 mnt) |
| `pixel-rpg` | piksel, UI game (bar HP, kotak dialog, menu) | analogi tubuh/penyakit sebagai pertempuran | **belum** (perlu modul piksel) |
| `ilustrasi-infografis` | ilustrasi lukis + diagram anatomi tipis di latar biru gelap | hewan, anatomi | **sebagian** (diagram bisa; ilustrasi lukis butuh gambar PNG) |
| `dongeng-buku` / `dongeng-lembut` | ilustrasi gaya buku cerita/anime lembut, gelembung dialog | cerita rakyat | **belum**: butuh gambar ilustrasi (PNG) dari pengguna atau generator gambar; Blender hanya menganimasikan |

## Gaya teks narasi (dipilih per gaya)
- `serif-kiri-atas`: Georgia, kata kunci miring emas (diorama, makro, epik). **siap**
- `tebal-bawah`: 1–3 kata besar sans tebal di bawah tengah, kata kunci kuning (kartun, isometrik, potongan).
- `mono-hud`: huruf mono kecil kiri atas seperti log alat (trail-cam, termal).
- `kotak-noir`: kotak narasi krem bergaris kuning di pojok panel aktif (komik-noir, bawaan). `kotak-komik`: kotak kuning kapital (versi lama, `"halaman": false`).

## Cara memilih
1. Topik mesin/alat → `isometrik-teknis`; konstruksi/lapisan → `potongan-lapisan`.
2. Sejarah/kisah besar → `diorama-meja` atau `epik-gelap`; sejarah wilayah → `peta-antik-tokoh`.
3. Geografi/angka luas → `peta-kartun` atau `voxel`.
4. Kebiasaan sehari-hari/tubuh → `kartun-datar`, `pixel-rpg`, atau `komik-noir`.
5. Suhu/panas → `kamera-termal`.
6. Bila waktu render penting → pilih gaya 2D atau isometrik.
Tawarkan 2–3 gaya yang cocok kepada pengguna beserta perkiraan lama rendernya.
