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
SINEMA = cfg.get('gaya') in ('sinema', 'isometrik', 'komik')   # 3D: diorama / isometrik teknis
sn = None
if SINEMA:
    import sinema as sn
    film = sn.setup(mk.Film(cfg, timing))
else:
    film = mk.setup(mk.Film(cfg, timing))
sc = bpy.context.scene
slug = cfg.get('slug', os.path.basename(proj))

t_build = time.time()
code = open(os.path.join(proj, 'adegan.py')).read()
g = dict(mk=mk, sn=sn, film=film, bpy=bpy, math=__import__('math'), random=__import__('random'), PROYEK=proj)
exec(compile(code, os.path.join(proj, 'adegan.py'), 'exec'), g)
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

# ---- suara: narasi + musik (dengan ducking saat narator bicara)
se = out.sequence_editor_create()
strips = se.strips if hasattr(se, 'strips') else se.sequences
nar = os.path.join(proj, 'audio', 'narasi.wav')
st = strips.new_sound('narasi', nar, 40 if SINEMA else 1, 1)
musik = cfg.get('musik')
if musik:
    musik = musik if os.path.isabs(musik) else os.path.join(proj, musik)
if musik and os.path.exists(musik):
    vol = cfg.get('volume_musik', 0.12)
    f, ch = 1, (41 if SINEMA else 2)
    while f < sc.frame_end:
        m = strips.new_sound('musik', musik, ch, f)
        m.volume = vol
        spans = [(s['audio_start'], s['audio_start'] + s['audio_dur']) for s in timing['shots'] if s['audio_dur'] > 0]
        for a, b in spans:
            for t, v in ((a - 0.25, vol), (a, vol * 0.4), (b, vol * 0.4), (b + 0.4, vol)):
                fr = film.f(t)
                if m.frame_final_start <= fr <= m.frame_final_end:
                    m.volume = v; m.keyframe_insert('volume', frame=fr)
        f = m.frame_final_end
        ch = (ch + 1) if ch in (2, 41) else (ch - 1)
    print(f"[build] musik ditambahkan: {musik}")
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=blend, check_existing=False)
print(f"[build] tersimpan: {blend}")

# ---- skrip render sekali klik
blender_bin = bpy.app.binary_path
scene_opt = f' -S {out.name}' if SINEMA else ''
cmdf = os.path.join(proj, 'render.command')
open(cmdf, 'w').write(f'''#!/bin/bash
# Klik dua kali untuk merender video ini dengan Blender (tanpa membuka jendela Blender).
cd "$(dirname "$0")"
echo "Merender {slug} ... (jendela ini boleh dibiarkan; selesai otomatis)"
"{blender_bin}" -b scene.blend{scene_opt} -a
F=$(ls -t {slug}*.mp4 2>/dev/null | head -1)
[ -n "$F" ] && mv -f "$F" "{slug}.mp4" && open "{slug}.mp4"
echo "Selesai: {slug}.mp4"
''')
os.chmod(cmdf, os.stat(cmdf).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
# versi Windows: klik dua kali render.bat di File Explorer
batf = os.path.join(proj, 'render.bat')
with open(batf, 'w', newline='\r\n') as fb:
    fb.write(f'''@echo off
rem Klik dua kali untuk merender video ini dengan Blender (tanpa membuka jendela Blender).
cd /d "%~dp0"
echo Merender {slug} ... (jendela ini boleh dibiarkan; selesai otomatis)
"{blender_bin}" -b scene.blend{scene_opt} -a
for /f "delims=" %%F in ('dir /b /o-d "{slug}*.mp4" 2^>nul') do (
  if /i not "%%F"=="{slug}.mp4" move /y "%%F" "{slug}.mp4" >nul
  goto :buka
)
:buka
if exist "{slug}.mp4" start "" "{slug}.mp4"
echo Selesai: {slug}.mp4
pause
''')

# ---- pemeriksaan visual: hanya beberapa frame diam
cek = opt('--cek')
if cek:
    dcek = os.path.join(proj, 'cek'); os.makedirs(dcek, exist_ok=True)
    if hasattr(r.image_settings, 'media_type'):
        r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'
    r.resolution_percentage = 50
    sc.render.resolution_percentage = 50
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
