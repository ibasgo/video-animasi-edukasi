# Panduan penyutradaraan

Baca bersama spesifikasi gaya di [katalog gaya](katalog-gaya.md). Pemisahan antara konsep video, spesifikasi gaya,
dan uji gambar mengambil inspirasi dari [panduan penyutradaraan lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/DIRECTOR.md)
(CC BY-NC 4.0). Terapkan prinsipnya dengan desain, aset, dan adegan Blender orisinal.

## 1. Ringkas brief sebelum merancang

- Tulis satu kalimat tentang apa yang perlu dipahami penonton setelah menonton. Catat audiens, durasi, rasio,
  platform, nada, dan materi yang sudah diberikan. Pakai keputusan pengguna dan default skill untuk melengkapi brief.
- Pilih acuan dengan fungsi yang jelas, misalnya satu contoh untuk framing dan satu untuk ritme. Catat hal yang
  ingin dipelajari, seperti bagaimana lapisan terungkap atau seberapa lama label terbaca. Spesifikasi dan contoh
  bawaan cukup ketika acuan luar sulit diakses. Gunakan [panduan naskah](naskah.md) untuk bukti fakta dan kredit aset.
- Padukan ketentuan yang perlu dikonfirmasi dengan pembahasan naskah. Jika pengguna secara khusus meminta
  storyboard untuk ditinjau, tampilkan rancangan dan beberapa gambar uji pada tahap yang disepakati.

## 2. Rancang cerita dan shot

Tulis `rancangan.md` setelah naskah disetujui. Sesuaikan panjangnya dengan jumlah shot dan kerumitan animasi.

1. **Kalimat inti dan struktur.** Tulis bagaimana keadaan berubah dari awal melalui titik balik hingga akhir.
   Jika pilihan struktur belum jelas, bandingkan hingga tiga opsi singkat, seperti perjalanan, sebelum-sesudah,
   kasus detektif, atau satu benda diperbesar bertahap.
2. **Pembuka dan penutup.** Mulai dengan pertanyaan, konflik, atau aksi yang terbaca dalam 1–3 detik. Tuntaskan
   dengan kembali ke pembuka, mengungkap skala, atau mengulangi aksi yang kini dipahami. Jika ada logo pembuka,
   pastikan tidak mengambil waktu dari aksi pertama.
3. **Satu momen khas.** Gunakan kekuatan medium gaya itu untuk menjelaskan titik balik. Lihat bagian “Jurus khas”
   pada spesifikasi gaya untuk ide. Contohnya kamera masuk ke ruang antarlapisan setelah bagian terangkat.
4. **Urutan shot.** Untuk tiap ID dari `naskah.json`, tulis ide visual, sudut dan ukuran gambar, perubahan
   terpenting, alasan kamera bergerak, serta perkiraan panjang. Jelaskan hubungan gambar dengan narasi dan
   rencanakan suara yang memperjelas aksi.

Bandingkan rancangan dengan contoh gaya pada struktur, pembuka, momen khas, jalur kamera, bentuk musik, dan penutup.
Ubah bagian yang terasa sebagai pengulangan contoh. Keputusan tiap shot harus sesuai dengan materi video ini.

### Contoh tabel storyboard

| Shot | Fungsi dan gambar | Aksi serta kamera | Suara dan ruang teks |
|---|---|---|---|
| `s01` | Tetapkan perbedaan antara dua lapisan | Bingkai sedang menahan dua lapisan rapat. Bagian atas mulai terangkat. | Satu gesekan kertas saat lapisan bergerak. Sisakan sisi kiri untuk label. |
| `s02` | Perlihatkan apa yang tertahan di celah | Kamera mendekat ke celah dan menahan posisi sampai perbandingan terbaca. | Musik turun saat narasi menjelaskan perbedaan. Label sejajar dengan bagian yang ditunjuk. |

## 3. Buktikan tampilan dengan gambar jangkar

Saat membuat adegan baru, susun geometri inti dan pengaturan gambar dari kode produksi. Uji pembuka, momen
penjelasan terpadat atau pengungkapan utama, dan penutup jika penutup punya tata letak berbeda. Dua atau tiga
frame biasanya cukup untuk menemukan masalah besar sebelum memoles semua shot. Pakai rasio akhir dan periksa
hasil pada ukuran ponsel untuk video vertikal. Uji teks terhadap latar, keterbacaan subjek, margin antarmuka
platform, bayangan, dan material. Untuk perubahan kecil, cukup uji ulang frame yang terdampak.

Gunakan frame awal ini sebagai storyboard visual jika pengguna memintanya. Setiap gambar menjelaskan fungsi shot
serta hal yang akan berubah. Jika uji menunjukkan masalah komposisi, benahi kamera atau ruang teks sebelum
menyelesaikan animasi.

Pada pembuka, periksa satu frame awal dan satu frame dalam tiga detik pertama. Tanyakan informasi apa yang sudah
terbaca. Pada pengungkapan utama, periksa fase sebelum, saat, dan sesudah perubahan. Jika perhatian berpindah
ke label atau latar yang kurang penting, kurangi elemen saat itu dan tahan gambar bukti lebih lama.

## 4. Hubungkan suara dan visual lewat tabel cue

Setelah `tts.py` menghasilkan `timing.json`, ubah waktu perkiraan menjadi rentang nyata. Catat kata pemicu, aksi,
efek, musik, atau hening pada ketukan yang perlu dirancang. Ketukan bisa berupa perubahan fokus atau detail yang
terungkap. Satu aksi tidak perlu mendapat potongan kamera jika masih terbaca dalam bingkai yang sama.

| Shot | Patokan di kode | Aksi atau teks | Bunyi |
|---|---|---|---|
| `s01` | `sh.word("lapisan")` | Bagian atas mulai terangkat ketika “lapisan” diucapkan. | Gesekan singkat mengikuti kontak. |
| `s02` | `sh.word("menahan", akhir=True)` | Sorot bagian penyaring setelah kata selesai. | Turunkan musik selama keterangan. |
| `s02` | `sh.at(-0.25)` | Tahan subjek pada akhir shot sebelum transisi. | Biarkan ekor efek mereda. |

- `sh.word()` mencari awalan kata dalam `timing.json`; pilih token dari ucapan aktual. Gunakan `ke=2` untuk
  kemunculan kedua atau `akhir=True` untuk akhir kata. Kata yang tidak ditemukan memicu peringatan dan jatuh ke
  awal audio shot. Perbaiki ejaan, pilih jangkar tepercaya, atau gunakan `sh.at()` untuk aksi yang waktunya
  ditentukan oleh shot.
- Angka yang dieja dalam `ucapan` mungkin berbeda dari `narasi`. Cek pengucapan kata kunci, angka, nama, dan
  singkatan sambil mendengarkan. Jika mesin memperkirakan waktu per kata, cek ketukan utama dengan WAV. Setelah
  narasi berubah, perbarui tabel cue dan periksa ulang potongan atau aksi yang memakai detik tetap.
- Bedakan gerak berirama narasi dari gerak yang mengikuti musik. Kunci gerak ke ketukan musik hanya ketika
  pengaruhnya memang terdengar. Pada peralihan penting, coba bunyi shot berikut masuk lebih awal atau teruskan
  bunyi shot lama melewati potongan jika membantu hubungan antargambar.

## 5. Ritme dan waktu baca

- Variasikan percepatan, penahanan, dan luncuran. Gunakan perubahan fokus, pengungkapan detail, atau gerak kecil
  untuk menjaga perhatian. Pembacaan label, perbandingan grafik, dan perubahan penting perlu waktu lihat.
- Gunakan sasaran baca sebagai panduan. Uji pada frame nyata karena panjang kata, ukuran huruf, dan kontras
  memengaruhi keterbacaan. Untuk label, mulai dari sekitar `jumlah huruf / 15 + 1,5` detik setelah tampil utuh
  (`sn.label_layar` memberi peringatan bila terlalu singkat). Untuk kartu judul yang panjang, sediakan sekitar
  empat detik. Ringkas teks atau perpanjang tahanan jika pembaca tidak sempat menangkap isi.
- Kapsi kata demi kata harus terbaca sebagai satuan makna dan mengikuti narasi. Untuk teks penjelas yang berdiri
  sendiri, pertahankan sampai maksudnya terbaca. Utamakan kontras, ruang kosong, dan ukuran yang sesuai platform.

## 6. Kamera dan gerak

- Gunakan framing untuk menjawab pertanyaan penonton pada tiap shot. Di momen kunci, cek apakah subjek mengisi
  ruang yang cukup (sekitar sepertiga tinggi bingkai sebagai patokan) dan tetap jelas saat teks muncul.
- Variasikan dorong, tarik, geser, naik-turun, putar, atau pindah fokus bila membantu cerita. Gunakan bingkai
  tetap untuk perbandingan visual dan penahanan yang penting.
- Gunakan transisi yang berasal dari materi adegan bila cocok, seperti halaman bergulir untuk komik, garis
  pindai untuk termal, dan gerak antarlapisan untuk isometrik. Sisakan waktu melihat isi sebelum kamera berubah.
- Beri antisipasi, aksi, dan lanjutan pada gerak penting. Goyangan mikro dapat menghidupkan objek, tetapi
  fokus utama harus tetap jelas. Susun rentang visibilitas objek dan beri jarak antarlapisan untuk menghindari
  kedip dari permukaan berimpit.

## 7. Suara

- Tetapkan fungsi setiap lapisan yang dipakai. Narasi membawa penjelasan, suasana memberi tempat, efek
  memperjelas kontak atau perubahan, dan musik membentuk ritme. Sisakan ruang untuk kata kunci dan napas.
- Sesuaikan karakter efek dengan bahan dan aksi. Mixer membuat efek otomatis pada kejadian tertentu.
  Gunakan `sn.bunyi(t, jenis)` untuk aksen penting yang perlu cue tersendiri, lalu cek hasil pada
  `audio/efek.json` jika mixer menulisnya. Hindari efek ganda pada cue yang sama.
- Saat ingin memberi jeda sebelum titik balik, atur `"hening": ["s04"]` untuk meredam musik dan suasana
  sebelum shot itu. Kode biasanya memilih jeda sebelum shot terakhir jika ada lebih dari dua shot. Cek apakah
  jeda benar-benar terdengar dan apakah efek penting yang menyusul tepat waktu.
- Pilih musik sesuai brief dan izin penggunaan. Musik turun saat narasi dalam mixer. Dengarkan campuran
  aktual karena angka level saja tidak bisa membuktikan kata mudah dipahami.

## 8. Sebelum diserahkan

1. **Periksa log dan artefak.** Buka hasil build terbaru. Pastikan `scene.blend` membuka adegan yang dimaksud,
   `timing.json` dan `subtitle.srt` sesuai narasi, serta PNG referensi, font, audio, dan dependensi relatif
   tersedia. Selidiki peringatan cue, label, jalur aset, dan kegagalan mixer.
2. **Periksa gambar.** Buat lembar cek dari frame build terbaru. Utamakan pembuka, shot terpadat, titik balik,
   sebelum dan sesudah potongan yang berisiko, serta penutup. Enam sampai dua belas frame setengah resolusi
   cukup untuk kebanyakan proyek. Cari bingkai kosong, bagian terpotong, kontras rendah, atau teks di atas subjek.
3. **Periksa gerak.** Gunakan [potongan draf](produksi.md#uji-gerak-dan-mp4) bila satu gambar diam tidak bisa
   menunjukkan masalah pada transisi, interpolasi kamera, atau aksi mengikuti suara. Tonton sekali tanpa
   suara untuk memeriksa fokus dan keterbacaan. Tonton dengan suara untuk memeriksa cue dan jeda.
   Simpan render video penuh untuk permintaan eksplisit.
4. **Periksa suara.** Dengarkan audio campuran atau WAV narasi yang dipakai. Cocokkan kata kunci dengan cue
   dan cek suara tidak pecah, jeda, level musik saat bicara, serta kesesuaian SRT. Mixer menargetkan `-15 LUFS`
   secara bawaannya saat campuran dibuat. Periksa level aktual bila target menjadi bagian dari brief.
5. **Perbaiki dan cek ulang.** Catat rentang waktu, gejala, perubahan yang dibuat, dan hasil cek ulang
   untuk temuan yang mengubah pemahaman atau pengalaman penonton. Bedakan pemeriksaan artefak yang lulus
   dari penilaian gambar dan suara. Sebutkan bagian yang masih perlu diuji saat penyerahan.

Catat sumber fakta dan data, izin penggunaan musik, gambar, atau rekaman, serta materi yang perlu diberi kredit.
Gunakan [panduan naskah dan sumber](naskah.md) agar informasi ini ikut tersaji dalam keterangan unggahan.
