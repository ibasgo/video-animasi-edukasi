# video-animasi-edukasi

Skill Claude Code untuk membuat **video animasi edukasi berbahasa Indonesia**. Skill ini membantu riset, naskah, narasi dengan timing per kata, dan pembuatan proyek Blender. Hasil utama adalah `scene.blend`, audio, aset terkait, dan subtitle SRT yang siap diperiksa dan dirender.

Gunakan 9:16 untuk Shorts/Reels atau 16:9 untuk video mendatar. Pilih diorama sinema, isometrik teknis, motion graphics datar, visualisasi data, dossier investigasi, komik-noir, atau termal sesuai hal yang perlu dipahami penonton.

## Kebutuhan

- Blender **5.x**. Gunakan aplikasi Blender di Linux, macOS, atau Windows. Di Linux tanpa GUI, gunakan modul resmi `bpy` dan versi Python yang cocok dengan wheel.
- Python 3 dan FFmpeg.
- Internet untuk Edge TTS. Edge tidak memerlukan kunci. Gemini dan ElevenLabs bersifat opsional dan memerlukan akses milik pengguna.
- Claude Code untuk memasang dan memanggil plugin. Skrip dapat dijalankan langsung dari checkout.

Font pengganti berlisensi SIL OFL disertakan. Pengaturan proyek, suara, render, dan penggunaan Cloud dijelaskan di [panduan produksi](skills/video-animasi-edukasi/references/produksi.md).

## Pasang di Claude Code

```text
/plugin marketplace add ibasgo/video-animasi-edukasi
/plugin install video-animasi-edukasi@ibasgo
```

Instal FFmpeg melalui pengelola paket sistem. Siapkan paket Edge di folder konfigurasi skill pada Linux atau macOS:

```sh
python3 -m venv ~/.config/video-animasi-edukasi/.venv
~/.config/video-animasi-edukasi/.venv/bin/python -m pip install edge-tts
```

Di Windows, gunakan `python -m venv %USERPROFILE%\.config\video-animasi-edukasi\.venv` dan jalankan `Scripts\python.exe -m pip install edge-tts` dari lingkungan tersebut.

## Pakai

> Buatkan Shorts 9:16 tentang kenapa Bulan seperti mengikuti kita. Gunakan diorama sinema dan tampilkan sumber utama bersama draf naskah.

Setelah naskah disetujui, skill menyusun narasi, merancang ketukan visual, membangun adegan, dan memeriksa beberapa gambar diam. Proyek biasanya berada di `video/<slug>/`. Pertahankan folder audio dan aset bersama `scene.blend`. Buka proyek di Blender lalu pilih **Render → Render Animation**. Pada gaya 3D, pilih scene `Final` terlebih dahulu.

Untuk merender lewat terminal Linux atau macOS, jalankan `./render.sh draf` dari folder proyek setelah build. Di Windows, gunakan `render.bat`.

- [Alur kerja skill](skills/video-animasi-edukasi/SKILL.md)
- [Katalog gaya dan contoh](skills/video-animasi-edukasi/references/katalog-gaya.md)
- [Riset, penyutradaraan, dan pemeriksaan adegan](skills/video-animasi-edukasi/references/sutradara.md)

## Pembaruan

```text
/plugin marketplace update ibasgo
```

Untuk memperbarui plugin yang sudah terpasang, jalankan perintah berikut di terminal, lalu buka kembali sesi Claude Code.

```sh
claude plugin update video-animasi-edukasi@ibasgo
```

Jalankan build kembali dari sumber adegan untuk menerapkan perubahan visual pada proyek Blender lama. Panduan
produksi mencakup potongan uji pendek dari Blender dan pemeriksaan MP4 pada ukuran ponsel.

## Lisensi

Kode berlisensi MIT. Font di `assets/fonts/` berlisensi SIL OFL 1.1. Beberapa prinsip penyutradaraan diadaptasi ke alur kerja Blender setelah mempelajari [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar).
