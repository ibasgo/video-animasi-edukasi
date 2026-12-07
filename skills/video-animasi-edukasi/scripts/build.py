"""Dijalankan DI DALAM Blender (headless) untuk MENYUSUN video, bukan merender seluruhnya:

  Blender -b --factory-startup --python build.py -- <folder_proyek> [opsi]

Hasil:
  <proyek>/scene.blend     adegan lengkap + narasi (+ musik) + pengaturan output MP4.
                           Buka di Blender lalu Render > Render Animation (Ctrl+F12).
  <proyek>/render.command  (macOS, klik dua kali di Finder) dan render.bat (Windows, klik dua kali
                          di File Explorer) untuk render tanpa membuka Blender.
  Video jadi tersimpan sebagai <proyek>/<slug>.mp4 (sudah bersuara).

Opsi:
  --cek 1.5,4,12.3   render BEBERAPA gambar diam pada detik tsb ke <proyek>/cek/ (pemeriksaan visual)
  --render           sekalian render seluruh video sekarang (biasanya biarkan pengguna yang merender)
"""
import bpy, sys, os, json, time, stat

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    print(__doc__); sys.exit(1)
proj = os.path.abspath(argv[0])
opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import motionkit as mk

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
print(f"[build] adegan dibangun dalam {time.time() - t_build:.1f}s, {len(bpy.data.objects)} objek, "
      f"{sc.frame_end} frame ({film.total:.1f}s)")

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
import kualitas as kq
blender_bin = bpy.app.binary_path
scene_opt = f' -S {out.name}' if SINEMA else ''
bawaan = cfg.get('kualitas', 'cepat') if cfg.get('kualitas', 'cepat') in kq.TINGKAT else 'cepat'
gaya_q = cfg.get('gaya') if SINEMA else 'datar'
nf = out.frame_end
pilihan = []
for i, q in enumerate(kq.URUTAN, 1):
    m = kq.perkiraan_menit(gaya_q, q, nf)
    lama = f'{m:.0f} menit' if m < 90 else f'{m / 60:.1f} jam'
    pilihan.append((i, q, f"{i}) {q:<6} ±{lama:<10} {kq.TINGKAT[q]['ket']}" + ('  [bawaan]' if q == bawaan else '')))
nb = kq.URUTAN.index(bawaan) + 1
out['slug'] = slug                     # dipakai kualitas.terapkan saat render
cmdf = os.path.join(proj, 'render.command')
menu_sh = '\n'.join(f'echo "  {t}"' for _, _, t in pilihan)
kasus_sh = ' '.join(f'{i}) Q={q};;' for i, q, _ in pilihan)
open(cmdf, 'w').write(f'''#!/bin/bash
# Klik dua kali untuk merender video ini dengan Blender (tanpa membuka jendela Blender).
# Perkiraan waktu diukur di Apple M4 untuk {film.total:.0f} detik video.
cd "$(dirname "$0")"
echo "Merender {slug}. Pilih kualitas (Enter atau tunggu 20 detik = {bawaan}):"
{menu_sh}
read -t 20 -p "Nomor: " P
Q={bawaan}
case "$P" in {kasus_sh} esac
echo "Kualitas: $Q  (jendela ini boleh dibiarkan; selesai otomatis)"
"{blender_bin}" -b scene.blend{scene_opt} --python-expr "import sys; sys.path.insert(0, r'{here}'); import kualitas; kualitas.terapkan('$Q')" -a
F=$(ls -t "{slug}-$Q"[0-9]*.mp4 2>/dev/null | head -1)
[ -n "$F" ] && mv -f "$F" "{slug}-$Q.mp4" && open "{slug}-$Q.mp4"
echo "Selesai: {slug}-$Q.mp4"
''')
os.chmod(cmdf, os.stat(cmdf).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
# versi Windows: klik dua kali render.bat di File Explorer
batf = os.path.join(proj, 'render.bat')
menu_bat = '\n'.join(f'echo   {t}' for _, _, t in pilihan)
kasus_bat = '\n'.join(f'if %P%=={i} set Q={q}' for i, q, _ in pilihan)
with open(batf, 'w', newline='\r\n') as fb:
    fb.write(f'''@echo off
rem Klik dua kali untuk merender video ini dengan Blender (tanpa membuka jendela Blender).
cd /d "%~dp0"
echo Merender {slug}. Pilih kualitas (tunggu 20 detik = {bawaan}):
{menu_bat}
choice /c 1234 /t 20 /d {nb} /n /m "Nomor: "
set P=%errorlevel%
set Q={bawaan}
{kasus_bat}
echo Kualitas: %Q%  (jendela ini boleh dibiarkan; selesai otomatis)
"{blender_bin}" -b scene.blend{scene_opt} --python-expr "import sys; sys.path.insert(0, r'{here}'); import kualitas; kualitas.terapkan('%Q%')" -a
for /f "delims=" %%F in ('dir /b /o-d "{slug}-%Q%0*.mp4" 2^>nul') do (
  move /y "%%F" "{slug}-%Q%.mp4" >nul
  goto :buka
)
:buka
if exist "{slug}-%Q%.mp4" start "" "{slug}-%Q%.mp4"
echo Selesai: {slug}-%Q%.mp4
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
    bpy.ops.wm.open_mainfile(filepath=blend)
    bpy.ops.render.render(animation=True, scene=out.name)
