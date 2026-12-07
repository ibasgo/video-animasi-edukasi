#!/usr/bin/env python3
"""Periksa masukan dan hasil produksi tanpa menjalankan Blender atau adegan.py."""

import argparse
import json
import math
import re
import struct
import sys
import wave
from pathlib import Path


GAYA = ('datar', 'sinema', 'isometrik', 'komik', 'termal', 'dataviz', 'dossier')
MESIN = ('auto', 'edge', 'gemini', 'elevenlabs', 'say')
NAMA = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_-]*')
KHUSUS_WINDOWS = {'CON', 'PRN', 'AUX', 'NUL',
                  *(f'{awalan}{n}' for awalan in ('COM', 'LPT') for n in range(1, 10))}
# tts.py membulatkan waktu setiap shot ke tiga angka desimal.
TOLERANSI = 0.003


def angka(nilai, minimum=0):
    if type(nilai) is int:
        return minimum <= nilai <= sys.float_info.max
    return type(nilai) is float and math.isfinite(nilai) and nilai >= minimum


def nama_aman(nilai):
    return (isinstance(nilai, str) and NAMA.fullmatch(nilai)
            and nilai.upper() not in KHUSUS_WINDOWS)


def baca_json(path, galat):
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as exc:
        galat.append(f'{path.name}: JSON tidak valid (baris {exc.lineno}, kolom {exc.colno}).')
        return None
    except (OSError, ValueError) as exc:
        galat.append(f'{path.name}: tidak dapat dibaca ({exc}).')
        return None
    if not isinstance(data, dict):
        galat.append(f'{path.name}: isi harus berupa objek JSON.')
        return None
    return data


def periksa_jeda(data, field, letak, galat):
    for nama in field:
        if nama in data and not angka(data[nama]):
            galat.append(f'{letak}.{nama}: isi dengan detik, minimal 0.')


def periksa_naskah(cfg, galat, peringatan):
    gaya = cfg.get('gaya', 'datar')
    if gaya not in GAYA:
        galat.append(f'naskah.json.gaya: pilih salah satu dari {", ".join(GAYA)}.')
    elif 'gaya' not in cfg:
        peringatan.append('naskah.json.gaya belum diisi. Blender akan memilih datar.')
    if 'slug' in cfg and not nama_aman(cfg['slug']):
        galat.append('naskah.json.slug: pakai huruf Latin, angka, tanda hubung, atau garis bawah. '
                     'Awali dengan huruf atau angka.')
    fps = cfg.get('fps', 30)
    if type(fps) is not int or fps <= 0:
        galat.append('naskah.json.fps: isi dengan bilangan bulat positif.')
    resolusi = cfg.get('resolusi', [1920, 1080])
    if (not isinstance(resolusi, list) or len(resolusi) != 2
            or any(type(sisi) is not int or sisi <= 0 for sisi in resolusi)):
        galat.append('naskah.json.resolusi: isi dengan [lebar, tinggi] dalam piksel positif.')
    suara = cfg.get('suara', {})
    if not isinstance(suara, dict) or suara.get('mesin', 'auto') not in MESIN:
        galat.append(f'naskah.json.suara: isi objek dengan mesin dari {", ".join(MESIN)}.')
    periksa_jeda(cfg, ('jeda_awal', 'jeda_akhir', 'ekor'), 'naskah.json', galat)

    shots = cfg.get('shots')
    if not isinstance(shots, list) or not shots:
        galat.append('naskah.json.shots: tambahkan minimal satu shot.')
        return
    id_terpakai = {'narasi', 'campuran'}  # Nama keluaran audio, bukan nama shot.
    for i, shot in enumerate(shots, start=1):
        letak = f'naskah.json.shots ke-{i}'
        if not isinstance(shot, dict):
            galat.append(f'{letak}: isi dengan objek JSON.')
            continue
        sid = shot.get('id')
        if not nama_aman(sid):
            galat.append(f'{letak}.id: pakai nama berkas yang aman, misalnya s{i:02}.')
        elif sid.casefold() in id_terpakai:
            galat.append(f'{letak}.id: {sid!r} sudah dipakai atau dipesan untuk keluaran audio.')
        else:
            id_terpakai.add(sid.casefold())
        for nama in ('narasi', 'ucapan', 'kapsi'):
            if nama in shot and not isinstance(shot[nama], str):
                galat.append(f'{letak}.{nama}: isi dengan teks.')
        periksa_jeda(shot, ('jeda_awal', 'jeda_akhir', 'durasi_min'), letak, galat)


def periksa_kata(kata, awal, akhir, letak, galat, peringatan):
    if not isinstance(kata, list):
        galat.append(f'{letak}.words: isi daftar dengan waktu setiap kata.')
        return
    sebelumnya = awal - TOLERANSI
    ada_di_luar_audio = False
    for i, item in enumerate(kata, start=1):
        if (not isinstance(item, dict) or not isinstance(item.get('text'), str)
                or not angka(item.get('start')) or not angka(item.get('dur'))):
            galat.append(f'{letak}.words ke-{i}: cek text, start, dan dur.')
            continue
        if item['start'] + TOLERANSI < sebelumnya:
            galat.append(f'{letak}.words ke-{i}: urutkan kata menurut waktu mulai.')
        sebelumnya = item['start']
        ada_di_luar_audio |= (item['start'] < awal - TOLERANSI
                             or item['start'] + item['dur'] > akhir + 0.05)
    if ada_di_luar_audio:
        peringatan.append(f'{letak}: waktu beberapa kata melewati audio. Cek hasil sinkronisasi.')


def periksa_timing(cfg, timing, galat, peringatan):
    total = timing.get('total')
    if not angka(total, minimum=TOLERANSI):
        galat.append('timing.json.total: durasi harus positif. Buat ulang dengan tts.py.')
    if 'fps' in timing and timing['fps'] != cfg.get('fps', 30):
        galat.append('timing.json.fps berbeda dari naskah.json. Jalankan ulang tts.py.')
    shots = timing.get('shots')
    if (not isinstance(shots, list)
            or any(not isinstance(shot, dict) for shot in shots)
            or [shot.get('id') for shot in shots] != [shot['id'] for shot in cfg['shots']]):
        galat.append('timing.json.shots: id dan urutan tidak sesuai naskah.json. Jalankan ulang tts.py.')
        return
    batas = 0
    for teks, shot in zip(cfg['shots'], shots):
        letak = f'timing.json, shot {teks["id"]}'
        if not all(angka(shot.get(k)) for k in ('start', 'dur', 'audio_start', 'audio_dur')):
            galat.append(f'{letak}: cek start, dur, audio_start, dan audio_dur.')
            continue
        awal, dur, mulai_audio, dur_audio = (shot[k] for k in ('start', 'dur', 'audio_start', 'audio_dur'))
        akhir = awal + dur
        if dur <= 0 or awal + TOLERANSI < batas:
            galat.append(f'{letak}: durasi harus positif dan shot tidak boleh bertumpuk.')
        if mulai_audio + TOLERANSI < awal or mulai_audio + dur_audio > akhir + TOLERANSI:
            galat.append(f'{letak}: audio harus berada dalam rentang waktu shot.')
        batas = akhir
        if shot.get('narasi') != teks.get('narasi', '').strip():
            galat.append(f'{letak}: narasi berbeda dari naskah.json. Jalankan ulang tts.py.')
        ucapan = teks.get('ucapan', teks.get('narasi', '').strip())
        if 'ucapan' in shot and shot['ucapan'] != ucapan:
            galat.append(f'{letak}: ucapan berbeda dari naskah.json. Jalankan ulang tts.py.')
        if ucapan.strip() and not dur_audio:
            galat.append(f'{letak}: narasi di naskah belum memiliki durasi audio.')
        kata = shot.get('words', [])
        if dur_audio > 0 and kata == []:
            peringatan.append(f'{letak}: waktu per kata kosong. Cek animasi yang memakai sh.word().')
        periksa_kata(kata, mulai_audio, mulai_audio + dur_audio, letak, galat, peringatan)
    if angka(total) and batas > total + TOLERANSI:
        galat.append('timing.json.total lebih pendek daripada shot terakhir.')


def periksa_audio(path, total, galat):
    try:
        with wave.open(str(path), 'rb') as audio:
            frame, laju = audio.getnframes(), audio.getframerate()
            if frame == 0:
                galat.append(f'{path.name}: WAV kosong. Jalankan ulang tts.py.')
                return
            audio.setpos(frame - 1)
            if len(audio.readframes(1)) != audio.getnchannels() * audio.getsampwidth():
                galat.append(f'{path.name}: data WAV terpotong. Jalankan ulang tts.py.')
            if angka(total) and abs(frame / laju - total) > TOLERANSI:
                galat.append(f'{path.name}: durasi tidak sesuai timing.json. Jalankan ulang tts.py.')
    except (OSError, EOFError, wave.Error) as exc:
        galat.append(f'{path.name}: WAV tidak dapat dibaca ({exc}). Jalankan ulang tts.py.')


def periksa_masukan_build(proyek, cfg, galat, peringatan):
    try:
        compile((proyek / 'adegan.py').read_bytes(), 'adegan.py', 'exec')
    except SyntaxError as exc:
        galat.append(f'adegan.py baris {exc.lineno}: {exc.msg}.')
    except OSError as exc:
        galat.append(f'adegan.py: tidak dapat dibaca ({exc}).')
    timing = baca_json(proyek / 'timing.json', galat)
    if timing is None:
        return
    periksa_timing(cfg, timing, galat, peringatan)
    periksa_audio(proyek / 'audio' / 'narasi.wav', timing.get('total'), galat)
    perlu_subtitle = any(shot.get('narasi', '').strip()
                         and shot.get('ucapan', shot.get('narasi', '')).strip()
                         for shot in cfg['shots'])
    try:
        isi = (proyek / 'subtitle.srt').read_text(encoding='utf-8-sig')
        if perlu_subtitle and not re.search(r'(?m)^\d{2}:\d{2}:\d{2},\d{3} --> ', isi):
            galat.append('subtitle.srt: tidak ada cue untuk narasi. Jalankan ulang tts.py.')
    except (OSError, UnicodeError) as exc:
        galat.append(f'subtitle.srt: tidak dapat dibaca ({exc}). Jalankan ulang tts.py.')


def periksa_hasil(proyek, detik, galat):
    try:
        with (proyek / 'scene.blend').open('rb') as blend:
            header = blend.read(16)
        if len(header) < 16 or not header.startswith((b'BLENDER', b'\x1f\x8b', b'\x28\xb5\x2f\xfd')):
            galat.append('scene.blend: header Blender tidak terbaca. Jalankan ulang build.py.')
    except OSError as exc:
        galat.append(f'scene.blend: tidak dapat dibaca ({exc}). Jalankan build.py.')
    for waktu in detik:
        path = proyek / 'cek' / f't{waktu:07.2f}.png'
        try:
            with path.open('rb') as png:
                header = png.read(24)
            if (len(header) < 24 or header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR'
                    or not all(struct.unpack('>II', header[16:24]))):
                galat.append(f'cek/{path.name}: header PNG tidak valid. Render ulang gambar cek ini.')
        except OSError as exc:
            galat.append(f'cek/{path.name}: tidak dapat dibaca ({exc}). Render ulang gambar cek ini.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('proyek', type=Path, help='Folder proyek yang berisi naskah.json.')
    parser.add_argument('--tahap', choices=('naskah', 'build', 'hasil'), default='naskah')
    parser.add_argument('--cek', help='Untuk tahap hasil, waktu gambar cek dalam detik (misalnya 1.2,4.5).')
    args = parser.parse_args()
    detik = []
    if args.cek is not None:
        if args.tahap != 'hasil':
            parser.error('--cek hanya untuk --tahap hasil.')
        try:
            detik = [float(waktu) for waktu in args.cek.split(',')]
        except ValueError:
            pass
        if not detik or not all(angka(waktu) for waktu in detik):
            parser.error('--cek perlu daftar detik nonnegatif, misalnya 1.2,4.5.')

    galat, peringatan = [], []
    cfg = baca_json(args.proyek / 'naskah.json', galat)
    if cfg is not None:
        periksa_naskah(cfg, galat, peringatan)
    if not galat and args.tahap != 'naskah':
        periksa_masukan_build(args.proyek, cfg, galat, peringatan)
    if args.tahap == 'hasil':
        periksa_hasil(args.proyek, detik, galat)
    for pesan in peringatan:
        print(f'PERINGATAN: {pesan}', file=sys.stderr)
    for pesan in galat:
        print(f'GALAT: {pesan}', file=sys.stderr)
    if galat:
        return 1
    print(f'Validasi {args.tahap} lulus untuk {args.proyek}.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
