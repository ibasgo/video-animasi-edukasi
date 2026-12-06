# Menulis naskah

Gaya bicaranya santai, akrab, dan ingin tahu, seperti ngobrol: "kamu", "gak", "Kenapa sih?", "eh", "Coba lihat…".
Bukan gaya buku teks. Kalimat 5–12 kata, tanpa istilah yang tidak dijelaskan.
**Panjang Shorts: 45–50 detik, ±100–110 kata** (acuan Motionformat, median 48 detik, 127 kata/menit saat bicara,
jeda antarkalimat ±0,4 detik). Video landscape boleh 120–220 kata.

## Struktur (pola keempat video contoh)
1. **Hook pengalaman sehari-hari** (1–2 kalimat): "Pernah perhatikan, saat naik mobil di malam
   hari…" atau "Minggu ini, kamu mungkin sudah makan dinosaurus."
2. **Pertanyaan atau klaim mengejutkan**: "Apa Bulan benar-benar mengikuti kita?" lalu "Tentu tidak."
3. **Kunci jawaban dalam satu kata**: "Rahasianya ada pada satu hal: jarak."
4. **Penjelasan bertahap dengan contoh yang bisa dilihat** (3–5 kalimat). Setiap kalimat punya visualnya sendiri.
5. **Istilah ilmiah** dikenalkan setelah konsepnya dipahami: "Para ilmuwan menyebutnya paralaks gerak."
6. **Angka dan analogi skala**: angka asli, lalu analogi manusiawi ("menyetir 3.500 km, 35 jam
   tanpa berhenti", "naik mobil butuh 170 tahun").
7. **Penutup punchline** yang membalik hook, kadang dengan ajakan berkomentar ("Kamu tim yang mana?").

## Pembuka dan penutup yang dipakai Motionformat
- Pembuka (detik pertama menentukan): klaim mengejutkan ("Cengkih pernah lebih mahal dari emas."),
  pertanyaan sehari-hari ("Nasi sisa semalam, masih aman dimakan, gak?"), POV ("Kalau kamu jadi bakteri…"),
  langsung ke adegan ("Jam 3 pagi, di tengah hutan…"), atau kejadian sehari-hari ("…tiba-tiba, jeglek. Rumah gelap.").
- Penutup: punchline pendek ("Kasus ditutup."), gema pembuka, tips praktis, atau pertanyaan ajakan komentar
  ("Kamu tim yang mana?").

## Narasi ekspresif (ElevenLabs v3)
Uji Des 2026, suara yang sama, kalimat yang sama: `eleven_v3` memberi variasi nada **6,1 semiton**,
`eleven_multilingual_v2` 3,9, dan `eleven_v4` 3,6. Acuan Motionformat 4,3. Jadi untuk narasi yang hidup pakai
`"eleven_model": "eleven_v3"` (stability 0,5). Arahkan dengan tag di field `ucapan` (tag tidak diucapkan, dan tidak
ikut ke subtitle maupun waktu per kata):
- emosi atau cara bicara: `[curious]`, `[excited]`, `[serious]`, `[whispers]`, `[dramatically]`, `[sighs]`,
  `[laughs]`, `[surprised]`; tag berbahasa Indonesia seperti `[berbisik]` juga dipahami;
- jeda: `...` untuk menahan napas, `—` untuk patahan; tanda tanya dan seru benar-benar mengubah intonasi.
- Pakai 1–2 tag per shot, di titik belok saja (hook, kejutan, penutup). Terlalu banyak tag terdengar dibuat-buat.
- v3 tidak memakai konteks kalimat tetangga, jadi tiap shot sebaiknya kalimat utuh.
Contoh: `"ucapan": "[serious] Musim panas 1906... enam dari sebelas penghuni tiba-tiba demam tinggi. [whispers] Dan pelakunya? Ada di dapur."`

## Suara dan efek
Efek bunyi otomatis dipicu oleh kata sorot pertama di `kapsi` (stinger), `sn.sfx` (impact), `sn.label` (tik),
`sn.tumbuh` benda utama (pop), potongan kamera (whoosh), dan riser menjelang shot terakhir. Jadi letakkan `*kata*`
pada kata yang memang ingin ditekankan. Beri dua detik hening (tanpa efek baru) sebelum puncak cerita.

## Aturan
- Pakai format angka Indonesia di `narasi` (384.400, 7,5). Jika TTS salah membaca, eja di `ucapan`.
- Satu shot berisi 1–2 kalimat (3–8 detik) untuk satu ide visual. Tulis rencana visualnya di field `visual`.
- Fakta harus bisa diverifikasi. Bulatkan dengan jujur ("sekitar", "±"), dan simpan sumber untuk deskripsi.
- Hindari kalimat pasif yang panjang dan kata "merupakan". Pilih kata kerja aktif.
- Deskripsi YouTube: 2–3 kalimat ringkasan dengan angka kunci, "Sumber: …", dan 3–5 tagar.
