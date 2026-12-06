# video-animasi-edukasi

Plugin Claude Code untuk membuat **video animasi edukasi berbahasa Indonesia** di Blender, dari topik sampai file `scene.blend` siap render:

1. riset fakta dan naskah narasi;
2. suara narasi (Edge TTS gratis, Gemini, atau ElevenLabs) dengan waktu per kata;
3. animasi otomatis di Blender, termasuk teks narasi kata demi kata;
4. Anda merender sendiri di Blender, sehingga kredit Claude tidak terpakai untuk render.

Gaya yang tersedia:
- diorama 3D sinematik;
- isometrik teknis (mesin dibongkar, label garis tipis);
- motion graphics 2D datar atau kertas.

Format video 16:9 atau 9:16 (Shorts/Reels/TikTok).

## Kebutuhan

- **macOS**. Skrip memakai font bawaan macOS (Georgia, DIN Alternate, Andale Mono).
- **Claude Code**: CLI, aplikasi desktop (tab Code), atau ekstensi IDE.
- **Blender 5.x** di `/Applications/Blender.app`.
- **Python 3** dan koneksi internet untuk suara narasi.

## Pasang

Di Claude Code, jalankan:

```
/plugin marketplace add ibasgo/video-animasi-edukasi
/plugin install video-animasi-edukasi@ibasgo
```

Atau lewat terminal:

```bash
claude plugin marketplace add ibasgo/video-animasi-edukasi
```

```bash
claude plugin install video-animasi-edukasi@ibasgo
```

Lalu siapkan paket suara Edge TTS (sekali saja):

```bash
python3 -m venv ~/.config/video-animasi-edukasi/.venv
```

```bash
~/.config/video-animasi-edukasi/.venv/bin/pip install edge-tts
```

## Suara narasi (opsional)

Edge TTS sudah cukup tanpa kunci apa pun. Untuk suara yang lebih natural, siapkan kunci API **milik Anda sendiri**:

- **ElevenLabs** (paling natural). Buat kunci tanpa menyalinnya ke mana pun:
  ```bash
  npx -y @elevenlabs/cli@latest onboard connect --env-path ~/.config/video-animasi-edukasi/.env
  ```
  Paket gratis ElevenLabs wajib mencantumkan atribusi dan tidak untuk komersial.
- **Gemini**: tambahkan `export GEMINI_API_KEY="..."` ke `~/.zshrc`.

Jangan pernah menempelkan kunci API ke chat.

## Pakai

Minta saja ke Claude, misalnya:

> Buatkan video animasi Shorts tentang kenapa langit berwarna biru, gaya diorama 3D.

Claude akan menunjukkan naskah dulu, lalu membuat suara dan adegan. Hasilnya ada di `video/<slug>/`. Render dengan membuka `render.command` (klik dua kali) atau buka `scene.blend` di Blender.

## Update

```
/plugin marketplace update ibasgo
```

## Lisensi

Kode: MIT. Font di `assets/fonts/`: SIL OFL 1.1.
