# Komik noir — spesifikasi gaya (`"gaya": "komik"`)

> Halaman komik detektif yang bergulir di layar: panel-panel 3D bertinta (toon + screentone titik) di kertas krem,
> satu warna aksen kuning, kotak narasi mesin ketik, balon dialog, dan kata efek bunyi yang dihantamkan.
> Isinya kasus: ada korban, petunjuk, tersangka, putusan.

## 1. Inti, dan yang bukan

Ciri yang membuat satu frame langsung terbaca sebagai gaya ini:
- halaman krem dengan panel bergaris tinta tebal, dan satu panel hidup di tengah layar;
- benda putih-abu dengan arsiran titik dan garis tepi hitam;
- **satu** aksen kuning (merah hanya untuk tali petunjuk dan bahaya);
- kotak narasi krem dengan bilah kuning di kiri, berhuruf mesin ketik;
- kata efek bunyi besar miring (UHUK!, WABAH!).

Bukan komik superhero (tanpa warna penuh), bukan storyboard (panel punya tinta dan arsiran), dan bukan papan
infografik (cerita bergerak maju sebagai kasus).

## 2. Bahan dan render

- `sn.bahan_komik(warna)`: toon dua-tiga nada dengan screentone titik di sisi gelap, dan garis tepi dari Freestyle
  atau cangkang terbalik. Bayangan keras dari satu matahari dengan sudut 0 (tepi tajam).
- `_stabilkan_komik` wajib, dan sudah otomatis. Isinya:
  - motion blur mati;
  - sinar dan langkah bayangan 1;
  - lampu tanpa jitter;
  - clip_start ≥ 0,1.

  Tanpa ini ambang toon berkedip.
- Halaman (`_halaman_komik`): setiap potongan kamera menjadi satu panel. Panel tetangga tampil sebagai gambar diam
  frame pertama/terakhir. Gulir 0,45 detik.

## 3. Logika warna

- Dasarnya krem dan tiga nilai abu (`#f4efe6`, `#b9b2a6`, `#6d6860`), ditambah hitam tinta.
- Kuning `sn.KUNING` hanya untuk satu hal per panel: subjek yang sedang dibicarakan (yang sakit, tahun, cap).
- Merah hanya untuk tali petunjuk, salib rumah sakit, dan cap peringatan. Jangan pernah dua warna aksen
  memperebutkan perhatian.
- Jendela/lampu boleh kuning pucat bercahaya. Latar gelap = malam/rahasia; latar abu terang = siang/fakta.

## 4. Huruf dan teks

- Narasi memakai gaya `kotak-noir`: huruf mono di kotak krem dengan bilah kuning, di kiri atas panel. Kata kunci
  berwarna kunyit.
- Label informasi (tahun, nama, tempat) memakai `sn.label_layar`: pelat kuning, teks hitam DIN, sepertiga bawah
  panel. Tidak pernah melayang di dunia 3D.
- Kata efek bunyi (`sn.sfx`) dan balon (`sn.balon`) adalah bagian dunia, menempel pada sumber bunyi/penutur.
- Waktu baca: narasi ≥ max(1,8 dtk, ucapan + 0,6); label ≥ huruf/15 + 1,5 dtk.

## 5. Kualitas gerak

- Semua masuk dengan **lontaran** (BACK, 0,3–0,45 dtk), bukan pudar.
- Cap atau kata efek dihantam ±2,5× → 1× dalam 0,1 dtk, lalu memantul kecil, disertai bunyi impact pada frame yang
  sama.
- Benda diam bergoyang mikro (`hidupkan`). Satu ketukan baru tiap ±1 detik: denyut, garis tergambar, uap, label.
- Yang tidak pernah bergerak: bingkai panel dan kotak narasi.

## 6. Tata bahasa kamera

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Potong ke panel baru (gulir halaman) | ketukan cerita berikutnya | daftar bukti; lompatan waktu; tempat baru |
| Dorong pelan ke satu benda | kecurigaan | nama tersangka; angka kunci |
| Mundur sambil benda bermunculan | gambaran utuh | papan bukti; deretan korban |
| Geser menyusuri papan/meja | hubungan antarbukti | kronologi; rantai penularan |
| Panel diam, isi berubah | waktu berjalan | antrean menipis; korban bertambah |

- Satu panel = satu ide, kira-kira 4–10 detik.
- Potongan cepat (±1 dtk) hanya untuk deretan bukti.
- Kamera di dalam panel tetap meluncur (`mulus_kamera`).

## 7. Palet suara

- **Musik**: jazz noir (kontrabas petik, sikat drum, piano rendah, saksofon redup); pustaka `noir-detektif.mp3`.
- **Suasana**: hujan dan detak jam (otomatis).
- **Efek**: impact pada cap dan kata efek; gores pena pada garis tergambar; pop pada tokoh yang muncul; whoosh pada
  gulir halaman.
- **Hening**: sebelum putusan atau penutup. Musik turun, lalu cap atau kata penutup masuk sendirian.
- Narator: datar, tenang, seperti laporan detektif.

## 8. Jurus khas

- **Papan bukti.** Kartu dan foto dipasang satu per satu, lalu tali merah tergambar ke pusat. Cocok untuk: rantai
  penularan; asal-usul hoaks; jejak uang korupsi.
- **Cap putusan.** Kata besar dihantam ke berkas (TERBUKTI, BOHONG, POSITIF). Cocok untuk: cek fakta; hasil uji
  lab; vonis sejarah.
- **Lingkaran merah.** Lingkaran tergambar di sekitar petunjuk yang menentukan. Cocok untuk: angka di laporan;
  gejala yang terlewat; tanggal.
- **Panel yang sama, tiga kali.** Komposisi sama, sesuatu berubah. Cocok untuk: korban bertambah; waktu berlalu;
  stok menipis.
- **Foto tersangka.** Subjek menghadap depan dengan papan nama dan kilat putih (≤ 50%). Cocok untuk: bakteri
  penyebab; nyamuk; obat palsu.
- **Bayangan di jendela.** Siluet di balik kaca menyala. Cocok untuk: rahasia; penyakit yang tersembunyi.

## 9. Jebakan medium

- **Duplikat benda di posisi yang sama → kedip z-fighting.** Hanya buat benda yang dianimasikan; benda tanpa
  animasi terlihat sepanjang video.
- **Teks 3D terpotong tepi panel** saat kamera bergerak → pakai `sn.label_layar`.
- **Bayangan ganda teks di dinding/papan** → `obj.visible_shadow = False`.
- **Balon atau label keluar panel**: panel lebih sempit dari frame kamera (±91% lebar, 50–62% tinggi). Taruh
  sesuatu di tengah.
- **Panel tetangga menampilkan benda yang lalu menghilang** → pratinjau memakai frame pertama panel (otomatis).
- **Terlalu banyak kuning** → kuning kehilangan arti. Satu subjek per panel.

## 10. Mesin

- `scripts/sinema.py`: `bahan_komik`, `bahan_aksen`, `sfx`, `balon`, `label_layar`, `gambar`, `_halaman_komik`,
  `_stabilkan_komik`, `mulus_kamera`, `hidupkan`.
- Contoh lengkap: `assets/contoh-komik/` (Typhoid Mary). Untuk potongan antarpanel, pakai helper `potong()` di
  contoh.

## 11. Ruang variasi

Yang diputuskan per video: kasus, tokoh, struktur, pembuka, penutup, jumlah panel, dan warna latar per panel.

- **Struktur**:
  - kronologi kasus (korban → penyelidikan → tersangka → putusan);
  - interogasi (tanya-jawab balon dengan satu saksi);
  - tiga tersangka (tiga panel sama, satu dicoret).
- **Pembuka**:
  - TKP di malam hujan;
  - berkas yang dicap "BELUM TERPECAHKAN";
  - suara detak jam di panel gelap.
- **Penutup**:
  - cap putusan;
  - kembali ke TKP yang kini terang;
  - berkas ditutup dan diletakkan di tumpukan kasus lain.
