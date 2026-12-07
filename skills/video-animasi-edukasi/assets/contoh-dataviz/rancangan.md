# Rancangan: Garis yang selalu bangkit (dataviz, portrait)

## Struktur calon
1. Garis waktu yang ditelusuri pensil dari 1970 sampai sekarang, dengan dua kali jatuh. **Dipilih**: datanya memang
   punya dua titik balik yang jelas (tsunami 2004, pandemi 2020–21), dan penonton bisa ikut "menunggu" garis.
2. Grafik sudah jadi lalu dibaca mundur dari 2024. Kuat, tapi kehilangan ketegangan saat garis jatuh.
3. Dua titik berhadapan (1970 vs 2024) sebagai grafik slope. Terlalu cepat selesai untuk 40 detik.

## Inti
Harapan hidup Indonesia naik 18 tahun sejak 1970; dua kali jatuh, dua kali bangkit.
Awal: satu titik tinta (bayi 1970). Titik balik: pandemi. Akhir: sel kosong 2025 (nilai berikutnya belum diketahui).

## Kode visual
- Satu titik per tahun (55 titik). Warna = **perubahan dari tahun sebelumnya** (ramp RdBu, pusat 0, rentang ±2
  tahun): naik biasa biru pucat, melambat hampir putih, jatuh merah, pulih biru tua. Titik 1970 tinta (belum ada
  pembanding). Subjudul menjelaskan kodenya.
- Plot tinggi untuk portrait: 0,165 × 0,21 m. Gambaran utuh = lebar bingkai 0,205 m (plot ±85 % lebar).
- Judul serif tebal 0,019 m (±5 % tinggi bingkai utuh), angka tik mono abu 0,006, catatan tangan 0,0078–0,0105.

## Jurus khas
Satu tanda = satu fakta (pembuka); pensil berganti merah saat bencana; kurung "+18 tahun" pada gambaran utuh;
**kamera rendah** menyapu kertas (jurus Blender: deret menjadi jalan, DOF nyata) pada "bisa jatuh"; penutup
**sel kosong** "2025 ?".

## Shot
| Waktu | Framing | Gerak | Alasan |
|---|---|---|---|
| 0–5 | sangat dekat titik 1970 (lebar 0,042) | pelan melebar mengikuti catatan | satu kehidupan dulu, baru polanya |
| 5–8 | gambaran utuh | tarik, judul dicetak, tahan 1,3 dtk | satuan dan judul datang bersama sumbu |
| 8–12 | ikut pensil, terbaru di 60 % lebar | geser + sedikit mundur saat titik merapat | kemajuan; percepatan |
| 13–17 | dorong cepat ke 2004 | punch-in | kejutan, garis patah |
| 17–22 | ikut pensil sampai 2019 | geser | bangkit |
| 22–28 | (hening) lalu dorong cepat ke 2020–21 | punch-in, tahan catatan | titik balik |
| 28–34 | dekat 2024, lalu utuh | tarik | skala: +18 tahun |
| 35–38 | kamera rendah menyusuri garis, DOF | menukik dan berputar | "bisa jatuh": lembah-lembah garis terasa |
| 38–akhir | sel kosong 2025 | naik, dorong pelan | masa depan belum tertulis |

## Suara
- suasana ruang; plonk bernada untuk SETIAP titik (nada = nilai, pentatonik), makin rapat saat tahun dipercepat;
  titik penting lebih keras; gores untuk tulisan tangan
- hening sebelum s05 (pandemi); musik edukasi-ringan −13 dB (nada data adalah musiknya)
