# Uji kualitas suara

## Bandingkan dua cuplikan jika pilihan suara penting

Ambil 8–12 detik yang berisi pembuka dan satu bagian yang rawan salah, seperti nama tempat, singkatan, atau angka
desimal. Sintesis dua cuplikan sungguhan dengan **teks, tanda baca, dan jeda yang sama**. Dengan Edge TTS, mulai
dengan `id-ID-GadisNeural` dan `id-ID-ArdiNeural` pada laju yang sama. Jika suaranya sudah dipilih, bandingkan
dua laju yang berdekatan dengan satu suara. Dua cuplikan ini dapat dibuat tanpa layanan berbayar.

Buat dua folder uji di luar proyek utama, masing-masing berisi `naskah.json` singkat. Isi `shots` dengan satu
atau dua penggalan dari naskah, lalu ubah hanya `suara.edge_voice` atau `suara.laju` pada salinan kedua.

```sh
python3 "$SK/scripts/tts.py" "$UJI_A"
python3 "$SK/scripts/tts.py" "$UJI_B"
```

Dengarkan kedua `audio/narasi.wav` dengan volume setara. Cek pengucapan, penekanan, batas antarkalimat, dan apakah
pembuka terdengar sesuai audiens. Pilih berdasarkan bagian yang benar-benar terdengar. Jika cuplikan hanya bisa
diukur, laporkan pengukuran dan minta penilaian dengar bila pilihan suara masih menentukan hasil. Untuk konfigurasi
mesin dan akses Edge, lihat [panduan produksi](produksi.md#suara-musik-dan-merek).

## Periksa narasi sebelum menyetel campuran

- Cocokkan angka dan nama di `narasi` dengan lafal di `ucapan`. Jika perlu, eja angka atau pisahkan klausa dengan
  tanda baca lalu jalankan kembali sintesis. Pertahankan isi naskah yang sudah disetujui.
- Gunakan `audio_start`, `audio_dur`, dan `words` dari `timing.json`. Bandingkan awal kata penting dengan awal
  gerak di [tabel cue](sutradara.md#4-hubungkan-suara-dan-visual-lewat-tabel-cue). Untuk menemukan shot yang mungkin
  terlalu padat, hitung perkiraan kata per menit dari `60 × jumlah penanda kata / audio_dur`. Angka ini mencakup
  jeda dalam shot, bergantung pada penanda yang tersedia, dan perlu diperiksa dengan mendengarkan bagian terkait.
- Jika transkripsi luring sudah tersedia, gunakan pada cuplikan atau WAV narasi untuk menandai bagian yang berbeda
  dari `ucapan`. Cek nama, angka, istilah, dan hasil dengan keyakinan rendah secara manual. Jalankan lagi pada hasil
  campuran jika perlu mencari bagian yang tertutup musik atau efek. Kecocokan transkripsi membantu memeriksa kata
  yang dikenali. Dengarkan karakter suara dan tekanan kalimat secara terpisah.

## Ukur berkas yang akan diserahkan

Jalankan pada MP4 akhir atau WAV campuran untuk memeriksa loudness, puncak, dan rentang dinamika.

```sh
ffmpeg -hide_banner -nostats -i "$HASIL" -map 0:a:0 \
  -af 'loudnorm=I=-15:TP=-1:LRA=10:print_format=json' -f null -
ffmpeg -hide_banner -nostats -i "$HASIL" -map 0:a:0 \
  -af 'silencedetect=noise=-36dB:d=0.35' -f null -
```

Baca `input_i` (LUFS), `input_tp` (dBTP), dan `input_lra` (LU) untuk nilai berkas masukan. Campuran repo
menargetkan sekitar −15 LUFS dan puncak maksimal −1 dBTP. `silencedetect` menandai rentang dengan level di bawah
ambang selama waktu tertentu. Pada berkas campuran, musik dan suasana dapat mengisi jeda narator. Ukur WAV
narasi tersendiri untuk melihat jeda suara pembaca. Setel keseimbangan musik dan efek jika kata penting
terdengar lebih jelas pada WAV narasi. Nilai pengucapan dan intonasi dengan mendengarkan cuplikan. Tinjau
sinkronisasi dengan memutar cuplikan gambar bersama audionya.

Panduan ini mengadaptasi gagasan uji suara per bagian dan pemeriksaan audio akhir dari
[lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/TECHNIQUE.md#4-voice).
