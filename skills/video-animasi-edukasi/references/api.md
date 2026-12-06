# API motionkit (`mk`)

Di dalam `adegan.py` tersedia `mk`, `film`, `bpy`, `math`, dan `random`. Satuan: 1 unit = 100 px.
Waktu dalam **detik absolut**. Argumen umum yang dimiliki hampir semua pembuat objek:
`z=None` (lapisan, makin besar makin depan, otomatis bila kosong), `parent=` (objek induk; posisi menjadi
relatif terhadapnya), `alpha=`, `rot=` (derajat). Semua pembuat objek mengembalikan objek Blender.

## Waktu
| | |
|---|---|
| `sh = film.shot('s02')` | `sh.t0`, `sh.t1`, `sh.dur`, `sh.audio0` (narator mulai bicara) |
| `sh.at(1.5)` / `sh.at(-0.5)` | 1,5 detik setelah awal shot / 0,5 detik sebelum akhir shot |
| `sh.word('jarak', ke=1, akhir=False)` | waktu kata itu diucapkan (pencocokan awalan, tanpa beda huruf besar) |
| `film.pal['aksen']` | warna palet: bg bg2 teks sorot sorot_teks aksen aksen2 kartu kartu_garis gelap tanah bayang angka |
| `film.W`, `film.H` | lebar dan tinggi layar dalam unit (19,2 × 10,8; portrait 10,8 × 19,2) |
| `PROYEK` | path folder proyek (untuk memanggil adegan.py proyek lain) |

## Bentuk dasar
- `poligon(pts, warna, x, y, garis=None, tebal_garis=.08, bayangan=False, tekstur=0)`: bentuk apa pun, boleh cekung.
- `lingkaran(r, warna, x, y, ry=None, ...)` · `kotak(w, h, warna, x, y, r=sudut_bulat, ...)` · `segitiga(w, h, warna, x, y)`
- Generator titik: `pts_lingkaran(r, ry, n, a0, a1)`, `pts_kotak(w, h, r)`, `pts_bintang(r1, r2, k)`,
  `pts_sobek(w, h, kasar, rapat, sisi='atas bawah')`, `offset_pts(pts, d)`
- `grup(x, y, z, nama, parent)`: empty untuk mengelompokkan bagian karakter atau latar.
- `gambar_png(path, x, y, tinggi, bingkai='#ffffff')`: menempel gambar atau foto, dengan bingkai polaroid opsional.

## Garis
- `garis(pts, warna, tebal=.06, x, y, tutup=False, putus=(0.2, 0.15))`: garis, kurva, atau garis putus-putus.
- `panah(p1, p2, warna, tebal, kepala, lengkung=0.3)`: panah lurus atau melengkung.
- `lingkar_coret(x, y, r, warna)`: lingkaran coretan tangan untuk menandai objek.

## Teks dan komponen
- `teks(isi, x, y, ukuran=.6, warna, font='judul'|'teks'|'tangan', rata='LEFT'|'CENTER'|'RIGHT', garis=None, lebar=None)`
- `judul(isi, x=None, y=None, ukuran=.78, sorot=['kata'], gaya='kotak'|'potongan'|'stiker', rata='LEFT', layar=True)`: default di pojok kiri atas sesuai orientasi dan menempel di layar. Dianimasikan dengan `muncul_judul(j, t)`.
- `di_layar(obj)`: tempelkan label atau kartu ke layar agar tidak ikut bergerak bersama kamera.
- `label(isi, x, y, gaya='tag'|'pita'|'tangan'|'pil', warna, ukuran=.4, rot)`
- `kartu_angka('384.400', 'km', 'keterangan', x, y, ukuran=.7, gaya='gelap'|'terang'|'kalender')`: isi dengan nilai **akhir**.
- `ukur(obj)` mengembalikan `(lebar, tinggi)`.

## Karakter dan pemandangan
- `wajah(induk, ukuran, ekspresi='senang'|'tidur'|'kaget'|'keren'|'datar', x, y)` dan `kedip(wajah, t)`
- `gunung(x, y, w, h, warna, salju=True)` · `pohon(x, y, ukuran, 'bulat'|'cemara', warna, garis=None)`
- `rumah(x, y, ukuran, warna, atap, jendela)` · `awan(x, y, ukuran, bayangan=False)`
- `mobil(x, y, ukuran, warna, garis=None, lampu=True)` + `jalan_mobil(mobil, t0, t1, dari_x, ke_x)` (roda ikut berputar)
- `jalan(y=-4.3, tinggi=1.6)`: grup dengan anak `marka`. Gulirkan marka dengan `gulir()` untuk kesan melaju.
- `latar(warna, warna2, tekstur=.04, vinyet=.35)`: buat satu per adegan.
- `bintang_langit(n, warna, seed, gaya='titik'|'kilau')` · `tekstur_kertas(kuat=.05)` (sekali untuk seluruh video)
- `partikel_jatuh(t0, t1, n, warna)`: salju atau debu.

Karakter khusus (dinosaurus, ayam, gedung, dan sebagainya) disusun sendiri dari `poligon`,
`lingkaran`, dan `garis` di dalam satu `grup`, lalu ditambah `wajah()`. Buat fungsi pembantu di
`adegan.py` agar bisa dipakai ulang.

## Animasi
| fungsi | efek |
|---|---|
| `muncul(o, t, dur=.45, gaya='pop'\|'pudar'\|'geser', dari=(dx,dy))` | masuk (otomatis tersembunyi sebelum t) |
| `hilang(o, t, dur=.3, gaya='pop'\|'pudar')` | keluar dan tersembunyi |
| `tampil(o, t0, t1)` · `adegan(sh, *objs, sebelum=0, sesudah=0)` | atur masa tampil |
| `geser(o, t, dur, ke=(x,y), dari=None, ease='CUBIC')` · `skala(o, t, dur, ke)` · `putar(o, t, dur, derajat)` | transformasi |
| `gambar(garis, t, dur)` | garis atau panah tampak digambar |
| `sapu(o, t, dur)` | skala x dari 0 ke 1 dari tepi kiri |
| `ayun(o, t0, t1, amp, periode)` · `goyang(o, t0, t1, derajat, periode)` | gerak idle |
| `denyut(o, t)` · `guncang(o, t)` | penekanan |
| `gulir(o, t0, t1, kecepatan)` | gerak linear terus-menerus (paralaks) |
| `hitung(o_or_kartu, t0, t1, dari, ke, desimal=0, awalan='', akhiran='')` | angka menghitung naik |
| `ketik(teks_obj, t0, t1)` | efek mesin ketik |
| `kamera(t, dur, x, y, zoom)` | pan dan zoom kamera |
| `transisi(t, 'sapu'\|'pudar'\|'lingkaran', warna, dur=.6)` | transisi antar-adegan |
| `nilai(target, 'prop', t, index)` | nilai properti menurut keyframe pada waktu t (pakai ini, jangan `obj.location`) |
| `kf(target, 'prop', t, nilai, ease, arah, index)` | keyframe manual (ease: LINEAR BEZIER CONSTANT SINE CUBIC EXPO BACK ELASTIC BOUNCE) |

`hitung` dan `ketik` diubah otomatis menjadi salinan teks yang bergantian tampil (`bake_teks`) saat build,
sehingga `scene.blend` bisa dirender tanpa skrip atau izin "Auto Run Python".
