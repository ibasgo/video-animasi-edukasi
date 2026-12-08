"""Tingkat kualitas render dan perintah yang disalin ke folder proyek oleh build.py.

  blender -b --factory-startup scene.blend --python-exit-code 1 --python render.py -- draf
  python render.py -- draf   # dengan paket bpy yang sesuai
  python render.py -- draf --detik 20 22   # potongan untuk mengecek gerak dan suara

Waktu per frame diukur di Apple M4 (Des 2026), 1080x1920, EEVEE. Mesin lain bisa lebih cepat/lambat.
"""
import argparse
from fractions import Fraction
from math import ceil, isfinite
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import bpy

TINGKAT = {
    #          resolusi %  sampel  sinar/langkah bayangan  motion blur
    'draf':  dict(persen=50, sampel=4, sinar=1, langkah=2, blur=False,
                  ket='setengah resolusi, untuk mengecek gerak & suara'),
    'cepat': dict(persen=100, sampel=12, sinar=1, langkah=4, blur=False,
                  ket='resolusi penuh dengan sampel rendah'),
    'penuh': dict(persen=100, sampel=32, sinar=2, langkah=6, blur=True,
                  ket='lebih halus, motion blur (kecuali komik)'),
    'ultra': dict(persen=100, sampel=64, sinar=3, langkah=8, blur=True,
                  ket='paling halus; bedanya tipis dari penuh'),
}
URUTAN = ['draf', 'cepat', 'penuh', 'ultra']

# detik per frame di Apple M4, diukur 7 Des 2026 (rata-rata 6 frame, +10% untuk muat scene & encode video)
DETIK_PER_FRAME = {
    'sinema':    {'draf': 0.39, 'cepat': 0.80, 'penuh': 2.27, 'ultra': 5.2},
    'isometrik': {'draf': 0.21, 'cepat': 0.52, 'penuh': 1.13, 'ultra': 2.4},
    'komik':     {'draf': 0.25, 'cepat': 0.53, 'penuh': 0.96, 'ultra': 1.65},
    'dataviz':   {'draf': 0.2, 'cepat': 0.45, 'penuh': 1.0, 'ultra': 2.0},    # perkiraan awal
    'dossier':   {'draf': 0.15, 'cepat': 0.3, 'penuh': 0.6, 'ultra': 1.2},     # perkiraan: datar, ortografis
    'termal':    {'draf': 0.2, 'cepat': 0.45, 'penuh': 0.9, 'ultra': 1.7},    # perkiraan awal
    'datar':     {'draf': 0.1, 'cepat': 0.35, 'penuh': 0.6, 'ultra': 1.1},     # perkiraan, belum diukur
}


def perkiraan_menit(gaya, nama, n_frame):
    g = gaya if gaya in DETIK_PER_FRAME else 'datar'
    return DETIK_PER_FRAME[g][nama] * n_frame / 60


def terapkan_scene(sc, nama, komik=False):
    """Atur scene 3D (EEVEE): sampel, bayangan, motion blur."""
    q = TINGKAT[nama]
    e = sc.eevee
    e.taa_render_samples = q['sampel']
    sinar, langkah = (1, 1) if komik else (q['sinar'], q['langkah'])
    for k, v in (('shadow_ray_count', sinar), ('shadow_step_count', langkah)):
        if hasattr(e, k):
            setattr(e, k, v)
    sc.render.use_motion_blur = q['blur'] and not komik


def terapkan(nama):
    """Dipanggil saat render: atur semua scene lalu ganti nama file keluaran menjadi <slug>-<nama>."""
    q = TINGKAT[nama]
    final = bpy.data.scenes.get('Final')
    dio = bpy.data.scenes.get('Diorama')
    if dio is not None:
        terapkan_scene(dio, nama, komik=bool(dio.get('komik')))
        dio.render.resolution_percentage = 100     # strip scene ikut persen scene Final
    out = final or bpy.context.scene
    if final is None and out.render.engine == 'BLENDER_EEVEE':
        terapkan_scene(out, nama)
    out.render.resolution_percentage = q['persen']
    slug = out.get('slug') or bpy.path.basename(bpy.data.filepath).rsplit('.', 1)[0]
    out.render.filepath = f'//{slug}-{nama}'
    print(f'[kualitas] {nama}: {q["ket"]}')
    return out


def salinan_720(sumber, lebar, tinggi):
    """Salinan kecil untuk unggah/kirim: sisi pendek 720 px, H.264 CRF 23 + faststart, audio disalin.
    Butuh ffmpeg di PATH; dilewati bila sisi pendek video sudah <= 720 (mis. draf)."""
    if min(lebar, tinggi) <= 720:
        return None
    ff = shutil.which('ffmpeg') or next((p for p in ('/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg')
                                         if os.path.exists(p)), None)
    if ff is None:
        print('ffmpeg tidak ditemukan: salinan 720p dilewati.', file=sys.stderr)
        return None
    skala = 'scale=720:-2' if lebar < tinggi else 'scale=-2:720'
    tujuan = sumber.with_name(sumber.stem + '-720.mp4')
    sementara = tujuan.with_name('.' + tujuan.name)
    hasil = subprocess.run([ff, '-y', '-loglevel', 'error', '-i', str(sumber), '-vf', skala + ':flags=lanczos',
                            '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                            '-c:a', 'copy', '-movflags', '+faststart', str(sementara)])
    if hasil.returncode != 0 or not sementara.exists():
        print('Salinan 720p gagal dibuat; video utama tetap aman.', file=sys.stderr)
        sementara.unlink(missing_ok=True)
        return None
    sementara.replace(tujuan)
    return tujuan


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser(description='Render scene.blend menjadi MP4 H.264/AAC.')
    parser.add_argument('kualitas', choices=URUTAN)
    parser.add_argument('--detik', nargs=2, type=float, metavar=('AWAL', 'AKHIR'),
                        help='render potongan dari AWAL (termasuk) hingga AKHIR (tidak termasuk)')
    parser.add_argument('--buka', action='store_true', help='buka hasil di macOS atau Windows')
    args = parser.parse_args(argv)

    if not bpy.data.filepath:
        blend = Path(__file__).resolve().with_name('scene.blend')
        if not blend.is_file():
            parser.error(f'Berkas tidak ditemukan: {blend}')
        bpy.ops.wm.open_mainfile(filepath=str(blend))
    out = terapkan(args.kualitas)
    tujuan = Path(bpy.path.abspath(out.render.filepath) + '.mp4')
    if args.detik is not None:
        awal, akhir = args.detik
        if not isfinite(akhir) or not 0 <= awal < akhir:
            parser.error('--detik membutuhkan 0 <= AWAL < AKHIR dengan angka yang terbatas.')

        fps = out.render.fps / Fraction(str(out.render.fps_base))
        durasi = (out.frame_end - out.frame_start + 1) / fps
        awal_frame = ceil(Fraction(str(awal)) * fps)
        akhir_frame = ceil(Fraction(str(akhir)) * fps) - 1
        if Fraction(str(akhir)) > durasi:
            parser.error(f'AKHIR di luar durasi scene ({float(durasi):.6g} detik).')
        if awal_frame > akhir_frame:
            parser.error('Rentang --detik tidak memuat satu frame pun.')

        frame_asal = out.frame_start
        out.frame_start = frame_asal + awal_frame
        out.frame_end = frame_asal + akhir_frame
        out.frame_step = 1
        tujuan = tujuan.with_stem(f'{tujuan.stem}-cek-f{out.frame_start:04d}-{out.frame_end:04d}')
        print(f'[kualitas] potongan {awal:g}–{akhir:g} detik, frame {out.frame_start}–{out.frame_end}')

    # Blender menambahkan rentang frame ke nama MP4. Folder sementara menjaga hasil lama jika render gagal.
    with TemporaryDirectory(prefix='.render-', dir=tujuan.parent) as sementara:
        out.render.filepath = str(Path(sementara) / tujuan.stem)
        hasil = bpy.ops.render.render(animation=True, scene=out.name)
        video = list(Path(sementara).glob('*.mp4'))
        if hasil != {'FINISHED'} or len(video) != 1 or not video[0].stat().st_size:
            raise RuntimeError('Render tidak menghasilkan satu MP4 yang lengkap.')
        video[0].replace(tujuan)

    print(f'Selesai: {tujuan}')
    if args.detik is None:
        r = out.render
        kecil = salinan_720(tujuan, r.resolution_x * r.resolution_percentage // 100,
                            r.resolution_y * r.resolution_percentage // 100)
        if kecil:
            print(f'Salinan 720p: {kecil} ({kecil.stat().st_size / 1e6:.1f} MB)')
    if args.buka:
        try:
            if sys.platform == 'darwin':
                subprocess.run(['open', str(tujuan)], check=True)
            elif os.name == 'nt':
                os.startfile(tujuan)
        except (OSError, subprocess.CalledProcessError) as e:
            print(f'Video tersimpan tetapi tidak dapat dibuka otomatis: {e}', file=sys.stderr)


if __name__ == '__main__':
    main()
