# Grafik bercerita (dataviz) — spesifikasi gaya (`"gaya": "dataviz"`)

> Grafik dari data nyata digambar tanda demi tanda di kertas krem oleh pensil merah-biru 3D, dengan catatan
> tulisan tangan yang disematkan ke angka. Grafiknya sekaligus menjadi kamera, ritme, dan alur cerita.
> (Ide gaya diilhami "dataviz" lemo-opuscar, CC BY-NC; teks dan kode ditulis sendiri.)

## 1. Inti, dan yang bukan

- **Grafik adalah videonya.** Setiap tanda adalah angka nyata, dan setiap gerak adalah operasi grafik: tanda mendarat,
  sumbu tumbuh, garis melewati tahun, catatan disematkan. Yang boleh diubah hanya framing, angkanya tidak pernah.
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

## 2. Bahan dan render

- Kertas krem dengan serat halus dan kisi titik samar, keduanya menempel ke posisi dunia (`bahan_kertas_dv`). Penutup
  tulisan tangan memakai bahan yang sama sehingga tak terlihat.
- Tinta gelap hangat untuk sumbu dan deret; abu hangat pucat untuk garis bantu. Tanda data diberi cincin tinta tipis
  supaya nilai pucat tetap terlihat di krem.
- Pensil merah-biru nyata (heksagonal, kayu diserut, ujung grafit berwarna), condong dari kanan bawah. Hanya
  ujungnya yang dekat; bayangannya menjauh saat terangkat.
- Lapisan z dipisah (`Z_GRID < Z_TINTA < Z_TANDA < Z_TEKS < Z_TUTUP`), sehingga tidak ada dua permukaan berimpit.
  Tanpa DOF dan tanpa vinyet.

## 3. Logika warna

- Warna mengodekan **satu hal: nilai**. Ramp divergen (keluarga RdBu) berpusat pada nilai acuan yang bermakna,
  dengan rentang simetris (`warna_nilai(v, pusat, rentang)`). Data tanpa pusat alami memakai satu ramp berurutan.
- **Jujur lebih penting dari dramatis**: nilai dekat acuan tetap pucat. Jangan meregangkan ramp agar perubahan
  terlihat lebih besar.
- Dua mata pensil punya arti: **biru = kenangan dan catatan manusia, merah = rekor dan peringatan**. Pergantian mata
  (`pensil_ganti`) menandai titik balik.

## 4. Huruf dan teks

- Keterangan narasi gaya `dataviz`: serif tinta di pita kertas, kata kunci merah miring, di bawah plot.
- Judul grafik serif di dunia (`dv.judul`), di atas plot. Angka tik memakai huruf mono kecil.
- Catatan memakai tulisan tangan (`tangan.ttf`), biru atau merah, ditulis dari kiri ke kanan dengan pensil menari.
  Garis penunjuk bergoyang dan berakhir dengan lingkaran **terbuka** di sekitar tanda.
- Waktu baca: keterangan ≥ max(1,8 dtk, ucapan + 0,6). Catatan bertahan sampai akhir (ia menjadi "ingatan" di kertas).

## 5. Kualitas gerak

- **Ritme data adalah ritme video.** Garis tiba di setiap tahun tepat pada waktunya (`garis_data(data, waktu)`).
  Percepat dengan memadatkan tahun per detik, perlambat untuk tahun penting (satu tanda per kata).
- Pensil berakting: terangkat sebelum menyentuh, mendarat, lalu memantul kecil. Ia menari di tinggi-x saat menulis,
  dan pergi di akhir (`pensil_keluar`) untuk menyerahkan cerita ke penonton.
- Tanda mendarat dengan pop kecil dan riak tipis. Tidak ada pudar ke kosong; transisinya adalah operasi grafik.
- Tidak ada goyang hidup pada tanda data (`hidup` mati), karena data tidak bergoyang.

## 6. Tata bahasa kamera

Kamera 2D di atas satu lembar kertas (`dv.kamera(t, cx, cy, tinggi)`). Tinggi bingkai yang terlihat ≈
tinggi × 36 / lens; `dv.tinggi_untuk(m)` menghitung kebalikannya.

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Sangat dekat satu tanda, ikuti penunjuknya | satu fakta, satu kehidupan | kasus pertama; satu orang |
| Mundur saat sumbu tumbuh | bingkai datang bersama satuannya | menyebut ukuran |
| Ikuti pensil, tanda terbaru di ±60% lebar | kemajuan | deret waktu; perlombaan |
| Dorong cepat | kejutan, garis patah | pencilan; jatuh |
| Gambaran utuh | pola sebelum atau sesudah kasus | ringkasan; skala |
| Tahan di satu tanda, lalu mundur | bagian di dalam keseluruhan | putusan |

Kamera tidak lebih dekat dari tinggi 0,16 m, karena pensil (17,5 cm) akan menutup layar. Subjek berada di atas pita
keterangan (20% bawah).

## 7. Palet suara

- **Sonifikasi**: `sn.bunyi(t, 'plonk@<semiton>')`, dengan nada dari `nada_dari(v, rentang)` pada tangga pentatonik.
  Tanda penting bernada jelas; titik di sepanjang garis lebih pelan (0,2).
- **Efek**: gores pensil untuk tulisan dan penunjuk; desis untuk sumbu; tik saat mata pensil berganti.
- **Suasana**: ruang (otomatis). **Musik**: ringan dan pelan (−10 dB), karena nada data adalah musiknya.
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
- **Sel kosong berikutnya.** Kotak putus-putus untuk nilai yang belum diketahui. Cocok untuk: target 2030; hasil
  survei tahun depan.
- **Skala bergeser** (belum ada fungsinya): satu nilai → deret → rekor yang lebih panjang.

## 9. Jebakan medium

- Fakta yang diucapkan harus berasal dari `data.json`. Cetak angkanya saat menulis naskah, dan bulatkan dengan jujur
  ("hampir tiga tahun" untuk 2,8).
- Catatan bertabrakan dengan data yang datang belakangan → taruh di sisi kosong, rencanakan tempatnya di rancangan.
- Pensil menutupi tanda baru → kamera sedikit ke kiri dari pensil (tanda terbaru ±60% lebar).
- Rotasi di `sn.grup`/`sn.kotak` memakai **derajat**, bukan radian.
- Titik terlalu besar di dekat kamera terlihat seperti molekul → `r` 0,0022–0,0034 dan kamera ≥ 0,18 m.

## 10. Mesin

- `scripts/dataviz.py` (`dv` di adegan):
  - grafik: `kertas`, `Grafik` (`p`, `sumbu_x`, `sumbu_y`, `garis_data`, `titik`, `batang`);
  - tulisan: `catatan`, `penunjuk`, `judul`, `teks`, `tulis_pada`;
  - pensil: `pensil`, `pensil_ganti`, `pensil_keluar`;
  - kamera dan warna: `kamera`, `tinggi_untuk`, `warna_nilai`, `nada_dari`.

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
