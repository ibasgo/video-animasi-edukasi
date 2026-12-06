#!/usr/bin/env python3
"""Alat bantu SETELAH pengguna merender video di Blender (opsional, tidak merender ulang).

  python3 periksa.py <folder_proyek> lembar           -> lembar_kontak.jpg (cuplikan tiap 3 detik)
  python3 periksa.py <folder_proyek> subtitle-tempel  -> <slug>_sub.mp4 (subtitle dibakar ke video)
"""
import json, os, subprocess, sys, glob

proj = os.path.abspath(sys.argv[1]); aksi = sys.argv[2] if len(sys.argv) > 2 else 'lembar'
cfg = json.load(open(os.path.join(proj, 'naskah.json')))
slug = cfg.get('slug', os.path.basename(proj))
vids = sorted(glob.glob(os.path.join(proj, f'{slug}*.mp4')), key=os.path.getmtime)
vids = [v for v in vids if not v.endswith('_sub.mp4')]
if not vids:
    sys.exit(f"Belum ada video {slug}*.mp4 di {proj}. Render dulu di Blender (render.command).")
vid = vids[-1]
if aksi == 'lembar':
    out = os.path.join(proj, 'lembar_kontak.jpg')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-vf', 'fps=1/3,scale=480:-1,tile=4x8',
                    '-frames:v', '1', out], check=True)
    print(out)
elif aksi == 'subtitle-tempel':
    srt = os.path.join(proj, 'subtitle.srt').replace(':', r'\:').replace("'", r"\'")
    out = os.path.join(proj, f'{slug}_sub.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid, '-vf',
                    f"subtitles='{srt}':force_style='FontSize=20,Outline=2,MarginV=40'", '-c:a', 'copy', out], check=True)
    print(out)
