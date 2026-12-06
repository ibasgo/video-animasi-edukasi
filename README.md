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

- **macOS atau Windows 10/11**.
- **Claude Code**: CLI, aplikasi desktop (tab Code), atau ekstensi IDE.
- **Blender 5.x**:
  - macOS: di `/Applications/Blender.app`;
  - Windows: pasang dari blender.org; lokasi bawaannya `C:\Program Files\Blender Foundation\`.
- **Python 3**, **ffmpeg**, dan koneksi internet untuk suara narasi.

Font yang dibutuhkan sudah ikut di plugin. Georgia, DIN Alternate, atau Andale Mono dipakai bila tersedia di sistem; bila tidak, plugin memakai font pengganti yang ikut di dalamnya.

## Pasang

Di Claude Code, jalankan:

```
/plugin marketplace add ibasgo/video-animasi-edukasi
/plugin install video-animasi-edukasi@ibasgo
```

Lalu siapkan ffmpeg dan paket suara Edge TTS (sekali saja).

### macOS

```bash
brew install ffmpeg
```

```bash
python3 -m venv ~/.config/video-animasi-edukasi/.venv
```

```bash
~/.config/video-animasi-edukasi/.venv/bin/pip install edge-tts
```

### Windows (Command Prompt)

```bat
winget install ffmpeg
```

```bat
python -m venv %USERPROFILE%\.config\video-animasi-edukasi\.venv
```

```bat
%USERPROFILE%\.config\video-animasi-edukasi\.venv\Scripts\pip install edge-tts
```

Tutup lalu buka lagi terminal setelah memasang ffmpeg supaya perintahnya dikenali.

## Suara narasi (opsional)

Edge TTS sudah cukup tanpa kunci apa pun. Untuk suara yang lebih natural, siapkan kunci API **milik Anda sendiri**:

- **ElevenLabs** (paling natural). Buat kunci tanpa menyalinnya ke mana pun:
  ```bash
  npx -y @elevenlabs/cli@latest onboard connect --env-path ~/.config/video-animasi-edukasi/.env
  ```
  Di Windows ganti `~` dengan `%USERPROFILE%`.
  Paket gratis ElevenLabs wajib mencantumkan atribusi dan tidak untuk komersial.
- **Gemini**:
  - macOS: tambahkan `export GEMINI_API_KEY="..."` ke `~/.zshrc`;
  - Windows: `setx GEMINI_API_KEY "..."`, lalu buka terminal baru.

Jangan pernah menempelkan kunci API ke chat.

## Pakai

Minta saja ke Claude, misalnya:

> Buatkan video animasi Shorts tentang kenapa langit berwarna biru, gaya diorama 3D.

Claude akan menunjukkan naskah dulu, lalu membuat suara dan adegan. Hasilnya ada di `video/<slug>/`. Render dengan cara klik dua kali `render.command` (macOS) atau `render.bat` (Windows), atau buka `scene.blend` di Blender.

## Update

```
/plugin marketplace update ibasgo
```

## Lisensi

Kode: MIT. Font di `assets/fonts/`: SIL OFL 1.1.
