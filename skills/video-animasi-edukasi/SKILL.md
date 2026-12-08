---
name: video-animasi-edukasi
description: Membuat video penjelasan dan animasi edukasi berbahasa Indonesia. Gunakan untuk riset dan naskah video, storyboard, narasi TTS, motion graphics 2D, diorama 3D, visualisasi data, Shorts/Reels 9:16, atau proyek Blender 16:9 yang siap dirender.
---

# Video Animasi Edukasi

Buat satu proyek Blender yang menjelaskan satu gagasan kepada audiens tertentu. Hasil utama adalah `scene.blend` beserta audio, aset terkait, dan `subtitle.srt`. Kerjakan sampai pemeriksaan gambar diam. Render video penuh hanya jika diminta.

`SK` adalah folder skill ini. `PROYEK` adalah folder proyek, biasanya `video/<slug>` di folder kerja. Untuk proyek yang sudah ada, baca naskah, timing, adegan, dan hasil pemeriksaan sebelum mengubahnya. Pertahankan bagian yang sudah disetujui dan jalankan ulang tahap yang terdampak.

## 1. Tetapkan arah dan gaya

Tentukan audiens, pertanyaan yang terjawab, platform, orientasi, target durasi, dan materi yang tersedia. Jika pengguna belum memberi ukuran, gunakan 1080 × 1920 untuk Shorts/Reels dan 1920 × 1080 untuk video mendatar. Untuk Shorts, 45–50 detik adalah titik awal. Sesuaikan setelah mendengar narasi, karena jeda dan pengucapan memengaruhi durasi.

Gunakan gaya yang diminta. Jika bebas memilih, pilih dari tujuan: grafik untuk membaca data, bongkar-rakit untuk menjelaskan bagian atau mekanisme, diorama untuk mengikuti kejadian dalam ruang. Gunakan sinema sebagai pilihan awal Shorts umum. Saat dua gaya memberi hasil yang berbeda secara berarti, jelaskan perbedaannya bersama draf naskah.

| Nilai `gaya` | Jika penonton perlu… | Spesifikasi dan contoh |
|---|---|---|
| `sinema` | mengikuti cerita lewat satu set diorama 3D | [Sinema](references/gaya/sinema.md) · [Contoh](assets/contoh-sinema/adegan.py) |
| `isometrik` | melihat bagian, aliran, atau cara kerja mekanisme | [Isometrik](references/gaya/isometrik.md) · [Contoh](assets/contoh-isometrik/adegan.py) |
| `datar` | mengikuti konsep dengan bentuk, diagram, dan teks 2D | [Datar](references/gaya/datar.md) · [Contoh](assets/contoh/adegan.py) |
| `dataviz` | memahami tren, perbandingan, dan satuan | [Dataviz](references/gaya/dataviz.md) · [Contoh](assets/contoh-dataviz/adegan.py) |
| `dossier` | menelusuri bukti, kronologi, dan ketidakpastian | [Dossier](references/gaya/dossier.md) · [Contoh](assets/contoh-dossier/adegan.py) |
| `komik` | mengikuti adegan panel dengan aksi yang jelas | [Komik-noir](references/gaya/komik-noir.md) · [Contoh](assets/contoh-komik/adegan.py) |
| `termal` | membaca pola atau gradien suhu | [Termal](references/gaya/termal.md) |

[Data fisik](references/gaya/data-fisik.md) adalah variasi untuk membandingkan besaran melalui benda 3D. Gunakan nilai `gaya` yang ditentukan dalam resepnya. Untuk variasi lain, lihat [katalog gaya](references/katalog-gaya.md) dan [peta referensi lemo-opuscar](references/katalog-lemo.md). Ambil prinsip visual seperti bagaimana sebuah medium menunjukkan perubahan. Rancang sendiri tata letak, adegan, gerak, teks, dan bunyinya. Spesifikasi dan contoh dalam repo cukup untuk mulai bekerja jika gambar referensi lokal tidak tersedia.

## 2. Riset dan setujui naskah

Simpan klaim penting dalam `fakta.md` dengan nomor shot, sumber, tanggal, satuan, dan konteks yang memengaruhi interpretasi. Utamakan sumber primer. Untuk data, catat penyebut, lokasi, periode, dan batas perbandingan. Tandai ilustrasi dan skenario dengan jelas saat tampil di layar.

Buat pembuka yang dapat dipahami dalam tiga detik pertama, lalu gunakan satu ide visual per shot. Susun `naskah.json` dengan `gaya` eksplisit, ID shot unik, `narasi` untuk teks, dan `ucapan` jika angka atau singkatan perlu dieja. Sertakan draf narasi, arah visual, dan sumber utama saat meminta persetujuan. Ikuti [panduan naskah](references/naskah.md) dan [konfigurasi proyek](references/produksi.md). Jika pengguna sudah memberi naskah final dan meminta pembuatan, gunakan versi tersebut.

```sh
python3 "$SK/scripts/validasi.py" "$PROYEK" --tahap naskah
```

## 3. Buat suara dan rancang adegan

```sh
python3 "$SK/scripts/tts.py" "$PROYEK"
```

Edge TTS adalah pilihan awal tanpa kunci. Gunakan Gemini atau ElevenLabs jika pengguna memilih layanan itu dan aksesnya tersedia. Gunakan audio pengguna jika sudah tersedia bersama timing yang sesuai, atau berhenti pada tahap yang dapat dikerjakan jika sintesis terhalang. Jangan mengklaim narasi siap berdasarkan audio uji. Dengarkan pelafalan kata penting, periksa jeda, dan tinjau `timing.json`, `subtitle.srt`, serta `audio/narasi.wav`. Baca [konfigurasi suara dan musik](references/produksi.md#suara-musik-dan-merek).

Jika karakter narator memengaruhi hasil, bandingkan dua sampel pendek berisi teks yang sama sebelum menyintesis seluruh naskah. Ukuran loudness dan timing membantu menemukan bagian untuk diperiksa. Gunakan [panduan uji suara](references/suara-qa.md) untuk memisahkan pengukuran dari penilaian pengucapan.

Tulis `rancangan.md` sebelum menyelesaikan adegan. Pilih struktur cerita, perubahan visual di titik balik, dan satu gerak yang lahir dari medium. Pakai tabel ketukan yang menunjuk ID shot serta kata atau detik **dari audio aktual**. Catat framing, kamera, aksi, keterbacaan teks, dan bunyi penting. Untuk proyek kompleks, buktikan lebih dulu tampilan pembuka, penjelasan inti, dan puncak dengan gambar yang benar-benar dirender dari Blender. Ikuti [panduan penyutradaraan](references/sutradara.md).

- Untuk 2D, gunakan `mk`. Untuk 3D, gunakan `sn`. `dataviz` juga menyediakan `dv`, dan `dossier` menyediakan `ds`. Pelajari [API](references/api.md) dan salin pola teknis dari contoh gaya, lalu tulis adegan baru untuk proyek.
- Gunakan `film.shot('s01')`. `sh.word('kata', ke=2)` memilih kemunculan kata kedua dan `sh.at(0.4)` menjadwalkan gerak 0,4 detik dari awal shot. Periksa log kata yang gagal cocok dan gunakan `ucapan` aktual saat mencari kata yang dieja.
- Rancang gerak yang menjelaskan perubahan. Tahan gambar cukup lama untuk dibaca, beri legenda jika warna punya arti, dan pisahkan label dari subjek. Tinjau ulang cue berbasis detik setelah narasi berubah.
- Untuk Dataviz, mulai dengan satu angka yang bermakna. Gunakan perubahan grafik untuk menjawab pertanyaan awal dan tempatkan perbandingan terpenting sebagai momen fokus. Untuk grafik yang dibaca sebagai satu kesatuan, tentukan batas konten bersama label, lalu bingkai dengan `dv.kamera_muat`. [Rancangan dan kamera Dataviz](references/gaya/dataviz.md)
- Untuk versi portrait dan landscape, pertahankan sumber adegan yang sama dan gunakan `film.H > film.W` untuk menyesuaikan komposisi. Periksa hasil keduanya.

## 4. Bangun dan periksa

Gunakan Blender 5.x. `BL` adalah path ke program Blender. Lihat [cara menjalankan di Linux dan dengan modul bpy](references/produksi.md#blender-dan-preview).

```sh
python3 "$SK/scripts/validasi.py" "$PROYEK" --tahap build
# Ganti waktu contoh dengan cue aktual dari rancangan.md dan timing.json.
CEK=1.2,4.5,9.0
"$BL" -b --factory-startup --python-exit-code 1 --python "$SK/scripts/build.py" -- "$PROYEK" --cek "$CEK"
python3 "$SK/scripts/validasi.py" "$PROYEK" --tahap hasil --cek "$CEK"
```

Buka gambar dalam `cek/`. Pilih pembuka, dua sisi potongan penting, kemunculan label, keadaan akhir gerak, dan penutup. Pada video vertikal, periksa hasil pada lebar sekitar 360 piksel untuk melihat apakah angka, satuan, dan hubungan antarelemen terbaca. Untuk gerak yang sulit diperiksa dari gambar diam, render satu potongan pendek yang mencakup sebelum dan sesudah titik balik dengan `render.py -- draf --detik AWAL AKHIR`. Tonton potongan itu bersama audionya jika tersedia. Catat temuan per detik, perbaiki adegan, dan cek ulang rentang yang terdampak. [Cara meninjau potongan dan MP4](references/produksi.md#uji-gerak-dan-mp4)

## 5. Serahkan proyek

- Sertakan `scene.blend`, `audio/`, `subtitle.srt`, aset yang dirujuk (misalnya `font/` dan `panel/`), naskah, dan rancangan. Simpan direktori proyek sebagai satu kesatuan agar jalur relatif tetap bekerja.
- Catat sumber, kredit, dan batas penggunaan untuk aset, data, musik, dan suara dalam `kredit.md`. Buat judul, caption, alt text, atau sampul ketika diminta untuk kebutuhan unggahan.
- Jelaskan cara membuka `scene.blend`. Untuk gaya 3D, pilih scene `Final` sebelum **Render → Render Animation**. Untuk 2D, gunakan scene aktif. Beri tahu kualitas yang dipakai saat cek dan apa saja yang benar-benar diperiksa.
- Untuk video yang sudah dirender, gunakan `scripts/periksa.py` bila perlu membuat lembar kontak atau menempel subtitle. Lihat [panduan produksi](references/produksi.md#serah-terima).
