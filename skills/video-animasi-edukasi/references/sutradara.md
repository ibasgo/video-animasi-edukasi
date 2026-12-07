# Panduan penyutradaraan

Baca sebelum menulis `adegan.py`. Spesifikasi tiap gaya ada di `references/gaya/<gaya>.md`.

Prinsip dan urutan kerja ini disarikan dari praktik pembuatan video penjelasan, sebagian diilhami panduan lemo-opuscar
(github.com/lemomo-ai/lemo-opuscar, dokumen CC BY-NC 4.0). Teks mereka tidak disalin: yang diambil hanya idenya,
lalu ditulis ulang dan disesuaikan untuk Blender dan Shorts berbahasa Indonesia.

## 1. Rancangan dulu (`rancangan.md`), baru adegan

Tulis berkas pendek ini di folder proyek setelah naskah disetujui dan sebelum adegan:

1. **Tiga struktur calon** (2–3 baris masing-masing), lalu pilihan dan alasannya. Contoh struktur:
   - satu perjalanan;
   - sebelum-sesudah;
   - hitung mundur;
   - daftar yang berbalik di akhir;
   - kasus detektif;
   - satu benda diperbesar bertahap.

   Ide pertama yang muncul untuk sebuah gaya biasanya klise gaya itu.
2. **Satu kalimat inti**, lalu awal → titik balik → akhir.
3. **Jurus khas** (lihat bagian 8 di `gaya/<gaya>.md`): satu momen yang hanya bisa dibuat gaya ini. Letakkan di
   puncak emosi, bukan di pembuka.
4. **Daftar shot**: framing (jauh/sedang/dekat/sisipan), gerak kamera, durasi, dan **alasan** shot itu.
5. **Ketukan per detik**: apa yang berubah di layar kira-kira tiap 1 detik, menempel ke kata di narasi.
6. **Tabel suara** per bagian: suasana, efek utama, keadaan musik (penuh/turun/hening).

Jangan mengulang contoh. Bandingkan rancangan dengan `assets/contoh-<gaya>/` pada enam hal: struktur, pembuka,
shot khas, jalur kamera, bentuk musik, dan penutup. Minimal empat harus berbeda.

## 2. Cerita

- **Satu subjek, satu tujuan, satu titik balik.** Akhir berbeda dari awal.
- **Kait dalam 3 detik pertama.** Tidak ada logo atau judul pelan di awal; logo hanya di kartu penutup.
- **Penutup menggema:** kembali ke gambar pembuka, ungkap skala, atau ulangi aksi yang kini benar.
- **Buang tambahan.** Satu lelucon yang terbaca di layar ponsel lebih baik daripada tiga yang tidak. Ketukan yang
  perlu dijelaskan sebaiknya dihapus.

## 3. Ritme dan waktu baca

- **Variasikan kecepatan**: cepat-lambat bergantian, satu percepatan atau perlambatan yang jelas, dan satu napas
  (tahan atau luncuran panjang). Video yang lajunya rata terasa mati.
- Satu aksi = satu bunyi = satu ketukan, tetapi jangan memotong di setiap ketukan. Beri waktu melihat.
- **Waktu baca minimum:**
  - teks narasi tampil ≥ max(1,8 dtk, durasi ucapan + 0,6 dtk);
  - label ≥ max(1,5 dtk, jumlah huruf ÷ 15 + 1,5 dtk), dihitung sejak label utuh di layar
    (`sn.label_layar` mencetak PERINGATAN bila kurang);
  - kartu judul ≥ 4 dtk.
- Cepat itu boleh, asal caranya dengan mengurangi kata per layar, bukan memotong sebelum penonton selesai membaca.

## 4. Kamera

- Minimal **empat jenis gerak** berbeda (dorong, tarik, geser, naik/turun, putar, fokus pindah) dan perubahan framing
  yang nyata.
- **Satu shot khas** yang diingat: luncuran tanpa potongan, pengungkapan skala, atau transisi dari medium gaya itu
  sendiri.
- **Transisi dibuat dari mediumnya:** halaman bergulir (komik), garis pindai (termal), bongkar-rakit (isometrik),
  luncuran ke set berikutnya (sinema). Hindari pudar standar.
- Di momen kunci, subjek mengisi ≥ 1/3 tinggi bingkai, dan teks tidak menutupi subjek.
- Label yang harus terbaca menempel ke layar (`sn.label_layar`), bukan melayang di dunia 3D.

## 5. Suara adalah separuh video

- **Setiap aksi yang terlihat punya bunyi** yang sesuai bahannya: kertas, kayu, logam, tinta, dan kaca berbunyi
  berbeda. `bunyi.py` mengurus yang otomatis; tambahkan `sn.bunyi(t, jenis)` untuk aksi penting yang belum berbunyi.
- **Tiga lapisan**: suasana (otomatis per gaya), efek (aksi), dan musik. Musik turun saat narasi.
- **Hening**: minimal satu jeda sunyi sebelum titik balik. Bawaannya sebelum shot terakhir; tambah lewat
  `"hening": ["s04"]`. Bunyi pertama sesudah hening harus salah satu bunyi terpenting.
- **Suara sebagai transisi**: bunyi adegan berikut masuk sedikit lebih awal (J-cut), atau bunyi adegan lama
  menyeberang potongan (L-cut).
- Musik memakai warna instrumen gaya itu (lihat bagian 7 di `gaya/<gaya>.md`), bukan "piano dan string" generik.

## 6. Gerak

- **Antisipasi, aksi, lanjutan** pada setiap gerak bermakna: mundur sedikit sebelum melompat, lalu memantul saat
  mendarat.
- Tidak ada yang membeku. `hidupkan` memberi goyang mikro, tetapi tetap butuh satu ketukan baru tiap ±1 detik.
- Benda yang dibuat tetapi tidak dianimasikan **terlihat sepanjang video**. Jangan membuat duplikat cadangan di posisi
  yang sama: tumpang tindih menimbulkan kedip (z-fighting).

## 7. Kegagalan yang paling sering

- Subjek terlalu kecil, terlalu jauh, atau menempel ke tepi bingkai/panel.
- Terlalu gelap, atau warna di atas warna serupa (merah di atas merah, hitam di atas gelap).
- Teks menutupi subjek, atau terpotong tepi panel.
- Lelucon atau kejadian terlalu cepat untuk dipahami.
- Frame kosong atau hitam di transisi (termasuk menjelang kartu penutup).
- Kamera berhenti di setiap kunci sehingga gerak terasa "jalan-berhenti".

## 8. Sebelum diserahkan

- **Lembar cek**: 9–12 momen, termasuk satu tepat sebelum dan sesudah setiap potongan, serta saat kartu penutup.
- **Pita gerak** untuk satu-dua aksi penting: render klip pendek beresolusi 25%, lalu ambil frame tiap 0,2 detik.
- **Satu putaran perbaikan**: perbaiki semua temuan sekaligus, lalu cek sekali lagi. Catatan pengguna sesudahnya
  dihitung sebagai putaran baru, dan yang diubah hanya yang diminta.
- Kekerasan suara −15 LUFS (oleh `bunyi.py`), dan setiap baris tabel suara benar-benar ada di campuran.

## 9. Hak cipta

- Referensi hanya untuk mempelajari tata bahasa visual.
- Jangan menyalin tokoh, tata letak, huruf, musik, atau frame dari video atau gaya acuan.
- Jangan menyebut nama acuan di dalam video.
- Gambar, data, atau rekaman pihak ketiga hanya dipakai bila lisensinya jelas, dan sumbernya dicatat di deskripsi
  unggahan.
