# Grafik bercerita (dataviz) — spesifikasi gaya (`"gaya": "dataviz"`)

> Grafik dari data nyata digambar tanda demi tanda di kertas krem oleh pensil merah-biru 3D, dengan catatan
> tulisan tangan yang disematkan ke angka. Grafiknya sekaligus menjadi kamera, ritme, dan alur cerita.
> (Ide gaya diilhami "dataviz" lemo-opuscar, CC BY-NC; teks dan kode ditulis sendiri.)

## 1. Inti, dan yang bukan

- **Grafik adalah videonya.** Setiap tanda adalah angka nyata, dan setiap gerak adalah operasi grafik: tanda mendarat,
  sumbu tumbuh, garis melewati tahun, catatan disematkan. Yang boleh diubah hanya framing, angkanya tidak pernah.
- **Beri penonton angka yang dapat dibaca sejak pembuka.** Tampilkan satu tanda dengan nilai, label, dan konteks
  secukupnya dalam 1–3 detik. Tambahkan sumbu, kategori, atau legenda saat penonton mulai membutuhkannya.
- **Jadwalkan perubahan cara membaca data.** Untuk tiap bagian, tulis apa yang bisa disimpulkan penonton setelah
  perubahan gambar. Tahan bukti terpenting dalam bingkai stabil. Akhiri dengan jawaban yang masih terlihat,
  misalnya dua titik berlabel dan selisihnya di atas grafik yang sudah dibangun.
- **Data nyata, berlisensi terbuka, bisa ditelusuri.** Simpan di `data.json` proyek beserta sumber dan lisensinya
  (mis. API Bank Dunia, CC BY 4.0), dan tulis sumbernya di kertas.
- **Pilih grafik yang diminta datanya:**
  - perubahan waktu → garis;
  - membandingkan kategori → batang;
  - sebelum-sesudah → slope;
  - bagian dari keseluruhan → unit/waffle;
  - tempat → peta.
- Tiga lapisan menjadikannya cerita: **skala manusia** (catatan tangan), **pelaku** (pensil yang menggambar), dan
  **sonifikasi** (tiap tanda bernada; tren terdengar sebelum terbaca).

Bukan dasbor (satu ide sekali waktu), bukan presentasi dengan grafik, dan tidak pernah sekadar hiasan.

Untuk menjelaskan jumlah kasus dan insidens, pertahankan dua wilayah yang sama pada tiga bagian.
Tampilkan jumlah kasus, munculkan penyebut penduduk, lalu ungkap pembalikan pada skala kasus per 100.000.
Letakkan unit dekat angka dan tampilkan label ilustrasi jika datanya fiktif. Grafik harus bisa menjawab
pertanyaan awal ketika penonton memutar video tanpa suara.

Pada demo *A Hundred Summers*, lihat bagaimana satu titik dibaca pada pembuka, jeda sebelum puncak,
dan perubahan deret menjadi pita warna sekitar detik 37–38. Cari pengungkapan yang berasal dari cerita
dan data proyek sendiri. [Demo Dataviz lemo-opuscar](https://lemomo-ai.github.io/lemo-opuscar/styles/dataviz/)

## 2. Bahan dan render

- Kertas krem **sangat terang** (#f6f1e6) dengan serat halus dan kisi titik samar (jarak 5 mm), keduanya menempel
  ke posisi dunia (`bahan_kertas_dv`). Penutup tulisan tangan memakai bahan yang sama sehingga tak terlihat.
- **View transform Standard** (bukan AgX) dan cahaya dihitung agar kertas = matahari·cos/π + dunia ≈ 1,0: warna hex
  terender persis. AgX atau cahaya berlebih membuat krem menjadi kuning kusam atau abu-abu.
- Matahari hampir tegak (12°, sudut 1,5°) dan dunia terang: bayangan pensil pendek, tajam, dan pucat (±45 %).
  Yang terlihat kamera di cakrawala (kamera rendah) diberi warna kertas.
- Tinta gelap hangat untuk sumbu dan deret; abu hangat pucat untuk garis bantu. Tanda data diberi cincin tinta tipis
  supaya nilai pucat tetap terlihat di krem.
- Pensil merah-biru nyata (heksagonal, kayu diserut, ujung grafit berwarna), skala 0,62 (±11 cm), condong dari
  kanan bawah. Diameternya ≤ 10 % lebar bingkai terdekat; bayangannya menjauh saat terangkat.
- Lapisan z dipisah (`Z_GRID < Z_TINTA < Z_TANDA < Z_TEKS < Z_TUTUP`), sehingga tidak ada dua permukaan berimpit.
  Tanpa vinyet. DOF f/64 (tajam) pada kamera 2D; DOF nyata hanya pada `kamera_rendah`.

## 3. Logika warna

- Warna mengodekan **satu hal**: nilai, atau perubahan dari tahun sebelumnya. Ramp divergen (keluarga RdBu,
  11 warna) berpusat pada acuan yang bermakna (rata-rata periode acuan, atau 0 untuk perubahan), dengan rentang
  simetris (`warna_nilai(v, pusat, rentang, balik=)`). Tulis kodenya di subjudul ("biru naik, merah turun").
- Data yang terus naik tanpa pusat alami (harapan hidup, cakupan imunisasi) paling jujur diwarnai **perubahan
  tahunan**: kenaikan biasa biru pucat, perlambatan nyaris putih, jatuh merah, pemulihan biru tua.
- **Satu titik per tahun**, masing-masing dengan cincin tinta tipis (`Grafik.deret`). Kepadatan titik itulah yang
  membuat satu frame bercerita; garis polos tanpa titik terlihat seperti grafik kantor.
- **Jujur lebih penting dari dramatis**: nilai dekat acuan tetap pucat. Jangan meregangkan ramp agar perubahan
  terlihat lebih besar.
- Dua mata pensil punya arti: **biru = kenangan dan catatan manusia, merah = rekor dan peringatan**. Pergantian mata
  (`pensil_ganti`) menandai titik balik.

## 4. Huruf dan teks

- Keterangan narasi gaya `dataviz`: serif tinta langsung di kertas (pitanya sewarna kertas), kata kunci merah
  miring, di 20 % bawah.
- Judul grafik serif TEBAL dan BESAR di dunia (`dv.judul(..., sub=)`, ±5–6 % tinggi bingkai utuh), subjudul mono abu
  dua baris (apa yang diukur; kode warna). Subjudul harus pendek: bingkai dekat di kanan tidak boleh memotongnya.
- Ukuran untuk portrait (plot 0,165 m): angka tik 0,006 abu (#6e665c), catatan 0,0078–0,0105, judul 0,019.
- Catatan memakai tulisan tangan **per huruf** (`teks_tangan`: putaran ±1,7°, garis dasar ±2,5 %, ukuran ±3 %,
  baris miring −1,5°), biru atau merah, ditulis dari kiri ke kanan dengan pensil menari. Coretan kecil di ujungnya
  (`coret='ombak'/'hati'/'bintang'`). Garis penunjuk bergoyang dan berakhir dengan lingkaran **terbuka**.
- Waktu baca: keterangan ≥ max(1,8 dtk, ucapan + 0,6). Catatan bertahan sampai akhir (ia menjadi "ingatan" di kertas).

- **Zona aman Reels/Shorts**: kapsi duduk di 21–34 % dari bawah layar. Adegan tetap ditata seolah konten mengisi
  20–100 % bingkai. `dv.kamera()` memperbesar bingkai ×1,25 dan menurunkan pusatnya, sehingga konten jatuh di
  35–98,5 % layar (`SKALA_AMAN`, `GESER_AMAN`). `kamera_rendah` tidak dipetakan.
- Untuk komposisi 9:16 baru, cek pada lebar 360 px. Angka inti, label pembanding, dan unit harus terbaca tanpa
  memperbesar gambar. Simpan ruang untuk ikon Reels di sisi kanan, judul di atas, serta kapsi di bawah grafik.
  Jika kapsi menutup pensil atau catatan, ubah lintasannya atau keluarkan benda itu setelah selesai bekerja.

## 5. Kualitas gerak

- **Ritme data adalah ritme video.** Garis tiba di setiap tahun tepat pada waktunya (`deret(data, waktu, ...)`).
  Mulai satu titik per ketukan, lalu makin rapat (percepatan), dan melambat untuk tahun penting (satu tanda per
  kata).
- Pensil berakting: terangkat sebelum menyentuh, mendarat, lalu memantul kecil. Ia menari di tinggi-x saat menulis,
  dan pergi di akhir (`pensil_keluar`) untuk menyerahkan cerita ke penonton.
- Tanda mendarat dengan pop ×1,5 (0,25 dtk) dan riak tipis (riak hanya untuk tanda penting). Tidak ada pudar ke kosong; transisinya adalah operasi grafik.
- Tidak ada goyang hidup pada tanda data (`hidup` mati), karena data tidak bergoyang.

## 6. Tata bahasa kamera

Kamera 2D di atas satu lembar kertas (`dv.kamera(t, cx, cy, tinggi)`), rotasinya dikunci langsung (tanpa
track-to, jadi tidak pernah terpelintir saat melihat lurus ke bawah). `dv.tinggi_lebar(m)` = tinggi kamera agar `m`
meter memenuhi lebar bingkai; `dv.bingkai(h)` = (lebar, tinggi) yang terlihat.

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Sangat dekat satu tanda, ikuti penunjuknya | satu fakta, satu kehidupan | kasus pertama; satu orang |
| Mundur saat sumbu tumbuh | bingkai datang bersama satuannya | menyebut ukuran |
| Ikuti pensil, tanda terbaru di ±60% lebar | kemajuan | deret waktu; perlombaan |
| Dorong cepat | kejutan, garis patah | pencilan; jatuh |
| Gambaran utuh | pola sebelum atau sesudah kasus | ringkasan; skala |
| Tahan di satu tanda, lalu mundur | bagian di dalam keseluruhan | putusan |
| **Kamera rendah** menyapu kertas, DOF nyata (`kamera_rendah`) | garis menjadi lanskap; naik-turun terasa | lembah dan puncak; "bisa jatuh" |

Aturan framing:

- Gunakan `dv.kamera_muat(t, (xmin, ymin, xmax, ymax))` untuk membingkai grafik beserta label, judul, dan
  legenda pada bidang kertas. Tetapkan batas menurut elemen yang perlu dibaca bersama. Helper mengisi zona
  baca 9:16 atau 16:9 sesuai resolusi. `area=(kiri, bawah, kanan, atas)` mengganti zona dalam koordinat
  layar 0–1. Uji kedua ujung dan bagian tengah gerak kamera karena batas ini diterapkan pada keyframe.
- **Gambaran utuh: plot mengisi ±85 % lebar bingkai** (portrait: plot tinggi, bukan lebar). Judul di atas, di
  bawah logo; label sumbu x tepat di atas pita keterangan.
- Bingkai dekat paling sempit 0,042 m (pembuka); tracking 0,10–0,13 m, tanda terbaru di 60 % lebar.
- Subjek berada di atas pita keterangan (20 % bawah). Bingkai dekat tidak memotong judul/subjudul di tepi atas.
- Kamera rendah: tinggi 2–3 cm, jarak 6–7 cm, f/36–40 (lebih kecil dari itu, semua buram karena skala makro).
- Kunci kamera memakai handle AUTO_CLAMPED: tidak melambung lewat batas (gambaran utuh tetap presisi).

## 7. Palet suara

- **Sonifikasi**: SETIAP titik bernada (`deret(..., nada=)` → `plonk@<semiton>`), nada dari `nada_dari(v, rentang)`
  pada tangga pentatonik. Tanda penting 0,45; titik biasa 0,2. Saat tahun dipercepat, nada merapat menjadi arpeggio
  naik: tren terdengar sebelum terbaca.
- **Efek**: gores pensil untuk tulisan dan penunjuk; desis untuk sumbu; tik saat mata pensil berganti.
- **Suasana**: ruang (otomatis). **Musik**: ringan dan pelan (−13 dB), karena nada data adalah musiknya.
- **Hening** sebelum tanda penentu (`"hening": ["s05"]`). Bunyi pertama sesudahnya adalah tanda itu.

## 8. Jurus khas

- **Satu tanda = satu fakta.** Video dibuka dengan satu titik dan satu catatan. Cocok untuk: pasien pertama; tahun
  vaksin pertama; desa pertama yang bebas BAB sembarangan.
- **Sumbu tumbuh bersama cerita.** Sumbu y muncul saat narasi pertama menyebut satuannya. Cocok untuk: kasus per
  100.000; persen cakupan imunisasi; rupiah.
- **Pensil berganti merah.** Bencana atau rekor buruk digambar merah; kembali biru saat pulih. Cocok untuk: wabah;
  krisis; lonjakan harga.
- **Kurung selisih.** Garis acuan putus-putus dan kurung dengan "+18 tahun". Cocok untuk: kesenjangan kota-desa;
  target vs capaian.
- **Sel kosong berikutnya** (`Grafik.sel_kosong`). Kolom putus-putus untuk nilai yang belum diketahui, dengan
  catatan "2025 ?". Cocok untuk: target 2030; hasil survei tahun depan; penutup yang membuka pertanyaan.
- **Kamera rendah** (jurus Blender, `kamera_rendah`). Kamera menukik dan berputar sampai 2–3 cm di atas kertas,
  melihat sepanjang deret. Gunakan paralaks dan perpindahan fokus untuk memperlihatkan bentuk lereng, lalu
  kembali ke pandangan atas untuk membaca angka yang tepat.
- **Skala bergeser** (belum ada fungsinya): satu nilai → deret → rekor yang lebih panjang.

## 9. Jebakan medium

- Fakta yang diucapkan harus berasal dari `data.json`. Cetak angkanya saat menulis naskah, dan bulatkan dengan jujur
  ("hampir tiga tahun" untuk 2,8).
- Catatan bertabrakan dengan data yang datang belakangan → taruh di sisi kosong, rencanakan tempatnya di rancangan.
- Pensil menutupi tanda baru → kamera sedikit ke kiri dari pensil (tanda terbaru ±60% lebar).
- Rotasi di `sn.grup`/`sn.kotak` memakai **derajat**, bukan radian.
- Titik per tahun saling menempel → `r` ≈ 0,45 × jarak antartahun (0,00125 untuk 2,75 mm/tahun).
- Kertas abu-abu atau kuning kusam → jangan menimpa view transform Standard dan cahaya di `setup_cahaya`.
- Warna kotak di scene Final (VSE) diubah ke linear: untuk menyamai kertas #f3eee3 terender, pakai #faf7f2.
- Plot kecil di gambaran utuh → hitung kamera dengan `tinggi_lebar(lebar_plot / 0,85)`, jangan menebak tinggi.
- Pensil menutupi catatan saat menulis memang wajar; tetapi sesudahnya kamera bergeser ke kiri pensil.

## 10. Mesin

- `scripts/dataviz.py` (`dv` di adegan):
  - grafik: `kertas`, `Grafik` (`p`, `sumbu_x`, `sumbu_y`, `deret`, `garis_data`, `titik`, `batang`, `sel_kosong`);
  - tulisan: `catatan`, `teks_tangan`, `coretan`, `penunjuk`, `judul(sub=)`, `teks`, `tulis_pada`;
  - pensil: `pensil`, `pensil_ganti`, `pensil_keluar`;
  - kamera dan warna: `kamera`, `kamera_rendah`, `tinggi_lebar`, `bingkai`, `tinggi_untuk`, `warna_nilai`,
    `nada_dari`.

  `selesai()` dipanggil otomatis oleh build.
- Contoh: `assets/contoh-dataviz/` (harapan hidup Indonesia 1970–2024, Bank Dunia).

## 11. Ruang variasi

- **Struktur**:
  - garis waktu dengan titik balik;
  - perlombaan batang (provinsi berganti urutan);
  - dua tahun berhadapan sebagai slope, satu garis dibiarkan belum selesai.
- **Pembuka**:
  - satu titik dan satu catatan;
  - plot kosong dengan pertanyaan tulisan tangan;
  - grafik sudah jadi, lalu dibaca mundur.
- **Penutup**:
  - satu tanda, dekat;
  - judul dicoret dan ditulis ulang dengan yang benar;
  - sel kosong untuk tahun depan.
