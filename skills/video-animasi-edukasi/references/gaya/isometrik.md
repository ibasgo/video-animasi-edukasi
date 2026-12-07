# Isometrik teknis — spesifikasi gaya (`"gaya": "isometrik"`)

> Satu benda atau sistem melayang di latar biru tua, dibongkar dan dipotong di depan kamera; label garis tipis
> berhuruf mono menempel pada bagiannya, dan penanda perbesaran (×1 → ×200) membawa penonton masuk ke dalamnya.

## 1. Inti, dan yang bukan

- **Benda adalah panggungnya.** Tanpa meja, tanpa ruang: benda melayang di latar gradasi biru tua dengan cahaya
  studio.
- **Bagian dibongkar sepanjang satu sumbu** (exploded view), lalu dirakit lagi. Potongan melintang menunjukkan isi.
- **Label teknis**: titik, garis, nama berhuruf kapital kecil, dan keterangan satu baris.
- **Skala diumumkan**: HUD "MASKER N95 › DIBONGKAR" dan penanda "×200" di layar.

Bukan render iklan produk (tanpa kilau dramatis atau pantulan lantai), bukan diorama meja (tanpa DOF miniatur), dan
bukan cetak biru 2D.

## 2. Bahan dan render

- `sn.tata_cahaya_studio()`, tanpa DOF, dan latar dari scene Final.
- Bahan matte atau setengah matte dengan warna rata per subsistem. Bagian yang sedang dibahas memakai satu warna
  aksen.
- `sn.potong` untuk tampilan potongan: tepi potong diberi warna lebih gelap atau arsiran.
- Dunia mikro (×200) dibangun terpisah dan jauh (x = 30). Kamera "menyelam" dengan kunci CONSTANT.

## 3. Logika warna

- Dasar: latar biru tua, benda abu-putih atau warna aslinya yang diredam.
- **Satu warna per subsistem** (lapisan filter, karet, logam). Bagian yang sedang dibahas mendapat aksen emas/kuning.
- Aliran (`sn.aliran`) memakai satu warna bercahaya untuk "yang bergerak": udara, arus, partikel.
- Teks putih/abu muda. Emas hanya untuk segmen terakhir HUD dan kata kunci narasi.

## 4. Huruf dan teks

- Narasi gaya `tebal-bawah` (DIN tebal, kuning-putih, sepertiga bawah). HUD di atas memakai huruf mono kapital.
- `sn.label`: maksimal 3–4 label bersamaan. Label tidak menutupi bagian lain dan sisinya dipilih otomatis.
- **Kunci kamera dulu sebelum memanggil label**, karena posisinya dihitung dari kamera pada waktu t.
- Waktu baca label ≥ huruf/15 + 1,5 dtk.

## 5. Kualitas gerak

- **Tidak ada yang bergerak tanpa garis yang memimpin**: garis potong digambar dulu, baru kulit bergeser; garis label
  tumbuh dulu, baru teks muncul.
- Bongkar: semua bagian bergerak di satu sumbu dengan jeda bertingkat 0,05–0,1 dtk, ease keluar. Rakit: kebalikannya
  dengan sedikit pantulan.
- Benda padat datang dengan gerak, bukan dengan transparansi (benda setengah transparan yang bergerak terlihat
  seperti hantu).
- Putaran lambat (turntable) untuk mengisi napas.

## 6. Tata bahasa kamera

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Putar pelan mengelilingi benda | memperkenalkan | benda pertama; benda selesai dirakit |
| Masuk ke celah di antara lapisan | menyelidiki isi | filter; sirkuit; organ |
| Menyelam ke dunia mikro (×1 → ×200) | pindah skala | serat; sel; molekul |
| Mundur cepat | gambaran utuh sesudah detail | ringkasan; perbandingan ukuran |
| Bingkai terkunci, bagian berganti | proses | urutan perakitan; aliran |

Lingkaran sisipan (`"inset"`) menjaga konteks: dari mana kita datang.

## 7. Palet suara

- **Musik**: elektronik bersih atau marimba-pizzicato ringan (`edukasi-ringan.mp3`).
- **Suasana**: dengung ruangan (otomatis `ruang`).
- **Efek**: tik pada label, whoosh saat menyelam, klik saat bagian terkunci kembali.
- **Hening**: sebelum menyelam ke dunia mikro, lalu bunyi pertama saat tiba.

## 8. Jurus khas

- **Bongkar bertingkat.** Lapisan terangkat satu per satu, dan kamera masuk ke celah. Cocok untuk: helm; baterai;
  kulit manusia.
- **Selam skala.** Kamera menembus permukaan ke dunia ×200 dengan penanda perbesaran. Cocok untuk: masker; daun;
  layar ponsel.
- **Satu bagian berwarna.** Semua kelabu kecuali bagian yang dibahas. Cocok untuk: katup jantung; sekering; gigi yang
  berlubang.
- **Potongan melintang.** Benda dibelah dan tepinya berarsir. Cocok untuk: pipa; telur; dinding rumah.
- **Ikuti aliran.** Partikel bercahaya melewati jalur di dalam benda. Cocok untuk: udara lewat filter; darah; listrik.

## 9. Jebakan medium

- Label dihitung dari kamera → kunci kamera dulu, dan `t_akhir` harus > `t`.
- Benda gepeng (skala 0) masih berbayang → `tumbuh` sudah menyembunyikannya.
- Lompatan ke dunia mikro terlihat bila tidak dikunci CONSTANT, atau bila dunia mikro terlihat dari dunia makro.
- Bagian terlalu banyak sekaligus → maksimal 5–6 lapisan per bongkaran.
- Benda tanpa bagian khasnya terbaca sebagai benda lain → beri ciri: tali masker, katup, sekrup.

## 10. Mesin

- `scripts/sinema.py`: `tata_cahaya_studio`, `label`, `bongkar`, `rakit`, `potong`, `aliran`, HUD (`"hud"`), zoom
  (`"zoom"`), `"inset"`.
- Contoh: `assets/contoh-isometrik/` (masker N95).

## 11. Ruang variasi

- **Struktur**:
  - bongkar → masuk → rakit;
  - dua benda dibandingkan lapis demi lapis;
  - ikuti satu partikel dari luar sampai tertangkap.
- **Pembuka**:
  - benda sudah terbongkar lalu merakit diri;
  - detail ×200 dulu, baru benda utuh;
  - benda rusak, lalu kita cari penyebabnya.
- **Penutup**:
  - rakit dan berputar;
  - mundur sampai semua label terlihat sebagai satu infografik;
  - kembali ke ×1 dengan satu angka.
