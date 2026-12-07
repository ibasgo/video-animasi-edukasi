# Menulis naskah dan mencatat sumber

Tulis dalam bahasa Indonesia yang alami untuk audiensnya. “Kamu”, “gak”, dan kalimat pendek cocok untuk banyak
Shorts santai. Untuk audiens sekolah atau profesional, sesuaikan ragam bahasa dan tetap jelaskan istilah baru
lewat gambar, akibat, atau contoh yang dekat.

## Bentuk cerita

1. **Pembuka.** Mulai dari pengalaman, pertanyaan, atau kejadian yang menimbulkan rasa ingin tahu. Beri gambar
   yang langsung menunjukkan pokok pertanyaan.
2. **Perkembangan.** Bawa penonton dari sesuatu yang akrab menuju mekanisme atau perbandingan baru. Beri setiap
   shot satu gagasan utama yang bisa dijelaskan oleh gambar.
3. **Titik balik.** Letakkan temuan atau skala yang mengubah cara penonton memahami pembuka. Tunjukkan lewat
   aksi, contoh, atau data yang bisa diperiksa.
4. **Penutup.** Jawab pertanyaan awal, perlihatkan hasil akhirnya, atau beri satu implikasi praktis yang memang
   mengikuti penjelasan.

Bentuk tersebut bisa menjadi perjalanan, perbandingan sebelum-sesudah, penyelidikan, atau pengungkapan bertahap.
Pertahankan urutan fakta sambil memilih struktur yang sesuai topik. Jika pengguna memberi naskah, bahas perubahan
makna atau klaim saat peninjauan naskah. Perubahan lafal kecil bisa dibuat di `ucapan`.

## Panjang dan waktu aktual

Untuk Shorts sekitar 45–50 detik, pakai 100–110 kata sebagai perkiraan awal dan siapkan ruang memangkas naskah.
Landscape dapat mulai dari 120–220 kata bila cocok dengan durasi yang diminta. Laju pembaca, tanda baca, jeda,
durasi minimum shot, dan kartu penutup memengaruhi panjang akhir. Ukur `timing.json` sesudah sintesis, cek durasi
scene Blender, dan pendekkan bagian berulang atau perpanjang shot penting jika hasil meleset.

Pecah naskah menjadi shot dengan ID unik yang stabil, misalnya `s01`. Satu atau dua kalimat untuk 3–8 detik
sering cukup. Ikuti kebutuhan aksi dan waktu baca jika sebuah shot perlu lebih panjang. Baca keras untuk
menemukan frasa yang kaku dan singkatan yang perlu dieja.

## Field yang berkaitan dengan narasi

| Field shot | Penggunaan |
|---|---|
| `id` | Penghubung ke `timing.json`, rancangan, dan `film.shot()` di adegan. |
| `narasi` | Teks utama. Dipakai sebagai ucapan bawaan dan teks `subtitle.srt`. |
| `ucapan` | Opsional. Lafal yang dikirim ke mesin suara, termasuk ejaan angka atau singkatan. |
| `kapsi` | Opsional untuk gaya yang membangun teks layar otomatis. Boleh diringkas agar cepat dibaca. `*kata*` menandai sorotan. |
| `visual` | Catatan storyboard tentang gambar atau perubahan yang menjelaskan kalimat. |
| `durasi_min` | Durasi minimum shot dalam detik jika penonton perlu waktu melihat aksi atau label. |

Gunakan format angka Indonesia di layar, misalnya `384.400` dan `7,5`. Jika suara salah melafalkan angka, tulis
versi terbaca di `ucapan`, misalnya “tiga ratus delapan puluh empat ribu empat ratus”. Saat mengatur
`sh.word()`, cocokkan dengan kata hasil mesin di `timing.json`. Pastikan perubahan ejaan dan pemendekan
`kapsi` mempertahankan informasi penting dari `narasi`.

### Narasi ekspresif

Gunakan pertanyaan, tanda baca, dan jeda untuk membedakan pembuka, penjelasan, dan titik balik. Kalau pengguna
memilih ElevenLabs dengan `"eleven_model": "eleven_v3"`, coba tag seperti `[curious]`, `[excited]`, atau
`[whispers]` di `ucapan` pada satu atau dua momen yang perlu perubahan nada. Tulis kalimat utuh per shot
karena v3 berjalan tanpa kiriman konteks tetangga dari skrip ini. Simpan teks subtitle yang bersih di
`narasi` dan cek audio klip pertama untuk memastikan tag memberi hasil yang diinginkan.

Sesudah sintesis, dengarkan nama, angka, istilah, dan pemenggalan kalimat. Cek apakah subtitle mencerminkan
ucapan serta apakah kode adegan bisa memakai jangkar kata yang direncanakan. Gunakan [tabel cue](sutradara.md#4-hubungkan-suara-dan-visual-lewat-tabel-cue)
untuk menghubungkan hasil suara dengan aksi.

## Simpan bukti klaim di `fakta.md`

- Kaitkan klaim penting ke ID shot. Utamakan data primer, publikasi, atau lembaga yang kompeten untuk fakta
  teknis, kesehatan, sejarah, dan angka. Catat tautan langsung ke halaman, tabel, atau dataset yang
  mendukung pernyataannya. Catat bagian yang meragukan sebagai hal yang perlu diperiksa.
- Untuk angka, catat satuan, pembulatan, tahun, definisi, penyebut, dan cakupan yang relevan. Analogi hasil hitung
  memerlukan sumber untuk nilai dasarnya dan langkah konversi yang bisa diperiksa. Untuk grafik, simpan
  metadata atau berkas data yang dipakai dan catat perubahan seperti pengelompokan, pemilihan rentang, atau
  penghilangan data kosong.
- Tinjau klaim pada narasi dan visual. Grafik, ikon perbandingan, peta, simulasi, dan rekonstruksi
  dapat menyampaikan klaim secara mandiri. Tandai skema atau ilustrasi bila bentuk, suhu, ukuran, atau
  waktunya hanya pendekatan. Pertahankan skala yang konsisten saat membandingkan keadaan.

| Shot | Klaim | Sumber | Konteks |
|---|---|---|---|
| `s01` | Harapan hidup saat lahir di Indonesia pada 1970 sekitar 53 tahun. | Bank Dunia, seri `SP.DYN.LE00.IN`, [data yang dipakai contoh dataviz](../assets/contoh-dataviz/data.json) | Total populasi Indonesia. Nilai 53,25 tahun dibulatkan untuk narasi. |

## Catat hak dan kredit di `kredit.md`

Untuk musik, foto, font tambahan, peta, data, rekaman, dan aset pihak ketiga yang dipakai, simpan nama berkas,
pembuat, sumber, izin atau lisensi, serta bentuk atribusi yang diperlukan. Catat pemberian izin dari pengguna jika
itu yang menjadi dasar penggunaan. Periksa batas penggunaan pada kanal yang dituju, termasuk monetisasi bila
relevan. Catat materi buatan sendiri dan sumber audio sintetis ketika kanal membutuhkan pengungkapan.

| Berkas atau materi | Pembuat atau sumber | Izin atau lisensi | Kredit |
|---|---|---|---|
| `musik/latar.mp3` | Nama pembuat dan tautan unduhan | Lisensi yang berlaku untuk versi tersebut | Teks atribusi sesuai ketentuan sumber |

Untuk keterangan unggahan, rangkum topik dalam dua atau tiga kalimat, sertakan sumber utama dari `fakta.md`,
dan salin kredit serta pengungkapan yang berlaku dari `kredit.md`. Pakai tagar hanya jika berguna bagi kanal.
