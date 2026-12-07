"""sinema — mode diorama 3D sinematik (gaya Shorts Motionformat) untuk Blender 5.x.

Aktif bila naskah.json berisi  "gaya": "sinema".  Bedanya dengan motionkit (2D datar):
  * kamera perspektif yang SELALU bergerak pelan (dolly) + DOF (latar buram),
  * benda 3D bercahaya fisik (cahaya kunci hangat, bayangan lembut, AgX, bloom),
  * satu set (meja) yang terus berubah, bukan ganti layar,
  * teks narasi muncul kata demi kata (serif, kiri atas, kata kunci miring emas)
    dibuat OTOMATIS dari naskah, sebagai strip teks di scene "Final".

Satuan dunia = meter; z ke atas; meja di z = 0. Waktu = detik absolut (sh.t0, sh.word()).
Fungsi animasi umum (kf, nilai, tampil) dipinjam dari motionkit.
"""
import bpy, bmesh, math, os, random
import motionkit as mk
from motionkit import kf, nilai, hex2lin, tampil

FILM = None
BUNYI = []          # kejadian efek bunyi (t, jenis, kuat, manual) -> dipakai bunyi.py saat build


def bunyi(t, jenis='impact', kuat=1.0):
    """Efek bunyi manual pada waktu t: impact, boom, riser (puncaknya di t), whoosh, desis, stinger,
    ding, pop, tik. Efek manual selalu dipakai (tidak terkena batas kepadatan)."""
    BUNYI.append((t, jenis, kuat, True))


def _catat(t, jenis, kuat=1.0):
    if t is not None and t > 0.05:
        BUNYI.append((t, jenis, kuat, False))
# Font: pakai font sistem bila ada (macOS / Windows), selain itu font OFL di assets/fonts.
_FONTDIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts'))
_MACF = '/System/Library/Fonts/Supplemental'
_WINF = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')


def _cari_font(mac, win, cadangan):
    # VAE_FONT_BAWAAN=1: selalu pakai font OFL bawaan (tampilan sama di semua OS)
    if os.environ.get('VAE_FONT_BAWAAN'):
        return os.path.join(_FONTDIR, cadangan)
    for p in (os.path.join(_MACF, mac), os.path.join(_WINF, win) if win else None,
              os.path.join(_FONTDIR, cadangan)):
        if p and os.path.exists(p):
            return p
    return os.path.join(_FONTDIR, cadangan)


SERIF = _cari_font('Georgia.ttf', 'georgia.ttf', 'Gelasio-Regular.ttf')
SERIF_I = _cari_font('Georgia Italic.ttf', 'georgiai.ttf', 'Gelasio-Italic.ttf')
SERIF_B = _cari_font('Georgia Bold.ttf', 'georgiab.ttf', 'Gelasio-Bold.ttf')
EMAS = '#e9c46a'
KREM = '#f6efe2'


def _font(path):
    if not os.path.exists(path):
        path = mk.FILM.font('judul').filepath if mk.FILM.font('judul') else path
    return bpy.data.fonts.load(path, check_existing=True)


# ================================================================ setup
def setup(film, latar='#120d0a', terang_latar=1.0, sampel=None):
    """naskah.json "kualitas": draf | cepat (bawaan) | penuh | ultra (lihat kualitas.py). Bisa diganti saat render."""
    global FILM
    import kualitas
    nama_q = film.cfg.get('kualitas', 'cepat')
    if nama_q not in kualitas.TINGKAT:
        print(f'[sinema] PERINGATAN: kualitas "{nama_q}" tidak dikenal; memakai "cepat"'); nama_q = 'cepat'
    FILM = film
    mk.FILM = film
    sc = bpy.context.scene
    sc.name = 'Diorama'
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    r = sc.render
    sc.render.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y = film.res
    r.fps = film.fps
    sc.frame_start, sc.frame_end = 1, film.f(film.total) - 1
    try:
        sc.view_settings.view_transform = 'AgX'
        for lk in ('AgX - Medium High Contrast', 'Medium High Contrast'):
            try:
                sc.view_settings.look = lk; break
            except Exception:
                pass
    except Exception:
        sc.view_settings.view_transform = 'Filmic'
    e = sc.eevee
    for k, v in (('use_shadows', True), ('use_raytracing', False), ('use_fast_gi', False)):
        if hasattr(e, k):
            setattr(e, k, v)
    kualitas.terapkan_scene(sc, nama_q)
    if sampel:
        e.taa_render_samples = sampel
    r.motion_blur_shutter = 0.5
    w = bpy.data.worlds.new('Dunia'); sc.world = w
    try:
        bg = w.node_tree.nodes['Background']
        bg.inputs[0].default_value = hex2lin(latar); bg.inputs[1].default_value = terang_latar
    except Exception:
        w.color = hex2lin(latar)[:3]
    # kamera + titik fokus
    cd = bpy.data.cameras.new('Kamera')
    cd.lens, cd.sensor_width = 50, 36
    cd.clip_start, cd.clip_end = 0.02, 300
    cam = bpy.data.objects.new('Kamera', cd); film.col.objects.link(cam)
    fok = bpy.data.objects.new('Fokus', None); film.col.objects.link(fok)
    c = cam.constraints.new('TRACK_TO'); c.target = fok
    c.track_axis, c.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
    iso = film.cfg.get('gaya') == 'isometrik'
    film.iso = iso
    cd.dof.use_dof = not iso; cd.dof.focus_object = fok; cd.dof.aperture_fstop = 2.8
    if iso:                         # latar dari scene Final (gradasi); benda melayang tanpa lantai
        r.film_transparent = True
        if 'latar' not in film.cfg:
            try:
                w.node_tree.nodes['Background'].inputs[0].default_value = hex2lin('#6d7f90')
                w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
            except Exception:
                pass
    cd.dof.aperture_blades = 7
    if film.H > film.W:
        cd.shift_y = 0.05          # subjek sedikit turun: ruang atas untuk teks
    sc.camera = cam
    film.cam, film.fokus = cam, fok
    _komposit(sc)
    if film.cfg.get('gaya') == 'komik':
        _setup_komik(sc, cd, w, film)
    if film.cfg.get('gaya') == 'termal':
        _setup_termal(sc, cd, w, film)
    if film.cfg.get('gaya') == 'dataviz':
        _setup_dataviz(sc, cd, w, film)
    if film.cfg.get('gaya') == 'dossier':
        import dossier
        dossier.setup(sc, cd, w, film)
    return film


def _setup_dataviz(sc, cd, w, film):
    """Kertas di meja, kamera 2D dari atas: DOF tipis (kertas tetap tajam), cahaya lembut, latar krem gelap."""
    import dataviz as dv
    cd.dof.use_dof = True           # f/64 (tajam) di kamera 2D; f/2 hanya untuk dv.kamera_rendah
    cd.dof.aperture_fstop = 64
    cd.clip_start, cd.clip_end = 0.003, 20
    film.cam.constraints.clear()    # rotasi dikunci langsung oleh dv.kamera (lihat lurus ke bawah tanpa pelintir)
    cd.shift_y = 0.0
    try:
        w.node_tree.nodes['Background'].inputs[0].default_value = hex2lin('#e9dfcc')
        w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
    except Exception:
        pass
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    dv.setup_cahaya()


# ================================================================ gaya kamera termal
# palet "iron" kamera termal: hitam-ungu (dingin) -> magenta -> merah-oranye -> kuning -> putih (panas)
PALET_BESI = [(0.0, '#06020f'), (0.16, '#24095f'), (0.36, '#7e0f9c'), (0.56, '#d8332f'), (0.74, '#ff8a00'),
              (0.9, '#ffd21a'), (1.0, '#fff8dc')]


def _rentang_termal():
    t = FILM.cfg.get('termal', {})
    return float(t.get('min', 20.0)), float(t.get('maks', 62.0))


def warna_suhu(suhu):
    """Warna palet besi (linear RGBA) untuk suhu °C pada rentang naskah "termal": {"min", "maks"}."""
    a, b = _rentang_termal()
    x = min(1.0, max(0.0, (suhu - a) / (b - a)))
    for (x0, c0), (x1, c1) in zip(PALET_BESI, PALET_BESI[1:]):
        if x <= x1:
            k = (x - x0) / (x1 - x0)
            p, q = hex2lin(c0), hex2lin(c1)
            return tuple(p[i] + (q[i] - p[i]) * k for i in range(3)) + (1.0,)
    return hex2lin(PALET_BESI[-1][1])


def _setup_termal(sc, cd, w, film):
    """Kamera termal: semua benda memancarkan warna sesuai suhunya (bahan_termal), tanpa DOF, sedikit pendar."""
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    cd.dof.use_dof = False
    a, b = _rentang_termal()
    try:
        bg = w.node_tree.nodes['Background']
        bg.inputs[0].default_value = warna_suhu(film.cfg.get('termal', {}).get('latar', a + 1))
        bg.inputs[1].default_value = 1.0
    except Exception:
        pass
    film.termal = True


def bahan_termal(suhu, variasi=0.8, tepi=-2.5, skala=4.0, nama=None):
    """Bahan kamera termal: warna dari suhu (°C), bukan dari cahaya. variasi = belang acak ±°C (tekstur),
    tepi = beda suhu di sisi yang menyamping (bentuk tetap terbaca). Ubah suhu dengan sn.ubah_suhu(m, t, ke)."""
    a, b = _rentang_termal()
    m = bpy.data.materials.new(nama or f'termal_{suhu}')
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    val = N.new('ShaderNodeValue'); val.name = 'suhu'; val.outputs[0].default_value = suhu
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = skala
    nz.inputs['Detail'].default_value = 3.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    def mth(op, x, y):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    acak = mth('MULTIPLY', mth('SUBTRACT', nz.outputs['Fac'], 0.5), 2 * variasi)
    T = mth('ADD', mth('ADD', val.outputs[0], acak), mth('MULTIPLY', lw.outputs['Facing'], tepi))
    derau = (FILM.cfg.get('termal') or {}).get('derau', 0.25) if FILM is not None else 0.25
    if derau:
        # derau sensor: butir kasar seukuran piksel detektor (±320 kolom), berganti tiap frame (bukan gradasi CG mulus)
        vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'
        rw, rh = FILM.res if FILM is not None else (1080, 1920)
        vm.inputs[1].default_value = (320.0 * rw / max(rw, rh), 320.0 * rh / max(rw, rh), 1.0)
        L.new(tc.outputs['Window'], vm.inputs[0])
        fl = N.new('ShaderNodeVectorMath'); fl.operation = 'FLOOR'; L.new(vm.outputs[0], fl.inputs[0])
        wn = N.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '4D'
        L.new(fl.outputs[0], wn.inputs['Vector'])
        d = wn.inputs['W'].driver_add('default_value').driver
        d.type = 'SCRIPTED'; d.expression = 'frame'
        T = mth('ADD', T, mth('MULTIPLY', mth('SUBTRACT', wn.outputs['Value'], 0.5), 2 * derau))
    mr = N.new('ShaderNodeMapRange'); mr.clamp = True
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = a, b
    L.new(T, mr.inputs['Value'])
    ramp = N.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = PALET_BESI[0][0], hex2lin(PALET_BESI[0][1])
    el[1].position, el[1].color = PALET_BESI[-1][0], hex2lin(PALET_BESI[-1][1])
    for x, c in PALET_BESI[1:-1]:
        e = el.new(x); e.color = hex2lin(c)
    L.new(mr.outputs['Result'], ramp.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); L.new(ramp.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs[0], out.inputs['Surface'])
    m['a0'] = 1.0
    m['suhu'] = suhu
    return m


def ubah_suhu(m, t, ke, dur=1.0):
    """Suhu bahan termal naik/turun dari nilai sekarang ke `ke` °C dalam `dur` detik mulai t."""
    s = m.node_tree.nodes['suhu'].outputs[0]
    kf(s, 'default_value', t, m.get('suhu', s.default_value))
    kf(s, 'default_value', t + dur, ke)
    m['suhu'] = ke


def _angka(nilai):
    return f'{nilai:.1f}'.replace('.', ',')


def bidik(pos, t, nilai, t_akhir=None, ukuran=0.1, parent=None, sisi=1):
    """Titik bidik kamera termal (lingkaran + silang + angka °C), selalu menghadap kamera.
    pos = titik dunia yang diukur; sisi=-1 menaruh angka di kiri."""
    g = grup(pos, parent=parent, nama='bidik')
    c = g.constraints.new('DAMPED_TRACK'); c.target = FILM.cam; c.track_axis = 'TRACK_Z'
    putih = bahan_aksen('#ffffff')
    r, tb = ukuran, ukuran * 0.06
    garis(pts_lingkaran(r, 48), tb, putih, parent=g, tutup=True, nama='bidik_cincin')
    for (x0, y0), (x1, y1) in (((-r * 0.35, 0), (r * 0.35, 0)), ((0, -r * 0.35), (0, r * 0.35))):
        garis([(x0, y0, 0), (x1, y1, 0)], tb, putih, parent=g, nama='bidik_silang')
    tx = teks3d(_angka(nilai) + ' °C', (sisi * r * 1.35, 0, 0), r * 0.9, putih, font=DIN,
                rata='LEFT' if sisi > 0 else 'RIGHT', parent=g, nama='bidik_angka')
    tumbuh(g, t, 0.25, _bunyi=False)
    _catat(t, 'tik', 1.0)
    if t_akhir:
        susut(g, t_akhir, 0.2)
    return g


def _setup_komik(sc, cd, w, film):
    """Gaya komik-noir: warna datar (Standard), garis tinta Freestyle, tanpa DOF/bloom."""
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    cd.dof.use_dof = False
    sc.render.use_compositing = False
    try:
        bg = w.node_tree.nodes['Background']
        bg.inputs[0].default_value = hex2lin(film.cfg.get('latar_komik', '#1a1a1a')); bg.inputs[1].default_value = 1.0
    except Exception:
        pass
    r = sc.render
    r.use_freestyle = True
    r.line_thickness_mode = 'RELATIVE'
    fs = sc.view_layers[0].freestyle_settings
    ls = fs.linesets[0]
    for k in ('select_silhouette', 'select_border', 'select_crease'):
        setattr(ls, k, True)
    st = ls.linestyle
    st.color = (0.02, 0.02, 0.02)
    st.thickness = film.cfg.get('tebal_tinta', 1.5)
    film.komik = True


def bahan_komik(warna='#f4efe6', gelap=0.12, arsir=0.42, rapat=None, tinta='#141414', nama=None, pola='titik'):
    """Material toon noir: terang = warna, bayang tengah = screentone (pola='titik', ala komik cetak) atau
    arsiran diagonal (pola='garis'), bayang dalam = hitam.
    Cahaya dihitung dari Diffuse putih (ShaderToRGB), jadi ambangnya tidak tergantung warna benda."""
    rapat = rapat or (900.0 if pola == 'titik' else 260.0)
    key = ('komik', warna, gelap, arsir, rapat, tinta, pola)
    if nama is None and key in _CACHE_KOMIK:
        return _CACHE_KOMIK[key]
    m = bpy.data.materials.new(nama or f'komik_{warna}')
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    dif = N.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    bw = N.new('ShaderNodeRGBToBW'); L.new(s2r.outputs['Color'], bw.inputs[0])
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Window'], sep.inputs[0])
    def mth(op, a, b):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    asp = FILM.W / FILM.H if FILM else 0.5625
    xa = mth('MULTIPLY', sep.outputs[0], asp)
    if pola == 'titik':        # kisi titik miring 45 derajat: sin(u)*sin(v) di atas ambang = titik tinta
        u = mth('SINE', mth('MULTIPLY', mth('ADD', xa, sep.outputs[1]), rapat), 0)
        v = mth('SINE', mth('MULTIPLY', mth('SUBTRACT', xa, sep.outputs[1]), rapat), 0)
        garis_ = mth('GREATER_THAN', mth('MULTIPLY', u, v), 0.3)
    else:
        garis_ = mth('GREATER_THAN', mth('SINE', mth('MULTIPLY', mth('ADD', xa, sep.outputs[1]), rapat), 0), 0.35)
    m_hitam = mth('LESS_THAN', bw.outputs[0], gelap)
    m_arsir = mth('MULTIPLY', mth('LESS_THAN', bw.outputs[0], arsir), garis_)
    def mix(fac, a, b):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'
        L.new(fac, n.inputs['Factor'])
        for sock, v in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                L.new(v, sock)
        return n.outputs[2]
    hitam = tuple(hex2lin(tinta))
    c1 = mix(m_arsir, tuple(hex2lin(warna)), hitam)
    c2 = mix(m_hitam, c1, hitam)
    em = N.new('ShaderNodeEmission'); L.new(c2, em.inputs['Color'])
    L.new(em.outputs[0], out.inputs['Surface'])
    m['a0'] = 1.0
    if nama is None:
        _CACHE_KOMIK[key] = m
    return m


_CACHE_KOMIK = {}


KUNING = '#f2b705'          # aksen komik-noir (acuan: kertas krem + kuning)


def bahan_aksen(warna=KUNING, kuat=1.0):
    """Warna datar tanpa bayangan (aksen kuning komik noir, teks SFX)."""
    m = bpy.data.materials.new(f'aksen_{warna}')
    nt = m.node_tree; N = nt.nodes
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hex2lin(warna); em.inputs['Strength'].default_value = kuat
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    m['a0'] = 1.0
    return m


def sfx(isi, pos, t, ukuran=0.35, warna=KUNING, t_akhir=None, parent=None):
    """Teks efek bunyi komik (HOEK!, DUAR!) yang muncul memantul dan selalu menghadap kamera."""
    o = teks3d(isi, pos, ukuran, bahan_aksen(warna), font=DIN, tebal=0.03, parent=parent, nama='sfx',
               hadap_kamera=True)
    tumbuh(o, t, 0.35, ease='BACK', _bunyi=False)
    _catat(t, 'impact')
    if t_akhir:
        susut(o, t_akhir, 0.2)
    return o


def balon(teks, pos, t, t_akhir=None, ukuran=0.08, ekor=(-0.25, -0.9), parent=None, pikiran=False):
    """Balon dialog komik yang selalu menghadap kamera. '|' = ganti baris. ekor = ujung ekor relatif ukuran
    balon (x, y), mis. (-0.25, -0.9) ke kiri bawah menuju mulut tokoh. pikiran=True: tanpa ekor runcing,
    diganti dua bulatan kecil."""
    baris = teks.split('|')
    w = max(len(b) for b in baris) * ukuran * 0.62 + ukuran * 2.0
    h = len(baris) * ukuran * 1.3 + ukuran * 1.5
    g = grup(pos, parent=parent, nama='balon')
    c = g.constraints.new('DAMPED_TRACK'); c.target = FILM.cam; c.track_axis = 'TRACK_Z'
    putih = bahan_aksen('#fbf8f1')
    isi = cakram(0.5, (0, 0, 0), putih, parent=g, nama='balon_isi')
    isi.scale = (w, h, 1)
    ex, ey = ekor[0] * w, ekor[1] * h
    if pikiran:
        for k, r in ((0.55, 0.07), (0.85, 0.045)):
            b = cakram(r * h, (ex * k, ey * k, -0.002), putih, parent=g, nama='balon_ekor')
    else:
        prisma([(-0.09 * w, -0.25 * h), (0.07 * w, -0.25 * h), (ex, ey)], 0.001, (0, 0, -0.003), putih,
               parent=g, nama='balon_ekor')
    teks3d('\n'.join(baris), (0, 0, 0.003), ukuran, bahan_aksen('#141414'), font=MONO, parent=g, nama='balon_teks')
    tumbuh(g, t, 0.3, _bunyi=False)
    _catat(t, 'pop', 0.7)
    if t_akhir:
        susut(g, t_akhir, 0.2)
    return g


def _bingkai_panel(path, W, H, tepi=0.03, garis=0.007, kertas='#efe9dd'):
    """Bingkai panel komik: margin kertas + garis hitam tebal (overlay PNG)."""
    import numpy as np
    px = np.zeros((H, W, 4))
    m, g = int(tepi * W), max(3, int(garis * W))
    k = _srgb(kertas)
    for sl in (np.s_[:m, :], np.s_[H - m:, :], np.s_[:, :m], np.s_[:, W - m:]):
        px[sl + (np.s_[:3],)] = k; px[sl + (3,)] = 1
    for sl in (np.s_[m:m + g, m:W - m], np.s_[H - m - g:H - m, m:W - m], np.s_[m:H - m, m:m + g],
               np.s_[m:H - m, W - m - g:W - m]):
        px[sl + (np.s_[:3],)] = 0.02; px[sl + (3,)] = 1
    _png(path, px)


def _komposit(sc):
    """Bloom halus untuk benda bercahaya."""
    try:
        ng = bpy.data.node_groups.new('Komposit', 'CompositorNodeTree')
        sc.compositing_node_group = ng
        ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new('CompositorNodeRLayers')
        gl = ng.nodes.new('CompositorNodeGlare')
        out = ng.nodes.new('NodeGroupOutput')
        for k, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.2),
                     ('Strength', 0.35), ('Size', 0.6)):
            s = gl.inputs.get(k)
            if s is not None:
                try:
                    s.default_value = v
                except Exception:
                    pass
        ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
        ng.links.new(gl.outputs['Image'], out.inputs[0])
    except Exception as ex:
        print('[sinema] komposit dilewati:', ex)


# ================================================================ kamera
def kamera(t, pos, lihat, lens=None, f=None):
    """Kunci posisi kamera & titik yang dilihat pada waktu t. Di antara kunci, kamera meluncur
    halus (Bezier). Beri kunci tiap 3–6 detik supaya kamera tidak pernah diam."""
    cam, fok = FILM.cam, FILM.fokus
    kf(cam, 'location', t, pos)
    kf(fok, 'location', t, lihat)
    if lens is not None:
        kf(cam.data, 'lens', t, lens)
    if f is not None:
        kf(cam.data.dof, 'aperture_fstop', t, f)


def goyang_kamera(t0, t1, amp=0.006, periode=3.7):
    """Getar tangan sangat halus (handheld) lewat modifier noise."""
    cam = FILM.cam
    cam.keyframe_insert('location', frame=FILM.f(t0))
    for fc in mk._fcurves(cam):
        if fc.data_path == 'location':
            m = fc.modifiers.new('NOISE')
            m.scale, m.strength = periode * FILM.fps, amp * 2
            m.phase = fc.array_index * 13.7


def mulus_kamera(dorong=0.06):
    """Kamera tidak pernah berhenti: handle AUTO (kecepatan menerus melewati kunci, bukan melambat-berhenti di
    tiap kunci) dan segmen yang nyaris diam diberi dorongan pelan ke titik lihat. Dipanggil otomatis oleh final()."""
    import mathutils
    cam, fok = FILM.cam, FILM.fokus
    # dataviz: AUTO_CLAMPED (tanpa lewat batas): kamera presisi di atas kertas, tidak menembus kertas saat menukik
    tipe = 'AUTO_CLAMPED' if (FILM.cfg.get('gaya') == 'dataviz' or FILM.cfg.get('kamera_klem')) else 'AUTO'
    if FILM.cfg.get('gaya') == 'dataviz':
        dorong = min(dorong, 0.015)     # bingkai grafik dihitung presisi: dorongan kecil saja
    for ob in (cam, fok):
        for fc in mk._fcurves(ob):
            if fc.data_path == 'location':
                kp = list(fc.keyframe_points)
                for i, k in enumerate(kp):
                    if k.interpolation == 'BEZIER':
                        k.handle_left_type = k.handle_right_type = tipe
                for i in range(1, len(kp)):        # potongan (dua kunci berdempet): jangan berayun melewati lompatan
                    if kp[i].co[0] - kp[i - 1].co[0] <= 3:
                        kp[i - 1].handle_left_type = 'VECTOR'
                        kp[i].handle_left_type = kp[i].handle_right_type = 'VECTOR'
                fc.update()
    fcs = {fc.array_index: fc for fc in mk._fcurves(cam) if fc.data_path == 'location'}
    ffs = {fc.array_index: fc for fc in mk._fcurves(fok) if fc.data_path == 'location'}
    if len(fcs) < 3:
        return 0
    v = lambda d, f: mathutils.Vector([d[i].evaluate(f) if i in d else 0 for i in range(3)])
    akhir = bpy.context.scene.frame_end
    frames = sorted({round(k.co[0]) for fc in fcs.values() for k in fc.keyframe_points})
    if frames[-1] < akhir - FILM.fps:          # setelah kunci terakhir kamera masih terus mendorong pelan
        frames.append(akhir)
        p = v(fcs, frames[-2])
        for i in range(3):
            fcs[i].keyframe_points.insert(akhir, p[i])
    n = 0
    for fa, fb in zip(frames, frames[1:]):
        if fb - fa <= 3 or fb - fa < FILM.fps * 0.8:
            continue
        pa, pb = v(fcs, fa), v(fcs, fb)
        tgt = v(ffs, fb) if len(ffs) == 3 else mathutils.Vector(fok.location)
        jarak = (tgt - pb).length
        if (pb - pa).length < 0.03 * jarak:
            pb2 = pb + (tgt - pb) * dorong
            for i in range(3):
                for k in fcs[i].keyframe_points:
                    if round(k.co[0]) == fb:
                        k.co[1] = pb2[i]; k.handle_left_type = k.handle_right_type = tipe
            n += 1
    for fc in fcs.values():
        fc.update()
    return n


def hidupkan(kuat=1.0, seed=3):
    """Gerak hidup halus untuk benda yang muncul lewat tumbuh(): bergoyang dan naik-turun pelan sendiri
    (modifier noise, menumpang di atas animasi yang ada). Dipanggil otomatis oleh final() (bukan untuk sinema)."""
    rng = random.Random(seed)
    n = 0
    for o in list(bpy.data.objects):
        if o.parent is not None or o.type in ('CAMERA', 'LIGHT') or o.name.startswith(('Fokus', 'Kamera')):
            continue
        fcs = list(mk._fcurves(o))
        if not any(fc.data_path == 'scale' for fc in fcs):
            continue
        dims = [max(c.dimensions) for c in [o] + list(o.children_recursive) if hasattr(c, 'dimensions')]
        ukuran = max(dims) if dims else 0.3
        for path, idx, amp in (('rotation_euler', 2, math.radians(2.2) * kuat), ('location', 2, 0.012 * ukuran * kuat)):
            fc = next((f for f in mk._fcurves(o) if f.data_path == path and f.array_index == idx), None)
            if fc is None:
                o.keyframe_insert(path, index=idx, frame=1)
                fc = next((f for f in mk._fcurves(o) if f.data_path == path and f.array_index == idx), None)
            if fc is None:
                continue
            m = fc.modifiers.new('NOISE')
            m.scale = rng.uniform(1.6, 2.8) * FILM.fps
            m.strength = amp * 2
            m.phase = rng.uniform(0, 100)
        n += 1
    return n


def kejadian_kamera():
    """Baca kunci lokasi kamera: lompatan (kunci CONSTANT, potong panel) -> whoosh; luncuran jauh -> desis."""
    import mathutils
    fcs = {fc.array_index: fc for fc in mk._fcurves(FILM.cam) if fc.data_path == 'location'}
    if len(fcs) < 3:
        return []
    kunci = sorted({round(k.co[0], 2) for fc in fcs.values() for k in fc.keyframe_points})
    titik = [(f, mathutils.Vector([fcs[i].evaluate(f) for i in range(3)])) for f in kunci]
    fok = FILM.fokus
    out = []
    for (fa, pa), (fb, pb) in zip(titik, titik[1:]):
        lompat = fb - fa <= 3                              # dua kunci berdempet = potong
        jarak = (pb - pa).length
        ref = max(0.05, (pa - mathutils.Vector(fok.location)).length)
        t = (fb if lompat else fa) / FILM.fps
        if lompat and jarak > 0.05:
            out.append((t, 'whoosh', 1.0, False))
        elif not lompat and jarak / ref > 0.6 and (fb - fa) / FILM.fps < 4:
            out.append((t + 0.4, 'desis', 0.8, False))
    return out


# ================================================================ cahaya
def cahaya(jenis, pos, energi, warna='#fff1dc', ukuran=1.0, arah=None, lihat=None, nama='cahaya', bayang=True, kilau=1.0):
    """kilau=0: lampu tidak tampak sebagai pantulan (kotak putih) di permukaan mengilap."""
    L = bpy.data.lights.new(nama, jenis)
    L.specular_factor = kilau
    L.energy, L.color = energi, hex2lin(warna)[:3]
    if jenis == 'AREA':
        L.size = ukuran
    elif jenis in ('POINT', 'SPOT'):
        L.shadow_soft_size = ukuran
    elif jenis == 'SUN':
        L.angle = math.radians(ukuran)
    try:
        L.use_shadow = bayang
    except Exception:
        pass
    o = bpy.data.objects.new(nama, L); o.location = pos; FILM.col.objects.link(o)
    if lihat is not None:
        t = bpy.data.objects.new(nama + '_t', None); t.location = lihat; FILM.col.objects.link(t)
        c = o.constraints.new('TRACK_TO'); c.target = t
        c.track_axis, c.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
    elif arah is not None:
        o.rotation_euler = [math.radians(a) for a in arah]
    return o


def tata_cahaya(pusat=(0, 0, 0), kunci=900, isi=120, warna_kunci='#ffd9a8', warna_isi='#9fb6ff'):
    """Tata cahaya standar diorama: kunci hangat besar dari kiri-atas, isi dingin dari kanan."""
    x, y, z = pusat
    a = cahaya('AREA', (x - 4, y - 3, 6), kunci, warna_kunci, ukuran=4, lihat=pusat, nama='kunci')
    b = cahaya('AREA', (x + 5, y + 2, 3), isi, warna_isi, ukuran=6, lihat=pusat, nama='isi', bayang=False, kilau=0)
    c = cahaya('AREA', (x + 1, y + 6, 4), isi * 1.5, '#ffe7c4', ukuran=3, lihat=pusat, nama='pinggir', kilau=0.3)
    return a, b, c


def tata_cahaya_studio(pusat=(0, 0, 0), kunci=4.0, warna_kunci='#fff4e6'):
    """Cahaya studio bersih untuk gaya isometrik: matahari lembut + pinggir dingin."""
    x, y, z = pusat
    a = cahaya('SUN', (x - 3, y - 4, 6), kunci, warna_kunci, ukuran=8, lihat=pusat, nama='kunci')
    b = cahaya('SUN', (x + 4, y + 3, 2), kunci * 0.35, '#bcd4ff', ukuran=15, lihat=pusat, nama='pinggir', bayang=False)
    return a, b


# ================================================================ bahan (material)
_BAHAN = {}


def _pbsdf(m):
    nt = m.node_tree
    return next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def bahan(warna, kasar=0.55, logam=0.0, emisi=0.0, warna_emisi=None, alpha=1.0, kaca=0.0,
          lapis=0.0, nama=None, unik=False):
    """Material fisik (Principled). emisi>0 = menyala (kena bloom). kaca>0 = transmisi.
    Material dibagi-pakai; unik=True membuat salinan sendiri (perlu bila akan dianimasikan)."""
    key = (warna, kasar, logam, emisi, warna_emisi, alpha, kaca, lapis)
    if not unik and key in _BAHAN:
        return _BAHAN[key]
    m = bpy.data.materials.new(nama or 'bahan')
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = _pbsdf(m)
    b.inputs['Base Color'].default_value = hex2lin(warna)
    b.inputs['Roughness'].default_value = kasar
    b.inputs['Metallic'].default_value = logam
    if emisi:
        b.inputs['Emission Color'].default_value = hex2lin(warna_emisi or warna)
        b.inputs['Emission Strength'].default_value = emisi
    if kaca:
        b.inputs['Transmission Weight'].default_value = kaca
    if lapis:
        b.inputs['Coat Weight'].default_value = lapis
    b.inputs['Alpha'].default_value = alpha
    if alpha < 1:
        _bayang_tembus(m)
    m.diffuse_color = hex2lin(warna)
    if not unik:
        _BAHAN[key] = m
    return m


def _bayang_tembus(m):
    for k in ('use_transparent_shadow', 'use_transparency_overlap'):
        if hasattr(m, k):
            try:
                setattr(m, k, True)
            except Exception:
                pass


def _tekstur(m, skala=8.0, kuat=0.12, jenis='noise', warna2=None, pita=None):
    """Tambah serat (kertas/kayu) pada Base Color material."""
    nt = m.node_tree; b = _pbsdf(m)
    base = tuple(b.inputs['Base Color'].default_value)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if jenis == 'kayu':      # serat memanjang searah x
        tx = nt.nodes.new('ShaderNodeTexNoise')
        tx.inputs['Scale'].default_value = skala
        tx.inputs['Detail'].default_value = 8
        tx.inputs['Roughness'].default_value = 0.6
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.25, 9, 1)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], tx.inputs['Vector'])
        fac = tx.outputs['Fac']
    else:
        tx = nt.nodes.new('ShaderNodeTexNoise')
        tx.inputs['Scale'].default_value = skala
        tx.inputs['Detail'].default_value = 10
        tx.inputs['Roughness'].default_value = 0.65
        nt.links.new(tc.outputs['Object'], tx.inputs['Vector'])
        fac = tx.outputs['Fac']
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    c2 = hex2lin(warna2) if warna2 else tuple(max(0, v * (1 - kuat * 3)) for v in base[:3]) + (1,)
    ramp.color_ramp.elements[0].color = c2
    ramp.color_ramp.elements[1].color = base
    ramp.color_ramp.elements[0].position = 0.35 if not pita else pita[0]
    ramp.color_ramp.elements[1].position = 0.75 if not pita else pita[1]
    nt.links.new(fac, ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def bahan_kertas(warna='#efe4cc', kuat=0.08, tua=False):
    m = bahan(warna, kasar=0.85, unik=True, nama='kertas')
    _tekstur(m, skala=14 if not tua else 5, kuat=kuat if not tua else 0.18)
    return m


def bahan_kayu(warna='#6b4226', warna2='#3e2414'):
    m = bahan(warna, kasar=0.45, lapis=0.3, unik=True, nama='kayu')
    _tekstur(m, skala=1.6, jenis='kayu', warna2=warna2, pita=(0.3, 0.75))
    return m


def bahan_gradasi(warna_tengah='#ffef9a', warna_luar='#e63b2e', kuat=4.0, nama='panas'):
    """Gumpalan bercahaya bulat (untuk peta panas): tengah terang, pinggir memudar."""
    m = bpy.data.materials.new(nama)
    try:
        m.use_nodes = True
    except Exception:
        pass
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, hex2lin(warna_luar)[:3] + (0.0,)
    el[1].position, el[1].color = 0.75, hex2lin(warna_tengah)[:3] + (1.0,)
    e3 = el.new(0.35); e3.color = hex2lin(warna_luar)[:3] + (0.75,)
    nt.links.new(gr.outputs['Fac'], ramp.inputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = kuat
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    a = nt.nodes.new('ShaderNodeValue'); a.name = 'Alpha'; a.outputs[0].default_value = 1.0
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(ramp.outputs['Alpha'], mul.inputs[0]); nt.links.new(a.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs['Fac'])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


# ================================================================ objek dasar
def _link(o, parent=None, pos=(0, 0, 0), rot=(0, 0, 0)):
    FILM.col.objects.link(o)
    if parent is not None:
        o.parent = parent
    o.location = pos
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def _mesh_obj(nama, bm, m, parent, pos, rot, halus=False):
    me = bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free()
    if halus:
        for p in me.polygons:
            p.use_smooth = True
    if m is not None:
        me.materials.append(m)
    return _link(bpy.data.objects.new(nama, me), parent, pos, rot)


def grup(pos=(0, 0, 0), rot=(0, 0, 0), parent=None, nama='grup'):
    return _link(bpy.data.objects.new(nama, None), parent, pos, rot)


def kotak(ukuran, pos=(0, 0, 0), m=None, bevel=0.0, rot=(0, 0, 0), parent=None, nama='kotak', pusat_bawah=True):
    """Balok (sx, sy, sz). Titik asal di dasar (pusat_bawah) supaya bisa 'tumbuh' dari meja."""
    sx, sy, sz = ukuran
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z = v.co.z * sz + (sz / 2 if pusat_bawah else 0)
    o = _mesh_obj(nama, bm, m, parent, pos, rot)
    if bevel:
        bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = bevel; bv.segments = 3
        bv.limit_method = 'ANGLE'
    return o


def silinder(r, h, pos=(0, 0, 0), m=None, n=40, rot=(0, 0, 0), parent=None, nama='silinder', r2=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    o = _mesh_obj(nama, bm, m, parent, pos, rot, halus=True)
    o.modifiers.new('ws', 'WEIGHTED_NORMAL') if False else None
    if bevel:
        bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
    return o


def bola(r, pos=(0, 0, 0), m=None, parent=None, nama='bola', skala=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    o = _mesh_obj(nama, bm, m, parent, pos, (0, 0, 0), halus=True)
    o.scale = skala
    return o


def prisma(pts, tinggi, pos=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), nama='prisma', bevel=0.0):
    """Ekstrusi poligon 2D (daftar (x,y)) setinggi `tinggi` (untuk gedung, denah, pulau)."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    f = bm.faces.new(vs)
    if f.normal.z < 0:
        f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += tinggi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _mesh_obj(nama, bm, m, parent, pos, rot)
    if bevel:
        bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
    return o


def bidang(w, h, pos=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), nama='bidang', tebal=0.0, bevel=0.0):
    if tebal:
        return kotak((w, h, tebal), pos, m, bevel=bevel, rot=rot, parent=parent, nama=nama)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= w; v.co.y *= h
    return _mesh_obj(nama, bm, m, parent, pos, rot)


def cakram(r, pos=(0, 0, 0), m=None, parent=None, nama='cakram', n=64, tebal=0.0):
    if tebal:
        return silinder(r, tebal, pos, m, n=n, parent=parent, nama=nama)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=n, radius=r)
    return _mesh_obj(nama, bm, m, parent, pos, (0, 0, 0))


def pts_lingkaran(r, n=48, a0=0, a1=360, cx=0, cy=0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (0 if a1 - a0 >= 360 else 1))]


def garis(pts, tebal=0.01, m=None, pos=(0, 0, 0), parent=None, tutup=False, datar=True, nama='garis', rot=(0, 0, 0)):
    """Garis (kurva bertabung). pts: (x,y) atau (x,y,z). datar=True: pipih seperti tinta di kertas.
    Bisa 'digambar' dengan gambar(obj, t, dur)."""
    cu = bpy.data.curves.new(nama, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = tebal / 2; cu.bevel_resolution = 3; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2] if len(q) > 2 else 0, 1)
    sp.use_cyclic_u = tutup
    if m is not None:
        cu.materials.append(m)
    o = _link(bpy.data.objects.new(nama, cu), parent, pos, rot)
    if datar:
        o.scale = (1, 1, 0.08)
    return o


def garis_putus(pts, tebal=0.01, m=None, panjang=0.06, jarak=0.04, **kw):
    """Garis putus-putus sebagai satu grup; tiap ruas jadi kurva sendiri."""
    g = grup(kw.get('pos', (0, 0, 0)), parent=kw.get('parent'), nama=kw.get('nama', 'putus'))
    pts = [tuple(p) + ((0,) if len(p) == 2 else ()) for p in pts]
    seg, acc, on = [], 0.0, True
    cur = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b); s = 0.0
        while s < d:
            lim = (panjang if on else jarak) - acc
            step = min(lim, d - s)
            s += step; acc += step
            p = tuple(a[i] + (b[i] - a[i]) * s / d for i in range(3))
            if on:
                cur.append(p)
            if acc >= (panjang if on else jarak) - 1e-9:
                if on:
                    seg.append(cur)
                on = not on; acc = 0.0; cur = [p]
    if on and len(cur) > 1:
        seg.append(cur)
    for s in seg:
        garis(s, tebal, m, parent=g, datar=kw.get('datar', True), nama='ruas')
    return g


def busur(a, b, tinggi=0.4, n=40):
    """Titik-titik lengkung (parabola) dari a ke b (3D), terangkat setinggi `tinggi`."""
    a = tuple(a) + ((0,) if len(a) == 2 else ()); b = tuple(b) + ((0,) if len(b) == 2 else ())
    return [tuple(a[k] + (b[k] - a[k]) * i / n for k in range(2)) +
            (a[2] + (b[2] - a[2]) * i / n + tinggi * 4 * (i / n) * (1 - i / n),) for i in range(n + 1)]


def teks3d(isi, pos=(0, 0, 0), ukuran=0.1, m=None, font=SERIF, rata='CENTER', rot=(0, 0, 0), tebal=0.0,
           parent=None, nama='teks', jarak_huruf=1.0, hadap_kamera=False):
    """Teks 3D. Berbaring di meja: rot=(0,0,θ). Berdiri: rot=(90,0,θ). hadap_kamera=True: selalu
    menghadap kamera (label melayang)."""
    cu = bpy.data.curves.new(nama, 'FONT')
    cu.body = isi; cu.font = _font(font); cu.size = ukuran
    cu.align_x = rata; cu.align_y = 'CENTER'; cu.extrude = tebal
    cu.space_character = jarak_huruf
    if m is not None:
        cu.materials.append(m)
    o = _link(bpy.data.objects.new(nama, cu), parent, pos, rot)
    if hadap_kamera:
        c = o.constraints.new('DAMPED_TRACK'); c.target = FILM.cam; c.track_axis = 'TRACK_Z'
    return o


def label_layar(isi, t, t_akhir, y=-0.13, x=0.0, ukuran=0.042, teks='#141414', pelat=None, lebar_maks=0.36):
    """Label yang MENEMPEL DI LAYAR (anak kamera, 1 m di depannya): tidak terpotong tepi panel dan tidak ikut
    bergeser saat kamera meluncur. Untuk tahun, nama tempat/tokoh, cap. x, y dalam satuan tinggi bingkai/2 pada
    lens 40 (y -0.13 = sepertiga bawah panel komik terkecil; batas aman |x| <= 0.2, |y| <= 0.2).
    pelat: warna pelat di belakang teks (bawaan kuning KUNING), None = kuning; '' = tanpa pelat."""
    cam = FILM.cam
    perlu = max(1.5, len(isi) / 15 + 1.5)                 # waktu baca: huruf/15 + 1,5 detik
    if t_akhir - t < perlu - 0.05:
        print(f'[sinema] PERINGATAN: label "{isi}" tampil {t_akhir - t:.1f} dtk, perlu >= {perlu:.1f} dtk untuk dibaca')
    bpy.context.scene.frame_set(FILM.f(t))
    k = 40.0 / cam.data.lens
    g = grup((x * k, y * k, -1.0), parent=cam, nama='label_layar')
    tx = teks3d(isi, (0, 0, 0.002), ukuran * k, bahan_aksen(teks), font=DIN, parent=g, nama='label_teks')
    bpy.context.view_layer.update()
    w, h = tx.dimensions.x, tx.dimensions.y
    if w > lebar_maks * k:
        f = lebar_maks * k / w; tx.scale = (f, f, f); w, h = w * f, h * f
    objs = [tx]
    if pelat != '':
        objs.append(kotak((w + 0.035 * k, h + 0.03 * k, 0.001), (0, 0, 0), bahan_aksen(pelat or KUNING),
                          parent=g, pusat_bawah=False, nama='label_pelat'))
    for o in objs:
        o.visible_shadow = False
    tumbuh(g, t, 0.3)
    susut(g, t_akhir, 0.22)
    return g


# ================================================================ benda siap pakai
def rumah3d(pos, w=0.12, d=0.1, h=0.1, dinding='#e9dfcf', atap='#8c4a3a', rot=0, parent=None,
            jendela='#ffc879', nyala=0.0, nama='rumah', cerobong=False):
    """Rumah kecil: badan + atap pelana (+ jendela yang bisa menyala)."""
    g = grup(pos, (0, 0, rot), parent, nama)
    kotak((w, d, h), m=bahan(dinding, 0.8), parent=g, bevel=0.003, nama=nama + '_badan')
    ah = h * 0.55
    tri = [(-w / 2 - 0.008, 0), (w / 2 + 0.008, 0), (0, ah)]
    r = prisma(tri, d + 0.016, (0, d / 2 + 0.008, h), bahan(atap, 0.7), parent=g, rot=(90, 0, 0), nama=nama + '_atap')
    if cerobong:
        kotak((w * 0.15, w * 0.15, ah * 0.9), (w * 0.25, 0, h + ah * 0.3), bahan('#5b4036', 0.8), parent=g)
    g['jendela'] = []
    if jendela:
        mj = bahan(jendela, 0.4, emisi=nyala, unik=True, nama='jendela')
        for jx in (-w * 0.25, w * 0.25):
            j = kotak((w * 0.16, 0.004, h * 0.28), (jx, -d / 2 - 0.001, h * 0.45), mj, parent=g, nama='jendela')
        g['mat_jendela'] = mj.name
    return g


def pin(pos, warna='#e2463c', tinggi=0.12, parent=None, nama='pin', nyala=0.6):
    """Penanda peta 3D (jarum + kepala bulat)."""
    g = grup(pos, parent=parent, nama=nama)
    m = bahan(warna, 0.3, emisi=nyala, lapis=0.6)
    silinder(0.004, tinggi * 0.75, m=bahan('#cfcfcf', 0.25, logam=1.0), parent=g, n=12)
    bola(tinggi * 0.18, (0, 0, tinggi * 0.78), m, parent=g)
    cakram(tinggi * 0.12, (0, 0, 0.0008), bahan('#000000', 1, alpha=0.25), parent=g)
    return g


def pohon3d(pos, ukuran=0.08, warna='#4f7d4a', parent=None):
    g = grup(pos, parent=parent, nama='pohon')
    silinder(ukuran * 0.08, ukuran * 0.5, m=bahan('#6b4a35', 0.8), parent=g, n=10)
    bola(ukuran * 0.42, (0, 0, ukuran * 0.75), bahan(warna, 0.75), parent=g, skala=(1, 1, 1.15))
    return g


# ================================================================ animasi 3D
def _ease_set(obj, path, t, ease, arah):
    pass


def tumbuh(o, t, dur=0.55, sumbu='xyz', ease='BACK', arah='EASE_OUT', dari=0.0, _bunyi=True):
    """Muncul dengan membesar dari 0 (sumbu='z' = naik dari meja seperti diekstrusi)."""
    if _bunyi and ease == 'BACK' and o.parent is None:
        _catat(t + dur * 0.3, 'pop', 0.8)      # hanya benda utama (bukan anak grup)
    s = nilai(o, 'scale', t + dur)
    s0 = tuple((s[i] * dari if 'xyz'[i] in sumbu else s[i]) for i in range(3))
    if t > 0.01:
        tampil(o, t)          # benda gepeng (skala 0 di satu sumbu) tetap berbayang: sembunyikan dulu
    kf(o, 'scale', 0, s0 if t > 0.01 else s, 'CONSTANT')
    kf(o, 'scale', t, s0, ease, arah)
    kf(o, 'scale', t + dur, s, ease, arah)


def susut(o, t, dur=0.35, ease='BACK', arah='EASE_IN'):
    s = nilai(o, 'scale', t)
    kf(o, 'scale', t, s, ease, arah)
    kf(o, 'scale', t + dur, (0.0, 0.0, 0.0), ease, arah)


def jatuh(o, t, tinggi=0.6, dur=0.5, ease='BOUNCE', arah='EASE_OUT'):
    """Jatuh dari atas ke posisinya sekarang (memantul)."""
    p = nilai(o, 'location', t + dur)
    p0 = (p[0], p[1], p[2] + tinggi)
    tumbuh_tersembunyi = nilai(o, 'scale', t + dur)
    kf(o, 'scale', 0, (0, 0, 0), 'CONSTANT')
    kf(o, 'scale', t, tumbuh_tersembunyi, 'CONSTANT')
    kf(o, 'location', t, p0, ease, arah)
    kf(o, 'location', t + dur, p, ease, arah)


def gerak(o, t, dur, ke, dari=None, ease='CUBIC', arah='EASE_IN_OUT'):
    kf(o, 'location', t, dari if dari is not None else nilai(o, 'location', t), ease, arah)
    kf(o, 'location', t + dur, ke, ease, arah)


def putar(o, t, dur, ke_derajat, ease='CUBIC', arah='EASE_IN_OUT'):
    kf(o, 'rotation_euler', t, nilai(o, 'rotation_euler', t), ease, arah)
    kf(o, 'rotation_euler', t + dur, [math.radians(a) for a in ke_derajat], ease, arah)


def skala(o, t, dur, ke, ease='CUBIC', arah='EASE_IN_OUT'):
    ke = (ke, ke, ke) if isinstance(ke, (int, float)) else ke
    kf(o, 'scale', t, nilai(o, 'scale', t), ease, arah)
    kf(o, 'scale', t + dur, ke, ease, arah)


def denyut(o, t, dur=0.4, kuat=1.25):
    s = nilai(o, 'scale', t)
    kf(o, 'scale', t, s, 'SINE', 'EASE_IN_OUT')
    kf(o, 'scale', t + dur / 2, tuple(v * kuat for v in s), 'SINE', 'EASE_IN_OUT')
    kf(o, 'scale', t + dur, s, 'SINE', 'EASE_IN_OUT')


def ayun(o, t0, t1, amp=0.02, periode=2.4, sumbu=2):
    """Melayang naik-turun pelan."""
    base = nilai(o, 'location', t0)
    n = max(1, int((t1 - t0) / (periode / 2)))
    for i in range(n + 1):
        t = t0 + i * (t1 - t0) / n
        p = list(base); p[sumbu] += amp * (1 if i % 2 else -1) * (0 if i == 0 else 1)
        kf(o, 'location', t, tuple(p), 'SINE', 'EASE_IN_OUT')


def gambar(o, t, dur=0.8, ease='CUBIC', arah='EASE_IN_OUT', mundur=False):
    """Garis/kurva tergambar dari ujung ke ujung (semua kurva dalam grup)."""
    if not mundur:
        _catat(t, 'gores', 0.7)
    kurva = [n for n in mk._tree(o) if n.type == 'CURVE']
    k = len(kurva)
    for i, c in enumerate(kurva):
        a = t + dur * i / max(1, k) * 0.9 if k > 1 else t
        d = dur / max(1, k) * 1.4 if k > 1 else dur
        v0, v1 = (1.0, 0.0) if mundur else (0.0, 1.0)
        if not mundur:
            kf(c.data, 'bevel_factor_end', 0, v0, 'CONSTANT')
        kf(c.data, 'bevel_factor_end', a, v0, ease, arah)
        kf(c.data, 'bevel_factor_end', a + d, v1, ease, arah)


def _bahan_unik(o):
    out = []
    for n in mk._tree(o):
        if n.type in ('MESH', 'CURVE', 'FONT') and n.data:
            mats = n.data.materials
            for i, m in enumerate(mats):
                if m is None:
                    continue
                if not m.get('sn_unik'):
                    m2 = m.copy(); m2['sn_unik'] = 1
                    m2['a0'] = _alpha_socket(m2).default_value
                    mats[i] = m2; m = m2
                out.append(m)
    return list({m.name: m for m in out}.values())


def _alpha_socket(m):
    nt = m.node_tree
    a = nt.nodes.get('Alpha')
    if a is not None and a.type == 'VALUE':
        return a.outputs[0]
    return _pbsdf(m).inputs['Alpha']


def pudar(o, t, dur=0.5, ke=1.0, dari=None):
    """Ubah transparansi objek (dan anaknya). dari=None: dari nilai sekarang."""
    for m in _bahan_unik(o):
        if m.surface_render_method != 'BLENDED':
            m.surface_render_method = 'DITHERED'
        _bayang_tembus(m)
        s = _alpha_socket(m)
        a0 = m.get('a0', 1.0)     # alfa asli material: ke/dari relatif terhadapnya
        if dari is not None:
            kf(s, 'default_value', 0, dari * a0, 'CONSTANT')
            kf(s, 'default_value', t, dari * a0, 'SINE', 'EASE_IN_OUT')
        else:
            kf(s, 'default_value', t, nilai(s, 'default_value', t), 'SINE', 'EASE_IN_OUT')
        kf(s, 'default_value', t + dur, ke * a0, 'SINE', 'EASE_IN_OUT')


def nyala(o, t, dur=0.4, ke=3.0, dari=None, ease='SINE'):
    """Atur kuat cahaya (Emission Strength) material objek."""
    for m in _bahan_unik(o):
        nt = m.node_tree
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        s = b.inputs['Emission Strength'] if b else next(n for n in nt.nodes if n.type == 'EMISSION').inputs['Strength']
        if b and tuple(b.inputs['Emission Color'].default_value)[:3] == (0, 0, 0):
            b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value
        v0 = nilai(s, 'default_value', t) if dari is None else dari
        if dari is not None:
            kf(s, 'default_value', 0, dari, 'CONSTANT')
        kf(s, 'default_value', t, v0, ease, 'EASE_IN_OUT')
        kf(s, 'default_value', t + dur, ke, ease, 'EASE_IN_OUT')


def nyala_bahan(m, t, dur, ke, dari=None):
    """Seperti nyala() tetapi langsung pada satu material (mis. jendela rumah3d: g['mat_jendela'])."""
    if isinstance(m, str):
        m = bpy.data.materials[m]
    s = _pbsdf(m).inputs['Emission Strength']
    if tuple(_pbsdf(m).inputs['Emission Color'].default_value)[:3] == (0, 0, 0):
        _pbsdf(m).inputs['Emission Color'].default_value = _pbsdf(m).inputs['Base Color'].default_value
    if dari is not None:
        kf(s, 'default_value', 0, dari, 'CONSTANT')
    kf(s, 'default_value', t, nilai(s, 'default_value', t) if dari is None else dari, 'SINE', 'EASE_IN_OUT')
    kf(s, 'default_value', t + dur, ke, 'SINE', 'EASE_IN_OUT')


def nyala_cahaya(lampu, t, dur, ke):
    kf(lampu.data, 'energy', t, nilai(lampu.data, 'energy', t), 'SINE', 'EASE_IN_OUT')
    kf(lampu.data, 'energy', t + dur, ke, 'SINE', 'EASE_IN_OUT')


def kepak(o, t0, t1, derajat=35, periode=0.08, sumbu=1):
    """Gerak bolak-balik cepat (sayap)."""
    base = list(nilai(o, 'rotation_euler', t0))
    t, i = t0, 0
    while t <= t1:
        r = list(base); r[sumbu] += math.radians(derajat) * (1 if i % 2 else -1)
        kf(o, 'rotation_euler', t, tuple(r), 'SINE', 'EASE_IN_OUT')
        t += periode / 2; i += 1


def terbang(o, t0, t1, titik, ease='LINEAR'):
    """Ikuti daftar titik 3D merata dari t0 ke t1, menghadap arah gerak (sumbu z diputar)."""
    n = len(titik) - 1
    for i, p in enumerate(titik):
        t = t0 + (t1 - t0) * i / n
        kf(o, 'location', t, p, 'BEZIER')
        if i < n:
            q = titik[i + 1]
            kf(o, 'rotation_euler', t, (0, 0, math.atan2(q[1] - p[1], q[0] - p[0])), 'BEZIER')


# ================================================================ gaya isometrik: label, bongkar, aliran
def _kamera_di(t):
    """Matriks kamera & tinggi bingkai (m per tinggi layar) di jarak 1, pada waktu t."""
    sc = bpy.context.scene
    sc.frame_set(FILM.f(t))
    cam = FILM.cam
    mw = cam.matrix_world.copy()
    W, H = FILM.res
    besar = 2 * math.tan(math.atan(cam.data.sensor_width / 2 / cam.data.lens))
    tinggi = besar * (H / max(W, H))
    return mw, tinggi


def label(anchor, teks, t, sub=None, arah='auto', naik=1, t_akhir=None, ukuran=0.025, panjang=0.09, warna='#ffffff',
          parent=None, dekat=0.5):
    """Label penunjuk gaya teknis: titik di benda, garis miring lalu garis datar, teks MONO kapital
    di atasnya (+ subjudul kecil). anchor = (x,y,z) dunia atau objek. arah=1 ke kanan, -1 ke kiri;
    naik=1 ke atas, -1 ke bawah. ukuran/panjang = pecahan tinggi layar. PANGGIL SETELAH kamera dikunci."""
    import mathutils
    if t_akhir is not None and t_akhir <= t + 0.5:
        print(f"[sinema] PERINGATAN: label '{teks}' t_akhir ({t_akhir:.2f}) tidak setelah t ({t:.2f}); diperpanjang")
        t_akhir = t + 1.5
    if hasattr(anchor, 'matrix_world'):
        bpy.context.scene.frame_set(FILM.f(t))
        p = anchor.matrix_world.translation.copy()
    else:
        p = mathutils.Vector(anchor)
    mw, tinggi = _kamera_di(t)
    kanan, atas = mw.col[0].xyz.normalized(), mw.col[1].xyz.normalized()
    C = mw.translation.copy()
    p = C + (p - C) * dekat            # tarik label mendekati kamera: posisi di layar sama, tidak tertutup benda
    d = (p - C).length
    u = tinggi * d                                     # meter per tinggi layar di jarak label
    fs = ukuran * u
    lebar = max(_lebar_kata(MONO, teks.upper().replace(' ', 'x')), _lebar_kata(MONO, (sub or '').replace(' ', 'x')) * 0.6) * fs
    W_, H_ = FILM.res
    if arah == 'auto':                 # pilih sisi yang muat di layar
        from bpy_extras.object_utils import world_to_camera_view
        sx = world_to_camera_view(bpy.context.scene, FILM.cam, p).x
        butuh = ((lebar + fs) / u + 0.6 * panjang) * (H_ / W_)
        arah = 1 if (sx + butuh < 0.95 or (1 - sx) >= sx) else -1
        ruang = (0.95 - sx) if arah > 0 else (sx - 0.05)
        if butuh > ruang > 0.05:          # tidak muat: kecilkan huruf
            k = ruang / butuh
            fs *= k; lebar *= k
    siku = p + (kanan * arah * 0.6 + atas * naik) * panjang * u
    ujung = siku + kanan * arah * (lebar + fs * 0.4)
    g = grup((0, 0, 0), parent=parent, nama='label')
    mt = bahan(warna, 0.5, emisi=2.2, unik=True, nama='label')
    tebal = 0.0016 * u
    titik = bola(tebal * 2.4, tuple(p), bahan('#5ec8ff', 0.3, emisi=6), parent=g, nama='label_titik')
    gs = garis([tuple(p), tuple(siku), tuple(ujung)], tebal, mt, parent=g, datar=False, nama='label_garis')
    for o in (titik, gs):
        o.visible_shadow = False
    rot = mw.to_euler()
    def _tx(isi, uk, pos, warna_):
        o = teks3d(isi, tuple(pos), uk, bahan(warna_, 0.5, emisi=2.0, unik=True), font=MONO,
                   rata='LEFT' if arah > 0 else 'RIGHT', parent=g)
        o.rotation_euler = rot; o.data.align_y = 'BOTTOM'; o.visible_shadow = False
        return o
    x0 = siku + kanan * arah * fs * 0.2
    t1 = _tx(teks.upper(), fs, x0 + atas * fs * 0.35, warna)
    t2 = _tx(sub, fs * 0.6, x0 - atas * fs * 1.0, '#aab6c2') if sub else None
    # pelat gelap tipis di belakang teks supaya terbaca di atas benda terang
    tengah = siku + kanan * arah * (lebar / 2 + fs * 0.2) + atas * fs * (0.25 if sub else 0.8) - (mw.col[2].xyz.normalized() * fs * 0.05)
    pl = bidang(lebar + fs * 0.8, fs * (2.6 if sub else 1.5), tuple(tengah), bahan('#0e1620', 1.0, alpha=0.55, unik=True),
                parent=g, nama='label_pelat')
    pl.rotation_euler = rot; pl.visible_shadow = False
    pudar(pl, t + 0.3, 0.35, ke=1.0, dari=0.0)
    tumbuh(titik, t, 0.3, _bunyi=False)
    _catat(t, 'tik')
    gambar(gs, t + 0.1, 0.5)
    for o in (t1, t2):
        if o:
            pudar(o, t + 0.35, 0.35, ke=1.0, dari=0.0)
    tampil(g, max(0, t - 0.01), t_akhir)
    return g


def bongkar(bagian, t, dur=1.0, jeda=0.08, ease='CUBIC'):
    """Bongkar (exploded view): bagian = [(obj, (dx,dy,dz)), ...] bergeser satu per satu."""
    for k, (o, off) in enumerate(bagian):
        p = nilai(o, 'location', t)
        gerak(o, t + k * jeda, dur, tuple(p[i] + off[i] for i in range(3)), ease=ease)


def rakit(bagian, t, dur=1.0, jeda=0.08):
    """Kebalikan bongkar: kembali ke posisi sebelum digeser."""
    for k, (o, off) in enumerate(reversed(bagian)):
        p = nilai(o, 'location', t)
        gerak(o, t + k * jeda, dur, tuple(p[i] - off[i] for i in range(3)))


def potong(objs, t, dur=1.0, sumbu='y', sisi=1, ukuran=20.0, nama='pemotong'):
    """Tampilan potongan (cutaway): setengah benda terpangkas mulai t. objs: daftar objek mesh."""
    ax = 'xyz'.index(sumbu)
    pos_luar = [0, 0, 0]; pos_luar[ax] = sisi * (ukuran * 1.5)
    pos_dalam = [0, 0, 0]; pos_dalam[ax] = sisi * ukuran / 2
    c = kotak((ukuran, ukuran, ukuran), tuple(pos_luar), None, nama=nama, pusat_bawah=False)
    c.hide_render = True; c.display_type = 'WIRE'
    for o in objs:
        if o.type == 'MESH':
            m = o.modifiers.new('potong', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c
            m.solver = 'EXACT' if hasattr(m, 'solver') else m.solver
    gerak(c, t, dur, tuple(pos_dalam), dari=tuple(pos_luar))
    return c


def aliran(a, b, t0, t1, n=40, jari=0.2, warna='#5ec8ff', periode=1.2, panjang=0.08, tebal=0.008,
           emisi=6.0, seed=3, parent=None, nama='aliran'):
    """Garis-garis kecil bercahaya mengalir dari a ke b berulang (udara, air, arus)."""
    import mathutils
    R = random.Random(seed)
    A, B = mathutils.Vector(a), mathutils.Vector(b)
    arah = (B - A).normalized()
    q = arah.to_track_quat('X', 'Z')
    g = grup((0, 0, 0), parent=parent, nama=nama)
    m = bahan(warna, 0.4, emisi=emisi)
    tegak = arah.orthogonal().normalized(); tegak2 = arah.cross(tegak)
    for i in range(n):
        ang, rr = R.uniform(0, 6.283), jari * math.sqrt(R.random())
        off = tegak * math.cos(ang) * rr + tegak2 * math.sin(ang) * rr
        o = kotak((panjang * R.uniform(0.6, 1.4), tebal, tebal), (0, 0, 0), m, parent=g, nama='butir', pusat_bawah=False)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.visible_shadow = False
        fase = R.uniform(0, periode)
        ta = t0 - fase
        kf(o, 'location', ta, tuple(A + off), 'LINEAR')
        kf(o, 'location', ta + periode, tuple(B + off), 'LINEAR')
        for fc in mk._fcurves(o):
            if fc.data_path == 'location':
                fc.modifiers.new('CYCLES')
    tampil(g, t0, t1)
    return g


# ================================================================ scene Final: teks kata-demi-kata
def _lebar_kata(font_path, kata):
    cu = bpy.data.curves.new('_ukur', 'FONT'); cu.body = kata; cu.font = _font(font_path); cu.size = 1
    o = bpy.data.objects.new('_ukur', cu); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    xs = [v[0] for v in o.bound_box]
    w = max(xs) - min(xs) if kata.strip() else 0
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    return w


def _token(kapsi):
    """'Tahun *1854*, wabah' -> [(kata, sorot)]. Kata di antara *...* jadi miring emas."""
    out, sorot = [], False
    for w in kapsi.split():
        a = w.startswith('*'); w2 = w.lstrip('*')
        if a:
            sorot = True
        b = w2.rstrip('.,:;?!').endswith('*') or w2.endswith('*')
        w3 = w2.replace('*', '')
        out.append((w3, sorot))
        if b:
            sorot = False
    return out


def _selaras_kata(tok, waktu, kata, a0, ad):
    """Waktu tiap token kapsi diselaraskan ke waktu kata yang diucapkan (timing.json) bila teksnya cocok;
    token yang tidak cocok (mis. '1906' vs 'sembilan belas nol enam') diinterpolasi di antara jangkar."""
    norm = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
    jangkar, j = {}, 0
    for i, (w, _) in enumerate(tok):
        k = norm(w)
        if not k:
            continue
        for jj in range(j, min(j + 8, len(kata))):
            if norm(kata[jj]['text']) == k:
                jangkar[i] = kata[jj]['start'] - 0.05; j = jj + 1
                break
    if not jangkar:
        return waktu
    ref = [a0 - 0.05] + list(waktu) + [a0 + ad]           # indeks geser +1
    tj = {0: a0 - 0.05, len(tok) + 1: a0 + ad}
    tj.update({i + 1: t for i, t in jangkar.items()})
    kunci = sorted(tj)
    hasil = []
    for i in range(1, len(tok) + 1):
        if i in tj:
            hasil.append(tj[i]); continue
        p = max(k for k in kunci if k < i); n = min(k for k in kunci if k > i)
        u = (ref[i] - ref[p]) / max(1e-6, ref[n] - ref[p])
        hasil.append(tj[p] + u * (tj[n] - tj[p]))
    for i in range(1, len(hasil)):
        hasil[i] = max(hasil[i], hasil[i - 1])
    return hasil


def _png(path, px):
    H, W = px.shape[:2]
    img = bpy.data.images.new('tmp_png', W, H, alpha=True)
    img.pixels.foreach_set(px.astype('float32').ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)


def _vinyet(path, W, H, kuat=0.55, atas=0.78, bawah=0.0):
    """PNG hitam beralfa: vinyet + gelap lembut di atas/bawah (ruang baca teks)."""
    import numpy as np
    ys, xs = np.mgrid[0:H, 0:W]
    nx, ny = (xs / W - 0.5) * 2, (ys / H - 0.5) * 2        # ny=+1 = atas gambar
    r = np.sqrt((nx * 0.85) ** 2 + (ny * 0.85) ** 2)
    v = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * kuat
    top = np.clip((ny - 0.05) / 0.6, 0, 1) ** 1.3 * atas
    bot = np.clip((-ny - 0.35) / 0.65, 0, 1) ** 1.3 * bawah
    px = np.zeros((H, W, 4)); px[..., 3] = np.maximum(np.maximum(v, top), bot)
    _png(path, px)


def _latar_radial(path, W, H, tengah='#2f4558', tepi='#121c25'):
    """Latar gradasi bulat (gaya isometrik)."""
    import numpy as np
    ys, xs = np.mgrid[0:H, 0:W]
    nx, ny = (xs / W - 0.5) * 2 * (W / max(W, H)), (ys / H - 0.55) * 2 * (H / max(W, H))
    r = np.clip(np.sqrt(nx ** 2 + ny ** 2) / 1.1, 0, 1) ** 1.4
    a = np.array(_srgb(tengah)); b = np.array(_srgb(tepi))
    px = np.ones((H, W, 4)); px[..., :3] = a * (1 - r[..., None]) + b * r[..., None]
    _png(path, px)


def _srgb(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


# kalibrasi: px per satuan kurva-teks berukuran 1, per font_size 1 (strip teks VSE)
# (diukur ulang Des 2026: nilai font sistem cocok dengan pengukuran lama)
_KALIB = {'georgia': 1.375, 'din alternate': 1.383, 'andale mono': 1.212,
          'gelasio-italic': 1.219, 'gelasio-bold': 1.265, 'gelasio': 1.257,
          'barlowsemicondensed': 1.321, 'jetbrainsmono': 1.207}


def _k(path):
    nama = os.path.basename(path).lower()
    for k, v in _KALIB.items():
        if k in nama:
            return v
    return 1.3


DIN = _cari_font('DIN Alternate Bold.ttf', None, 'BarlowSemiCondensed-Bold.ttf')
MONO = _cari_font('Andale Mono.ttf', None, 'JetBrainsMono-Regular.ttf')

GAYA_KAPSI = {
    # serif kiri atas, kata kunci miring emas (diorama, makro, epik)
    'serif-kiri-atas': dict(font=SERIF, font_sorot=SERIF_I, ukuran=0.05, rata='LEFT', y=0.115, maks=0.85,
                            baris=3, warna=KREM, sorot=EMAS),
    # sans tebal di bawah tengah, potongan pendek (isometrik, potongan, kartun)
    'tebal-bawah': dict(font=DIN, font_sorot=DIN, ukuran=0.062, rata='CENTER', y=0.76, maks=0.8,
                        baris=2, warna='#ffffff', sorot='#f2c14e', maks_kata=5, spasi=1.6),
    # kotak narasi kuning ala komik (komik-noir): huruf kapital hitam, kata kunci merah-oranye
    'kotak-komik': dict(font=DIN, font_sorot=DIN, ukuran=0.046, rata='LEFT', y=0.07, maks=0.72, baris=3,
                        warna='#141414', sorot='#c8321e', kotak='#f2d16b', bayang=False, maks_kata=9, spasi=2.0,
                        kapital=True, kiri=0.09),
    # keterangan gambar (dataviz): serif tinta di pita kertas, kata kunci merah pensil, di bawah plot.
    # kotak '#faf7f2' (VSE mengubahnya ke linear) terender = warna kertas #f3eee3: pita menyatu dengan kertas.
    # bar keterangan berkas (dossier): pil tinta navy, teks warna kertas, kata kunci kuning sorot. Warna VSE diubah ke
    # linear, jadi nilai di sini sudah dinaikkan agar terender navy #1d2747 / kertas #f3e9d2 / kuning #f2c230.
    'dossier': dict(font=DIN, font_sorot=DIN, ukuran=0.048, rata='CENTER', y=0.665, maks=0.8, baris=2,
                    warna='#faf5eb', sorot='#f9e378', kotak='#5e6e8f', bayang=False, maks_kata=6, spasi=1.3),
    'dataviz': dict(font=SERIF, font_sorot=SERIF_I, ukuran=0.044, rata='LEFT', y=0.665, maks=0.8, baris=2,
                    warna='#2b2723', sorot='#a8283a', kotak='#faf7f2', bayang=False, maks_kata=8, spasi=1.2,
                    kiri=0.08),
    # teks tebal putih kiri atas, kata kunci kuning (kamera termal)
    'termal': dict(font=DIN, font_sorot=DIN, ukuran=0.05, rata='LEFT', y=0.105, maks=0.8, baris=2,
                   warna='#ffffff', sorot='#ffd84a', maks_kata=6, spasi=1.4, kiri=0.11),
    # kotak narasi krem bergaris kuning di pojok kiri atas panel aktif (halaman komik-noir multi-panel)
    'kotak-noir': dict(font=MONO, font_sorot=MONO, ukuran=0.036, rata='LEFT', y=0.25, maks=0.7, baris=3,
                       warna='#151515', sorot='#b07800', kotak='#f6f1e7', bilah='#f2b705', bayang=False,
                       maks_kata=10, spasi=1.0, kiri=0.09),
}


def _teks_strip(se, nama, teks, font_path, fs, x, y, warna, f0, f1, ch, W, H, rata='LEFT', fps=30,
                masuk=0.3, keluar=0.2, naik=True, bayang=True):
    s = se.strips.new_effect(name=nama, type='TEXT', channel=ch, frame_start=f0, length=max(1, f1 - f0))
    s.text = teks; s.font = _font(font_path); s.font_size = fs
    s.anchor_x, s.anchor_y = rata, 'TOP'
    s.blend_type = 'ALPHA_OVER'
    if bayang:
        s.use_shadow = True
        for k, v in (('shadow_color', (0, 0, 0, 0.8)), ('shadow_blur', 0.5), ('shadow_offset', 0.04)):
            if hasattr(s, k):
                try:
                    setattr(s, k, v)
                except Exception:
                    pass
    c = hex2lin(warna) if isinstance(warna, str) else warna
    dy = fs * 0.17 if naik else 0
    s.color = (c[0], c[1], c[2], 0.0); s.keyframe_insert('color', index=3, frame=f0)
    s.location = (x / W, (y - dy) / H); s.keyframe_insert('location', index=1, frame=f0)
    fi = min(f0 + round(masuk * fps), f1)
    s.color = (c[0], c[1], c[2], 1.0); s.keyframe_insert('color', index=3, frame=fi)
    s.location = (x / W, y / H); s.keyframe_insert('location', index=1, frame=fi)
    fo = f1 - round(keluar * fps)
    if keluar > 0 and fo > fi:          # keluar=0: tetap tampil penuh sampai akhir strip
        s.keyframe_insert('color', index=3, frame=fo)
        s.color = (c[0], c[1], c[2], 0.0); s.keyframe_insert('color', index=3, frame=f1)
    return s


def _kapsi(se, film, cfg, timing, gaya, ch_base=10):
    g = GAYA_KAPSI[gaya]
    W, H = film.res
    potret = H > W
    fs = round(g['ukuran'] * (W if potret else H * 1.0))
    maks = g['maks'] * W if potret else min(g['maks'] * W, 0.55 * W)
    maks_baris = g['baris'] if potret else 2
    maks_kata = g.get('maks_kata', 99)
    shots = {s['id']: s for s in cfg['shots']}
    n = 0
    for sd in timing['shots']:
        tok = _token(shots[sd['id']].get('kapsi', shots[sd['id']]['narasi']))
        if not tok:
            continue
        a0, ad = sd['audio_start'], max(0.5, sd['audio_dur'])
        bobot = [len(w) + 1.5 + (4 if w[-1] in '.?!:' else 2 if w[-1] in ',;' else 0) for w, _ in tok]
        tot = sum(bobot); waktu, acc = [], 0.0
        for b in bobot:
            waktu.append(a0 + ad * acc / tot - 0.05); acc += b
        waktu = _selaras_kata(tok, waktu, sd.get('words') or [], a0, ad)
        # potong jadi chunk -> baris -> kata (x relatif baris)
        chunks, cur, line, x = [], [], 0, 0.0
        for i, (w, sor) in enumerate(tok):
            if g.get('kapital'):
                w = w.upper()
            fp = g['font_sorot'] if sor else g['font']
            K = _k(fp) * fs
            lw = _lebar_kata(fp, w) * K
            sp = (_lebar_kata(fp, 'a a') - _lebar_kata(fp, 'aa')) * K * g.get('spasi', 1.0)
            if x > 0 and x + lw > maks:
                line += 1; x = 0.0
            prev_end = cur and tok[i - 1][0][-1] in '.?!,:' and len(cur) >= 2
            frasa = sor and tok[i - 1][1] if i else False      # jangan putus di tengah frasa sorot
            if line >= maks_baris or (len(cur) >= maks_kata and not frasa) or \
                    (cur and tok[i - 1][0][-1] in '.?!' and len(cur) >= 4) or \
                    (maks_kata < 99 and prev_end):
                chunks.append(cur); cur, line, x = [], 0, 0.0
            cur.append([i, w, sor, x, line, lw])
            x += lw + sp
        if cur:
            chunks.append(cur)
        akhir_shot = sd['start'] + sd['dur']
        K0 = _k(g['font']) * fs
        baris_h = K0 * 1.2
        for ci, ck in enumerate(chunks):
            nb = max(c[4] for c in ck) + 1
            if g['rata'] == 'CENTER':
                for b in range(nb):
                    ws = [c for c in ck if c[4] == b]
                    lebar = ws[-1][3] + ws[-1][5]
                    for c in ws:
                        c[3] += (W - lebar) / 2
                y_atas = H - g['y'] * H
            else:
                for c in ck:
                    c[3] += g.get('kiri', 0.075) * W
                y_atas = H - g['y'] * H
            t_end = waktu[chunks[ci + 1][0][0]] - 0.08 if ci + 1 < len(chunks) else akhir_shot - 0.05
            if g.get('kotak'):          # kotak narasi: satu strip per baris di bawah kata-kata
                fk0, fk1 = film.f(max(0, waktu[ck[0][0]] - 0.1)), film.f(t_end)
                for b in range(nb):
                    ws = [c for c in ck if c[4] == b]
                    if ws:      # kotak baris berikutnya muncul bersama kata pertamanya, bukan kosong lebih dulu
                        fk0 = max(fk0, film.f(max(0, waktu[ws[0][0]] - 0.1)))
                    if fk1 <= fk0 or not ws:
                        continue
                    kb = _teks_strip(se, f'kotak{n:04d}_{b}', (' ' * max(1, round(g.get('spasi', 1.0)))).join(c[1] for c in ws), g['font'], fs, ws[0][3],
                                     y_atas - b * baris_h, g['kotak'], fk0, fk1, ch_base - 3 + b, W, H,
                                     fps=film.fps, masuk=0.12, naik=False, bayang=False)
                    kb.use_box = True; kb.box_color = (*hex2lin(g['kotak'])[:3], 1.0)
                    kb.box_margin = 0.014
                    if g.get('bilah'):     # garis tebal berwarna di sisi kiri kotak (spasi berkotak)
                        bl = _teks_strip(se, f'bilah{n:04d}_{b}', ' ', g['font'], fs,
                                         ws[0][3] - 0.014 * W - 0.0045 * W - 0.55 * fs, y_atas - b * baris_h,
                                         g['bilah'], fk0, fk1, ch_base - 6 + b, W, H, fps=film.fps, masuk=0.12,
                                         naik=False, bayang=False)
                        bl.use_box = True; bl.box_color = (*hex2lin(g['bilah'])[:3], 1.0); bl.box_margin = 0.0045
                    if hasattr(kb, 'use_outline'):
                        kb.use_outline = False
            for j, (i, w, sor, x, line, lw) in enumerate(ck):
                f0, f1 = film.f(max(0, waktu[i])), film.f(t_end)
                if f1 <= f0:
                    continue
                _teks_strip(se, f'kata{n:04d}', w, g['font_sorot'] if sor else g['font'], fs, x,
                            y_atas - line * baris_h, g['sorot'] if sor else g['warna'], f0, f1,
                            ch_base + j, W, H, fps=film.fps, bayang=g.get('bayang', True))
                n += 1
    return n


def _hud_termal(se, film, cfg, timing, proj, ch):
    """HUD kamera termal: skala suhu vertikal di kiri + angka, 'IRON · ε 0,95' kiri atas, 'MAKS xx,x°C' kanan atas
    (per shot dari field "maks", bawaan maks skala - 0,3)."""
    import numpy as np
    W, H = film.res
    a, b = _rentang_termal()
    x0, x1 = int(0.045 * W), int(0.062 * W)
    y0, y1 = int(0.30 * H), int(0.78 * H)                    # baris gambar dihitung dari bawah
    px = np.zeros((H, W, 4))
    for y in range(y0, y1):
        c = warna_suhu(a + (b - a) * (y - y0) / (y1 - y0))
        px[y, x0:x1, :3] = [_lin2srgb(v) for v in c[:3]]; px[y, x0:x1, 3] = 1
    tb = max(2, W // 540)
    px[y0 - tb:y0, x0 - tb:x1 + tb] = 1; px[y1:y1 + tb, x0 - tb:x1 + tb] = 1
    px[y0:y1, x0 - tb:x0] = 1; px[y0:y1, x1:x1 + tb] = 1
    pp = os.path.join(proj, 'skala_termal.png'); _png(pp, px)
    st = se.strips.new_image('skala_termal', pp, ch, 1); st.frame_final_duration = film.f(film.total)
    st.blend_type = 'ALPHA_OVER'
    akhir = film.f(film.total)
    fs = round(0.016 * H)
    for i in range(5):
        v = b - (b - a) * i / 4
        yy = y1 - (y1 - y0) * i / 4 + fs * 0.55
        _teks_strip(se, f'skala{i}', _angka(v), MONO, fs, x1 + 0.012 * W, yy, '#ffffff', 1, akhir, ch + 1 + i, W, H,
                    fps=film.fps, masuk=0.01, keluar=0.0, naik=False, bayang=True)
    _teks_strip(se, 'skala_c', '°C', MONO, fs, x0, y0 - 0.012 * H, '#ffffff', 1, akhir, ch + 6, W, H,
                fps=film.fps, masuk=0.01, keluar=0.0, naik=False, bayang=True)
    ya = H - 0.06 * H
    _teks_strip(se, 'termal_mode', cfg.get('termal', {}).get('mode', 'IRON · ε 0,95'), MONO, fs, 0.045 * W, ya,
                '#ffffff', 1, akhir, ch + 7, W, H, fps=film.fps, masuk=0.01, keluar=0.0, naik=False, bayang=True)
    shots = {x['id']: x for x in cfg['shots']}
    for k, sd in enumerate(timing['shots']):
        mx = shots[sd['id']].get('maks', b - 0.3)
        _teks_strip(se, f'termal_maks{k}', f'MAKS {_angka(mx)}°C', MONO, fs, W - 0.045 * W, ya, '#ffffff',
                    film.f(sd['start']), film.f(sd['start'] + sd['dur']), ch + 8 + k % 2, W, H, rata='RIGHT',
                    fps=film.fps, masuk=0.01, keluar=0.0, naik=False, bayang=True)
    return ch + 10


def _lin2srgb(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def ch_kapsi_maks(se):
    return max((st.channel for st in se.strips_all), default=1)


def _stabilkan_komik(dio):
    """Shader komik memakai ambang tajam (terang / titik / hitam), jadi derau kecil bayangan lembut EEVEE
    (jitter, tracing, resolusi peta bayangan yang berubah saat kamera bergerak) menjadi kedip antar-frame.
    Komik memakai bayangan keras dan stabil, tanpa motion blur (komik memang tidak kabur)."""
    dio.render.use_motion_blur = False
    dio['komik'] = True
    cd = FILM.cam.data                       # set komik berukuran meter: jarak klip lebih ketat = kedalaman lebih presisi
    cd.clip_start, cd.clip_end = max(cd.clip_start, 0.1), min(cd.clip_end, 150)
    e = dio.eevee
    for k, v in (('shadow_ray_count', 1), ('shadow_step_count', 1), ('shadow_resolution_scale', 1.0)):
        if hasattr(e, k):
            setattr(e, k, v)
    for L in bpy.data.lights:
        for k, v in (('use_shadow_jitter', False), ('shadow_jitter_overblur', 0.0), ('shadow_filter_radius', 0.0),
                     ('shadow_maximum_resolution', 0.0005), ('shadow_soft_size', 0.0)):
            if hasattr(L, k):
                try:
                    setattr(L, k, v)
                except Exception:
                    pass
        if L.type == 'SUN':
            L.angle = 0.0


def _halaman_komik(dio, film, proj, se):
    """Halaman komik bergulir: setiap potongan kamera (dua kunci berdempet, lihat potong() di contoh)
    menjadi satu panel. Panel bertumpuk vertikal di kertas krem; panel aktif di tengah layar dan hidup
    (strip scene), panel sebelum/sesudahnya tampil sebagai gambar diam yang dirender saat build
    (<proyek>/panel/). Saat potongan, halaman bergulir 0,45 detik ke panel berikutnya.
    Mengembalikan (channel bebas berikutnya, pecahan tinggi layar puncak panel terkecil)."""
    import numpy as np
    W, H = film.res
    fps, akhir = film.fps, dio.frame_end
    fcs = [fc for fc in mk._fcurves(FILM.cam) if fc.data_path == 'location']
    fr = sorted({int(round(k.co[0])) for fc in fcs for k in fc.keyframe_points})
    cuts = [b for a, b in zip(fr, fr[1:]) if b - a <= 3 and 1 < b < akhir]
    batas = [1] + cuts + [akhir + 1]
    seg = [(a, b - 1) for a, b in zip(batas, batas[1:]) if b - 1 > a]
    pola = film.cfg.get('tinggi_panel', [0.56, 0.5, 0.62])
    m = round(0.045 * W); pw = W - 2 * m; gut = round(0.022 * H); tb = max(4, round(0.006 * W))
    hs = [round(pola[i % len(pola)] * H) for i in range(len(seg))]
    pusat, y = [], 0
    for h in hs:
        pusat.append(y + h / 2); y += h + gut
    # kertas
    kp = os.path.join(proj, 'kertas.png')
    px = np.zeros((H, W, 4)); px[..., :3] = _srgb(film.cfg.get('kertas', '#ece5d6')); px[..., 3] = 1
    _png(kp, px)
    kt = se.strips.new_image('kertas', kp, 1, 1); kt.frame_final_duration = akhir
    # gambar diam panel (50%), dirender dari scene Diorama
    dpan = os.path.join(proj, 'panel'); os.makedirs(dpan, exist_ok=True)
    r = dio.render
    simpan = (r.filepath, r.resolution_percentage)
    if hasattr(r.image_settings, 'media_type'):
        r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'
    r.resolution_percentage = 50
    diam = {}
    intip = {j: a for j, (a, b) in enumerate(seg)}   # pratinjau = frame pertama: tidak ada benda yang muncul-hilang saat panel mulai hidup
    for j, (a, b) in enumerate(seg):
        for f in {intip[j], b}:
            if (j == 0 and f == intip[j]) or (j == len(seg) - 1 and f == b):
                continue                     # tidak pernah tampil diam
            dio.frame_set(f)
            r.filepath = os.path.join(dpan, f'p{j:02d}_{f:05d}.png')
            bpy.ops.render.render(write_still=True, scene=dio.name)
            diam[(j, f)] = r.filepath
    r.filepath, r.resolution_percentage = simpan
    print(f'[sinema] halaman komik: {len(seg)} panel, {len(diam)} gambar diam dirender')
    # bingkai tinta per tinggi panel
    bingkai = {}
    for h in set(hs):
        px = np.zeros((H, W, 4))
        y0, y1 = (H - h) // 2 - tb, (H + h) // 2 + tb
        x0, x1 = m - tb, W - m + tb
        px[y0:y1, x0:x1, :3] = 0.02; px[y0:y1, x0:x1, 3] = 1
        px[y0 + tb:y1 - tb, x0 + tb:x1 - tb, 3] = 0
        bingkai[h] = os.path.join(proj, 'panel', f'bingkai_{h}.png'); _png(bingkai[h], px)
    # status gulir: (frame, indeks panel di tengah)
    gulir = [(1, 0)]
    for i, (a, b) in enumerate(seg[1:], 1):
        gulir += [(a, i - 1), (a + round(0.45 * fps), i)]
    strips = []
    for j, (a, b) in enumerate(seg):
        ch = 2 + 2 * j
        cy, cx = (H - hs[j]) // 2, m
        def potong(st, k):
            st.crop.min_x = st.crop.max_x = int(cx * k); st.crop.min_y = st.crop.max_y = int(cy * k)
            strips.append((st, j))
        st = se.strips.new_scene(f'p{j}_hidup', dio, ch, 1)      # isi frame = frame timeline
        st.frame_final_end = b + 1; st.frame_final_start = a
        potong(st, 1.0)
        if (j, intip[j]) in diam and a > 1:
            st = se.strips.new_image(f'p{j}_awal', diam[(j, intip[j])], ch, 1, fit_method='FIT')
            st.frame_final_duration = a - 1; potong(st, 0.5)
        if (j, b) in diam and b < akhir:
            st = se.strips.new_image(f'p{j}_akhir', diam[(j, b)], ch, b + 1, fit_method='FIT')
            st.frame_final_duration = akhir - b; potong(st, 0.5)
        bk = se.strips.new_image(f'p{j}_bingkai', bingkai[hs[j]], ch + 1, 1)
        bk.frame_final_duration = akhir; bk.blend_type = 'ALPHA_OVER'
        strips.append((bk, j))
    for st, j in strips:
        for f, i in gulir:
            st.transform.offset_y = -(pusat[j] - pusat[i])
            st.transform.keyframe_insert('offset_y', frame=f)
    return 2 + 2 * len(seg) + 1, (H - min(hs)) / 2 / H


def _inset(fin, dio, film, proj, ins, se, ch):
    """Lingkaran sisipan pojok kanan atas: cuplikan diorama pada detik ins['waktu']."""
    import numpy as np
    W, H = film.res
    r = dio.render
    keep = (r.resolution_percentage, r.filepath, r.image_settings.file_format,
            getattr(r.image_settings, 'media_type', None))
    if hasattr(r.image_settings, 'media_type'):
        r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'
    r.resolution_percentage = 50
    dio.frame_set(film.f(ins['waktu']))
    raw = os.path.join(proj, 'inset_raw.png')
    r.filepath = raw
    bpy.ops.render.render(write_still=True, scene=dio.name)
    r.resolution_percentage, r.filepath, r.image_settings.file_format = keep[:3]
    img = bpy.data.images.load(raw)
    w, h = img.size
    a = np.array(img.pixels[:]).reshape(h, w, 4)
    bpy.data.images.remove(img)
    cx, cy = int(w * ins.get('x', 0.5)), int(h * (1 - ins.get('y', 0.5)))
    rr = int(min(w, h) * ins.get('jari', 0.22))
    D = int(W * 0.2)                                   # diameter di layar (px)
    ys, xs = np.mgrid[0:D, 0:D]
    sx = np.clip((cx - rr + xs * 2 * rr / D).astype(int), 0, w - 1)
    sy = np.clip((cy - rr + ys * 2 * rr / D).astype(int), 0, h - 1)
    out = a[sy, sx].copy()
    d = np.sqrt((xs - D / 2) ** 2 + (ys - D / 2) ** 2)
    out[..., 3] = np.where(d < D / 2 - 3, 1.0, 0.0) * (out[..., 3] * 0 + 1)
    ring = (d >= D / 2 - 4) & (d < D / 2)
    out[ring] = (0.85, 0.88, 0.9, 1.0)
    full = np.zeros((H, W, 4))
    x0, y0 = int(W * 0.93) - D, int(H * 0.035)          # dari atas
    full[H - y0 - D:H - y0, x0:x0 + D] = out
    path = os.path.join(proj, 'inset.png')
    _png(path, full)
    os.remove(raw)
    t0 = film.shot(ins['dari']).t0 if 'dari' in ins else 0
    t1 = film.shot(ins['sampai']).t1 if ins.get('sampai') else film.total
    st = se.strips.new_image('inset', path, ch, film.f(t0))
    st.frame_final_duration = film.f(t1) - film.f(t0)
    st.blend_type = 'ALPHA_OVER'
    if ins.get('label'):
        fs = round(W * 0.022)
        y = H - (y0 + D + W * 0.015)
        for k, baris in enumerate(ins['label'].upper().split('|')):
            _teks_strip(se, f'inset_lbl{k}', baris, MONO, fs, x0 + D / 2, y - k * fs * 1.25, '#d8dde3',
                        film.f(t0), film.f(t1), ch + 1 + k, W, H, rata='CENTER', fps=film.fps, naik=False)


def _hud(se, film, cfg, timing, ch=40):
    """Teks petunjuk atas-kiri per shot: 'hud': 'MESIN JET › DIBONGKAR', 'zoom': '×16'."""
    W, H = film.res
    shots = {s['id']: s for s in cfg['shots']}
    fs = round(W * 0.026); fz = round(W * 0.065)
    x, y = 0.07 * W, H - 0.035 * H
    runs = []                                      # gabungkan shot berurutan yang hud/zoom-nya sama
    for sd in timing['shots']:
        c = shots[sd['id']]
        key = (c.get('hud'), c.get('zoom'))
        t0, t1 = sd['start'], sd['start'] + sd['dur']
        if runs and runs[-1][0] == key:
            runs[-1][2] = t1
        else:
            runs.append([key, t0, t1])
    for k, ((hud, zoom), t0, t1) in enumerate(runs):
        f0, f1 = film.f(t0), film.f(t1)
        if hud:
            bag = [b.strip() for b in hud.upper().split('›')]
            xx = x
            for j, b in enumerate(bag):
                teks = b + ('  ›  ' if j < len(bag) - 1 else '')
                _teks_strip(se, f'hud{k}_{j}', teks, MONO, fs, xx, y, '#f2c14e' if j == len(bag) - 1 else '#c9d1d9',
                            f0, f1, ch + j, W, H, fps=film.fps, naik=False, bayang=False)
                xx += _lebar_kata(MONO, teks.replace(' ', 'x')) * _k(MONO) * fs
        if zoom:
            _teks_strip(se, f'zoom{k}', zoom, DIN, fz, x, y - fs * 2.0, '#ffffff', f0, f1, ch + 5, W, H,
                        fps=film.fps, naik=False, bayang=False)
            zw = _lebar_kata(DIN, zoom) * _k(DIN) * fz
            _teks_strip(se, f'zoomlbl{k}', 'ZOOM', MONO, round(fs * 0.8), x + zw + fs * 0.6, y - fs * 2.0 - fz * 0.55,
                        '#9aa7b3', f0, f1, ch + 6, W, H, fps=film.fps, naik=False, bayang=False)


MEREK_DIR = os.path.expanduser('~/.config/video-animasi-edukasi/merek')


def _merek(fin, se, film, cfg, ch):
    """Logo tim (watermark kanan atas, kecil, transparan 85%) + kartu penutup 1,6 detik (logo besar, nama, akun).
    Dibaca dari ~/.config/video-animasi-edukasi/merek/merek.json; naskah "merek": false mematikan,
    "penutup": false hanya mematikan kartu penutup."""
    mj = os.path.join(MEREK_DIR, 'merek.json')
    if cfg.get('merek') is False or not os.path.exists(mj):
        return
    import json as _json
    mk_ = _json.load(open(mj))
    W, H = film.res
    terang = (cfg.get('gaya') == 'komik' and cfg.get('halaman', True)) or cfg.get('gaya') in ('dataviz', 'dossier')   # krem: logo pekat
    lp = os.path.join(MEREK_DIR, mk_['logo'] if terang else mk_.get('logo_terang', mk_['logo']))
    if not os.path.exists(lp):
        print('[sinema] PERINGATAN: logo tidak ditemukan:', lp); return
    akhir = fin.frame_end
    img = bpy.data.images.load(lp); lw, lh = img.size; bpy.data.images.remove(img)
    # watermark: kanan atas (aman dari tombol & caption Reels); kiri atas bila ada inset di kanan atas
    lebar = 0.11 * W; k = lebar / lw
    kiri = cfg.get('inset') and cfg['inset'].get('x', 0.8) > 0.6 and cfg['inset'].get('y', 0.2) < 0.4
    wm = se.strips.new_image('logo', lp, ch, 1, fit_method='ORIGINAL')
    wm.frame_final_duration = akhir
    wm.transform.scale_x = wm.transform.scale_y = k
    wm.transform.offset_x = (-1 if kiri else 1) * (W / 2 - 0.055 * W - lebar / 2)
    wm.transform.offset_y = H / 2 - 0.065 * H - lh * k / 2
    wm.blend_type = 'ALPHA_OVER'
    wm.blend_alpha = 0.0; wm.keyframe_insert('blend_alpha', frame=film.f(0.4))
    wm.blend_alpha = 0.85; wm.keyframe_insert('blend_alpha', frame=film.f(0.9))
    if cfg.get('penutup') is False:
        return
    # kartu penutup setelah narasi selesai: video diperpanjang
    # ajakan (call to action) per video: naskah "ajakan" (atau merek.json "ajakan" sebagai bawaan); '|' = baris baru.
    # "ajakan": false mematikan ajakan bawaan.
    ajak = cfg.get('ajakan', mk_.get('ajakan')) if cfg.get('ajakan') is not False else None
    ekor = 3.8 if ajak else 1.6          # ajakan butuh waktu baca ±1 dtk setelah tampil utuh
    n = round(ekor * film.fps)
    f0 = akhir + 1
    fin.frame_end = akhir + n
    cfg['_ekor'] = ekor                                   # bunyi.py memperpanjang musik + ding
    # gambar terakhir tetap tampil di bawah kartu penutup (tanpa jeda hitam sebelum latar penutup menutup)
    for st in list(se.strips):
        if st.frame_final_end == f0 and st.type in ('SCENE', 'IMAGE', 'COLOR') and st.name != 'logo':
            if st.type == 'SCENE' and st.scene.frame_end < akhir + n:
                st.scene.frame_end = akhir + n
            st.frame_final_end = f0 + n
    latar = '#ece5d6' if terang else '#10161b'
    teks_w, teks2_w = ('#151515', '#6b5a2e') if terang else ('#f3efe6', '#8fb8ff')
    import numpy as np
    bp = os.path.join(os.path.dirname(lp), f'latar_{latar[1:]}_{W}x{H}.png')
    if not os.path.exists(bp):
        px = np.zeros((H, W, 4)); px[..., :3] = _srgb(latar); px[..., 3] = 1; _png(bp, px)
    bg = se.strips.new_image('penutup_latar', bp, ch + 1, f0); bg.frame_final_duration = n
    bg.blend_type = 'ALPHA_OVER'
    bg.blend_alpha = 0.0; bg.keyframe_insert('blend_alpha', frame=f0)
    bg.blend_alpha = 1.0; bg.keyframe_insert('blend_alpha', frame=f0 + 6)
    lg = se.strips.new_image('penutup_logo', lp, ch + 2, f0 + 3, fit_method='ORIGINAL')
    lg.frame_final_duration = n - 3
    k2 = 0.38 * W / lw
    lg.transform.scale_x = lg.transform.scale_y = k2; lg.transform.offset_y = 0.06 * H
    lg.blend_type = 'ALPHA_OVER'
    lg.blend_alpha = 0.0; lg.keyframe_insert('blend_alpha', frame=f0 + 3)
    lg.blend_alpha = 1.0; lg.keyframe_insert('blend_alpha', frame=f0 + 11)
    y_nama = H / 2 + 0.06 * H - lh * k2 / 2 - 0.035 * H     # di bawah logo (y dari bawah layar)
    _teks_strip(se, 'penutup_nama', mk_.get('nama', ''), DIN, round(0.047 * H), W / 2, y_nama,
                teks_w, f0 + 6, f0 + n, ch + 3, W, H, rata='CENTER', fps=film.fps, masuk=0.25, keluar=0.07,
                bayang=False)
    if mk_.get('akun'):
        _teks_strip(se, 'penutup_akun', mk_['akun'], MONO, round(0.026 * H), W / 2, y_nama - 0.06 * H,
                    teks2_w, f0 + 10, f0 + n, ch + 4, W, H, rata='CENTER', fps=film.fps, masuk=0.25,
                    keluar=0.0, bayang=False)
    if ajak:
        fs3 = round(0.03 * H)
        kotak = '#1d2747' if terang else '#f2c230'
        warna3 = '#faf5eb' if terang else '#10161b'
        for i, baris in enumerate(str(ajak).split('|')):
            y = y_nama - 0.15 * H - i * fs3 * 1.75
            st = _teks_strip(se, f'penutup_ajakan{i}', baris.strip(), DIN, fs3, W / 2, y, warna3,
                             f0 + round(0.55 * film.fps) + 4 * i, f0 + n, ch + 5 + i, W, H, rata='CENTER',
                             fps=film.fps, masuk=0.25, keluar=0.0, bayang=False)
            st.use_box = True; st.box_color = (*_srgb(kotak)[:3], 0.0); st.box_margin = 0.012
            fa = f0 + round(0.55 * film.fps) + 4 * i           # kotak memudar masuk bersama teksnya
            st.keyframe_insert('box_color', index=3, frame=fa)
            st.box_color = (*_srgb(kotak)[:3], 1.0)
            st.keyframe_insert('box_color', index=3, frame=fa + round(0.25 * film.fps))
            if hasattr(st, 'use_outline'):
                st.use_outline = False


def final(film, cfg, timing, proj):
    """Bangun scene 'Final': rekaman diorama (+ latar) + vinyet + HUD + teks narasi kata demi kata.
    Narasi diambil dari field 'kapsi' tiap shot (atau 'narasi'); *kata* = kata kunci berwarna."""
    dio = bpy.context.scene
    fin = bpy.data.scenes.new('Final')
    fin['slug'] = cfg.get('slug', os.path.basename(proj))
    W, H = film.res
    iso = cfg.get('gaya') == 'isometrik'
    fin.render.resolution_x, fin.render.resolution_y = W, H
    fin.render.fps = film.fps
    fin.frame_start, fin.frame_end = dio.frame_start, dio.frame_end
    fin.view_settings.view_transform = 'Standard'
    se = fin.sequence_editor_create()
    ch = 1
    if iso:
        lp = os.path.join(proj, 'latar.png')
        _latar_radial(lp, W, H, *cfg.get('latar', ('#2f4558', '#121c25')))
        lb = se.strips.new_image('latar', lp, ch, 1); lb.frame_final_duration = dio.frame_end
        ch += 1
    komik = cfg.get('gaya') == 'komik'
    halaman = komik and cfg.get('halaman', True)
    nk = mulus_kamera() if cfg.get('kamera_mulus', cfg.get('gaya') != 'dossier') else 0
    nh = hidupkan(cfg.get('kuat_hidup', 1.0)) if cfg.get('hidup', cfg.get('gaya') not in ('sinema', 'dataviz', 'dossier')) else 0
    print(f'[sinema] kamera mulus ({nk} segmen diam didorong), {nh} benda diberi gerak hidup')
    if komik:
        _stabilkan_komik(dio)
    if halaman:
        ch, atas = _halaman_komik(dio, film, proj, se)
        gk = dict(GAYA_KAPSI['kotak-noir']); gk['y'] = atas + 0.03
        GAYA_KAPSI['kotak-noir-halaman'] = gk
    else:
        st = se.strips.new_scene('diorama', dio, ch, 1)
        st.frame_final_duration = dio.frame_end
        st.blend_type = 'ALPHA_OVER'
        ch += 1
    if not halaman and cfg.get('gaya') not in ('dataviz', 'dossier') and cfg.get('vinyet', True):
        vpath = os.path.join(proj, 'vinyet.png')
        _vinyet(vpath, W, H, *((0.45, 0.25, 0.7) if iso else ()))
        vi = se.strips.new_image('vinyet', vpath, ch, 1)
        vi.frame_final_duration = dio.frame_end
        vi.blend_type = 'ALPHA_OVER'
    if komik and not halaman:
        bp = os.path.join(proj, 'bingkai.png')
        _bingkai_panel(bp, W, H)
        bk = se.strips.new_image('bingkai', bp, ch + 1, 1)
        bk.frame_final_duration = dio.frame_end; bk.blend_type = 'ALPHA_OVER'
    if cfg.get('inset'):
        _inset(fin, dio, film, proj, cfg['inset'], se, 5)
    _hud(se, film, cfg, timing)
    termal = cfg.get('gaya') == 'termal'
    if termal:
        _hud_termal(se, film, cfg, timing, proj, 50)
    bawaan = ('kotak-noir-halaman' if halaman else 'kotak-komik') if komik else \
        ('termal' if termal else ('tebal-bawah' if iso else
                                  (cfg.get('gaya') if cfg.get('gaya') in ('dataviz', 'dossier') else 'serif-kiri-atas')))
    n = _kapsi(se, film, cfg, timing, cfg.get('gaya_kapsi', bawaan), ch_base=max(20, ch + 7) if komik else 10)
    _merek(fin, se, film, cfg, max(ch_kapsi_maks(se) + 1, 60))
    try:
        for wm in bpy.data.window_managers:
            for win in wm.windows:
                win.scene = fin
    except Exception:
        pass
    print(f'[sinema] scene Final: {n} kata teks')
    return fin
