"""Sampul (cover) JPEG resolusi penuh dari scene Final: tanpa kapsi, dengan logo, plus judul pemancing di zona
potong grid 4:5. Pakai:
  $BL -b video/<slug>/scene.blend --python $SK/scripts/sampul.py -- <detik> <out.jpg> "JUDUL|subjudul" <y 0-1 dari bawah> <font.ttf>
"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
t, out = float(a[0]), a[1]
sc = bpy.data.scenes['Final']
for st in sc.sequence_editor.strips_all:     # sampul bersih: tanpa kapsi, tetap dengan logo
    if st.name.startswith(('kata', 'kotak', 'bilah')):
        st.mute = True
sc.render.resolution_percentage = 100
try:
    sc.render.image_settings.media_type = 'IMAGE'
except Exception:
    pass
sc.render.image_settings.file_format = 'JPEG'
sc.render.image_settings.quality = 92
f = round(t * sc.render.fps)
sc.frame_set(f)
# judul sampul: baris dipisah '|', diletakkan di zona potong grid 4:5 (y dari bawah, 0-1)
judul, y0, font = a[2].split('|'), float(a[3]), a[4]
fnt = bpy.data.fonts.load(font)
W = sc.render.resolution_x
for i, (baris, ukuran, warna, kotak) in enumerate([(judul[0], 0.062, (1, 0.96, 0.9, 1), (0.114, 0.153, 0.278, 1))] +
                                                  [(b, 0.038, (0.114, 0.153, 0.278, 1), None) for b in judul[1:]]):
    st = sc.sequence_editor.strips.new_effect(f'sampul{i}', 'TEXT', 120 + i, f, length=1)
    st.text = baris; st.font = fnt; st.font_size = round(ukuran * W * 1.25)
    st.color = warna; st.alignment_x = 'CENTER'; st.anchor_x = 'CENTER'; st.anchor_y = 'CENTER'
    st.location = (0.5, y0 - i * 0.06 - (0.012 if i else 0))
    if kotak:
        st.use_box = True; st.box_color = kotak; st.box_margin = 0.02
    st.blend_type = 'ALPHA_OVER'

sc.render.filepath = out
bpy.ops.render.render(write_still=True, scene=sc.name)
