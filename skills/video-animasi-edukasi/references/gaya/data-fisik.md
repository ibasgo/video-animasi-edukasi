# Data fisik di Blender

Balok, keping, atau benda seukuran membentuk ukuran yang bisa dibandingkan di atas meja. Gaya ini cocok saat pertanyaan utama penonton ialah “seberapa besar selisihnya?” atau “berapa banyak yang berubah ketika pembandingnya sama?”.

Referensi konsep materialisasi data oleh Lemo-Opuscar. [Data Physicalization](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/styles/data-physical/STYLE.md)

## 1. Ukuran yang diwakili

Pilih ukuran yang dapat dijelaskan dengan satu kalimat. Untuk hitungan atau angka yang dinormalkan, nyatakan arti satu keping dan, bila ada, penyebutnya. Gunakan garis nol dan skala yang sama untuk kategori sejenis. Untuk tiga kategori dengan satuan berbeda, tampilkan dampaknya dalam adegan terpisah dengan satuan masing-masing.

## 2. Bahan dan render

Keping berukuran identik dari kayu, tanah liat, atau logam matte membuat tepi tiap satuan terlihat. Gunakan alas berwarna tenang dengan bayangan pendek. Beri bevel kecil pada setiap keping agar batasnya terbaca pada layar ponsel. Semua tumpukan dimulai pada bidang nol yang sama.

## 3. Warna

Gunakan satu bahan dasar untuk kategori yang membandingkan ukuran serupa. Satu aksen boleh menandai nilai acuan atau kategori yang dibahas. Ulangi nama kategori dengan teks agar penonton juga dapat membacanya pada gambar monokrom. Beri batas putus-putus dan label eksplisit pada nilai target atau perkiraan.

## 4. Huruf dan teks

Tampilkan judul satuan di area tetap, misalnya “Orang per 100 pengunjung”. Letakkan angka persis di dekat tumpukan dan nama kelompok di pangkalnya. Gunakan label singkat untuk kode visual, misalnya “1 keping = 8 orang”.

Untuk 9:16, mulai dengan dua hingga tiga kelompok dalam satu bingkai. Sisakan ruang bagi kapsi, lalu periksa keterbacaan unit, angka, dan nama kategori pada gambar 540 × 960. Periksa kembali dengan lapisan antarmuka platform tujuan jika tersedia.

## 5. Gerak yang menjelaskan

Biarkan benda bertambah atau berkurang sesuai data. Setelah mendarat, tiap keping menetap pada ukuran aslinya. Sorot nilai dengan perubahan cahaya, penunjuk, atau suara yang halus. Tahan komposisi akhir cukup lama untuk membaca label dan menyelesaikan perbandingan.

## 6. Kamera

Gunakan sudut miring untuk memperkenalkan objek, kemudian kembali ke sudut ortografis sejajar skala untuk membaca tinggi. Pertahankan skala kamera saat membandingkan kelompok. Jika perlu memindahkan kamera lebih jauh untuk mengungkapkan kumpulan baru, tampilkan kedua kelompok sekaligus lagi dengan sumbu yang tampak penuh.

## 7. Suara

Pilih bunyi sesuai permukaan, misalnya ketukan kayu saat satu tumpukan selesai terbentuk. Beri jeda ketika penonton perlu membaca selisih, dan atur musik supaya angka dan satuan tetap jelas.

## 8. Jurus khas

- **Satu skala, dua tinggi.** Garis penunjuk menyambungkan dua ketinggian dan menampilkan selisih aktual. Bisa untuk perbandingan waktu antre, konsumsi air, atau jarak tempuh.
- **Satuan yang bisa dihitung.** Perkenalkan arti satu keping, lalu tambahkan keping sampai muncul nilai penuh. Bisa untuk koleksi perpustakaan, pengunjung acara, atau kapasitas tempat duduk.
- **Target yang belum tercapai.** Tampilkan ketinggian target sebagai tanda pada rel skala. Bisa untuk pengumpulan sampah, penghematan air, atau peminjaman buku.

## 9. Ketepatan data

- Simpan nilai, periode, satuan, penyebut, sumber, dan lisensi dalam berkas data proyek. Beri label terbaca pada simulasi atau angka ilustrasi. Data yang belum diketahui memerlukan keterangan tersendiri.
- Pertahankan luas alas jika tinggi menunjukkan nilai. Jika nilai perlu dibulatkan ke keping terdekat, beri keterangan pembulatan dan tulis angka aslinya. Gunakan balok dengan tinggi kontinu ketika ketelitian antarpecahan penting.
- Pertahankan urutan dan kategori data antara narasi, tampilan, dan catatan sumber. Untuk klaim berbasis survei, jelaskan populasi dan periode serta ketidakpastiannya bila memengaruhi perbandingan.

## 10. Mesin dan contoh

Gunakan `"gaya": "sinema"` untuk resep ini. Mode tersebut membuat scene `Diorama` dan `Final`, sehingga masih dapat memakai sound strip dan kapsi biasa. Gunakan `sn.kotak`, `sn.jatuh`, `sn.garis`, dan kamera ortografis. Matikan gerak hidup pada benda data dengan `"hidup": false`.

Contoh 9:16 memakai data ilustrasi pengunjung stasiun isi ulang. Salin isi [contoh-data-fisik](../../assets/contoh-data-fisik/) ke folder proyek baru yang dapat ditulis, lalu jalankan dari terminal yang telah menyiapkan Blender 5.x dan narasi.

```sh
python3 "$SK/scripts/tts.py" "$PROYEK"
blender -b --factory-startup --python-exit-code 1 --python "$SK/scripts/build.py" -- "$PROYEK" --cek 2,10.7,14.3
```

Sesuaikan waktu `--cek` dengan `timing.json` hasil narasi. Pilih gambar saat skala diperkenalkan, saat satu tumpukan selesai, dan setelah selisih diungkap.

## 11. Ruang variasi

Tampilkan satu perjalanan dari nol ke target, bandingkan kondisi awal dan hasil akhir, atau ungkap populasi di balik sebuah penyebut. Bentuk keping, palet, dan material dapat mengikuti topik. Pertahankan makna satu benda dan skala perbandingan selama satu adegan.
