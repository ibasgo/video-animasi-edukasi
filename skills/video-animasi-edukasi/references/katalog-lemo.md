# Peta 99 gaya lemo-opuscar → peluang gaya baru

Sumber: github.com/lemomo-ai/lemo-opuscar/tree/main/styles. Setiap gaya di sana punya `STYLE.md` bersusunan 11
bagian, yang kini juga dipakai skill ini (`references/gaya/_templat.md`).

Lisensi dokumennya **CC BY-NC 4.0**. Karena itu:
- Yang boleh diambil hanya **ide**. Teksnya tidak disalin.
- Saat membangun gaya baru, baca STYLE.md aslinya (di web, untuk belajar), lalu tulis spesifikasi sendiri di
  `references/gaya/<gaya>.md`.
- Kodenya MIT. Bila menyalin kode, cantumkan atribusinya.

Kolom **Kesehatan/data**: ★★★ = sangat cocok untuk topik kesehatan masyarakat dan analisis data (akun Numera Data),
★★ = cocok untuk sebagian topik, ★ = jarang cocok.

## A. Bisa dibangun dengan Blender 3D (`sinema.py`)

| Gaya | Ide inti (ringkas, kata-kata sendiri) | Kesehatan/data | Catatan |
|---|---|---|---|
| thermal-camera | dunia dilihat lewat kamera inframerah, suhu = warna | ★★★ | **siap** (`termal`) |
| iso-infographic | diorama isometrik tiga nada, dipotong untuk melihat isinya, angka berupa ikon Isotype | ★★★ | dekat `isometrik`; tambah ikon Isotype |
| isometric-picture-book | satu tempat nyata dalam isometrik, orang-orang kecil melakukan aturan berurutan, huruf di lantai | ★★★ | cocok untuk prosedur (cuci tangan, alur puskesmas) |
| data-physical | statistik dibangun dari benda nyata yang ditumpuk sesuai skala | ★★★ | mudah: `kotak` + instancing |
| white-model | maket putih kota/gedung, proyektor melukis data sebagai cahaya | ★★★ | peta sebaran kasus per wilayah |
| precise-mechanism | mekanisme 3D jujur, satu warna per subsistem seperti pelat anatomi | ★★ | jantung, paru, alat medis |
| hardcore-info | benda nyata dilacak menjadi gambar teknik garis hitam, dibongkar dan dipotong | ★★ | butuh Freestyle garis |
| teardown | produk nyata dibongkar lapis demi lapis seperti foto katalog | ★★ | dekat `isometrik` |
| hologram-hud | benda dipindai jadi wireframe bercahaya, kotak target, angka bergulir | ★★ | alat medis, data sensor |
| memphis-diorama | maket meja warna Memphis, garis tinta, bayangan ungu keras, banyak gerak kecil | ★★ | dekat `sinema`, lebih ceria |
| tilt-shift | tempat nyata dari atas dengan lensa miring, terbaca seperti maket, time-lapse | ★★ | dekat `sinema` |
| lowpoly-island | dunia bersegi dari lensa ortografis, setiap benda muncul memantul dengan satu nada | ★★ | dekat `voxel` di katalog lama |
| brick-toy | dunia dari bata mainan, stop-motion di meja nyata | ★★ | butuh model bata berstud |
| assembly-line-diagram | proses digambar sebagai pabrik terbelah, tiap ruang satu stasiun kerja | ★★★ | proses tubuh (pencernaan, imun) |
| security-xray | dilihat lewat mesin X-ray bagasi, warna = bahan | ★★ | isi makanan, isi rokok |
| hd-2d | sprite piksel di diorama 3D berkabut dengan lampu nyata | ★ | dekat `pixel-rpg` |
| one-bit-dither | dunia 3D hanya dua tinta, abu menjadi pola titik | ★ | |
| paper-lantern | kotak kertas berlapis diterangi dari belakang | ★ | |
| paper-popup | buku pop-up di meja menjadi panggung | ★★ | cerita anak, edukasi dasar |
| printed-long-take | dunia 3D dirender seperti cukilan papan gores, satu luncuran tanpa potong | ★ | |
| colored-pencil / crayon-world | dunia 3D digambar ulang tiap frame dengan pensil warna/krayon | ★★ | butuh shader NPR |
| glass-product | produk kaca bening, kaustik, cahaya merambat di dalamnya | ★ | |
| neon-tubes / stained-glass / shadow-puppet | tabung neon / kaca patri / wayang dari belakang layar | ★ | estetika, jarang untuk data |
| dark-documentary | dunia hitam sampai bidang pindai lewat dan meninggalkan garis kontur | ★★ | |
| flat-space-explainer | bentuk datar di biru malam, perubahan skala berkelanjutan | ★★ | ukuran virus → sel → tubuh |

## B. 2D (bisa `motionkit.py`, atau 3D datar di scene Final)

| Gaya | Ide inti | Kesehatan/data | Catatan |
|---|---|---|---|
| dataviz | grafik nyata digambar tanda demi tanda oleh pensil merah-biru, catatan tangan di angka | ★★★ | **siap** (`"gaya": "dataviz"`, `references/gaya/dataviz.md`) |
| pip-simulation | kerumunan tokoh kecil menjalankan simulasi nyata (epidemi, antrean) di papan lab | ★★★ | **prioritas**: SIR, vaksinasi, antrean RS |
| stick-explainer | orang lidi di kertas hangat, satu aksen, reaksi berantai | ★★★ | penularan, rantai rujukan |
| sketchnote | catatan visual dot-grid, spidol hitam, abu, satu kuning | ★★★ | ringkasan riset |
| whiteboard | papan tulis, tulisan ditulis urutan goresan, magnet, penghapus | ★★★ | |
| marker-paper | spidol di kertas: biru = yang diketahui, merah = yang dicari | ★★★ | soal hitung, statistik dasar |
| chalkboard | papan kapur, tulis-hapus-tulis ulang | ★★ | |
| spreadsheet | seluruh video di dalam satu lembar kerja, sel = piksel | ★★★ | sangat cocok untuk data |
| transit-map | jaringan digambar seperti peta MRT | ★★ | alur layanan kesehatan, rujukan |
| pictogram-motion | grid lingkaran dan piktogram, ketat ketukan | ★★★ | statistik populasi |
| swiss-motion | grid tipografi, satu warna sinyal | ★★ | angka kunci |
| bauhaus-shapes | lingkaran-persegi-segitiga, luas = jumlah | ★★ | proporsi |
| instruction-manual | buku manual perakitan isometrik garis hitam | ★★★ | cara pakai masker, P3K |
| halftone-dossier | berkas kasus cetak retro, cap, foto tersangka | ★★★ | **siap** (`"gaya": "dossier"`, `references/gaya/dossier.md`) |
| manga-panels | halaman manga bergerak, panel dibuka per ketukan | ★★ | butuh gambar ilustrasi |
| comic-history | negara sebagai boneka kertas berpaku di peta | ★★ | sejarah wabah antarnegara |
| pixel-rpg | game RPG 90-an 320×180, kotak teks, menu | ★★ | tubuh melawan penyakit |
| game-show / microgame | acara kuis ritmis / permainan kilat berganti gaya | ★★ | kuis kesehatan |
| oscilloscope-math | matematika digambar berkas elektron hijau | ★★ | rumus statistik |
| flow-field | medan aliran sebagai ribuan garis tinta | ★★ | sebaran polusi udara |
| one-line / pen-plotter | satu garis tak terputus / plotter menggambar | ★ | |
| risograph / silkscreen-poster / pop-art | cetak dua-tiga tinta, titik halftone | ★★ | poster kampanye |
| ink-wash / ukiyoe / woodcut / engraving / watercolor / urban-sketch | medium seni tradisional | ★ | estetika |
| midcentury-toon / rubber-hose / scifi-toon / cel-anime-80s | gaya kartun era tertentu | ★★ | iklan layanan masyarakat |
| art-deco / gilded-illumination / papercut-red / crayon-book / ipad-sketch / impasto / firefly-pointillism / scratch-film / silent-film / silhouette-rhythm / spy-titles / text-flash-cuts / ascii-crt / circuit-board / dark-keynote / desktop-flythrough / living-screencast | gaya estetis atau khusus produk/perangkat lunak | ★ | |

## C. Butuh rekaman, foto, atau data nyata (bukan murni animasi)

archive-lighttable, backrooms, briefing-board, caption-news, city-symphony, countdown, kino-montage, news-package,
newsreel, satellite-briefing, telestrator, visual-investigation, vintage-collage, microscope (citra mikroskop
berlisensi), lidar-survey, map-explainer (data elevasi). Bisa dibuat bila pengguna punya materialnya. Blender
berperan sebagai penata, bukan pembuat gambar.

## Pelajaran lintas gaya yang sudah diterapkan di skill

- Setiap gaya didokumentasikan dalam 11 bagian (`references/gaya/`), dan setiap video punya `rancangan.md`
  (`references/sutradara.md`).
- **Jurus khas** di puncak emosi, dan **tiga struktur, tiga pembuka, tiga penutup** supaya video tidak mengulang
  contoh.
- Waktu baca minimum untuk teks dan label (diperiksa `label_layar`).
- **Hening** sebelum titik balik (`bunyi.py`, `"hening"`).
- Termal: derau sensor yang berganti tiap frame.

## Calon gaya berikut (rekomendasi untuk akun data/kesehatan)

1. **dataviz** (grafik bercerita) dan **pip-simulation** (simulasi epidemi dengan tokoh kecil): paling dekat dengan
   identitas Numera Data.
2. **data-physical** dan **white-model**: mudah di Blender, dan angka menjadi benda.
3. **instruction-manual** / **isometric-picture-book**: untuk prosedur kesehatan.
