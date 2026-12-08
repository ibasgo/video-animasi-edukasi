# Rancangan: Garis yang selalu bangkit (dataviz, portrait)

## Struktur calon
1. Garis waktu yang ditelusuri pensil dari 1970 sampai sekarang, dengan dua kali jatuh. **Dipilih**: datanya memang
   punya dua titik balik yang jelas (tsunami 2004, pandemi 2020–21), dan penonton bisa ikut "menunggu" garis.
2. Grafik sudah jadi lalu dibaca mundur dari 2024. Kuat, tapi kehilangan ketegangan saat garis jatuh.
3. Dua titik berhadapan (1970 vs 2024) sebagai grafik slope. Terlalu cepat selesai untuk 40 detik.

## Inti
Harapan hidup Indonesia naik 18 tahun sejak 1970; dua kali jatuh, dua kali bangkit.
Mulai dengan titik dan angka 53 tahun untuk bayi kelahiran 1970. Titik baliknya adalah pandemi. Sesudah
sel kosong 2025 menunjukkan bahwa nilai berikutnya belum diketahui, kembali ke grafik penuh dan tahan
ringkasan 53 ke 71 tahun.

## Kode visual
- Satu titik per tahun (55 titik). Warna = **perubahan dari tahun sebelumnya** (ramp RdBu, pusat 0, rentang ±2
  tahun): naik biasa biru pucat, melambat hampir putih, jatuh merah, pulih biru tua. Titik 1970 tinta (belum ada
  pembanding). Subjudul menjelaskan kodenya.
- Plot tinggi untuk portrait: 0,165 × 0,21 m. Bingkai utuh mengikuti batas grafik beserta sumbu, judul, dan
  catatan memakai `dv.kamera_muat`. Ukuran huruf dan lintasan pensil dicek pada 360 piksel.
- Judul serif tebal 0,019 m (±5 % tinggi bingkai utuh), angka tik mono abu 0,006, catatan tangan 0,0078–0,0105.

## Jurus khas
Satu tanda = satu fakta (pembuka); pensil berganti merah saat bencana; kurung "+18 tahun" pada gambaran utuh;
**kamera rendah** menyapu kertas (jurus Blender: deret menjadi jalan, DOF nyata) pada "bisa jatuh"; penutup
**sel kosong** "2025 ?".

## Shot
| Waktu | Framing | Gerak | Alasan |
|---|---|---|---|
| 0–5 | dekat titik 1970 dan angka 53 tahun | buka dengan nilai lengkap, lalu geser mengikuti catatan | satu kehidupan dulu, baru polanya |
| 5–8 | gambaran utuh | tarik, judul dicetak, tahan 1,3 dtk | satuan dan judul datang bersama sumbu |
| 8–12 | ikut pensil, terbaru di 60 % lebar | geser + sedikit mundur saat titik merapat | kemajuan; percepatan |
| 13–17 | dorong cepat ke 2004 | punch-in | kejutan, garis patah |
| 17–22 | ikut pensil sampai 2019 | geser | bangkit |
| 22–28 | grafik utuh, lalu sisipan tiga tahun 2019–2021 | potong pada kata “garisnya”, ungkap selisih, tahan | nilai sebelum dan sesudah penurunan terbaca tanpa catatan lain |
| 28–34 | dekat 2024, lalu utuh | tarik | skala: +18 tahun |
| 35–38 | kamera rendah menyusuri garis, DOF | menukik dan berputar | "bisa jatuh": lembah-lembah garis terasa |
| 38–akhir | sel kosong 2025, lalu grafik penuh | tarik, tampilkan ringkasan, tahan | tutup dengan hasil yang bisa dibaca |

## Suara
- Suasana ruang. Nada pentatonik menandai titik balik dan angka penting. Gores pensil terdengar saat catatan dibuat.
- Jeda sebelum s05 (pandemi). Dengarkan apakah kata penting tetap jelas ketika efek dan narasi bertemu.
