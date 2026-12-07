"""Dijalankan DI DALAM Blender (headless) untuk MENYUSUN video, bukan merender seluruhnya:

  blender -b --factory-startup --python-exit-code 1 --python build.py -- <folder_proyek> [opsi]
  python build.py -- <folder_proyek> [opsi]   # dengan paket bpy yang sesuai

Hasil:
  <proyek>/scene.blend     adegan lengkap + narasi (+ musik) + pengaturan output MP4.
                           Buka di Blender lalu Render > Render Animation (Ctrl+F12).
  <proyek>/render.sh       launcher terminal Linux/macOS, misalnya ./render.sh draf
  <proyek>/render.command  launcher Finder (macOS) dan render.bat untuk File Explorer (Windows)
  <proyek>/render.py       skrip kualitas yang dipakai oleh launcher
  Video dari launcher tersimpan sebagai <proyek>/<slug>-<kualitas>.mp4 (sudah bersuara).

Opsi:
  --cek 1.5,4,12.3   render BEBERAPA gambar diam pada detik tsb ke <proyek>/cek/ (pemeriksaan visual)
  --render           sekalian render seluruh video sekarang (biasanya biarkan pengguna yang merender)
"""
import bpy, sys, os, json, time, stat
import hashlib
from pathlib import Path
import re
import shlex
import shutil

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    print(__doc__); sys.exit(1)
proj = os.path.abspath(argv[0])
opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import motionkit as mk
import kualitas as kq

cfg = json.load(open(os.path.join(proj, 'naskah.json')))
timing = json.load(open(os.path.join(proj, 'timing.json')))
SINEMA = cfg.get('gaya') in ('sinema', 'isometrik', 'komik', 'termal', 'dataviz', 'dossier')   # 3D: diorama / isometrik teknis
sn = dv = ds = None
if SINEMA:
    import sinema as sn
    if cfg.get('gaya') == 'dataviz':
        import dataviz as dv
    if cfg.get('gaya') == 'dossier':
        import dossier as ds
    film = sn.setup(mk.Film(cfg, timing))
else:
    film = mk.setup(mk.Film(cfg, timing))
sc = bpy.context.scene
slug = cfg.get('slug', os.path.basename(proj))

t_build = time.time()
code = open(os.path.join(proj, 'adegan.py')).read()
g = dict(mk=mk, sn=sn, dv=dv, ds=ds, film=film, bpy=bpy, math=__import__('math'), random=__import__('random'), PROYEK=proj)
exec(compile(code, os.path.join(proj, 'adegan.py'), 'exec'), g)
if dv is not None:
    dv.selesai()
if ds is not None:
    ds.selesai()
mk.bake_teks()
out = sn.final(film, cfg, timing, proj) if SINEMA else sc   # scene yang dirender jadi video
out['slug'] = slug
print(f"[build] adegan dibangun dalam {time.time() - t_build:.1f}s, {len(bpy.data.objects)} objek, "
      f"{sc.frame_end} frame ({film.total:.1f}s)")

# Salin font OFL yang dipakai agar folder proyek bisa dipindahkan bersama asetnya.
font_bawaan = (Path(here).parent / 'assets' / 'fonts').resolve()
folder_font = Path(proj) / 'font'
for font in bpy.data.fonts:
    if font.library or not font.filepath:
        continue
    sumber = Path(bpy.path.abspath(font.filepath)).resolve()
    if sumber.parent != font_bawaan or not sumber.is_file():
        continue
    isi = sumber.read_bytes()
    versi_font = hashlib.sha256(isi).hexdigest()[:12]
    tujuan = folder_font / f'{sumber.stem}-{versi_font}{sumber.suffix}'
    folder_font.mkdir(exist_ok=True)
    if not tujuan.exists():
        tujuan.write_bytes(isi)
    lisensi = folder_font / 'LISENSI.txt'
    if not lisensi.exists():
        shutil.copyfile(font_bawaan / lisensi.name, lisensi)
    font.filepath = str(tujuan)

# ---- output video langsung dari Blender (H.264 + AAC)
r = out.render
if hasattr(r.image_settings, 'media_type'):   # Blender 5.x
    r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.ffmpeg_preset = 'GOOD'
r.ffmpeg.audio_codec = 'AAC'
r.ffmpeg.audio_bitrate = 192
r.ffmpeg.audio_channels = 'STEREO'
r.use_file_extension = True

blend = os.path.join(proj, 'scene.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend, check_existing=False)   # simpan dulu agar path relatif bisa dipakai
r.filepath = f'//{slug}'

# ---- suara: narasi + efek bunyi + musik (ducking saat narator bicara), lihat bunyi.py
se = out.sequence_editor_create()
strips = se.strips if hasattr(se, 'strips') else se.sequences
nar = os.path.join(proj, 'audio', 'narasi.wav')
campuran = None
try:   # narasi + efek bunyi + musik + suasana -> satu trek ternormalisasi (bunyi.py)
    import bunyi
    kej = list(sn.BUNYI) + sn.kejadian_kamera() if SINEMA else []
    kej += [(t, j, k, False) for t, j, k in bunyi.kejadian_naskah(cfg, timing)] if cfg.get('efek', SINEMA) else []
    if not cfg.get('efek', SINEMA):
        kej = [e for e in kej if e[3]]                    # efek otomatis mati: sisakan yang manual
    if kej or cfg.get('musik') or cfg.get('suasana'):
        campuran, info = bunyi.campur(proj, cfg, timing, kej)
        ef = info.get('efek', [])
        print(f"[build] audio dicampur: {len(ef)} efek ({len(ef) / (film.total / 60):.1f}/menit), "
              f"musik: {info.get('musik', 'tidak ada')}, suasana: {info.get('suasana', 'tidak ada')}, LUFS {info['lufs_akhir']}")
        print("[build] efek:", ', '.join(f'{t}s {j}' for t, j in ef))
except Exception as e:
    print(f"[build] PERINGATAN: pencampuran audio gagal ({e}); memakai narasi saja")
    campuran = None
strips.new_sound('narasi', campuran or nar, 40 if SINEMA else 1, 1)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=blend, check_existing=False)
print(f"[build] tersimpan: {blend}")

# ---- skrip render sekali klik, dengan pilihan kualitas (kualitas.py)
blender_bin = bpy.app.binary_path
python_bin = sys.executable if not blender_bin else ''
bawaan = cfg.get('kualitas', 'cepat')
if bawaan not in kq.TINGKAT:
    bawaan = 'cepat'
gaya_q = cfg.get('gaya') if SINEMA else 'datar'
n_frame = out.frame_end - out.frame_start + 1
pilihan = []
for i, q in enumerate(kq.URUTAN, 1):
    m = kq.perkiraan_menit(gaya_q, q, n_frame)
    lama = f'{m:.0f} menit' if m < 90 else f'{m / 60:.1f} jam'
    pilihan.append((i, q, f"{i}) {q:<6} ~{lama:<10} {kq.TINGKAT[q]['ket']}" + ('  [bawaan]' if q == bawaan else '')))
nb = kq.URUTAN.index(bawaan) + 1
shutil.copyfile(kq.__file__, os.path.join(proj, 'render.py'))

menu_sh = '\n'.join(f'echo {shlex.quote("  " + t)}' for _, _, t in pilihan)
kasus_sh = ' '.join(f'{i}) Q={q};;' for i, q, _ in pilihan)
launcher = os.path.join(proj, 'render.sh')
with open(launcher, 'w', encoding='utf-8', newline='\n') as f:
    f.write(f'''#!/usr/bin/env bash
# Perkiraan waktu diukur di Apple M4 untuk {film.total:.0f} detik video.
set -e
cd "$(dirname "$0")"

opsi=()
if [[ ${{1:-}} == --buka ]]; then
    opsi+=(--buka)
    shift
fi
if [[ $# -gt 1 || ${{1:-}} == --help || ${{1:-}} == -h ]]; then
    echo 'Pakai: ./render.sh [draf|cepat|penuh|ultra]'
    [[ $# -le 1 ]]
    exit
fi
Q=${{1:-{bawaan}}}
if [[ $# == 0 && -t 0 ]]; then
    echo 'Pilih kualitas (Enter atau tunggu 20 detik = {bawaan}):'
{menu_sh}
    read -r -t 20 -p 'Nomor: ' P || true
    case "$P" in {kasus_sh} esac
fi
case "$Q" in
    {'|'.join(kq.URUTAN)}) ;;
    *) echo "Kualitas tidak dikenal: $Q" >&2; exit 2 ;;
esac

if [[ -n ${{BLENDER_PYTHON:-}} ]]; then
    exec "$BLENDER_PYTHON" render.py -- "$Q" "${{opsi[@]}}"
fi
blender_bawaan={shlex.quote(blender_bin)}
python_bawaan={shlex.quote(python_bin)}
if [[ -z ${{BLENDER_BIN:-}} && -x "$python_bawaan" ]]; then
    exec "$python_bawaan" render.py -- "$Q" "${{opsi[@]}}"
fi
if [[ ! -x "$blender_bawaan" ]]; then
    blender_bawaan=blender
fi
blender_bin=${{BLENDER_BIN:-$blender_bawaan}}
if ! command -v "$blender_bin" >/dev/null; then
    echo 'Blender tidak ditemukan. Atur BLENDER_BIN atau BLENDER_PYTHON (Python dengan bpy).' >&2
    exit 127
fi
exec "$blender_bin" -b --factory-startup scene.blend --python-exit-code 1 --python render.py -- "$Q" "${{opsi[@]}}"
''')
cmdf = os.path.join(proj, 'render.command')
with open(cmdf, 'w', encoding='utf-8', newline='\n') as f:
    f.write('''#!/usr/bin/env bash
exec "$(dirname "$0")/render.sh" --buka "$@"
''')
for path in (launcher, cmdf):
    os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

# versi Windows: klik dua kali render.bat di File Explorer
batf = os.path.join(proj, 'render.bat')
menu_bat = '\n'.join('echo   ' + re.sub(r'([&|<>()^])', r'^\1', t) for _, _, t in pilihan)
kasus_bat = '\n'.join(f'if %P%=={i} set Q={q}' for i, q, _ in pilihan)
win_blender = blender_bin.replace('%', '%%') if os.name == 'nt' else ''
win_python = python_bin.replace('%', '%%') if os.name == 'nt' else ''
with open(batf, 'w', encoding='utf-8', newline='\r\n') as fb:
    fb.write(f'''@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0" || exit /b 1
echo Pilih kualitas (tunggu 20 detik = {bawaan}):
{menu_bat}
choice /c {''.join(str(i) for i, _, _ in pilihan)} /t 20 /d {nb} /n /m "Nomor: "
set P=%errorlevel%
set Q={bawaan}
{kasus_bat}
if not defined BLENDER_BIN if not defined BLENDER_PYTHON if exist "{win_python}" set "BLENDER_PYTHON={win_python}"
if not defined BLENDER_BIN if exist "{win_blender}" set "BLENDER_BIN={win_blender}"
if not defined BLENDER_BIN set "BLENDER_BIN=blender"
if defined BLENDER_PYTHON (
    "%BLENDER_PYTHON%" render.py -- %Q% --buka
) else (
    "%BLENDER_BIN%" -b --factory-startup scene.blend --python-exit-code 1 --python render.py -- %Q% --buka
)
if errorlevel 1 (
    pause
    exit /b 1
)
pause
''')
print('[build] pilihan kualitas render:'); [print('   ', t) for _, _, t in pilihan]

# ---- pemeriksaan visual: hanya beberapa frame diam
cek = opt('--cek')
if cek:
    dcek = os.path.join(proj, 'cek'); os.makedirs(dcek, exist_ok=True)
    if hasattr(r.image_settings, 'media_type'):
        r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'
    r.resolution_percentage = 50
    sc.render.resolution_percentage = 50
    if SINEMA and out.sequence_editor and any(st.name.endswith('_hidup') for st in out.sequence_editor.strips_all):
        sc.render.resolution_percentage = 100   # halaman komik: potongan panel hidup dihitung pada 100% scene Diorama
    for tok in cek.split(','):
        t = float(tok)
        out.frame_set(film.f(t))
        if SINEMA:
            sc.frame_set(film.f(t))
        r.filepath = os.path.join(dcek, f't{t:07.2f}.png')
        bpy.ops.render.render(write_still=True, scene=out.name)
        print(f"[cek] {r.filepath}")

if '--render' in argv:
    nama_scene = out.name
    bpy.ops.wm.open_mainfile(filepath=blend)
    bpy.ops.render.render(animation=True, scene=nama_scene)
