"""Gaya "berkas kasus" (dossier) untuk Blender: berkas kasus cetak retro di kertas arsip krem. Bayangan berupa titik
halftone dalam beberapa tinta datar, judul tebal dengan bayangan salah-cetak, cap karet yang menghantam, tokoh
bergaris tinta tebal, dan barang bukti bernomor. Dipakai di adegan.py sebagai `ds` (naskah: "gaya": "dossier").
Spesifikasi gaya: references/gaya/dossier.md. Ide gaya diilhami "halftone-dossier" lemo-opuscar (CC BY-NC);
teks dan kode ditulis sendiri.

Satuan: 1 m dunia = 1000 px layar pada zoom 1 (bingkai portrait 1,08 x 1,92 m). Kamera ORTOGRAFIS lurus ke bawah:
semua lapisan datar sejajar layar, sehingga tidak ada perspektif yang membuat benda saling tembus atau berkedip.
Lapisan dipisah tegas di sumbu z (lihat Z_*); benda yang 'diangkat' (cap, kartu) menjatuhkan bayangan nyata.

Ringkas:
    ds.kamera(t, cx, cy, zoom=1)  /  ds.kamera(t, ..., potong=True)  /  ds.guncang(t)  /  ds.kilat(t)
    ds.sapu(t, warna)                       # transisi titik: layar tertutup penuh tepat di t (kamera boleh potong)
    ds.judul('TEKS', pos, t)                # judul tebal per huruf + bayangan salah-cetak
    ds.angka('1906', pos, t, ukuran)        # angka raksasa berisi halftone
    ds.cap('TANPA GEJALA', pos, t)          # cap karet menghantam (guncang + kilat + bunyi)
    ds.kartu(pos, (w, h), t, 'BUKTI 01')    # kartu barang bukti berpaku
    ds.bentuk(titik2, warna, pos)           # bentuk datar bergaris tinta tebal (dasar tokoh dan benda)
    ds.mary(pos) / ds.penyelidik(pos) / ds.orang(pos, warna) / ds.bakteri(pos) ...
"""
import bpy, math, os, random
import mathutils
import sinema as sn
import motionkit as mk

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')
BULAT = os.path.join(FONTS, 'judul.ttf')          # Fredoka: angka dan nama (gemuk, bulat)
TANGAN = os.path.join(FONTS, 'tangan.ttf')

# ------------------------------------------------------------------ palet: kertas + 1 tinta gelap + 4 tinta datar
KERTAS = '#efe3c8'     # kertas arsip
KERTAS_TERANG = '#f7efdc'   # kartu bukti
TINTA = '#1d2747'      # navy: semua garis, teks, bar keterangan
KOBALT = '#3a6bc4'     # bayangan salah-cetak, halftone dingin
KUNING = '#f2c230'     # sorot kata kunci dan angka
MERAH = '#d23a2a'      # cap dan alarm
PUTIH = '#fbf7ee'      # sorot mata, celemek
# warna lokal tokoh (tidak dipakai di tempat lain)
KULIT = '#f2b896'
RAMBUT = '#7a4a2c'
GAUN = '#5c8f7b'
JAS = '#6b7f9e'
PIPI = '#f08f86'

Z_PETA, Z_CETAK, Z_KARTU, Z_ATAS, Z_CAP = 0.0004, 0.0012, 0.004, 0.009, 0.03
# Zona aman Reels/Shorts: 1/5 bawah layar tertutup nama akun, caption, dan tombol aplikasi, jadi kapsi duduk di
# 21-34 % dari bawah. Adegan tetap ditata seolah kapsi di bawah (konten antara -0,62 dan 0,92 dari pusat kamera);
# kamera() memetakan rentang itu ke 35-98,5 % tinggi layar: zoom x SKALA_AMAN, pusat turun GESER_AMAN / zoom.
SKALA_AMAN, GESER_AMAN = 0.79, 0.257
TINGGI_KAMERA = 6.0
BINGKAI = (1.08, 1.92)

RIG = None
LAYAR = None
_FLASH = None
_M = {}
_MHT = {}
_LEBAR = {}
_BOIL = []


# ================================================================== setup
def setup(sc, cd, w, film):
    """Dipanggil sinema.setup untuk gaya dossier: kamera ortografis di atas kertas, warna persis (Standard),
    cahaya terkalibrasi (kertas = matahari*cos/pi + dunia ~ 1), lapisan layar (vinyet, butir, kilat)."""
    global RIG
    cam = film.cam
    cam.constraints.clear()
    cd.type = 'ORTHO'
    cd.ortho_scale = BINGKAI[1]
    cd.dof.use_dof = False
    cd.clip_start, cd.clip_end = 0.5, 20
    cd.shift_x = cd.shift_y = 0.0
    RIG = sn.grup((0, 0, TINGGI_KAMERA), nama='rig_kamera')
    cam.parent = RIG
    cam.location = (0, 0, 0)
    cam.rotation_euler = (0, 0, 0)
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    sc.render.use_motion_blur = False
    try:
        bg = w.node_tree.nodes['Background']
        bg.inputs[0].default_value = (1, 1, 1, 1)
        bg.inputs[1].default_value = 0.5
    except Exception:
        pass
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    ld = bpy.data.lights.new('matahari_ds', 'SUN'); ld.energy = 1.62; ld.angle = math.radians(2.5)
    lo = bpy.data.objects.new('matahari_ds', ld); sc.collection.objects.link(lo)
    # dari kiri atas: bayangan benda yang terangkat jatuh ke kanan bawah, seperti bayangan cetak
    lo.rotation_euler = (math.radians(18), math.radians(-14), 0)
    _lapisan_layar(cam)


def _lapisan_layar(cam):
    """Lapisan yang menempel di layar (anak kamera, di atas semua benda): vinyet hangat, debu cetak statis
    tipis, dan pelat kilat. Skalanya mengikuti ortho_scale (zoom)."""
    global LAYAR, _FLASH
    LAYAR = sn.grup((0, 0, -1.0), parent=cam, nama='lapisan_layar')
    d = LAYAR.driver_add('scale')
    for i, fc in enumerate(d):
        drv = fc.driver; drv.type = 'SCRIPTED'
        v = drv.variables.new(); v.name = 's'; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'CAMERA'; v.targets[0].id = cam.data; v.targets[0].data_path = 'ortho_scale'
        drv.expression = f's / {BINGKAI[1]}' if i < 2 else '1'
    # vinyet
    m = bpy.data.materials.new('ds_vinyet'); m.surface_render_method = 'BLENDED'
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    sk = N.new('ShaderNodeVectorMath'); sk.operation = 'MULTIPLY'; sk.inputs[1].default_value = (1 / 0.54, 1 / 0.96 * 0.85, 0)
    L.new(tc.outputs['Object'], sk.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sk.outputs[0], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.7; mr.inputs['From Max'].default_value = 1.45
    mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 0.38
    L.new(ln.outputs['Value'], mr.inputs['Value'])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = sn.hex2lin('#4a3520')
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(mr.outputs['Result'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    v = _bidang(BINGKAI[0] * 1.02, BINGKAI[1] * 1.02, m, LAYAR, (0, 0, 0.0), 'vinyet')
    # debu cetak: bintik kertas & tinta kecil, statis (yang berganti tiap frame terasa bergetar)
    m2 = bpy.data.materials.new('ds_debu'); m2.surface_render_method = 'BLENDED'
    nt = m2.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 160
    nz.inputs['Detail'].default_value = 0.0
    nz.inputs['W'].default_value = 7.31
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    hi = N.new('ShaderNodeMapRange'); hi.inputs['From Min'].default_value = 0.71; hi.inputs['From Max'].default_value = 0.74
    lo_ = N.new('ShaderNodeMapRange'); lo_.inputs['From Min'].default_value = 0.29; lo_.inputs['From Max'].default_value = 0.26
    for r in (hi, lo_):
        L.new(nz.outputs['Fac'], r.inputs['Value'])
    a_t = N.new('ShaderNodeMath'); a_t.operation = 'MULTIPLY'; a_t.inputs[1].default_value = 0.25
    L.new(lo_.outputs['Result'], a_t.inputs[0])
    a_k = N.new('ShaderNodeMath'); a_k.operation = 'MULTIPLY'; a_k.inputs[1].default_value = 0.35
    L.new(hi.outputs['Result'], a_k.inputs[0])
    e1 = N.new('ShaderNodeEmission'); e1.inputs['Color'].default_value = sn.hex2lin(TINTA)
    e2 = N.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = sn.hex2lin(KERTAS_TERANG)
    tr = N.new('ShaderNodeBsdfTransparent')
    m_a = N.new('ShaderNodeMixShader'); L.new(a_t.outputs[0], m_a.inputs[0]); L.new(tr.outputs[0], m_a.inputs[1])
    L.new(e1.outputs[0], m_a.inputs[2])
    m_b = N.new('ShaderNodeMixShader'); L.new(a_k.outputs[0], m_b.inputs[0]); L.new(m_a.outputs[0], m_b.inputs[1])
    L.new(e2.outputs[0], m_b.inputs[2])
    L.new(m_b.outputs[0], out.inputs['Surface'])
    _bidang(BINGKAI[0] * 1.02, BINGKAI[1] * 1.02, m2, LAYAR, (0, 0, 0.01), 'debu')
    # kilat
    m3 = bpy.data.materials.new('ds_kilat'); m3.surface_render_method = 'BLENDED'
    nt = m3.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, 1, 1, 1)
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.0
    L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    _bidang(BINGKAI[0] * 1.05, BINGKAI[1] * 1.05, m3, LAYAR, (0, 0, 0.03), 'kilat')
    _FLASH = mx.inputs[0]


def _bidang(w, h, m, parent=None, pos=(0, 0, 0), nama='bidang'):
    me = bpy.data.meshes.new(nama)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    o = sn._link(bpy.data.objects.new(nama, me), parent, pos)
    o.visible_shadow = False
    return o


# ================================================================== bahan
def M(warna):
    """Tinta datar: diffuse murni (tanpa kilap), warna hex terender persis di bawah cahaya terkalibrasi."""
    if warna not in _M:
        m = bpy.data.materials.new(f'ds_{warna}')
        bs = m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value = sn.hex2lin(warna)
        bs.inputs['Roughness'].default_value = 1.0
        for k in ('Specular IOR Level', 'Specular'):
            if k in bs.inputs:
                bs.inputs[k].default_value = 0.0
        _M[warna] = m
    return _M[warna]


def ht(dasar, titik=TINTA, rapat=0.45, rapat2=None, medan='rata', sudut=15, langkah=0.022, R=0.3, arah=(1, -1),
       pusat=(0, 0)):
    """Bahan halftone: warna dasar datar + titik tinta pada grid berputar (koordinat objek, jadi titik ikut
    bendanya). Ukuran titik = kerapatan x 0,72 sel (~0,7 = menyatu jadi blok). medan:
    'rata' (kerapatan tetap), 'linear' (rapat -> rapat2 searah `arah`, sejauh 2R), 'radial' (pusat -> tepi R).
    langkah >= 0,014 (14 px) agar tidak moire setelah dikodekan."""
    kunci = (dasar, titik, round(rapat, 3), rapat2, medan, sudut, langkah, R, arah, pusat)
    if kunci in _MHT:
        return _MHT[kunci]
    m = bpy.data.materials.new(f'ds_ht_{dasar}')
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = 1.0
    for k in ('Specular IOR Level', 'Specular'):
        if k in bs.inputs:
            bs.inputs[k].default_value = 0.0
    tc = N.new('ShaderNodeTexCoord')
    geser = N.new('ShaderNodeVectorMath'); geser.operation = 'SUBTRACT'; geser.inputs[1].default_value = (*pusat, 0)
    L.new(tc.outputs['Object'], geser.inputs[0])
    rot = N.new('ShaderNodeVectorRotate'); rot.rotation_type = 'Z_AXIS'
    rot.inputs['Angle'].default_value = math.radians(sudut)
    L.new(geser.outputs[0], rot.inputs['Vector'])
    sk = N.new('ShaderNodeVectorMath'); sk.operation = 'MULTIPLY'; sk.inputs[1].default_value = (1 / langkah, 1 / langkah, 0)
    L.new(rot.outputs[0], sk.inputs[0])
    fr = N.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; L.new(sk.outputs[0], fr.inputs[0])
    sb = N.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (0.5, 0.5, 0)
    L.new(fr.outputs[0], sb.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sb.outputs[0], ln.inputs[0])
    # kerapatan
    if medan == 'rata':
        dens = N.new('ShaderNodeValue'); dens.outputs[0].default_value = rapat; d_out = dens.outputs[0]
    else:
        if medan == 'linear':
            a = math.hypot(*arah)
            dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
            dp.inputs[1].default_value = (arah[0] / a, arah[1] / a, 0)
            L.new(geser.outputs[0], dp.inputs[0]); src = dp.outputs['Value']; lo, hi = -R, R
        else:
            l2 = N.new('ShaderNodeVectorMath'); l2.operation = 'LENGTH'
            L.new(geser.outputs[0], l2.inputs[0]); src = l2.outputs['Value']; lo, hi = 0.0, R
        mr = N.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
        mr.inputs['To Min'].default_value = rapat; mr.inputs['To Max'].default_value = rapat if rapat2 is None else rapat2
        L.new(src, mr.inputs['Value']); d_out = mr.outputs['Result']
    rad = N.new('ShaderNodeMath'); rad.operation = 'MULTIPLY'; rad.inputs[1].default_value = 0.72
    L.new(d_out, rad.inputs[0])
    # mask = clamp((rad - d) / 0.05 + 0.5): tepi titik halus
    sel = N.new('ShaderNodeMath'); sel.operation = 'SUBTRACT'
    L.new(rad.outputs[0], sel.inputs[0]); L.new(ln.outputs['Value'], sel.inputs[1])
    mk_ = N.new('ShaderNodeMath'); mk_.operation = 'MULTIPLY_ADD'; mk_.use_clamp = True
    mk_.inputs[1].default_value = 20.0; mk_.inputs[2].default_value = 0.5
    L.new(sel.outputs[0], mk_.inputs[0])
    mix = N.new('ShaderNodeMixRGB'); mix.blend_type = 'MIX'
    mix.inputs['Color1'].default_value = sn.hex2lin(dasar); mix.inputs['Color2'].default_value = sn.hex2lin(titik)
    L.new(mk_.outputs[0], mix.inputs['Fac']); L.new(mix.outputs[0], bs.inputs['Base Color'])
    _MHT[kunci] = m
    return m


def bahan_kertas():
    """Kertas arsip: krem dengan noda lebar halus dan butir serat, menempel di dunia."""
    m = bpy.data.materials.new('ds_kertas')
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N.get('Principled BSDF'); bs.inputs['Roughness'].default_value = 1.0
    for k in ('Specular IOR Level', 'Specular'):
        if k in bs.inputs:
            bs.inputs[k].default_value = 0.0
    geo = N.new('ShaderNodeNewGeometry')
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.6; n1.inputs['Detail'].default_value = 3
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 420; n2.inputs['Detail'].default_value = 2
    for n in (n1, n2):
        L.new(geo.outputs['Position'], n.inputs['Vector'])
    c = sn.hex2lin(KERTAS)
    gelap = (c[0] * 0.9, c[1] * 0.88, c[2] * 0.84, 1)
    a = N.new('ShaderNodeMixRGB'); a.inputs['Color1'].default_value = c; a.inputs['Color2'].default_value = gelap
    f1 = N.new('ShaderNodeMapRange'); f1.inputs['From Min'].default_value = 0.42; f1.inputs['From Max'].default_value = 0.72
    f1.inputs['To Max'].default_value = 0.55
    L.new(n1.outputs['Fac'], f1.inputs['Value']); L.new(f1.outputs['Result'], a.inputs['Fac'])
    b = N.new('ShaderNodeMixRGB'); b.inputs['Color2'].default_value = gelap
    f2 = N.new('ShaderNodeMapRange'); f2.inputs['From Min'].default_value = 0.55; f2.inputs['From Max'].default_value = 0.8
    f2.inputs['To Max'].default_value = 0.35
    L.new(n2.outputs['Fac'], f2.inputs['Value']); L.new(f2.outputs['Result'], b.inputs['Fac'])
    L.new(a.outputs[0], b.inputs['Color1'])
    L.new(b.outputs[0], bs.inputs['Base Color'])
    return m


def kertas(pusat=(4.8, 0), ukuran=(14, 4)):
    o = _bidang(ukuran[0], ukuran[1], bahan_kertas(), None, (pusat[0], pusat[1], 0), 'kertas')
    o.visible_shadow = False
    return o


# ================================================================== kamera
def _nilai_rig(t):
    return mk.nilai(RIG, 'location', t), mk.nilai(sn.FILM.cam.data, 'ortho_scale', t)


def kamera(t, cx, cy, zoom=1.0, potong=False, ease='CUBIC', arah='EASE_IN_OUT'):
    """Kamera 2D ortografis: pusat (cx, cy), zoom 1 = bingkai 1,08 x 1,92 m. potong=True: lompat tepat di t
    (pakai bersama sapu() agar tertutup)."""
    cam = sn.FILM.cam
    cy, zoom = cy - GESER_AMAN / zoom, zoom * SKALA_AMAN
    if potong:
        p, s = _nilai_rig(t - 1.0 / sn.FILM.fps)
        mk.kf(RIG, 'location', t - 1.0 / sn.FILM.fps, tuple(p), 'CONSTANT')
        mk.kf(cam.data, 'ortho_scale', t - 1.0 / sn.FILM.fps, s, 'CONSTANT')
    mk.kf(RIG, 'location', t, (cx, cy, TINGGI_KAMERA), ease, arah)
    mk.kf(cam.data, 'ortho_scale', t, BINGKAI[1] / zoom, ease, arah)


def guncang(t, kuat=0.014, dur=0.42, seed=None):
    """Guncangan meluruh kuadratik (pada kamera, di atas gerak rig)."""
    cam = sn.FILM.cam
    rng = random.Random(seed if seed is not None else int(t * 100))
    n = max(3, int(dur * sn.FILM.fps / 2))
    mk.kf(cam, 'location', t - 0.02, (0, 0, 0), 'LINEAR')
    for i in range(1, n + 1):
        u = i / n
        a = kuat * (1 - u) ** 2
        mk.kf(cam, 'location', t + dur * u, (rng.uniform(-a, a), rng.uniform(-a, a), 0) if i < n else (0, 0, 0),
              'LINEAR')


def kilat(t, kuat=0.5, dur=0.3):
    """Kilat putih (dipotret / pengungkapan). Maks 0,5 agar tidak terbaca sebagai frame hilang."""
    mk.kf(_FLASH, 'default_value', 0, 0.0, 'CONSTANT')
    mk.kf(_FLASH, 'default_value', t - 0.034, 0.0, 'LINEAR')
    mk.kf(_FLASH, 'default_value', t, min(0.5, kuat), 'QUAD', 'EASE_OUT')
    mk.kf(_FLASH, 'default_value', t + dur, 0.0, 'LINEAR')


def sapu(t, warna=None, kolom=7, dur=0.2, tunda=0.16, bunyi=True):
    """Transisi titik: lingkaran pada grid kasar membesar menutup layar dengan tunda diagonal, layar tertutup
    penuh antara t-0,04 dan t+0,04, lalu mengecil. Ganti halaman (kamera potong=True) tepat di t."""
    warna = warna or KERTAS_TERANG       # krem: tanpa kedip gelap-terang (navy terasa berkedip di layar HP)
    w, h = BINGKAI
    sel = w / kolom
    baris = int(math.ceil(h / sel)) + 1
    r = sel * 0.74                       # >= setengah diagonal sel: tertutup penuh
    g = sn.grup((0, 0, 0.02), parent=LAYAR, nama='sapu')
    m = bpy.data.materials.get(f'ds_sapu_{warna}')
    if m is None:
        m = bpy.data.materials.new(f'ds_sapu_{warna}')
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = sn.hex2lin(warna)
        out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs['Surface'])
    for i in range(kolom + 1):
        for j in range(baris):
            x = -w / 2 + sel * (i + 0.5) - sel / 2
            y = h / 2 - sel * j
            c = sn.cakram(r, (x, y, 0), m, parent=g, n=24, nama='sapu_titik')
            c.visible_shadow = False
            di = tunda * (i + j) / (kolom + baris)
            gs = t - 0.04 - tunda - dur + di
            ss = t + 0.04 + di
            mk.kf(c, 'scale', 0, (0, 0, 0), 'CONSTANT')
            mk.kf(c, 'scale', gs, (0, 0, 0), 'QUAD', 'EASE_IN')
            mk.kf(c, 'scale', gs + dur, (1, 1, 1), 'CONSTANT')
            mk.kf(c, 'scale', ss, (1, 1, 1), 'QUAD', 'EASE_OUT')
            mk.kf(c, 'scale', ss + dur, (0, 0, 0), 'CONSTANT')
    if bunyi:
        sn.bunyi(t - 0.12, 'whoosh', 0.6)
    return g


# ================================================================== teks
def teks(isi, pos, ukuran=0.03, warna=TINTA, font=None, rata='LEFT', z=Z_CETAK, rot=0, parent=None, bahan=None):
    o = sn.teks3d(isi, (pos[0], pos[1], z), ukuran, bahan or M(warna), font=font or sn.MONO, rata=rata,
                  rot=(0, 0, rot), parent=parent)
    o.visible_shadow = False
    return o


def lebar_teks(isi, ukuran, font):
    """Lebar teks (m) termasuk spasi di ujung."""
    kunci = (isi, round(ukuran, 6), font)
    if kunci in _LEBAR:
        return _LEBAR[kunci]
    def ukur(b):
        o = sn.teks3d(b, (0, 0, -5), ukuran, None, font=font, rata='LEFT', nama='_ukur')
        bpy.context.view_layer.update()
        w = o.dimensions.x
        cu = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
        return w
    w = ukur(isi + '|') - ukur('|') if isi else 0.0
    _LEBAR[kunci] = w
    return w


def muncul(o, t, dur=0.38, dari=0.0, bunyi='pop', kuat=0.35):
    """Masuk dengan lontaran (BACK) dari skala 0. Tidak ada yang memudar masuk."""
    s = tuple(o.scale)
    mk.kf(o, 'scale', 0, (0, 0, 0), 'CONSTANT')
    mk.kf(o, 'scale', t, tuple(v * dari for v in s), 'BACK', 'EASE_OUT')
    mk.kf(o, 'scale', t + dur, s, 'BACK', 'EASE_OUT')
    if bunyi:
        sn.bunyi(t, bunyi, kuat)
    return o


def naik(o, t, jarak=0.5, dur=0.45, bunyi='kertas', kuat=0.6):
    """Masuk naik dari bawah bingkai dengan lontaran (kartu, berkas)."""
    p = tuple(o.location)
    s0 = tuple(o.scale)
    mk.kf(o, 'scale', 0, (0, 0, 0), 'CONSTANT')
    mk.kf(o, 'scale', t - 0.001, s0, 'CONSTANT')
    mk.kf(o, 'location', t, (p[0], p[1] - jarak, p[2]), 'BACK', 'EASE_OUT')
    mk.kf(o, 'location', t + dur, p, 'BACK', 'EASE_OUT')
    if bunyi:
        sn.bunyi(t, bunyi, kuat)
    return o


def judul(isi, pos, t, ukuran=0.12, warna=TINTA, bayang=KOBALT, font=None, jeda=0.055, geser=0.009,
          bunyi=True, z=Z_CETAK + 0.0006):
    """Judul tebal per huruf: tiap huruf jatuh 30-100 px dan mendarat memampat (stagger `jeda`), dengan bayangan
    salah-cetak +geser/-geser dalam tinta `bayang`. Kembalikan grup."""
    font = font or BULAT
    g = sn.grup((pos[0], pos[1], z), nama='judul')
    rng = random.Random(hash(isi) & 0xfff)
    k = 0
    for i, ch in enumerate(isi):
        if ch == ' ':
            continue
        x = lebar_teks(isi[:i], ukuran, font)
        hg = sn.grup((x, 0, 0), parent=g, nama='huruf')
        a = sn.teks3d(ch, (0, 0, 0.0004), ukuran, M(warna), font=font, rata='LEFT', parent=hg)
        a.visible_shadow = False
        if bayang:
            b = sn.teks3d(ch, (geser, -geser, 0), ukuran, M(bayang), font=font, rata='LEFT', parent=hg)
            b.visible_shadow = False
        ti = t + k * jeda
        jatuh = ukuran * rng.uniform(0.3, 0.8)
        mk.kf(hg, 'scale', 0, (0, 0, 0), 'CONSTANT')
        mk.kf(hg, 'scale', ti - 0.001, (1, 1.12, 1), 'CONSTANT')
        mk.kf(hg, 'location', ti, (x, jatuh, 0), 'QUAD', 'EASE_IN')
        mk.kf(hg, 'location', ti + 0.12, (x, 0, 0), 'LINEAR')
        mk.kf(hg, 'scale', ti + 0.12, (1.12, 0.84, 1), 'SINE', 'EASE_OUT')
        mk.kf(hg, 'scale', ti + 0.3, (1, 1, 1), 'BACK', 'EASE_OUT')
        if bunyi and k % 2 == 0:
            sn.bunyi(ti + 0.12, 'ketik', 0.6)
        k += 1
    return g


def angka(isi, pos, t, ukuran=0.6, dasar=KUNING, titik=MERAH, rapat=(0.15, 0.75), font=None, rata='LEFT',
          z=Z_PETA + 0.0002, dur=0.45, sudut=45):
    """Angka raksasa berisi halftone (dasar datar + titik makin rapat ke bawah), boleh keluar bingkai.
    Masuk naik dengan lontaran."""
    font = font or BULAT
    m = ht(dasar, titik, rapat[0], rapat[1], 'linear', sudut=sudut, langkah=0.024, R=ukuran * 0.45, arah=(0, -1),
           pusat=(0, ukuran * 0.35))
    o = sn.teks3d(isi, (pos[0], pos[1], z), ukuran, m, font=font, rata=rata)
    o.visible_shadow = False
    if t is not None:
        p = tuple(o.location)
        mk.kf(o, 'scale', 0, (0, 0, 0), 'CONSTANT')
        mk.kf(o, 'scale', t - 0.001, (1, 1, 1), 'CONSTANT')
        mk.kf(o, 'location', t, (p[0], p[1] - ukuran * 0.6, p[2]), 'BACK', 'EASE_OUT')
        mk.kf(o, 'location', t + dur, p, 'BACK', 'EASE_OUT')
        sn.bunyi(t, 'whoosh', 0.35)
    return o


def hud(pos, kasus, bab, t=None):
    """Nomor berkas + chip bab (pojok kiri atas halaman)."""
    g = sn.grup((pos[0], pos[1], Z_CETAK), nama='hud')
    teks(kasus, (0, 0), 0.036, TINTA, sn.MONO, z=0, parent=g)
    w = lebar_teks(bab, 0.034, sn.DIN) + 0.04
    sn.kotak((w, 0.056, 0.0003), (w / 2, -0.064, 0), M(TINTA), parent=g, pusat_bawah=False).visible_shadow = False
    teks(bab, (0.02, -0.064), 0.034, KERTAS_TERANG, sn.DIN, z=0.0004, parent=g)
    if t is not None:
        muncul(g, t, 0.3, bunyi='ketik', kuat=0.5)
    return g


# ================================================================== bentuk bergaris tinta
def elips(rx, ry, n=28, cx=0.0, cy=0.0, a0=0.0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n)]


def kotak_bulat(w, h, r, cx=0.0, cy=0.0, n=5):
    r = min(r, w / 2 - 1e-4, h / 2 - 1e-4)
    pts = []
    for (sx, sy, a) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for i in range(n + 1):
            ang = math.radians(a + 90 * i / n)
            pts.append((ox + r * math.cos(ang), oy + r * math.sin(ang)))
    return pts


def _kurva2d(pts, nama, halus, offset=0.0):
    cu = bpy.data.curves.new(nama, 'CURVE')
    cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.resolution_u = 6 if halus else 1
    cu.offset = offset
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, (x, y) in zip(sp.bezier_points, pts):
        bp.co = (x, y, 0)
        bp.handle_left_type = bp.handle_right_type = 'AUTO' if halus else 'VECTOR'
    sp.use_cyclic_u = True
    return cu


def bentuk(pts, warna=None, pos=(0, 0), garis=0.007, rot=0.0, parent=None, halus=True, z=0.0, bahan=None,
           warna_garis=TINTA, nama='bentuk'):
    """Bentuk datar terisi dengan garis tinta tebal (salinan kurva yang diperlebar di bawahnya). pts relatif ke
    pos. garis=0: tanpa garis. Kembalikan grup (anak: isi, garis)."""
    g = sn.grup((pos[0], pos[1], z), rot=(0, 0, rot), parent=parent, nama=nama)
    isi = sn._link(bpy.data.objects.new(nama + '_isi', _kurva2d(pts, nama, halus)), g, (0, 0, 0.0005))
    isi.data.materials.append(bahan or M(warna or KERTAS_TERANG))
    isi.visible_shadow = False
    if garis:
        tepi = sn._link(bpy.data.objects.new(nama + '_garis', _kurva2d(pts, nama + 'g', halus, garis)), g, (0, 0, 0))
        tepi.data.materials.append(M(warna_garis))
        tepi.visible_shadow = False
    return g


def garis(pts, tebal=0.006, warna=TINTA, parent=None, z=0.0012, nama='garis'):
    o = sn.garis([(x, y, z) for x, y in pts], tebal, M(warna), parent=parent, nama=nama)
    o.visible_shadow = False
    return o


def lengkung(cx, cy, rx, ry, a0, a1, tebal=0.006, warna=TINTA, parent=None, z=0.0014, n=14):
    return garis([(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n))
                  for i in range(n + 1)], tebal, warna, parent, z)


def boil(o, t0, t1, kuat=1.0, fps_boil=10):
    """Garis 'bernapas': goyang kecil bertangga 10 fps (putaran +-0,5 derajat, geser +-1,5 mm) pada grup tokoh.
    Pasang pada grup DALAM (bukan grup yang dianimasikan posisinya)."""
    rng = random.Random(hash(o.name) & 0xffff)
    t = t0
    while t < t1:
        mk.kf(o, 'rotation_euler', t, (0, 0, math.radians(rng.uniform(-0.5, 0.5) * kuat)), 'CONSTANT')
        mk.kf(o, 'location', t, (rng.uniform(-0.0015, 0.0015) * kuat, rng.uniform(-0.0015, 0.0015) * kuat, 0),
              'CONSTANT')
        t += 1.0 / fps_boil


def kedip(mata, waktu, dur=0.15):
    """Mata (daftar objek/grup) menutup sebentar pada tiap waktu."""
    for o in mata:
        for t in waktu:
            mk.kf(o, 'scale', t - 0.01, (1, 1, 1), 'LINEAR')
            mk.kf(o, 'scale', t + dur * 0.4, (1, 0.08, 1), 'LINEAR')
            mk.kf(o, 'scale', t + dur, (1, 1, 1), 'LINEAR')


def _mata(parent, x, y, r=0.02, z=0.003):
    g = sn.grup((x, y, z), parent=parent, nama='mata')
    bentuk(elips(r * 0.78, r), TINTA, (0, 0), garis=0, parent=g)
    sn.cakram(r * 0.32, (r * 0.25, r * 0.38, 0.0012), M(PUTIH), parent=g, n=12).visible_shadow = False
    sn.cakram(r * 0.15, (-r * 0.22, -r * 0.3, 0.0012), M(PUTIH), parent=g, n=10).visible_shadow = False
    return g


# ================================================================== tokoh & benda
def mary(pos, skala=1.0, parent=None, z=Z_CETAK + 0.002, senyum=True):
    """Mary Mallon: juru masak, rambut disanggul, gaun hijau dengan celemek. Tinggi ±0,8 m (pada skala 1).
    Kembalikan dict: grup (posisi/animasi), dalam (boil), mata, tangan_kanan (titik dunia relatif), mulut."""
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='mary'); G.scale = (skala,) * 3
    D = sn.grup((0, 0, 0), parent=G, nama='mary_dalam')
    gaun = ht(GAUN, TINTA, 0.0, 0.55, 'linear', sudut=30, langkah=0.022, R=0.2, arah=(1, -0.3))
    bentuk([(-0.23, -0.42), (0.23, -0.42), (0.2, -0.1), (0.15, 0.06), (0.06, 0.11), (-0.06, 0.11), (-0.15, 0.06),
            (-0.2, -0.1)], None, (0, 0), 0.008, parent=D, bahan=gaun, z=0.0, nama='gaun')
    bentuk([(-0.13, -0.4), (0.13, -0.4), (0.11, -0.02), (-0.11, -0.02)], PUTIH, (0, 0), 0.006, parent=D, z=0.002,
           nama='celemek')
    bentuk([(-0.06, 0.0), (0.06, 0.0), (0.05, 0.07), (-0.05, 0.07)], PUTIH, (0, -0.03), 0.005, parent=D, z=0.003,
           nama='bib')
    # lengan dan tangan
    for s in (-1, 1):
        bentuk(kotak_bulat(0.07, 0.26, 0.035), GAUN, (s * 0.2, -0.06), 0.007, rot=s * 8, parent=D, z=0.001,
               nama='lengan')
        bentuk(elips(0.04, 0.042), KULIT, (s * 0.215, -0.2), 0.006, parent=D, z=0.0045, nama='tangan')
    # leher, rambut belakang, kepala
    bentuk(kotak_bulat(0.06, 0.06, 0.02), KULIT, (0, 0.13), 0.006, parent=D, z=0.0005, nama='leher')
    bentuk(elips(0.145, 0.13), RAMBUT, (0, 0.31), 0.008, parent=D, z=0.0015, nama='rambut')
    bentuk(elips(0.075, 0.06), RAMBUT, (0, 0.45), 0.008, parent=D, z=0.001, nama='sanggul')
    bentuk(elips(0.12, 0.135), KULIT, (0, 0.27), 0.008, parent=D, z=0.003, nama='kepala')
    bentuk([(-0.125, 0.33), (-0.06, 0.4), (0.06, 0.4), (0.125, 0.33), (0.06, 0.37), (0, 0.355), (-0.06, 0.37)],
           RAMBUT, (0, 0), 0.006, parent=D, z=0.0055, nama='poni')
    for s in (-1, 1):
        sn.cakram(0.022, (s * 0.07, 0.225, 0.0058), M(PIPI), parent=D, n=16).visible_shadow = False
    mata = [_mata(D, s * 0.045, 0.27, 0.021, 0.006) for s in (-1, 1)]
    mulut = lengkung(0, 0.225, 0.035, 0.022 if senyum else -0.006, math.radians(200), math.radians(340), 0.0055,
                     parent=D, z=0.0062)
    for s in (-1, 1):
        lengkung(s * 0.045, 0.305, 0.022, 0.008, math.radians(20), math.radians(160), 0.004, parent=D, z=0.0062)
    return dict(grup=G, dalam=D, mata=mata, mulut=mulut, tangan=(pos[0] + 0.215 * skala, pos[1] - 0.2 * skala))


def penyelidik(pos, skala=1.0, parent=None, z=Z_CETAK + 0.002, kaca=True):
    """George Soper: jas, topi bowler, kumis, kaca pembesar di tangan kanan."""
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='soper'); G.scale = (skala,) * 3
    D = sn.grup((0, 0, 0), parent=G, nama='soper_dalam')
    jas = ht(JAS, TINTA, 0.0, 0.5, 'linear', sudut=30, langkah=0.022, R=0.2, arah=(1, -0.3))
    bentuk([(-0.25, -0.42), (0.25, -0.42), (0.22, -0.05), (0.14, 0.08), (-0.14, 0.08), (-0.22, -0.05)], None, (0, 0),
           0.008, parent=D, bahan=jas, nama='jas')
    bentuk([(-0.05, 0.08), (0.05, 0.08), (0, -0.12)], PUTIH, (0, 0), 0.005, parent=D, z=0.002, halus=False,
           nama='kemeja')
    bentuk([(-0.018, 0.05), (0.018, 0.05), (0.012, -0.06), (0, -0.08), (-0.012, -0.06)], MERAH, (0, 0), 0.004,
           parent=D, z=0.003, halus=False, nama='dasi')
    bentuk(kotak_bulat(0.06, 0.06, 0.02), KULIT, (0, 0.1), 0.006, parent=D, z=0.0005, nama='leher')
    bentuk(elips(0.115, 0.13), KULIT, (0, 0.24), 0.008, parent=D, z=0.003, nama='kepala')
    bentuk([(-0.2, 0.33), (0.2, 0.33), (0.2, 0.35), (-0.2, 0.35)], '#2a2d3e', (0, 0), 0.007, parent=D, z=0.005,
           halus=False, nama='lis_topi')
    bentuk(kotak_bulat(0.2, 0.13, 0.06, 0, 0.41), '#2a2d3e', (0, 0), 0.007, parent=D, z=0.0045, nama='topi')
    bentuk([(-0.06, 0.2), (0, 0.215), (0.06, 0.2), (0.04, 0.185), (0, 0.195), (-0.04, 0.185)], RAMBUT, (0, 0), 0.004,
           parent=D, z=0.006, nama='kumis')
    mata = [_mata(D, s * 0.042, 0.255, 0.018, 0.006) for s in (-1, 1)]
    for s in (-1, 1):
        garis([(s * 0.065, 0.29), (s * 0.02, 0.297)], 0.006, TINTA, D, 0.0062)        # alis serius
    for s in (-1, 1):
        bentuk(kotak_bulat(0.075, 0.27, 0.035), JAS, (s * 0.22, -0.07), 0.007, rot=s * 8, parent=D, z=0.001,
               nama='lengan')
        bentuk(elips(0.04, 0.042), KULIT, (s * 0.235, -0.21), 0.006, parent=D, z=0.0045, nama='tangan')
    if kaca:
        K = sn.grup((0.3, -0.05, 0.007), rot=(0, 0, -20), parent=D, nama='kaca_pembesar')
        bentuk(kotak_bulat(0.03, 0.17, 0.012), RAMBUT, (0, -0.12), 0.006, parent=K, z=0.0, nama='gagang')
        bentuk(elips(0.085, 0.085), None, (0, 0.03), 0.012, parent=K, z=0.001,
               bahan=ht('#cfe0f2', KOBALT, 0.1, 0.45, 'radial', langkah=0.016, R=0.09), nama='lensa')
    return dict(grup=G, dalam=D, mata=mata)


def orang(pos, warna=KOBALT, skala=1.0, parent=None, z=Z_CETAK + 0.002, nama='orang'):
    """Piktogram penghuni: kepala bulat + badan setengah lingkaran, bergaris tinta. Ukuran ±0,12 m."""
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama=nama); G.scale = (skala,) * 3
    badan = bentuk(elips(0.055, 0.05, 20, 0, 0, 0, math.pi), warna, (0, -0.03), 0.006, parent=G, nama='badan')
    kepala = bentuk(elips(0.032, 0.032, 18), warna, (0, 0.035), 0.006, parent=G, z=0.001, nama='kepalaP')
    return G, badan, kepala


def termometer(pos, t=None, panas=True, parent=None, skala=1.0, z=Z_ATAS):
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='termometer'); G.scale = (skala,) * 3
    bentuk(kotak_bulat(0.028, 0.13, 0.014), PUTIH, (0, 0.03), 0.005, parent=G)
    bentuk(elips(0.026, 0.026), MERAH, (0, -0.045), 0.005, parent=G, z=0.001)
    h = 0.1 if panas else 0.045
    isi = sn.kotak((0.012, h, 0.0003), (0, -0.045 + h / 2, 0.0016), M(MERAH), parent=G, pusat_bawah=False)
    isi.visible_shadow = False
    if t is not None:
        muncul(G, t)
    return G


def rumah(pos, lebar=0.6, parent=None, z=Z_CETAK, t=None):
    """Rumah mewah fasad datar: badan, atap halftone, jendela, pintu, pilar."""
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='rumah')
    w = lebar; h = w * 0.55
    bentuk([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], None, (0, 0), 0.008, parent=G, halus=False,
           bahan=ht(PUTIH, KOBALT, 0.05, 0.4, 'linear', langkah=0.02, R=h * 0.6, arah=(0, -1), pusat=(0, h / 2)),
           nama='dinding')
    bentuk([(-w / 2 - 0.04, h), (w / 2 + 0.04, h), (0, h + w * 0.32)], None, (0, 0), 0.008, parent=G, halus=False,
           z=0.001, bahan=ht(MERAH, TINTA, 0.2, 0.6, 'linear', langkah=0.02, R=w * 0.2, arah=(1, -1),
                             pusat=(0, h + 0.1)), nama='atap')
    for i in range(4):
        for j in range(2):
            x = -w * 0.36 + i * w * 0.24
            if j == 0 and i in (1, 2):
                continue
            bentuk(kotak_bulat(w * 0.1, h * 0.24, 0.005), KUNING, (x, h * (0.3 + 0.38 * j)), 0.005, parent=G,
                   z=0.002, halus=False, nama='jendela')
    bentuk(kotak_bulat(w * 0.14, h * 0.42, 0.03), RAMBUT, (0, h * 0.21), 0.006, parent=G, z=0.002, nama='pintu')
    if t is not None:
        naik(G, t, 0.4)
    return G


def gelas(pos, parent=None, skala=1.0, z=Z_ATAS):
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='gelas'); G.scale = (skala,) * 3
    bentuk([(-0.07, -0.1), (0.07, -0.1), (0.09, 0.12), (-0.09, 0.12)], PUTIH, (0, 0), 0.007, parent=G, halus=False)
    bentuk([(-0.068, -0.09), (0.068, -0.09), (0.082, 0.06), (-0.082, 0.06)], None, (0, 0), 0, parent=G, z=0.001,
           halus=False, bahan=ht('#bcd6f0', KOBALT, 0.1, 0.5, 'linear', langkah=0.016, R=0.08, arah=(0, -1)))
    return G


def piring(pos, parent=None, skala=1.0, z=Z_ATAS, makanan=True):
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='piring'); G.scale = (skala,) * 3
    bentuk(elips(0.14, 0.06), PUTIH, (0, 0), 0.007, parent=G)
    bentuk(elips(0.1, 0.04), '#e9dfc9', (0, 0.002), 0.004, parent=G, z=0.001)
    if makanan:     # puding persik (dessert terkenal Mary): kubah + irisan persik
        bentuk(elips(0.07, 0.07, 24, 0, 0, 0, math.pi), '#f5d9a8', (0, 0.0), 0.006, parent=G, z=0.002)
        for x in (-0.03, 0.025):
            bentuk(elips(0.028, 0.02), '#f29c5a', (x, 0.045), 0.005, parent=G, z=0.003)
    return G


def bakteri(pos, rot=0.0, skala=1.0, parent=None, z=Z_ATAS, warna=MERAH, t=None):
    """Salmonella Typhi: batang (kapsul) dengan flagela bergelombang di sekelilingnya."""
    G = sn.grup((pos[0], pos[1], z), rot=(0, 0, rot), parent=parent, nama='bakteri'); G.scale = (skala,) * 3
    bentuk(kotak_bulat(0.16, 0.06, 0.03), None, (0, 0), 0.006, parent=G, z=0.001,
           bahan=ht(warna, TINTA, 0.05, 0.55, 'linear', langkah=0.012, R=0.04, arah=(0.3, -1)), nama='batang')
    rng = random.Random(int(pos[0] * 1000 + pos[1] * 77))
    for k in range(6):
        a = rng.uniform(0, 2 * math.pi)
        x0, y0 = 0.07 * math.cos(a), 0.025 * math.sin(a)
        pts = []
        for i in range(10):
            u = i / 9
            d = 0.02 + 0.07 * u
            pts.append((x0 + d * math.cos(a) - 0.008 * math.sin(u * 9) * math.sin(a),
                        y0 + d * math.sin(a) + 0.008 * math.sin(u * 9) * math.cos(a)))
        garis(pts, 0.0035, TINTA, G, 0.0)
    if t is not None:
        muncul(G, t, 0.3, bunyi=None)
    return G


def tangan_besar(pos, skala=1.0, parent=None, z=Z_CETAK + 0.002):
    """Tangan terbuka (telapak menghadap kamera), untuk detail 'lewat tangan'."""
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='tangan_besar'); G.scale = (skala,) * 3
    kulit = ht(KULIT, '#c27a5a', 0.0, 0.5, 'linear', langkah=0.022, R=0.25, arah=(1, -1))
    bentuk(kotak_bulat(0.34, 0.36, 0.12), None, (0, -0.05), 0.01, parent=G, bahan=kulit, nama='telapak')
    for i, (x, h) in enumerate(((-0.12, 0.25), (-0.04, 0.29), (0.04, 0.28), (0.12, 0.23))):
        bentuk(kotak_bulat(0.075, h, 0.037), None, (x, 0.1 + h / 2 - 0.02), 0.01, parent=G, bahan=kulit, z=-0.001,
               nama='jari')
    bentuk(kotak_bulat(0.075, 0.2, 0.037), None, (-0.2, -0.02), 0.01, rot=35, parent=G, bahan=kulit, z=-0.0005,
           nama='jempol')
    bentuk(kotak_bulat(0.2, 0.2, 0.08), GAUN, (0, -0.3), 0.01, parent=G, z=-0.002, nama='lengan_baju')
    return G


def kartu(pos, ukuran, t=None, label=None, rot=0.0, warna=KERTAS_TERANG, paku=MERAH, z=Z_KARTU, tebal=0.003):
    """Kartu barang bukti: kertas tebal 3 mm (bayangan nyata ke kanan bawah), paku, label mono di atas.
    Isi kartu: pakai parent=kartu dan z mulai Z_ATAS - Z_KARTU. Masuk naik dari bawah."""
    w, h = ukuran
    G = sn.grup((pos[0], pos[1], z), rot=(0, 0, rot), nama='kartu')
    k = sn.kotak((w, h, tebal), (0, 0, 0), M(warna), parent=G, pusat_bawah=True, nama='kartu_kertas')
    k.visible_shadow = True
    garis([(-w / 2 + 0.012, -h / 2 + 0.012), (w / 2 - 0.012, -h / 2 + 0.012), (w / 2 - 0.012, h / 2 - 0.012),
           (-w / 2 + 0.012, h / 2 - 0.012), (-w / 2 + 0.012, -h / 2 + 0.012)], 0.003, TINTA, G, tebal + 0.0003)
    if label:
        teks(label, (-w / 2 + 0.03, h / 2 - 0.045), 0.03, TINTA, sn.MONO, z=tebal + 0.0004, parent=G)
    if paku:
        p = sn.cakram(0.016, (0, h / 2 - 0.02, tebal + 0.006), M(paku), parent=G, n=20, tebal=0.006)
        p.visible_shadow = True
    if t is not None:
        naik(G, t, 0.55)
    return G


def cap(isi, pos, t, warna=MERAH, rot=-8, ukuran=0.085, z=Z_CAP, kuat=1.0, kilat_=0.3, guncang_=0.016, dua=True):
    """Cap karet menghantam: dari 2,6x dan terangkat (bayangan jauh) ke 1x dalam 0,09 dtk (ease-in), lalu
    pantul kecil; guncang + kilat + bunyi 'cap' pada frame yang sama. Tinta merah berbintik (tidak penuh)."""
    font = sn.DIN
    w = lebar_teks(isi, ukuran, font) + ukuran * 0.9
    h = ukuran * 1.75
    G = sn.grup((pos[0], pos[1], z), rot=(0, 0, rot), nama='cap')
    m = bpy.data.materials.new(f'ds_cap_{isi}')
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N.get('Principled BSDF'); bs.inputs['Base Color'].default_value = sn.hex2lin(warna)
    bs.inputs['Roughness'].default_value = 1.0
    for kk in ('Specular IOR Level', 'Specular'):
        if kk in bs.inputs:
            bs.inputs[kk].default_value = 0.0
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.36
    L.new(nz.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], bs.inputs['Alpha'])
    tx = sn.teks3d(isi, (0, 0, 0.0006), ukuran, m, font=font, rata='CENTER', parent=G)
    for d, tb in ((0.0, ukuran * 0.1), (ukuran * 0.22, ukuran * 0.045)) if dua else ((0.0, ukuran * 0.1),):
        pts = kotak_bulat(w - 2 * d, h - 2 * d, ukuran * 0.25)
        o = sn.garis([(x, y, 0.0006) for x, y in pts + pts[:1]], tb, m, parent=G, nama='bingkai_cap')
        o.visible_shadow = False
    tx.visible_shadow = False      # tanpa bayangan: kalau tidak, cap meninggalkan 'hantu' di kertas
    mk.kf(G, 'scale', 0, (0, 0, 0), 'CONSTANT')
    mk.kf(G, 'scale', t - 0.091, (2.6, 2.6, 1), 'QUAD', 'EASE_IN')
    mk.kf(G, 'location', t - 0.091, (pos[0], pos[1], z + 0.35), 'QUAD', 'EASE_IN')
    mk.kf(G, 'location', t, (pos[0], pos[1], z), 'LINEAR')
    mk.kf(G, 'scale', t, (0.94, 0.94, 1), 'SINE', 'EASE_OUT')
    mk.kf(G, 'scale', t + 0.07, (1.04, 1.04, 1), 'SINE', 'EASE_IN_OUT')
    mk.kf(G, 'scale', t + 0.16, (1, 1, 1), 'SINE', 'EASE_IN_OUT')
    guncang(t, guncang_ * kuat)
    if kilat_:
        kilat(t, kilat_)
    sn.bunyi(t, 'cap', kuat)
    return G


def plat_nama(isi, pos, t=None, ukuran=0.05, parent=None, z=Z_ATAS, rot=0):
    """Papan nama mugshot: pelat tinta, teks kertas tebal."""
    w = lebar_teks(isi, ukuran, BULAT) + ukuran * 1.2
    G = sn.grup((pos[0], pos[1], z), rot=(0, 0, rot), parent=parent, nama='plat_nama')
    k = sn.kotak((w, ukuran * 1.8, 0.002), (0, 0, 0), M(TINTA), parent=G, pusat_bawah=True)
    teks(isi, (0, 0), ukuran, KERTAS_TERANG, BULAT, 'CENTER', z=0.0024, parent=G)
    if t is not None:
        naik(G, t, 0.3)
    return G


def pengukur_tinggi(pos, lebar=0.86, tinggi=1.0, parent=None, z=Z_PETA, t=None, dari=150, langkah_cm=10):
    """Latar mugshot: garis tinggi tiap 10 cm dengan angka, garis tebal tiap 50."""
    G = sn.grup((pos[0], pos[1], z), parent=parent, nama='pengukur')
    sn.kotak((lebar, tinggi, 0.0002), (0, tinggi / 2, 0), ht('#e4d6b8', TINTA, 0.08, 0.08, langkah=0.02),
             parent=G, pusat_bawah=False).visible_shadow = False
    n = 6
    for i in range(n + 1):
        y = i * tinggi / n
        cm = dari + i * langkah_cm
        tb = 0.006 if cm % 50 == 0 else 0.0035
        garis([(-lebar / 2, y), (lebar / 2, y)], tb, TINTA, G, 0.0004)
        teks(str(cm), (-lebar / 2 + 0.015, y + 0.018), 0.026, TINTA, sn.MONO, z=0.0005, parent=G)
    if t is not None:
        muncul(G, t, 0.3, bunyi=None)
    return G


def tali(pts, t, dur=0.6, warna=MERAH, tebal=0.005, z=Z_ATAS + 0.006):
    """Benang merah antar-barang bukti, sedikit melengkung ke bawah, tergambar dari ujung ke ujung."""
    hasil = []
    for (a, b) in zip(pts, pts[1:]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.05)
        p = [(a[0] + (mid[0] - a[0]) * u * 2 if u < 0.5 else mid[0] + (b[0] - mid[0]) * (u - 0.5) * 2,
              (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * mid[1] + u ** 2 * b[1], z) for u in (i / 16 for i in range(17))]
        o = sn.garis(p, tebal, M(warna), nama='tali'); o.visible_shadow = True
        sn.gambar(o, t, dur, ease='SINE')
        hasil.append(o)
        t += dur * 0.8
    return hasil


def redaksi(pos, lebar, tinggi, t_cetak, t_angkat=None, z=Z_ATAS + 0.004, warna=TINTA):
    """Bar sensor: tercetak dari kiri ke kanan, lalu (opsional) terangkat lepas ke atas."""
    G = sn.grup((pos[0] - lebar / 2, pos[1], z), nama='redaksi')
    b = sn.kotak((lebar, tinggi, 0.002), (lebar / 2, 0, 0), M(warna), parent=G, pusat_bawah=True)
    mk.kf(G, 'scale', 0, (0, 1, 1), 'CONSTANT')
    mk.kf(G, 'scale', t_cetak, (0, 1, 1), 'QUAD', 'EASE_OUT')
    mk.kf(G, 'scale', t_cetak + 0.25, (1, 1, 1), 'QUAD', 'EASE_OUT')
    sn.bunyi(t_cetak, 'kertas', 0.5)
    if t_angkat:
        p = tuple(G.location)
        mk.kf(G, 'location', t_angkat, p, 'BACK', 'EASE_IN')
        mk.kf(G, 'location', t_angkat + 0.35, (p[0], p[1] + 0.25, p[2] + 0.1), 'BACK', 'EASE_IN')
        mk.kf(G, 'scale', t_angkat + 0.3, (1, 1, 1), 'LINEAR')
        mk.kf(G, 'scale', t_angkat + 0.36, (0, 0, 0), 'CONSTANT')
    return G


def coret_tally(pos, n, t0, jeda=0.08, tinggi=0.09, jarak=0.026, warna=TINTA, z=Z_ATAS, kolom=10):
    """Turus (tally) n buah, berkelompok lima (garis kelima menyilang), ditulis satu per `jeda`."""
    objs = []
    k = 0
    for i in range(n):
        grp, idx = divmod(i, 5)
        baris, kol = divmod(grp, kolom // 5 * 1)
        x0 = pos[0] + kol * (5 * jarak + 0.03)
        y0 = pos[1] - baris * (tinggi + 0.04)
        if idx < 4:
            pts = [(x0 + idx * jarak, y0), (x0 + idx * jarak + 0.004, y0 + tinggi)]
        else:
            pts = [(x0 - 0.01, y0 + tinggi * 0.25), (x0 + 3 * jarak + 0.012, y0 + tinggi * 0.75)]
        o = garis(pts, 0.007, warna, None, z)
        sn.gambar(o, t0 + i * jeda, 0.06, ease='LINEAR')
        if i % 2 == 0:
            sn.bunyi(t0 + i * jeda, 'ketik', 0.5)
        objs.append(o)
    return objs


def panah(a, b, t, warna=TINTA, tebal=0.012, z=Z_ATAS + 0.002, dur=0.4):
    """Panah tebal tergambar dari a ke b, dengan kepala segitiga yang muncul di ujung."""
    o = garis([a, b], tebal, warna, None, z)
    sn.gambar(o, t, dur, ease='CUBIC')
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    kp = bentuk([(0.0, 0.0), (-0.06, 0.035), (-0.06, -0.035)], warna, b, 0, rot=ang, halus=False, z=z + 0.0002)
    muncul(kp, t + dur * 0.9, 0.2, bunyi=None)
    return o, kp


def selesai():
    pass
