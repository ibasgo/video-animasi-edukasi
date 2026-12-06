# Panduan gaya visual

Diturunkan dari empat video contoh. Semuanya video sains berbahasa Indonesia berdurasi 60–110 detik,
berformat 1920x1080, dibawakan seorang narator, dan berisi ilustrasi 2D datar tanpa foto (kecuali
satu foto fosil yang ditempel seperti polaroid).

## Ciri bersama (wajib di setiap video)
1. **Hook di detik 0–3.** Adegan pembuka yang indah dan tenang, lalu judul berupa pertanyaan muncul
   di kiri atas dengan 1–2 kata disorot kotak berwarna ("Kenapa Bulan **ikut kita?**").
2. **Karakter berwajah.** Bulan, Matahari, Bumi, dan ayam punya mata titik, pipi merah muda, dan
   senyum. Ekspresinya berubah sesuai cerita (senang, tidur, kaget, atau keren berkacamata).
3. **Angka besar selalu di kartu.** Angka dalam kotak atau kartu kalender, dengan satuan kecil di
   sebelahnya dan keterangan kecil di atasnya. Angkanya sering **menghitung naik**.
4. **Anotasi tulisan tangan.** Label miring berwarna ("wuss! cepat", "geser sedikit") dilengkapi
   panah lengkung, lingkaran coretan merah untuk menandai objek, serta garis ukur putus-putus.
5. **Visualisasi perbandingan skala.** Penggaris, deretan 30 Bumi berjajar, mobil 100 km/jam
   menuju Bulan, dan gedung di samping Matahari.
6. **Gerak terus-menerus.** Paralaks (pohon lewat cepat, gunung lambat), objek melayang, mata
   berkedip, partikel salju atau debu. Elemen baru muncul dengan pop yang memantul tepat saat kata itu diucapkan.
7. **Ganti adegan setiap 5–12 detik** dengan transisi sapu, pudar, atau zoom kamera.
8. **Penutup menggemakan pembuka.** Kembali ke adegan pertama dengan kalimat punchline
   ("Bulan tidak mengikutimu. Ia hanya terlalu jauh untuk tertinggal."), kadang dengan pertanyaan ke penonton.
9. Latar bertekstur halus (serat kertas) dengan vinyet tipis. Warna lembut, tidak neon.

## Empat palet (`"palet"` di naskah.json)

| palet | suasana | latar | ciri komponen |
|---|---|---|---|
| `malam` | langit malam, tenang, astronomi | biru tua bergradasi + bintang titik | judul putih tebal + sorot kuning; kartu angka gelap bergaris tipis dengan angka kuning; anotasi tangan mint/koral; siluet gunung, pohon, rumah berjendela kuning |
| `kertas` | diorama kertas berlapis, geografi/bumi | langit pucat + awan + salju jatuh | setiap lapisan diberi bayangan jatuh; label `tag` putih dengan strip merah; penanda pin merah; penggaris kuning; judul serif gelap + sorot kuning/merah |
| `stiker` | kartun stiker ceria, perbandingan angka | krem dengan bintang 4 sudut (`gaya='kilau'`) | objek berkontur tebal gelap (`garis='#2b2b33'`) + tepi putih; kartu `kalender`; label `pita` merah; karakter berkacamata hitam |
| `kolase` | kolase kertas sobek vintage, biologi/sejarah | kraft cokelat bertekstur kuat (`tekstur=0.12`) | tepi sobek (`pts_sobek`), judul huruf potongan majalah (`gaya='potongan'`), lapisan tanah bergaris, siluet bayangan, foto polaroid |

Gaya dipilih menurut topik: astronomi/malam → `malam`; bumi, gunung, laut → `kertas`;
angka, jarak, skala → `stiker`; makhluk hidup, sejarah, fosil → `kolase`. Gaya boleh dicampur
antar-adegan (video Bulan-Matahari berganti dari krem ke angkasa gelap), tetapi palet utamanya tetap satu.

## Tata letak (layar 16:9, satuan motionkit)
- Judul atau pertanyaan di kiri atas (x −9, y 4,55), ukuran 0,7–0,8. Paling banyak 6 kata.
- Angka atau kartu di kanan atas atau tengah, ukuran 0,8–1,2.
- Garis tanah atau jalan di y −3,5 sampai −4,6. Langit dan objek utama di sepertiga atas.
- Margin aman 0,6 dari tepi. Jangan menaruh lebih dari 3 teks di layar dalam waktu bersamaan.
- Untuk 9:16 (Shorts), layar x ±5,4 dan y ±9,6. Judul di y 7,5, objek utama di tengah, dan
  bagian bawah (y < −6) dibiarkan kosong untuk antarmuka aplikasi.

## Ritme gerak
- Pop-in: 0,35–0,5 detik dengan kurva BACK (memantul). Keluar: 0,25 detik.
- Judul: kata per kata dengan jeda 0,07 detik, lalu kotak sorot disapu.
- Garis atau panah digambar 0,4–0,8 detik. Angka dihitung naik selama durasi kata angkanya diucapkan.
- Kamera: zoom pelan 1,0 → 1,15 sepanjang adegan statis, atau pan ke objek berikutnya (1–1,5 detik).
- Transisi 0,5–0,7 detik tepat di batas shot (`sh.t1`).
