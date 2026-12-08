#!/usr/bin/env python3
"""Tinjau MP4 pada detik yang dipilih, dengan lebar video 360 piksel.

    python3 periksa.py --video hasil.mp4 --detik 0.5,7.4,16.8 --keluar cek-video

Hasilnya lembar.png, satu PNG per waktu, dan audit-video.json. Jika folder
keluaran sudah ada, hasil baru disimpan dalam subfolder terpisah.
Tambahkan --audio untuk mengukur LUFS terintegrasi dan true peak.

Perintah lama masih tersedia:
    python3 periksa.py <folder_proyek> lembar
    python3 periksa.py <folder_proyek> subtitle-tempel
"""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory


def jalankan(perintah, konteks, cwd=None):
    try:
        proses = subprocess.run(perintah, cwd=cwd, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise ValueError(f'{perintah[0]} tidak ditemukan di PATH.') from exc
    if proses.returncode:
        pesan = '\n'.join(proses.stderr.strip().splitlines()[-4:])
        raise ValueError(f'{konteks}: {pesan or f"kode keluar {proses.returncode}"}')
    return proses


def angka(isi):
    try:
        nilai = float(Fraction(str(isi)))
    except (ValueError, ZeroDivisionError, OverflowError):
        return None
    return nilai if math.isfinite(nilai) else None


def metadata(video):
    bagian = ('stream=index,codec_type,codec_name,width,height,avg_frame_rate,duration,sample_rate,channels'
              ':stream_disposition=attached_pic:stream_side_data=rotation:format=duration')
    proses = jalankan(['ffprobe', '-v', 'error', '-show_entries', bagian, '-of', 'json', str(video)],
                      'Tidak dapat membaca metadata video')
    data = json.loads(proses.stdout)
    streams = data.get('streams', [])
    gambar = next((s for s in streams if s.get('codec_type') == 'video'
                   and not s.get('disposition', {}).get('attached_pic')), None)
    if gambar is None:
        raise ValueError('Berkas tidak memiliki trek video.')
    durasi = angka(gambar.get('duration')) or angka(data.get('format', {}).get('duration'))
    if durasi is None or durasi <= 0:
        raise ValueError('Durasi trek video tidak dapat ditentukan.')
    rotasi = next((s['rotation'] for s in gambar.get('side_data_list', []) if 'rotation' in s), 0)
    lebar, tinggi = gambar['width'], gambar['height']
    if rotasi % 180:
        lebar, tinggi = tinggi, lebar
    suara = next((s for s in streams if s.get('codec_type') == 'audio'), None)
    return {
        'video': video.name,
        'durasi_detik': durasi,
        'lebar': lebar,
        'tinggi': tinggi,
        'fps': angka(gambar.get('avg_frame_rate')),
        'kodek': gambar.get('codec_name'),
        'audio': {
            'kodek': suara.get('codec_name'),
            'sample_rate': angka(suara.get('sample_rate')),
            'kanal': suara.get('channels'),
        } if suara else None,
    }, gambar['index'], suara['index'] if suara else None


def ukur_audio(video, trek):
    # framelog=verbose membatasi keluaran ke ringkasan pada loglevel info.
    hasil = jalankan(['ffmpeg', '-hide_banner', '-nostdin', '-v', 'info', '-i', str(video),
                      '-map', f'0:{trek}', '-af', 'ebur128=framelog=verbose:peak=true', '-f', 'null', '-'],
                     'Pengukuran audio gagal')
    ringkasan = hasil.stderr.rsplit('Summary:', 1)[-1]
    lufs = re.search(r'\bI:\s+(-?\d+(?:\.\d+)?)\s+LUFS', ringkasan)
    puncak = re.search(r'\bPeak:\s+(-?\d+(?:\.\d+)?|-inf)\s+dBFS', ringkasan)
    if not lufs or not puncak:
        raise ValueError('FFmpeg tidak mengembalikan ringkasan loudness audio.')
    return {'lufs_terintegrasi': float(lufs[1]), 'true_peak_dbtp': angka(puncak[1])}


def ambil_frame(video, trek, detik, nomor, durasi, fps, kerja):
    nama = f'frame-{nomor:02d}.png'
    efek = ('scale=360:-2:flags=lanczos,setsar=1,pad=iw:ih+36:0:0:color=0x172033,'
            f'drawtext=fontfile=label.ttf:text={detik:.3f} s:fontcolor=white:fontsize=16:x=12:y=h-26')

    def ambil(t):
        jalankan(['ffmpeg', '-hide_banner', '-nostdin', '-v', 'error', '-ss', f'{t:.6f}', '-i', str(video),
                  '-map', f'0:{trek}', '-vf', efek, '-frames:v', '1', '-threads', '1', '-y', nama],
                 f'Gagal mengambil frame {detik:g} detik (FFmpeg perlu filter drawtext)', cwd=kerja)

    path = kerja / nama
    ambil(detik)
    # Sekitar akhir file, -ss dapat jatuh sesudah PTS frame terakhir.
    jarak_frame = 1 / (fps or 30)
    mundur = not path.is_file() and durasi - detik <= jarak_frame + 0.01
    if mundur:
        ambil(max(0, detik - jarak_frame))
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Tidak ada frame video pada {detik:g} detik.')
    return nama, mundur


def audit(args):
    video = args.video.resolve()
    if not video.is_file():
        raise ValueError(f'Video tidak ditemukan: {video}')
    ringkasan, trek, trek_audio = metadata(video)
    durasi, fps = ringkasan['durasi_detik'], ringkasan['fps']
    detik = [angka(v.strip()) for v in args.detik.split(',')]
    if len(detik) > 12:
        raise ValueError('Pilih paling banyak 12 waktu untuk satu lembar cek.')
    if any(t is None or t < 0 or t >= durasi for t in detik):
        raise ValueError(f'Isi --detik dengan waktu 0 hingga kurang dari {durasi:g} detik.')
    if args.audio and trek_audio is not None:
        ringkasan['audio'].update(ukur_audio(video, trek_audio))

    keluar = args.keluar.resolve()
    if keluar.exists() and not keluar.is_dir():
        raise ValueError(f'Lokasi keluaran bukan folder: {keluar}')
    keluar.parent.mkdir(parents=True, exist_ok=True)
    ringkasan['sampel'] = []
    with TemporaryDirectory(prefix='audit-video-', dir=keluar.parent) as sementara:
        kerja = Path(sementara)
        font = Path(__file__).resolve().parent.parent / 'assets' / 'fonts' / 'JetBrainsMono-Regular.ttf'
        shutil.copyfile(font, kerja / 'label.ttf')
        for nomor, waktu in enumerate(detik, start=1):
            nama, akhir = ambil_frame(video, trek, waktu, nomor, durasi, fps, kerja)
            ringkasan['sampel'].append({'detik': waktu, 'berkas': nama, 'frame_akhir': akhir})
            if akhir:
                print(f'{waktu:g} detik: memakai frame di dekat akhir video.', file=sys.stderr)
        kolom = min(len(detik), 3)
        baris = math.ceil(len(detik) / kolom)
        jalankan(['ffmpeg', '-hide_banner', '-nostdin', '-v', 'error', '-framerate', '1',
                  '-start_number', '1', '-i', 'frame-%02d.png', '-vf',
                  f'tile={kolom}x{baris}:padding=4:margin=4:color=0x172033',
                  '-frames:v', '1', '-threads', '1', 'lembar.png'], 'Gagal menyusun lembar cek', cwd=kerja)
        (kerja / 'label.ttf').unlink()
        (kerja / 'audit-video.json').write_text(json.dumps(ringkasan, ensure_ascii=False, indent=2) + '\n',
                                                encoding='utf-8')
        tujuan = keluar / kerja.name if keluar.exists() else keluar
        kerja.rename(tujuan)

    print(f'{ringkasan["lebar"]}×{ringkasan["tinggi"]}, {durasi:g} detik. '
          f'{len(detik)} sampel berlabel, lebar video 360 piksel.')
    if args.audio and ringkasan['audio']:
        suara = ringkasan['audio']
        puncak = suara['true_peak_dbtp']
        print(f'Audio {suara["lufs_terintegrasi"]:g} LUFS, true peak '
              f'{f"{puncak:g} dBTP" if puncak is not None else "−∞ dBTP"}.')
    print(f'Lembar cek: {tujuan / "lembar.png"}')
    print(f'Metadata: {tujuan / "audit-video.json"}')


def perintah_lama(argv):
    proyek = Path(argv[0]).resolve()
    aksi = argv[1] if len(argv) > 1 else 'lembar'
    cfg = json.loads((proyek / 'naskah.json').read_text(encoding='utf-8'))
    slug = cfg.get('slug', proyek.name)
    video = [p for p in proyek.glob(f'{slug}*.mp4')
             if not p.name.endswith('_sub.mp4') and not re.search(r'-cek-f\d+-\d+$', p.stem)]
    if not video:
        raise ValueError(f'Belum ada video {slug}*.mp4 di {proyek}. Render dulu di Blender.')
    terbaru = max(video, key=lambda p: p.stat().st_mtime)
    dasar = ['ffmpeg', '-y', '-loglevel', 'error', '-i', str(terbaru)]
    if aksi == 'lembar':
        hasil = proyek / 'lembar_kontak.jpg'
        jalankan(dasar + ['-vf', 'fps=1/3:start_time=0:round=up,scale=480:-1,tile=4x8',
                          '-frames:v', '1', '-threads', '1', '-update', '1', str(hasil)],
                 'Gagal membuat lembar kontak')
    elif aksi == 'subtitle-tempel':
        hasil = proyek / f'{slug}_sub.mp4'
        jalankan(dasar + ['-vf', "subtitles=subtitle.srt:force_style='FontSize=20,Outline=2,MarginV=40'",
                          '-c:a', 'copy', str(hasil)], 'Gagal menempel subtitle', cwd=proyek)
    else:
        raise ValueError('Pilih lembar atau subtitle-tempel.')
    print(hasil)


def main(argv):
    try:
        if argv and not argv[0].startswith('-'):
            perintah_lama(argv)
        else:
            parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
            parser.add_argument('--video', required=True, type=Path, help='Berkas MP4 yang akan diperiksa.')
            parser.add_argument('--detik', required=True, help='Daftar waktu dipisah koma, misalnya 0.5,6,12.4.')
            parser.add_argument('--keluar', required=True, type=Path, help='Folder untuk hasil audit.')
            parser.add_argument('--audio', action='store_true', help='Ukur loudness dengan membaca trek audio penuh.')
            audit(parser.parse_args(argv))
    except (OSError, ValueError) as exc:
        print(f'GALAT: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
