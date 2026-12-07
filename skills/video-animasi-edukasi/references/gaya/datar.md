# Kartun datar 2D — spesifikasi gaya (tanpa `"gaya"`, modul `motionkit.py`)

> Ilustrasi vektor datar yang lucu: tokoh berwajah, kartu angka besar, anotasi tulisan tangan, dan judul dengan kata
> yang disorot, semua bergerak sinkron dengan narasi. Palet dan bentuk dasar ada di `references/gaya.md`.

## 1. Inti, dan yang bukan

- Bentuk datar dengan satu tingkat bayangan. Tokoh dan benda **berwajah** bila membantu (bakteri, sel, planet).
- Satu kata besar tebal sebagai pusat perhatian. Angka ditampilkan sebagai kartu yang menghitung naik.
- Anotasi tulisan tangan (Patrick Hand) dan panah yang menunjuk benda.

Bukan slide presentasi (selalu ada yang bergerak), dan bukan infografik statis.

## 2. Bahan dan render

- Kurva dan mesh 2D dengan bahan emisi/datar. Render sangat cepat (5–15 menit).
- Tekstur kertas atau butir hanya untuk palet `kertas`/`kolase`.

## 3. Logika warna

- Satu palet per video (`malam`, `kertas`, `stiker`, `kolase`). `sorot` hanya untuk kata kunci dan satu subjek.
- Latar tenang, subjek jenuh. Jangan menaruh warna di atas warna serupa.

## 4. Huruf dan teks

- Judul memakai Fredoka; teks memakai Nunito Bold; anotasi memakai Patrick Hand. Simbol ≈ × → tidak tersedia, jadi
  pakai `mk.panah()`.
- Waktu baca sama dengan gaya lain.

## 5. Kualitas gerak

- `muncul` dengan lontaran, `ayun`/`goyang` untuk benda diam, `transisi` di setiap pergantian adegan.
- Squash-stretch saat mendarat. Mata berkedip sesekali.

## 6. Tata bahasa kamera

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Zoom ke satu benda | fokus | angka; tokoh |
| Geser ke adegan berikut | lanjut | urutan; daftar |
| Mundur | gambaran utuh | penutup |

## 7. Palet suara

- **Musik**: ringan dan lucu (pizzicato, ukulele, marimba).
- **Efek**: pop pada setiap kemunculan; boing untuk lelucon.
- **Suasana**: `ruang` atau tanpa suasana.

## 8. Jurus khas

- **Benda berwajah.** Benda bereaksi terhadap narasi: kaget, senang, takut. Cocok untuk: virus; gigi; sampah plastik.
- **Kartu angka menghitung.** Cocok untuk: jumlah kasus; jarak; uang.
- **Anotasi tangan.** Lingkaran dan panah tulisan tangan ke detail. Cocok untuk: label anatomi; cara membaca grafik.

## 9. Jebakan medium

- Anak yang ditambahkan setelah `tampil` tidak ikut dibatasi waktunya.
- Idle dan gerak pada sumbu yang sama saling menimpa.
- Lihat juga "Kesalahan umum" di SKILL.md.

## 10. Mesin

- `scripts/motionkit.py` (API lengkap di `references/api.md`).
- Contoh: `assets/contoh/`.

## 11. Ruang variasi

- **Struktur**: mitos lalu fakta; satu hari dalam hidup X; perbandingan dua hal.
- **Pembuka**: pertanyaan; angka mengejutkan; tokoh yang kebingungan.
- **Penutup**: gema pembuka; tips praktis; pertanyaan untuk penonton.
