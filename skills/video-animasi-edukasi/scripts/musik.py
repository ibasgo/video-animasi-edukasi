#!/usr/bin/env python3
"""Buat musik latar instrumental dengan ElevenLabs Music (MEMAKAI KREDIT ElevenLabs pengguna; tanyakan dulu).

  python3 musik.py "<deskripsi gaya musik>" <detik> <nama>
  contoh: python3 musik.py "playful light pizzicato and marimba, 120 BPM, curious, educational" 60 edukasi-ringan

Hasil: ~/.config/video-animasi-edukasi/musik/<nama>.mp3 (pustaka bersama, dipakai ulang di banyak video).
Isi naskah.json: "musik": "~/.config/video-animasi-edukasi/musik/<nama>.mp3" atau path absolut.
Jangan dijalankan ulang untuk "mencoba lagi": setiap panggilan memakai kredit.
"""
import json, os, sys, urllib.request, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tts import eleven_key, ELEVEN_API, CONFIG_DIR

SARAN = ', instrumental only, no vocals, steady background bed for a narrated explainer video, ' \
        'consistent energy, loopable ending'


def buat(prompt, detik, nama):
    out_dir = os.path.join(CONFIG_DIR, 'musik')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, nama + '.mp3')
    if os.path.exists(out):
        print('[musik] sudah ada, tidak dibuat ulang:', out); return out
    body = dict(prompt=prompt + SARAN, music_length_ms=int(detik * 1000), model_id='music_v2_5',
                force_instrumental=True)
    req = urllib.request.Request(ELEVEN_API + '/music?output_format=mp3_44100_128', data=json.dumps(body).encode(),
                                 method='POST', headers={'Content-Type': 'application/json', 'xi-api-key': eleven_key()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            open(out, 'wb').write(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f'ElevenLabs Music gagal ({e.code}): {e.read().decode(errors="replace")[:500]}')
    json.dump({'prompt': prompt, 'detik': detik}, open(out[:-4] + '.json', 'w'), ensure_ascii=False)
    print('[musik] tersimpan:', out)
    return out


if __name__ == '__main__':
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(1)
    buat(sys.argv[1], float(sys.argv[2]), sys.argv[3])
