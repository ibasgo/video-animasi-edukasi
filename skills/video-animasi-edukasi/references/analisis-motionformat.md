# Analisis 25 Shorts Motionformat (Des 2026)

Dibuat dengan `scripts/analisis_referensi.py`: PySceneDetect untuk potongan gambar, Demucs untuk memisah
narator dari musik dan efek bunyi, faster-whisper untuk waktu per kata, librosa untuk efek bunyi, tempo, dan
nada, serta pyloudnorm. Angkanya median dari 25 video (35–169 detik). Klasifikasi jenis efek bunyi masih kasar.
Video referensi hanya untuk analisis lokal dan tidak boleh dipakai ulang.

## Angka acuan (pakai sebagai target)

| Aspek | Median | Rentang | Arti untuk skill |
|---|---|---|---|
| Durasi | 48 dtk | 36–169 | Shorts ±45–50 detik, ±100–110 kata. Naskah kita (65–72 dtk) terlalu panjang. |
| Kecepatan narasi | 127 kata/menit saat bicara | 109–153 | Sama dengan kita. Jangan dipercepat. |
| Jeda antarkalimat | 0,41 dtk | 0,30–0,51 | Jeda pendek dan rapat. Narator bicara ±78% durasi. |
| Variasi nada narator | 4,3 semiton | 3,2–6,5 | Narasi ElevenLabs kita baru 3,6–3,7, lebih datar. Target ≥ 4,3. |
| Nada dasar narator | ±139 Hz | | Suara pria tengah, hangat, tidak terlalu berat. |
| Musik latar | **ada di 25/25 video** | | Wajib. |
| Level musik di bawah suara | −14,6 dB | −32 s/d +1 | Musik pelan dan stabil. |
| Musik dikecilkan saat bicara | hanya 2,7 dB | −2 s/d 7 | Ducking ringan. Level musik dasar memang sudah rendah. |
| Tempo musik | ±120 BPM | 90–225 | Musik ringan, berdenyut, dan cukup bergerak. |
| Efek bunyi | **4 per menit** (median) | 1–23 | Lebih padat pada gaya proses atau mekanis: potongan-lapisan 23, POV 13, Mars 13, noir 9–10, termal 9, timelapse 10. |
| Jenis efek | impact/boom 30%, riser 11%, nada/stinger 53%, pop/klik 5% | | Kebanyakan berupa stinger bernada dan hentakan, bukan klik kecil. |
| Efek di awal kata | 57% | | Efek menempel ke kata kunci yang diucapkan. |
| Efek di potongan gambar | 0% (median) | 0–60% | Kamera jarang dipotong, jadi efek menandai kejadian, bukan potongan. |
| Potongan gambar | 2,4 per menit | 0–28 | 11 dari 25 video **tanpa potongan sama sekali** (satu dunia, kamera terus bergerak). Noir, POV, dan dongeng memotong cepat (0,97–2 dtk). |
| Kekerasan suara | **−18,4 LUFS** | −19,2 s/d −17,8 | Mereka tidak menaikkan ke −14. Target kita −16 s/d −14 (standar YouTube −14). |

## Bahasa dan naskah

- Semua berbahasa Indonesia **santai dan akrab**: "gak", "kamu", "Kenapa sih?", "eh", "Coba lihat…".
  Menyapa penonton langsung, bukan gaya buku teks.
- Jenis pembuka:
  - **klaim mengejutkan**: "Cengkih dari Maluku pernah lebih berharga dari emas."
  - **pertanyaan**: "Nasi sisa semalam, besok paginya masih aman dimakan, gak?"
  - **POV/kamu**: "Kalau kamu lahir jadi Malin Kundang…", "Aku paket online."
  - **langsung ke adegan**: "Jam 3 pagi, di tengah hutan Sumatra…", "Pertarungan! Dimulai!"
  - **kejadian sehari-hari**: "Lagi masak nasi, nyetrika, AC nyala, tiba-tiba… jeglek. Rumah gelap."
- Jenis penutup:
  - punchline pendek: "Kasus ditutup.", "Kebalikan dari bumi!"
  - pertanyaan ajakan komentar: "Jadi, kamu tim tidur siang atau tim kopi?"
  - gema pembuka: "…semuanya berawal dari satu cawan yang lupa dicuci."
  - tips praktis: "Matikan dulu sebagian alat, baru naikkan lagi tuasnya."
- Kalimat pendek (5–12 kata) dan angka konkret ("282 juta", "0,5 × 0,5 meter").

## Gaya visual: catatan per gaya (dari lembar kontak di `references/motionformat/analisis/*_kontak.jpg`, lokal)

- **komik-noir** (nasi, kronologi):
  - beberapa panel dalam satu layar, muncul berurutan, dan kamera berpindah antarpanel;
  - kertas krem dengan aksen **kuning**, bukan oranye;
  - tokoh detektif ilustrasi bertopi fedora, balon dialog, kotak narasi putih bergaris kuning di kiri;
  - arsiran titik-titik (screentone);
  - kata efek bunyi di dalam panel (KLIK!, FWOOSH!, BUANG!, MENGEPUL!);
  - bakteri sebagai tokoh berwajah;
  - jam sebagai penanda waktu;
  - potongan rata-rata 1 detik.
  Sejak v0.5.0 versi kita meniru ini: halaman bergulir, screentone, palet krem-kuning, kotak narasi, dan balon dialog.
  Yang belum ada: tokoh berwajah ekspresif dan jam sebagai penanda waktu (bisa dibuat manual di adegan).
- Video tanpa potongan memakai **satu set yang terus berubah**. Kameranya meluncur, menyelam, dan keluar lagi. Pola ini sudah benar di sinema dan isometrik.

## Kesenjangan skill (urut dampak)

1. **Tidak ada musik latar.** Referensi selalu memakainya.
2. **Tidak ada efek bunyi.** Target 4–10 per menit, menempel pada kata kunci dan kejadian, dengan jenis stinger, impact, riser, dan whoosh.
3. **Narasi kurang ekspresif** (3,6 vs 4,3 semiton) **dan terlalu formal.** Solusinya: ElevenLabs v3/v4 dengan tag audio, plus naskah bergaya santai.
4. **Naskah kepanjangan** (65–72 dtk vs 48 dtk).
5. Komik-noir perlu tata letak multi-panel, palet krem-kuning, balon dialog, dan screentone.
6. Tidak ada mastering kekerasan suara.

Status v0.4.0: nomor 1, 2, 3, dan 6 sudah ditangani (`scripts/bunyi.py`, `eleven_v3` + tag, panduan naskah baru).
Musik tetap harus disediakan pengguna atau dibuat dengan ElevenLabs Music. Nomor 5 masuk tahap berikutnya.

## Ide dari repo terbuka (dipelajari, bukan disalin)

- lemo-opuscar (kode MIT): efek bunyi **disintesis dengan kode** (klik, whoosh, thump, ding, pop, gemuruh), dipicu daftar kejadian berwaktu; campuran akhir memakai kompresi suara lalu loudnorm dua tahap. Dokumennya berlisensi CC BY-NC, jadi hanya idenya yang dipakai:
  - tiga lapisan suara (suasana, aksi, musik);
  - setiap aksi terlihat punya bunyi;
  - dua momen hening sebelum puncak;
  - suara sebagai transisi (J-cut/L-cut).
- Motion-graphics-skill (tanpa lisensi, hanya ide):
  - pola riser → impact → whoosh;
  - bunyi berat bernada rendah dan lambat, bunyi kecil bernada tinggi dan singkat;
  - transien bunyi di frame puncak (±1 frame);
  - narasi 10–15 dB di atas musik;
  - ElevenLabs v3/v4 dengan tag `[curious]`, `[whispers]`, `[dramatically]`, jeda lewat `…` dan `—`;
  - anggaran ±2,4 kata/detik.
