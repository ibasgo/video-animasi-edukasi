# Konfigurasi dan produksi Blender

Gunakan folder proyek yang dapat dipindahkan sebagai satu kesatuan. Pisahkan aset yang diperlukan untuk merender dari bahan riset yang hanya perlu diberi kredit.

## Naskah JSON

Contoh yang dapat dibaca langsung oleh Python:

```json
{
  "judul": "Kenapa Bulan seperti mengikuti kita?",
  "slug": "bulan-mengikuti",
  "gaya": "datar",
  "palet": "malam",
  "fps": 30,
  "resolusi": [1080, 1920],
  "suara": {"mesin": "auto", "edge_voice": "id-ID-GadisNeural"},
  "jeda_awal": 0.35,
  "jeda_akhir": 0.45,
  "shots": [
    {
      "id": "s01",
      "narasi": "Kenapa Bulan seolah ikut kita?",
      "ucapan": "Kenapa bulan seolah ikut kita?",
      "visual": "Mobil bergerak. Bulan tampak tetap jauh.",
      "durasi_min": 3.0
    }
  ]
}
```

- `slug` dan ID shot dipakai sebagai nama file. Gunakan huruf, angka, tanda hubung, atau garis bawah.
- `narasi` dipakai sebagai teks subtitle, `ucapan` dipakai untuk sintesis dan penanda kata. `kapsi` mengganti teks kapsi 3D dan dapat memakai `*kata*` untuk sorotan. Lihat pengaturan khusus di spesifikasi gaya.
- `durasi_min` mempertahankan waktu layar bila audio singkat. Jeda awal/akhir juga bisa dipasang per shot.
- `palet`, `warna`, dan `font` menimpa pilihan tampilan yang sesuai gaya. Gunakan font bawaan atau simpan font berlisensi bersama proyek. Uji karakter seperti simbol matematika karena font subset dapat kehilangan glif.
- `kualitas` menerima `draf`, `cepat`, `penuh`, atau `ultra`. `cepat` adalah kualitas bawaan.
- Gaya 3D (`sinema`): `kamera_klem: true` memakai handle AUTO_CLAMPED agar kamera tidak melampaui kunci (menembus meja atau kertas) saat gerak cepat. `vinyet: false` mematikan vinyet gelap, cocok dengan `gaya_kapsi: "dataviz"` untuk tampilan kertas terang.

## Suara, musik, dan merek

| Nilai `suara.mesin` | Penggunaan |
|---|---|
| `auto` / `edge` | Edge TTS memakai Internet dan penanda kata dari layanan. Pilihan Indonesia mencakup `id-ID-GadisNeural` dan `id-ID-ArdiNeural`. `laju` dan `nada` menerima nilai seperti `"+5%"` dan `"+0Hz"`. `auto` jatuh ke `say` jika paket Edge tidak tersedia. |
| `say` | Opsi lokal macOS. Cek suara Damayanti tersedia. Timing kata diperkirakan. |
| `gemini` | Gunakan `GEMINI_API_KEY` atau `GOOGLE_API_KEY` milik pengguna, serta `gemini_model`, `gemini_voice`, dan opsional `gemini_gaya`. Nama model bergantung pada layanan. Timing kata diperkirakan. |
| `elevenlabs` | Gunakan `ELEVENLABS_API_KEY` milik pengguna dan `eleven_voice`. Atur `eleven_model` dan `eleven_settings` bila dibutuhkan. Untuk tag ekspresif, lihat [naskah.md](naskah.md). Cek ketentuan atribusi dan penggunaan komersial dari paket yang dipakai. |

Simpan kunci melalui mekanisme lingkungan atau berkas lokal yang diabaikan Git. Pilih layanan berbayar hanya dengan persetujuan. Di Cloud dengan proksi HTTP, Edge memerlukan rute WebSocket:

```sh
WSS_PROXY="${WSS_PROXY:-${HTTPS_PROXY:-${https_proxy:-}}}" python3 "$SK/scripts/tts.py" "$PROYEK"
```

`tempo_suara` (mis. `1.15`) mempercepat atau memperlambat audio yang sudah jadi beserta waktu katanya, tanpa sintesis ulang. Pakai ini bila suara terlalu lambat, terutama Gemini, agar kuota atau kredit tidak terpakai lagi.

`--ulang` membuat semua shot disintesis ulang. Untuk suara pengguna, pastikan `audio/narasi.wav` sesuai dengan `timing.json`, termasuk waktu setiap shot dan kata yang dipakai untuk gerak atau kapsi. Atur ulang cue suara saat berganti pengisi suara.

`bunyi.py` dapat memadukan narasi, efek, suasana, dan musik, lalu menormalkan hasil ke `lufs` (bawaan −15). Periksa apakah build benar-benar memakai `audio/campuran.wav` jika campuran diperlukan. Beberapa gaya menyediakan efek dan suasana bawaan. Gunakan `efek: false` untuk menonaktifkan efek otomatis, `suasana: ""` untuk mengosongkan latar, dan `hening: ["s04"]` untuk memberi ruang sebelum perubahan penting. `musik` menunjuk file lokal. `musik_db`, `ducking_db`, dan `suasana_db` mengatur campuran. Musik bersifat opsional. Baca hak pakai sebelum menyertakan musik dalam proyek.

Merek berasal dari konfigurasi lokal `~/.config/video-animasi-edukasi/merek/merek.json` bila tersedia, dan dipakai untuk gaya 3D. Gunakan merek yang diberikan pengguna untuk proyek tersebut. Set `merek: false` jika proyek perlu bebas dari konfigurasi merek lokal, atau `penutup: false` untuk menghapus kartu penutup saja.

## Blender dan preview

Butuh Blender 5.x dan FFmpeg. Blender 4.3.x memakai nama mesin EEVEE yang berbeda. Cek versi dengan `"$BL" --version`. Pada Linux, gunakan perintah `blender` atau path ke binari Blender 5.x. Pada macOS, path bawaan adalah `/Applications/Blender.app/Contents/MacOS/Blender`. Di Windows, pakai path penuh ke `blender.exe` jika tidak tersedia di PATH, dan jalankan Python sebagai `python` bila perlu.

Untuk Linux tanpa GUI Blender, modul resmi `bpy` 5.x dapat memproses file yang sama. Gunakan Python sesuai wheel, misalnya CPython 3.13 untuk `bpy==5.1.2`. Pastikan `bpy.app.build_options.codec_ffmpeg` dan `bpy.app.build_options.audaspace` aktif. Jika memakai lingkungan Cloud yang disiapkan untuk repo ini:

```sh
/workspace/.video-animasi-tools/bpy/bin/python "$SK/scripts/build.py" -- "$PROYEK" --cek 1.2,4.5
```

Angka `--cek` adalah waktu dalam detik, dipisahkan koma. Gunakan momen dari `timing.json`. Pilih gambar sebelum dan sesudah potongan yang berisiko, serta saat teks berada di layar. Untuk lembar kontak dari folder cek yang baru dibuat:

```sh
ffmpeg -pattern_type glob -i "$PROYEK/cek/t*.png" -vf 'scale=320:-1,tile=3x4' -frames:v 1 "$PROYEK/cek/lembar.jpg"
```

Untuk beberapa orientasi, ubah resolusi di naskah dan uji pergeseran tata letak. Naskah yang identik dapat memakai ulang audio jika pengaturan sintesis sama. Simpan sumber adegan yang digunakan masing-masing versi bersama proyek jika berkas itu juga diserahkan untuk dikembangkan.

## Uji gerak dan MP4

Sesudah build, ambil satu atau dua potongan pendek di sekitar pengungkapan angka atau perpindahan kamera.
Gunakan `render.py` yang dibuat oleh build. Contoh berikut mengambil waktu 20 sampai sebelum 22 detik
dari awal scene. Ganti rentang dengan cue proyek.

```sh
"$BL" -b --factory-startup "$PROYEK/scene.blend" --python-exit-code 1 \
  --python "$PROYEK/render.py" -- draf --detik 20 22
```

Dengan interpreter yang berisi `bpy`, jalankan `python "$PROYEK/render.py" -- draf --detik 20 22`.
Nama potongan memuat rentang frame sumber, sehingga keluaran render penuh tetap terpisah.
Tonton potongan berurutan untuk memeriksa perubahan fokus, benturan teks, dan sinkronisasi suara.

Untuk meninjau MP4 yang sudah ada, buat lembar kontak berlabel dari waktu yang dipilih. Contoh ini mengambil
sampel pembuka dan dua momen berikutnya pada lebar 360 piksel. Opsi `--audio` mengukur loudness dan true peak.

```sh
python3 "$SK/scripts/periksa.py" --video "$HASIL" --detik 0.5,7.4,16.8 \
  --keluar "$PROYEK/cek-video" --audio
```

Lembar, gambar per waktu, dan metadata tersimpan di folder keluaran. FFmpeg perlu filter `drawtext`
untuk label waktu. Catat detik, masalah yang terlihat atau terdengar, perubahan adegan, dan hasil cek ulang.

## Serah terima

Buka `scene.blend` di Blender. Pilih `Final` untuk gaya 3D dan scene aktif untuk gaya datar. Build membuat `render.sh` (Linux/macOS), `render.command` (macOS), dan `render.bat` (Windows). Pada sistem yang memakai nama atau lokasi Blender berbeda, atur `BLENDER_BIN` ke binari Blender 5.x atau `BLENDER_PYTHON` ke interpreter dengan `bpy`. Contoh perintah langsung dengan utilitas `render.py`:

```sh
"$BL" -b --factory-startup "$PROYEK/scene.blend" --python-exit-code 1 --python "$PROYEK/render.py" -- draf
```

Dengan interpreter yang berisi `bpy`, jalankan `python "$PROYEK/render.py" -- draf`. Kualitas `draf` memakai setengah resolusi. `cepat` memakai resolusi penuh dengan sampel rendah, `penuh` memperhalus bayangan, dan `ultra` menaikkan sampel lebih lanjut. Estimasi waktu di log build memakai pembanding Apple M4 dan dapat berbeda jauh dari mesin pengguna. Komik dapat merender gambar panel saat build karena gambar itu dipakai oleh `Final`.

Setelah render selesai, `render.py` otomatis membuat salinan kecil `<slug>-<kualitas>-720.mp4` (sisi pendek 720 px, H.264 CRF 23, faststart, audio disalin) bila `ffmpeg` tersedia. Contoh: 87 detik 1080×1920 turun dari 47 MB menjadi 10 MB, konversi ±45 detik di M4. Kualitas `draf` dilewati karena sudah di bawah 720 px. File 1080p tetap disimpan sebagai master.

Sesudah ada MP4, `python3 "$SK/scripts/periksa.py" "$PROYEK" lembar` membuat lembar kontak dari video terbaru dan `subtitle-tempel` membakar SRT bila FFmpeg mendukung filter `subtitles`. Untuk sampul gaya 3D, lihat penggunaan `scripts/sampul.py` yang mengambil gambar dari `Final` tanpa kapsi. Untuk gaya datar, pilih gambar cek yang sesuai sebagai dasar sampul.

Sebelum membagikan proyek, buka ulang `scene.blend` dan pastikan gambar, font, dan audio yang dirujuk tersedia. Build menaruh font bawaan yang dipakai di `font/`. Jika adegan memakai font lain, sertakan berkasnya jika lisensi mengizinkan, atau pilih font bawaan yang bisa ikut dipindahkan. Berikan SRT terpisah dan sertakan MP4 hanya bila memang dirender dan diperiksa.
