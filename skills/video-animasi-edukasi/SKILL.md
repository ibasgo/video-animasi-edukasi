---
name: video-animasi-edukasi
description: Membuat video animasi edukasi sains berbahasa Indonesia (gaya diorama 3D sinematik seperti Shorts Motionformat, atau motion graphics 2D datar/kertas, ±1–2 menit, 16:9 atau 9:16) dari sebuah topik sampai file Blender siap render: riset fakta, naskah narasi, storyboard, suara narasi TTS, animasi di Blender, lalu pengguna merender sendiri di Blender. Gunakan saat pengguna minta "buatkan video animasi", "video penjelasan/explainer", "video edukasi", konten YouTube/Shorts/Reels/TikTok bergaya animasi, atau menyebut Blender untuk video. Use for any request to make an animated explainer video with Blender.
---

# Video Animasi Edukasi (Blender)

Skill ini mengubah **satu topik** menjadi **scene.blend yang siap dirender**, lengkap dengan suara
narasi dan pengaturan output MP4. **Rendering penuh dikerjakan oleh pengguna di Blender**, bukan
oleh Claude, karena pengguna ingin kredit tidak terpakai untuk render. Claude hanya merender beberapa
gambar diam beresolusi 50% untuk memeriksa visual.

Gaya acuannya adalah video sains pendek ala channel *Motionformat*: ilustrasi datar yang lucu,
karakter berwajah, judul dengan kata yang disorot, angka besar di kartu, anotasi tulisan tangan,
dan gerak yang selalu sinkron dengan narasi. Detail tiap gaya ada di `references/gaya.md`.

Isi folder skill:
- `scripts/motionkit.py`: pustaka animasi 2D untuk Blender. API-nya ada di `references/api.md`.
- `scripts/tts.py`: membuat narasi suara, `timing.json` (waktu per shot dan per kata), dan `subtitle.srt`.
- `scripts/build.py`: dijalankan di Blender headless. Menyusun adegan, menyimpan `scene.blend`, `render.command` (macOS), dan `render.bat` (Windows), serta merender gambar cek.
- `scripts/periksa.py`: opsional, dipakai setelah pengguna merender. Membuat lembar kontak atau membakar subtitle ke video.
- `assets/contoh/`: contoh proyek lengkap (`naskah.json` dan `adegan.py`). Baca dulu sebelum menulis adegan.
- `assets/fonts/`: Fredoka (`judul.ttf`), Nunito Bold (`teks.ttf`), dan Patrick Hand (`tangan.ttf`), semuanya OFL, subset latin. Simbol seperti ≈ × → tidak tersedia, jadi pakai ± atau x, atau gambar panah dengan `mk.panah()`.

Path Blender, di bawah ini ditulis `$BL`:
- macOS: `/Applications/Blender.app/Contents/MacOS/Blender`
- Windows: biasanya `"C:\Program Files\Blender Foundation\Blender 5.x\blender.exe"` (cek versi foldernya dengan
  `dir "C:\Program Files\Blender Foundation"`). Di Windows pakai `python` bila `python3` tidak ada, dan tulis
  path dengan tanda kutip karena mengandung spasi.

Skrip berjalan di macOS dan Windows. Font gaya sinema/isometrik memakai Georgia/DIN/Andale Mono bawaan
sistem bila ada, selain itu font OFL di `assets/fonts` (Gelasio, Barlow Semi Condensed, JetBrains Mono).
tts.py butuh `ffmpeg` (macOS: `brew install ffmpeg`, Windows: `winget install ffmpeg`).
Path skill ditulis `$SK`: folder tempat SKILL.md ini berada ("Base directory for this skill"; biasanya `~/.claude/skills/video-animasi-edukasi`, atau folder cache plugin bila dipasang sebagai plugin).

## Alur kerja

Buat proyek di `<folder kerja>/video/<slug>/`. Tunjukkan naskah ke pengguna sebelum masuk tahap animasi.

### 1. Riset dan naskah
- Verifikasi setiap angka dan fakta dengan sumber tepercaya (NASA, USGS, jurnal, ensiklopedia) menggunakan pencarian web. Catat sumbernya untuk deskripsi video.
- Tulis naskah mengikuti `references/naskah.md`: hook berupa pertanyaan, kejutan, penjelasan bertahap, analogi angka, dan kalimat penutup yang menggemakan pembuka. Shorts: 45–50 detik (±100–110 kata), bahasa santai "kamu/gak"; landscape boleh 120–220 kata.
- Pecah naskah menjadi **shot** berisi 1–2 kalimat. Satu shot setara satu ide visual.
- Tulis `naskah.json` (format di bawah). **Minta persetujuan pengguna atas naskah** sebelum lanjut.

### 2. Suara narasi
```bash
python3 $SK/scripts/tts.py video/<slug>
```
Perintah ini menghasilkan `audio/*.wav`, `audio/narasi.wav`, `timing.json`, dan `subtitle.srt`. Durasi
setiap shot mengikuti panjang suaranya. Mesin default adalah `edge` (suara neural Microsoft
id-ID-GadisNeural/ArdiNeural, butuh internet, memberi waktu per kata yang akurat). Paket ini sudah
terpasang di `$SK/.venv` atau `~/.config/video-animasi-edukasi/.venv`, dan tts.py otomatis memakainya. Bila belum ada: `python3 -m venv ~/.config/video-animasi-edukasi/.venv && ~/.config/video-animasi-edukasi/.venv/bin/pip install edge-tts` (Windows: `python -m venv %USERPROFILE%\.config\video-animasi-edukasi\.venv` lalu `%USERPROFILE%\.config\video-animasi-edukasi\.venv\Scripts\pip install edge-tts`). Jika offline di macOS, pakai `--mesin say` (Damayanti); di Windows tidak ada mesin offline.

**ElevenLabs:** dipakai bila pengguna memilihnya (`"mesin": "elevenlabs"`). Suaranya paling natural, dan
server memberi waktu per huruf yang presisi, jadi sinkron animasi paling tepat. Kunci ada di `ELEVENLABS_API_KEY`
dan diatur pengguna sendiri (jangan pernah meminta atau mengetik kuncinya). Pilih suara dengan
`python3 tts.py --suara-elevenlabs`, lalu isi `"eleven_voice": "<voice_id>"`. Opsi lain: `eleven_model` (bawaan
`eleven_multilingual_v2`). **Untuk narasi ekspresif pakai `eleven_v3`** (uji: variasi nada 6,1 semiton vs 3,9 pada v2
dan 3,6 pada v4) dengan tag seperti `[whispers]`/`[excited]` di field `ucapan`; panduannya di `references/naskah.md` dan
`eleven_settings` ({stability, similarity_boost, style, speed}). Kalimat shot sebelum/sesudah ikut dikirim sebagai
konteks supaya intonasi antar-shot nyambung. Paket gratis wajib mencantumkan atribusi dan tidak boleh komersial,
jadi untuk channel yang dimonetisasi perlu paket berbayar. Ingatkan pengguna soal ini.

**Gemini TTS (Google AI Studio):** dipakai bila pengguna memilihnya (`"mesin": "gemini"` atau `--mesin gemini`).
Suaranya ekspresif dan bisa diberi arahan gaya lewat `gemini_gaya`. Waktu per kata hanya diperkirakan, jadi beri
jeda pop-in sedikit lebih longgar. Syaratnya, variabel `GEMINI_API_KEY` sudah diatur oleh **pengguna sendiri**
(`~/.zshrc`). Jangan pernah meminta atau mengetikkan kunci itu. Jika muncul galat 404, nama model sudah berubah:
cek nama model TTS terbaru di AI Studio, lalu isi `gemini_model`. Teks narasi dikirim ke Google, dan kuota gratisnya terbatas.
Untuk mengganti suara di proyek yang sudah jadi, ubah `suara`, jalankan tts.py, lalu jalankan build.py lagi.
Waktu animasi mengikuti suara yang baru secara otomatis. Bila angka atau singkatan
terbaca aneh, isi field `ucapan` dengan versi yang dieja ("tiga ratus delapan puluh empat ribu").
Field `narasi` tetap dipakai untuk subtitle.

### 3. Rancangan (`rancangan.md`) — wajib sebelum adegan
Baca `references/sutradara.md` dan spesifikasi gaya `references/gaya/<gaya>.md` (komik-noir, termal, isometrik,
sinema, dataviz, datar). Tulis `rancangan.md` pendek di folder proyek:
- tiga struktur calon dan pilihannya;
- satu jurus khas di puncak;
- daftar shot beserta alasannya;
- ketukan per ±1 detik;
- tabel suara (suasana, efek, musik, hening).

Minimal empat dari enam hal (struktur, pembuka, shot khas, jalur kamera, bentuk musik, penutup) harus berbeda dari
contoh proyek gaya itu. Rancangan tidak perlu disetujui pengguna, kecuali pengguna memintanya.

### 3b. Adegan (`adegan.py`)
- Pilih palet di `references/gaya.md` sesuai suasana topik.
- Tulis `adegan.py` memakai `mk` (motionkit) dan `film`. Setiap shot: `sh = film.shot('s01')`.
  **Sinkronkan gerak dengan kata yang diucapkan**: `mk.muncul(obj, sh.word('384'))`.
- Aturan gerak:
  - Selalu ada sesuatu yang bergerak, setidaknya satu aksi setiap 1–2 detik.
  - Objek idle diberi `ayun` atau `goyang`.
  - Setiap pergantian adegan memakai `transisi`.
  - Penutup kembali ke adegan pembuka.
- Batasi masa tampil objek dengan `mk.adegan(sh, obj, ...)` agar adegan tidak saling tumpang.

### 4. Bangun dan periksa (hemat)
```bash
$BL -b --factory-startup --python $SK/scripts/build.py -- video/<slug> --cek 1.2,4.5,9,15
```
- Pilih 6–12 momen penting (setelah elemen muncul, di tengah transisi, dan saat angka puncak), lalu
  gabungkan hasilnya menjadi satu lembar agar hemat:
  `ffmpeg -pattern_type glob -i 'video/<slug>/cek/t*.png' -vf "scale=640:-1,tile=3x4" -frames:v 1 video/<slug>/cek/lembar.jpg`.
  Lihat lembar itu dengan Read.
- Periksa teks yang terpotong atau keluar layar, tumpukan yang salah, objek yang tidak muncul,
  keterbacaan, dan kepadatan. Perbaiki, lalu bangun ulang. Maksimal 2–3 putaran.
- **Jangan merender video penuh** kecuali pengguna memintanya secara eksplisit.

### 5. Serahkan ke pengguna untuk dirender
Sampaikan ke pengguna:
- **Cara A:** klik dua kali `video/<slug>/render.command` di Finder (macOS) atau `render.bat` di File
  Explorer (Windows). Blender merender di belakang layar, lalu `<slug>.mp4` terbuka otomatis.
- **Cara B:** buka `scene.blend` di Blender, lalu pilih **Render → Render Animation** (Ctrl+F12).
  Hasilnya bernama `<slug>0001-NNNN.mp4` dan sudah berisi suara.
- Perkiraan waktu render di Apple M4 sekitar 0,35 detik per frame pada 1080p/30fps, atau sekitar
  15–20 menit untuk video 90 detik.
- Sertakan juga judul YouTube, deskripsi (ringkasan, sumber, tagar), dan `subtitle.srt` untuk diunggah.
- Siapkan berkas unggah di folder proyek: `caption.txt` (salin-tempel: pembuka, ringkasan, sumber, label suara AI,
  ajakan, tagar), `alt-text.txt`, dan `sampul.jpg` (`scripts/sampul.py`: frame tanpa kapsi + judul pemancing di
  zona potong 4:5, y ±0,25 dari bawah).

Jika pengguna membuka `scene.blend` di Blender dengan add-on MCP aktif, konektor Blender
(`mcp__Blender__*`) bisa dipakai untuk melihat atau menyunting adegan secara langsung. Ini opsional.

## Acuan angka: `references/analisis-motionformat.md`

Hasil bedah 25 Shorts referensi: durasi ±48 detik, bahasa santai menyapa "kamu", musik latar selalu ada (±15 dB di
bawah suara), efek bunyi 4–10/menit menempel pada kata kunci, variasi nada narator ≥4,3 semiton. Baca sebelum menulis
naskah. Untuk referensi baru, buat dulu lingkungannya (±1 GB, hapus lagi setelah selesai):
`uv venv -p 3.12 ~/.config/video-animasi-edukasi/analisis/.venv && uv pip install -p ~/.config/video-animasi-edukasi/analisis/.venv demucs faster-whisper scenedetect[opencv] librosa soundfile pyloudnorm`,
lalu `~/.config/video-animasi-edukasi/analisis/.venv/bin/python $SK/scripts/analisis_referensi.py <folder mp4>`.

## Lapisan suara (otomatis, `scripts/bunyi.py`)
build.py mencampur narasi + efek bunyi + musik + suasana menjadi `audio/campuran.wav` (−15 LUFS, puncak ≤ −1 dB)
dan memasangnya sebagai satu strip suara. Daftar efek tercetak di log build dan tersimpan di `audio/efek.json`.
- **Efek bunyi** disintesis dengan kode (gratis, tanpa file): stinger pada kata sorot pertama tiap shot, impact pada
  `sn.sfx`, tik pada `sn.label`, pop pada `sn.tumbuh` benda utama, gores pada `sn.gambar` (garis tergambar), whoosh
  pada potongan kamera, desis pada luncuran kamera jauh, riser menjelang shot terakhir. Dibatasi `kepadatan_efek` per
  menit (12; komik 18) dengan prioritas dan jarak minimum 0,7 detik. Efek manual: `sn.bunyi(t, 'boom')` (impact, boom,
  riser, whoosh, desis, stinger, ding, pop, tik, gores), selalu dipakai. `"efek": false` mematikan yang otomatis.
- **Suasana (bunyi latar)** disintesis otomatis, −22 dB di bawah narasi, tanpa ducking: komik `hujan+detak`, termal
  `mesin`, sinema/isometrik `ruang` (room tone). Pilihan: `hujan`, `detak` (jam), `ruang`, `mesin`, `kota`, `angin`,
  bisa digabung dengan `+`. Isi `"suasana"` dengan nama itu atau path file audio; `"suasana": ""` mematikannya.
- **Musik latar** wajib untuk Shorts (25/25 video acuan memakainya, ±120 BPM, ringan). Sumbernya: lagu bebas royalti
  milik pengguna (YouTube Audio Library, Pixabay Music), atau ElevenLabs Music (**memakai kredit pengguna**; tanyakan
  dulu). Simpan di `musik/` proyek atau pustaka bersama `~/.config/video-animasi-edukasi/musik/` lalu isi `"musik"`.
  Pustaka yang sudah ada (cek dulu dengan `ls ~/.config/video-animasi-edukasi/musik/` sebelum membuat baru):
  `noir-detektif.mp3` (jazz noir 100 BPM, untuk komik-noir/misteri) dan `edukasi-ringan.mp3` (pizzicato-marimba
  120 BPM, untuk sinema/isometrik/sains umum). Membuat lagu baru (setelah pengguna setuju):
  `python3 $SK/scripts/musik.py "<deskripsi berbahasa Inggris>" 60 <nama>`. Lagunya instrumental, tersimpan ke
  pustaka, dan tidak dibuat ulang bila namanya sudah ada.
- Acuan angka sound design ada di `references/analisis-motionformat.md`.

## Kemulusan gerak (otomatis di semua gaya 3D)
Video acuan tidak pernah diam: kamera terus meluncur dan isi panel terus berubah. Build menambahkan:
- `mulus_kamera`: kunci kamera berkurva halus (tanpa berhenti di tiap kunci), potongan tetap tajam, segmen yang hampir
  diam didorong pelan ke depan (6%). Matikan dengan `"kamera_mulus": false`.
- `hidupkan`: benda yang dimunculkan `tumbuh` diberi goyang mikro (rotasi ±2°, naik-turun ±1%) agar tidak membeku.
  Bawaan aktif kecuali gaya `sinema`; atur dengan `"hidup": true/false` dan `"kuat_hidup": 1.0`.
- Yang tetap tugas adegan: **satu ketukan visual tiap ±1 detik** yang menempel pada kata (tahun, nama, cap, lingkaran
  merah tergambar, uap, kaca pembesar, denyut bergelombang). Contoh: bagian "ketukan tambahan" di
  `assets/contoh-komik/adegan.py`.
- Label informasi (tahun, nama tempat/tokoh, cap) pakai `sn.label_layar(isi, t, t_akhir, y=-0.13, ukuran=0.042,
  teks=, pelat=)`: menempel di layar (anak kamera) sehingga tidak terpotong tepi panel atau ikut bergeser saat
  kamera meluncur. Teks 3D di dunia (`teks3d(..., hadap_kamera=True)`) hanya untuk angka besar yang memang bagian
  set, dan harus diletakkan dekat titik lihat kamera. Dua label yang tumpang waktu: beda `y` ±0,09.
- Kartu penutup memakai gambar terakhir sebagai dasar (tanpa jeda hitam). Beri kunci kamera terakhir sesudah akhir
  narasi (`film.total + 1.6`) supaya kamera tidak melambat lalu diam sebelum logo.
- Benda yang dibuat tetapi tidak dianimasikan **terlihat sepanjang video**;
  jangan membuat duplikat cadangan di posisi yang sama.

## Kualitas render (`scripts/kualitas.py`)
`render.command`/`render.bat` menampilkan menu kualitas beserta perkiraan waktunya; Enter atau tunggu 20 detik =
`"kualitas"` di naskah (bawaan `cepat`). Hasilnya `<slug>-<kualitas>.mp4`, jadi beberapa versi bisa dibandingkan.
Tidak perlu build ulang untuk mengganti kualitas.

| Kualitas | Isi | detik/frame (M4): sinema / isometrik / komik | Video 60 detik |
|---|---|---|---|
| `draf` | 540×960, 4 sampel | 0,39 / 0,21 / 0,25 | ±4–12 menit |
| `cepat` | 1080×1920, 12 sampel | 0,80 / 0,52 / 0,53 | ±16–24 menit |
| `penuh` | 32 sampel, bayangan lebih halus, motion blur (bukan komik) | 2,27 / 1,13 / 0,96 | ±29–68 menit |
| `ultra` | 64 sampel | 5,2 / 2,4 / 1,65 | ±50 menit–2,6 jam |

Saran: `draf` untuk mengecek gerak, sinkron, dan suara; `cepat` cukup untuk Instagram/Shorts (platform mengompres
ulang); `penuh` untuk video unggulan. `ultra` jarang sepadan. Selalu sampaikan perkiraan ini ke pengguna.

## Merek tim (logo + kartu penutup, otomatis)
Bila `~/.config/video-animasi-edukasi/merek/merek.json` ada (`nama`, `akun`, `logo`, `logo_terang`, file PNG di
folder yang sama), setiap video gaya 3D mendapat:
- **watermark** logo kecil di kanan atas (lebar 11% layar, transparan 85%). Posisi ini aman dari tombol dan caption
  Instagram Reels. Bila ada inset di kanan atas, logo pindah ke kiri atas. Gaya gelap memakai `logo_terang`.
- **kartu penutup 1,6 detik** setelah narasi selesai: logo besar, nama tim, akun, musik berlanjut, dan bunyi ding.
  Tidak ada logo di awal video, karena detik pertama untuk hook.
- `"merek": false` di naskah mematikan semuanya; `"penutup": false` hanya mematikan kartu penutup.
Pengguna sekarang: Numera Data (@numera_data), untuk Instagram tim. Logo 377 px hanya cukup untuk ukuran kecil;
minta versi ≥1000 px atau SVG bila kartu penutup terlihat buram.

## Pilih gaya dulu: `references/katalog-gaya.md`
Gaya yang sudah siap punya spesifikasi lengkap 11 bagian di `references/gaya/`. Gaya baru dibangun dengan
`references/gaya/_templat.md`, dan idenya boleh diambil dari peta 99 gaya lemo-opuscar di
`references/katalog-lemo.md` (dokumen mereka CC BY-NC: hanya ide, tidak disalin).

Ada ±20 gaya dari channel acuan (diorama 3D, isometrik teknis, potongan lapisan, voxel,
kamera termal, peta kartun, komik noir, pixel-RPG, dll.) beserta status kesiapan dan
perkiraan lama render. Sebelum menulis adegan, tawarkan 2–3 gaya yang cocok dengan topik
(sebut lama rendernya) dan biarkan pengguna memilih. Lihat gambar acuannya di
`references/contoh-gaya/<nama>.jpg` sebelum membangun.

## Mode sinema (diorama 3D) — BAWAAN untuk Shorts/Reels

Pengguna menilai gaya 2D datar "kurang bagus"; acuan mutunya adalah Shorts Motionformat:
diorama 3D di atas meja, kamera yang selalu meluncur pelan, latar buram (DOF), cahaya
hangat dengan bayangan lembut, satu set yang terus berubah (bukan ganti layar), dan teks
narasi serif kata demi kata di kiri atas dengan kata kunci miring emas. Pakai mode ini
kecuali pengguna minta gaya datar.

- `naskah.json`: `"gaya": "sinema"`. Tiap shot boleh punya `"kapsi"` (teks layar);
  `*kata*` = sorot emas miring. Tanpa `kapsi`, dipakai `narasi`.
- `adegan.py` memakai `sn` (scripts/sinema.py), dalam METER (z ke atas, meja di z=0):
  `sn.kotak/silinder/bola/prisma/bidang/cakram/garis/garis_putus/busur/teks3d`,
  `sn.rumah3d/pin/pohon3d`, `sn.bahan(warna, kasar, logam, emisi, alpha, kaca, lapis)`,
  `sn.bahan_kayu/bahan_kertas/bahan_gradasi`, `sn.tata_cahaya`, `sn.cahaya(..., kilau=0)`.
  Animasi: `sn.tumbuh` (sumbu='z' = naik dari meja), `susut`, `jatuh`, `gerak`, `putar`,
  `skala`, `denyut`, `ayun`, `gambar` (garis tergambar), `pudar` (relatif ke alfa asli),
  `nyala`/`nyala_bahan`/`nyala_cahaya`, `kepak`, `terbang`.
- Kamera: `sn.kamera(t, posisi, titik_lihat, lens=, f=)` tiap 3–6 detik; JANGAN biarkan
  diam. f/2–2,8 pada benda berukuran cm memberi kesan miniatur.
- Teks narasi TIDAK dibuat di adegan.py: build.py membuat scene "Final" (rekaman diorama +
  vinyet + strip teks per kata) secara otomatis; render.command/render.bat memakai `-S Final`.
- Contoh lengkap: `assets/contoh-sinema/` (QGIS, 12 shot, portrait).
- Waktu render: lihat tabel "Kualitas render" (sinema `cepat` ±0,8 dtk/frame → video 100 detik ±40 menit).
- Jebakan: benda gepeng (skala 0 di satu sumbu) tetap berbayang → `tumbuh` sudah
  menyembunyikannya sebelum muncul; lampu area tampak sebagai kotak putih di meja mengilap →
  `kilau=0`; label melayang pakai `hadap_kamera=True`; kamera jangan berada di antara
  benda melayang (lihat dari atas-depan, jarak cukup).

## Mode isometrik teknis (`"gaya": "isometrik"`)

Pakai `sn` yang sama, plus: latar gradasi biru tua (Final), benda melayang tanpa lantai,
tanpa DOF, cahaya `sn.tata_cahaya_studio()`, teks narasi `tebal-bawah` (DIN, kuning).
- Per shot di naskah: `"hud": "MASKER N95 › DIBONGKAR"` (bagian terakhir emas) dan
  `"zoom": "×200"`. Top-level `"inset": {"waktu": 3.0, "label": "masker|utuh", "dari": "s02",
  "jari": 0.42}` = lingkaran cuplikan di kanan atas.
- `sn.label(anchor, 'Nama bagian', t, sub='keterangan', t_akhir=)`: titik + garis + teks
  mono di atas pelat gelap; sisi kiri/kanan dipilih otomatis agar muat. anchor = objek
  (mis. `sn.grup` kecil yang di-parent ke bagian) atau titik. KUNCI KAMERA DULU sebelum
  memanggil label (posisinya dihitung dari kamera pada waktu t). t_akhir harus > t.
- `sn.bongkar([(obj, (dx,dy,dz)), ...], t)` / `sn.rakit(...)`; `sn.potong(objs, t)` untuk
  tampilan potongan; `sn.aliran(a, b, t0, t1)` garis-garis aliran bercahaya.
- Pindah skala (mis. ×1 → ×200): bangun dunia mikro jauh (x = 30) lalu kamera "menyelam"
  ke benda dan melompat ke dunia mikro dengan kunci CONSTANT (lihat contoh).
- Contoh: `assets/contoh-isometrik/` (masker N95, 5 shot, ±38 detik).

## Mode komik-noir (`"gaya": "komik"`)

Pakai `sn` yang sama. Tampilan meniru acuan Motionformat: **halaman komik bergulir**, yaitu kolom panel bertumpuk
di kertas krem. Panel aktif ada di tengah dan hidup, panel sebelum dan sesudahnya mengintip di atas dan bawah. Warna
datar (Standard), garis tinta Freestyle, arsiran titik (screentone), aksen **kuning**, dan kotak narasi krem bergaris
kuning (`kotak-noir`, huruf mono, `*kata*` kuning tua) di pojok kiri atas panel.
- **Panel = potongan kamera.** Bangun set terpisah (x = 0, 20, 40, ...) dan potong kamera dengan dua kunci berdempet
  (helper `potong()` di `assets/contoh-komik/adegan.py`). Setiap potongan otomatis jadi panel baru, dan halaman
  bergulir 0,45 detik ke panel itu. Potongan ±1 kali per 1–2 kalimat, sesuai acuan.
- Gambar diam panel tetangga dirender saat build ke `<proyek>/panel/` (beberapa detik per panel). Bingkai panel
  dipotong dari tengah layar, jadi **taruh pokok gambar di tengah 50–60% tinggi layar**. Pinggir atas dan bawah
  terpotong (tinggi panel bergantian 56/50/62% layar, ubah lewat `"tinggi_panel"`).
- Bahan: `sn.bahan_komik(warna)` (terang = warna, bayang tengah = titik screentone, bayang dalam = hitam;
  `pola='garis'` untuk arsiran diagonal), `sn.bahan_aksen(sn.KUNING)`, `sn.sfx('WABAH!', pos, t)`.
- Balon dialog: `sn.balon('Saya|sehat kok!', pos, t, t_akhir, ukuran=0.065, ekor=(0.45, -0.75))`.
  `|` = ganti baris, `ekor` = arah ujung ekor ke mulut tokoh, `pikiran=True` untuk balon pikiran. Taruh di dalam
  area tengah panel dan cek dengan `--cek`. Isi dialog harus sesuai fakta sejarah atau jelas fiktif.
- Cahaya: satu lampu SUN tajam (angle ±1,5°, energi ±3) dari arah kamera agak samping; tanpa `tata_cahaya_studio`.
- Opsi naskah: `"halaman": false` (kembali ke satu panel penuh layar + `kotak-komik`), `tebal_tinta` (1,5),
  `latar_komik` (#1a1a1a, latar di dalam panel), `kertas` (#ece5d6).
- Render ±0,5 dtk/frame (`cepat`) atau ±1 dtk/frame (`penuh`). Panel tetangga berupa gambar diam, jadi
  hampir tidak menambah waktu render.

## Versi portrait (9:16) dari video yang sama
Pengguna sering meminta versi landscape dan portrait sekaligus. Jangan menulis dua adegan terpisah:
1. Tulis satu `adegan.py` yang sadar orientasi:
   - `V = film.H > film.W`.
   - Helper `L(nilai_landscape, nilai_portrait)` untuk setiap posisi, skala, atau ukuran yang berbeda.
   - Judul panjang dipecah dua baris di portrait dengan penanda `|`. Contoh helper `J()` ada di
     `video/qgis-kesehatan/adegan.py` pada proyek pengguna.
2. Buat folder `video/<slug>-portrait/` berisi `naskah.json` hasil salinan (ubah `slug` dan
   `"resolusi": [1080, 1920]`), lalu salin folder `audio/`. Setelah itu jalankan `tts.py`. Hasilnya
   diambil dari cache, jadi tidak ada sintesis ulang.
3. Isi `adegan.py` portrait cukup memanggil file landscape. Variabel `PROYEK` tersedia dari build.py:
   ```python
   import os
   _sumber = os.path.join(PROYEK, '..', '<slug>', 'adegan.py')
   exec(compile(open(_sumber).read(), _sumber, 'exec'))
   ```
4. Kiat tata letak portrait (x ±5,4, y ±9,6):
   - Susun elemen bertumpuk vertikal, bukan berdampingan.
   - Peta lebar bisa diputar 90° lewat fungsi transformasi koordinat `T(x, y) -> (-y*k, x*k)`.
   - Perbesar latar dan tanah agar bagian bawah layar tidak kosong.
   - Judul ditaruh di y sekitar 8,7.

## Format `naskah.json`
```json
{
  "judul": "Kenapa Bulan seperti mengikuti kita?",
  "slug": "bulan-mengikuti",
  "palet": "malam",                     // malam | kertas | stiker | kolase  (lihat gaya.md)
  "warna": {"sorot": "#ffd23f"},        // opsional: timpa warna palet
  "fps": 30,
  "resolusi": [1920, 1080],             // [1080, 1920] untuk Shorts/Reels (layar 10.8 x 19.2 unit)
  "suara": {"mesin": "auto", "edge_voice": "id-ID-GadisNeural", "laju": "+5%",
            "say_voice": "Damayanti", "say_rate": 180,
            "gemini_model": "gemini-2.5-flash-preview-tts", "gemini_voice": "Kore",
            "gemini_gaya": "Bacakan dengan nada ramah dan penuh rasa ingin tahu"},   // mesin: auto | edge | gemini | elevenlabs | say
            // elevenlabs: "eleven_voice": "<voice_id>", "eleven_model": "eleven_multilingual_v2"
  "musik": "musik/latar.mp3",           // opsional; diulang, -7 dB dari narasi, turun 3 dB saat bicara
  "musik_db": -7, "ducking_db": 3.0, "suasana": "hujan+detak", "suasana_db": -22,
  "efek": true, "kepadatan_efek": 12, "volume_efek": 1.0, "lufs": -15,   // lihat "Lapisan suara"
  "font": {"judul": "/path/Fredoka-Bold.ttf"},   // opsional
  "jeda_awal": 0.35, "jeda_akhir": 0.45,
  "shots": [
    {"id": "s01", "narasi": "Teks untuk subtitle.", "ucapan": "(opsional) teks yang dibacakan",
     "visual": "catatan storyboard", "durasi_min": 3.0}
  ]
}
```
(Komentar `//` di atas hanya penjelasan; JSON aslinya tidak boleh berisi komentar.)

## Kesalahan umum
- **Jangan menumpuk dua benda di tempat yang sama** (mis. versi "sakit" 1,06× di atas versi normal). Permukaan yang
  hampir berimpit berebut kedalaman (*z-fighting*) dan berkedip saat dirender. Ganti dengan `susut` yang lama +
  `tumbuh` yang baru di waktu yang sama.
- Gaya komik otomatis memakai bayangan keras tanpa jitter dan tanpa motion blur: shader ambang tajam membuat derau
  bayangan lembut jadi kedip antar-frame.
- Pesan Blender `Warning: degenerated triangle detected, correcting.` saat render komik berasal dari Freestyle
  (benda berskala 0 sebelum `tumbuh`). Tidak berbahaya.
- `kartu_angka` diisi nilai **akhir**, lalu `hitung()` menganimasikannya dari nilai awal.
- Koordinat layar 16:9 adalah x ±9,6 dan y ±5,4. Sisakan margin sekitar 0,6. Judul ada di kiri atas (−9, 4,55).
- Objek yang dibuat lewat `muncul()` otomatis tersembunyi sebelum waktunya, tetapi tetap perlu
  `mk.adegan()` atau `mk.hilang()` agar hilang setelah shot selesai.
- Elemen bergerak lintas shot (mis. mobil berjalan terus) cukup dibuat satu kali dengan `mk.tampil(obj, t0, t1)`.
- Jika kata di `sh.word()` tidak ditemukan, build mencetak PERINGATAN. Cocokkan dengan teks `ucapan`, bukan `narasi`.
- Untuk objek yang digeser lalu diberi `ayun` atau `goyang` pada sumbu yang sama, pecah idle-nya menjadi
  dua rentang (sebelum dan sesudah gerak). Kalau tidak, keyframe idle menimpa gerakannya.
- Anak yang ditambahkan ke sebuah grup **setelah** `mk.tampil(grup, ...)` tidak ikut dibatasi waktunya.
  Panggil `tampil` atau `adegan` setelah semua anak dibuat.
- Judul (`mk.judul`) otomatis menempel di layar, sehingga tetap terlihat walau kamera zoom atau geser.
  Pakai `mk.di_layar(obj)` untuk label atau kartu yang juga harus menempel di layar.
