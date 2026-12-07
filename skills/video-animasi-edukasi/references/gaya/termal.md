# Kamera termal — spesifikasi gaya (`"gaya": "termal"`)

> Dunia dilihat lewat kamera inframerah: warna adalah suhu (palet besi: hitam → ungu → magenta → oranye →
> kuning → putih), dan instrumen kamera ada di layar (skala suhu, titik bidik dengan angka °C, MAKS).

## 1. Inti, dan yang bukan

- **Suhu adalah gambarnya.** Terang selalu berarti lebih hangat. Tidak ada warna untuk dramatisasi.
- **Terlihat seperti sensor, bukan render.** Agak lembut, berbutir halus yang berganti tiap frame. Tidak pernah
  gradasi mulus.
- **Fisika menentukan yang bercahaya.** Tubuh, mesin, dan lampu terlihat panas. Kaca dan logam mengilap tampak
  dingin karena memantulkan langit atau plafon.
- **Instrumen milik kamera**: skala dengan rentangnya, bidikan, MAKS. Bukan slide.

Bukan hologram fiksi ilmiah (tanpa wireframe bercahaya), bukan grading neon (tidak ada warna palsu tanpa skala), dan
bukan infografik.

## 2. Bahan dan render

- `sn.bahan_termal(suhu, variasi, tepi)` adalah emisi murni. Suhunya dibentuk dari:
  - nilai dasar;
  - belang acak (variasi ±°C);
  - sisi menyamping lebih dingin (`tepi`), supaya bentuk terbaca;
  - **derau sensor** ±0,25 °C per piksel detektor (±320 kolom) yang berganti tiap frame (`"termal": {"derau": 0.25}`,
    0 = mati).
- Emisivitas: kaca ≈ dingin (pantulan), kulit/cat/bata ≈ suhu sebenarnya, logam mengilap ≈ suhu pantulan. Atur
  langsung lewat `suhu` bahan.
- Napas, uap, dan knalpot: bidang semi-transparen hangat yang bergoyang.

## 3. Logika warna

- Satu palet per video (`PALET_BESI`). Rentang `"termal": {"min", "maks"}` adalah bagian cerita:
  - rentang lebar untuk gambaran umum;
  - rentang sempit untuk menampakkan detail halus;
  - rentang **sama** saat dua keadaan dibandingkan.
- Grafis di atas gambar (bidikan, label, skala) berwarna putih dengan bayangan gelap. Kuning `#ffd84a` hanya untuk
  kata kunci narasi.
- Jangan mewarnai benda di luar palet, kecuali satu warna isoterm (hijau) yang berarti "di atas ambang".

## 4. Huruf dan teks

- Angka, skala, dan nama ukuran memakai huruf mono. Narasi gaya `'termal'` (DIN putih, sorot kuning, sepertiga
  bawah).
- Angka bidikan duduk di samping tanda silangnya, satu desimal. Label lain menggantung pada garis ke bendanya.
- Waktu baca label ≥ huruf/15 + 1,5 dtk sejak tampil utuh.

## 5. Kualitas gerak

- Bidikan (`sn.bidik`) masuk dengan menyempit ke titiknya. Angka naik dari suhu sekitar lalu mendarat.
- Panas bergerak seperti panas: naik pelan (`ubah_suhu` 0,6–1,5 dtk), mendingin lebih lambat lagi, dan tubuh
  bernapas.
- Kamera meluncur tenang tanpa potongan (seperti petugas yang mengarahkan kamera).
- Yang tidak pernah bergerak: skala suhu dan teks MAKS.

## 6. Tata bahasa kamera

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Dorong ke satu bacaan | pemeriksaan, curiga | titik terpanas; dahi; sambungan listrik |
| Geser menyusuri barisan | survei | antrean orang; rak server; deretan rumah |
| Naik/menyorot dari atas | luas sebaran | atap; ladang; jalan raya |
| Bingkai terkunci, waktu berjalan | penilaian | sebelum-sesudah; mendingin; demam turun |
| Dorong rendah ke makhluk hidup | kehangatan, hidup | tangan; hewan tidur; bayi |

Subjek yang dibaca tidak boleh tertutup skala (kiri) atau MAKS/logo (kanan atas). Angka bidikan tidak menutupi titik
panas yang diukurnya. Transisi dibuat dari aksi sensor, bukan pudar silang.

## 7. Palet suara

- **Suasana**: dengung kipas/mesin kamera (otomatis `mesin`).
- **Efek**: tik saat bidikan mengunci; alarm dua nada (`ding` berulang) saat melewati ambang; klik saat rentang skala
  berubah.
- **Musik**: tipis dan dingin (vibrafon, kaca, harpa, string rendah). Detak boleh menjadi denyut jantung bila
  subjeknya tubuh. Satu akor hangat untuk putusan.
- **Hening**: sebelum alarm atau sebelum angka penentu.

## 8. Jurus khas

- **Bidikan terkunci.** Silang menyempit ke satu titik, lalu angka bergulir ke nilai sebenarnya. Cocok untuk: demam;
  sekring panas; kebocoran pipa.
- **Alarm ambang.** Semua di atas ambang berubah satu warna atau berkedip, disertai alarm. Cocok untuk: skrining
  bandara; kabel kelebihan beban; kulkas yang bocor.
- **Pelacak titik terpanas yang melompat.** Penanda MAKS diam di titik terpanas, lalu melompat saat sesuatu memanas.
  Cocok untuk: charger ponsel; mesin yang mulai rusak; mata yang terbuka.
- **Rentang menyempit.** Skala dipersempit sampai struktur halus muncul. Cocok untuk: pembuluh darah; rembesan
  dinding; pemanas lantai.
- **Jejak panas (hantu).** Panas yang tertinggal di tempat sesuatu tadi berada. Cocok untuk: siapa yang duduk di
  sini; tangan di meja; mobil yang baru pergi.
- **Dua waktu, satu skala.** Sebelum dan sesudah, berdampingan, skala dikunci. Cocok untuk: demam turun; atap
  diperbaiki; olahraga.

## 9. Jebakan medium

- **Kaca tidak tembus inframerah.** Ruangan di balik jendela tidak boleh terlihat panas.
- **Pantulan menipu.** Logam mengilap menunjukkan suhu sekitarnya.
- **Terlalu mulus terlihat seperti CG** → derau sensor (otomatis) dan variasi bahan.
- **Angka harus cocok dengan warna.** Nilai `bidik` sama dengan suhu bahan di titik itu; skala selalu terlihat saat
  angka tampil.
- **Perbandingan beda rentang tidak bermakna** → kunci min/maks.
- **Penanda gemetar di antara dua titik sama panas** (dua mata) → tempelkan bidikan ke satu titik pada benda
  (`parent=`), bukan dicari ulang tiap frame.
- **Logo/HUD bertabrakan**: MAKS ada di kanan atas bersama logo, jadi sisakan ruang.

## 10. Mesin

- `scripts/sinema.py`: `PALET_BESI`, `bahan_termal`, `ubah_suhu`, `warna_suhu`, `bidik`, `_hud_termal`,
  `_setup_termal`.
- Mulai dari struktur kamera dan shot di [contoh sinema](../../assets/contoh-sinema/adegan.py), lalu terapkan bahan termal, rentang suhu, dan tata letak sensor.
- Belum ada (dibuat manual di adegan bila perlu): garis pindai visual → termal, belah layar, warna isoterm.

## 11. Ruang variasi

- **Struktur**:
  - satu petugas memindai barisan;
  - sebelum-sesudah dengan skala dikunci;
  - menebak "yang mana yang panas?" lalu jawaban.
- **Pembuka**:
  - layar gelap yang menghangat;
  - bidikan sudah terkunci pada angka aneh;
  - alarm berbunyi sebelum kita tahu kenapa.
- **Penutup**:
  - jejak panas yang tertinggal;
  - penanda MAKS diam di benda terakhir yang hangat;
  - rentang melebar ke gambaran utuh.
