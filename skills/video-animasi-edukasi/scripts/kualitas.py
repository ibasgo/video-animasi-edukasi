"""Tingkat kualitas render. Dipakai build.py (nilai bawaan dari naskah "kualitas") dan render.command/.bat
(pengguna memilih saat merender, tanpa build ulang):

  blender -b scene.blend -S Final --python-expr "import sys; sys.path.insert(0, r'<scripts>'); import kualitas; kualitas.terapkan('draf')" -a

Waktu per frame diukur di Apple M4 (Des 2026), 1080x1920, EEVEE. Mesin lain bisa lebih cepat/lambat.
"""
import bpy

TINGKAT = {
    #          resolusi %  sampel  sinar/langkah bayangan  motion blur
    'draf':  dict(persen=50, sampel=4, sinar=1, langkah=2, blur=False,
                  ket='setengah resolusi (540x960), untuk mengecek gerak & suara'),
    'cepat': dict(persen=100, sampel=12, sinar=1, langkah=4, blur=False,
                  ket='1080x1920, cukup untuk Instagram/Shorts'),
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
