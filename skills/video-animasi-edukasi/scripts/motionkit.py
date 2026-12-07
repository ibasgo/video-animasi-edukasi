"""motionkit — pustaka animasi 2D (motion graphics) untuk Blender, tanpa bpy.ops.

Dipakai oleh build.py. Koordinat: 1 unit = 100 px. Untuk 1920x1080, layar
membentang x = -9.6..9.6, y = -5.4..5.4, titik (0,0) di tengah. Semua waktu
dalam DETIK absolut sejak awal video (pakai sh.t0, sh.at(), sh.word()).
Lapisan: argumen z (makin besar makin depan). Jika z tidak diisi, objek yang
dibuat belakangan otomatis berada di depan.
"""
import bpy, math, json, random, os

# ---------------------------------------------------------------- warna
def hex2lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

PALET = {
    # Gaya 1 — malam datar (contoh: "Bulan mengikuti mobil")
    'malam': dict(bg='#1d2b5c', bg2='#2c3f7a', teks='#f4f1e8', sorot='#ffd23f', sorot_teks='#1d2b5c',
                  aksen='#ff6b5b', aksen2='#7fe0c8', kartu='#16204a', kartu_garis='#e8e4d8',
                  gelap='#121a3a', tanah='#2a2f45', bayang='#000000', angka='#ffd23f'),
    # Gaya 2 — diorama kertas (contoh: "Everest")
    'kertas': dict(bg='#dde6ec', bg2='#eef3f6', teks='#26324a', sorot='#f6c544', sorot_teks='#26324a',
                   aksen='#e2463c', aksen2='#2f8fc4', kartu='#ffffff', kartu_garis='#26324a',
                   gelap='#26324a', tanah='#c9a26b', bayang='#1a2233', angka='#26324a'),
    # Gaya 3 — stiker kartun (contoh: "Bulan & Matahari")
    'stiker': dict(bg='#efe6d2', bg2='#f6efe0', teks='#2b2b33', sorot='#e8433a', sorot_teks='#ffffff',
                   aksen='#e8433a', aksen2='#2aa39a', kartu='#ffffff', kartu_garis='#2b2b33',
                   gelap='#1f2a55', tanah='#7cc35a', bayang='#2b2b33', angka='#2b2b33'),
    # Gaya 4 — kolase kertas sobek (contoh: "Ayam itu dinosaurus")
    'kolase': dict(bg='#cdb38c', bg2='#dcc7a3', teks='#2e2219', sorot='#d9442f', sorot_teks='#fbf3e2',
                   aksen='#d9442f', aksen2='#3e8a8f', kartu='#f3ead6', kartu_garis='#5a3e2b',
                   gelap='#4a3324', tanah='#6f8f3e', bayang='#1d140d', angka='#2e2219'),
}

# ---------------------------------------------------------------- film / waktu
class Shot:
    def __init__(self, film, d):
        self.film, self.id = film, d['id']
        self.t0, self.t1 = d['start'], d['start'] + d['dur']
        self.dur = d['dur']
        self.audio0 = d.get('audio_start', self.t0)
        self.words = d.get('words', [])

    def at(self, rel):
        """Waktu absolut: rel detik setelah shot mulai (negatif = dari akhir)."""
        return self.t0 + rel if rel >= 0 else self.t1 + rel

    def word(self, teks, ke=1, akhir=False):
        """Waktu saat kata `teks` diucapkan narator (pencocokan awalan, tanpa beda huruf besar).
        ke=2 untuk kemunculan kedua. akhir=True untuk waktu selesai diucapkan."""
        norm = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
        key, n = norm(teks), 0
        for w in self.words:
            if norm(w['text']).startswith(key):
                n += 1
                if n == ke:
                    return w['start'] + (w['dur'] if akhir else 0)
        print(f"[motionkit] PERINGATAN: kata '{teks}' tidak ditemukan di shot {self.id}; memakai awal audio shot")
        return self.audio0


class Film:
    def __init__(self, cfg, timing):
        self.cfg, self.fps = cfg, cfg.get('fps', 30)
        self.res = cfg.get('resolusi', [1920, 1080])
        self.W, self.H = self.res[0] / 100, self.res[1] / 100
        self.pal = dict(PALET[cfg.get('palet', 'malam')])
        self.pal.update(cfg.get('warna', {}))
        self.shots = {d['id']: Shot(self, d) for d in timing['shots']}
        self.order = [d['id'] for d in timing['shots']]
        self.total = timing['total']
        self.z = 0.0
        self.fonts = {}
        self.col = bpy.context.scene.collection
        self.seed = random.Random(cfg.get('seed', 7))

    def shot(self, sid):
        return self.shots[sid]

    def f(self, t):
        return round(t * self.fps) + 1

    def nz(self, z=None):
        if z is not None:
            return z
        self.z += 0.01
        return self.z

    def font(self, kind='judul'):
        """kind: judul | teks | tangan. Diambil dari cfg['font'] atau assets/fonts."""
        if kind in self.fonts:
            return self.fonts[kind]
        path = self.cfg.get('font', {}).get(kind)
        here = os.path.join(os.path.dirname(__file__), '..', 'assets', 'fonts')
        default = {'judul': 'judul.ttf', 'teks': 'teks.ttf', 'tangan': 'tangan.ttf'}[kind]
        cand = [path, os.path.join(here, default)]
        fnt = None
        for p in cand:
            if p and os.path.exists(p):
                fnt = bpy.data.fonts.load(os.path.abspath(p), check_existing=True)
                break
        self.fonts[kind] = fnt
        return fnt

# ---------------------------------------------------------------- material
def mat(color, alpha=1.0, tekstur=0.0, warna2=None, skala_tekstur=6.0, name='m'):
    """Material datar (emisi) dengan alfa yang bisa dianimasikan. tekstur>0 = serat kertas."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    a = nt.nodes.new('ShaderNodeValue'); a.name = 'Alpha'; a.outputs[0].default_value = alpha
    c = nt.nodes.new('ShaderNodeRGB'); c.name = 'Warna'; c.outputs[0].default_value = hex2lin(color)
    if tekstur > 0:
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = skala_tekstur
        nz.inputs['Detail'].default_value = 8
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        A = [s for s in mx.inputs if s.name == 'A' and s.type == 'RGBA'][0]
        B = [s for s in mx.inputs if s.name == 'B' and s.type == 'RGBA'][0]
        R = [s for s in mx.outputs if s.name == 'Result' and s.type == 'RGBA'][0]
        mx.inputs[0].default_value = tekstur
        nt.links.new(c.outputs[0], A)
        rng = nt.nodes.new('ShaderNodeMapRange')
        rng.inputs['From Min'].default_value = 0.3; rng.inputs['From Max'].default_value = 0.7
        rng.inputs['To Min'].default_value = 0.55; rng.inputs['To Max'].default_value = 1.0
        nt.links.new(nz.outputs['Fac'], rng.inputs['Value'])
        nt.links.new(rng.outputs[0], B)
        nt.links.new(R, em.inputs['Color'])
    else:
        nt.links.new(c.outputs[0], em.inputs['Color'])
    nt.links.new(a.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m

# ---------------------------------------------------------------- keyframe
def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        if cb:
            return cb.fcurves
    except Exception:
        pass
    return getattr(act, 'fcurves', [])


def kf(target, prop, t, value, ease='BEZIER', arah='AUTO', index=-1):
    """Sisipkan keyframe pada waktu t (detik). ease: BEZIER LINEAR CONSTANT SINE QUAD CUBIC
    EXPO BACK ELASTIC BOUNCE; arah: EASE_IN EASE_OUT EASE_IN_OUT AUTO."""
    fr = FILM.f(t)
    if index >= 0:
        getattr(target, prop)[index] = value
    else:
        setattr(target, prop, value)
    target.keyframe_insert(data_path=prop, frame=fr, index=index)
    idb = target.id_data
    path = prop if target == idb else target.path_from_id(prop)
    for fc in _fcurves(idb):
        if fc.data_path == path and (index < 0 or fc.array_index == index):
            for k in fc.keyframe_points:
                if abs(k.co.x - fr) < 0.5:
                    k.interpolation = ease
                    k.easing = arah



def nilai(target, prop, t, index=None):
    """Nilai properti pada waktu t menurut keyframe yang sudah ada (bukan nilai saat ini, karena
    Blender bisa sudah menimpanya dengan hasil evaluasi frame lain). Tanpa animasi -> nilai sekarang."""
    idb = target.id_data
    path = prop if target == idb else target.path_from_id(prop)
    cur = getattr(target, prop)
    arr = hasattr(cur, '__len__') and not isinstance(cur, str)
    vals = list(cur) if arr else [cur]
    fcs = {fc.array_index: fc for fc in _fcurves(idb) if fc.data_path == path}
    fr = FILM.f(t)
    for i in range(len(vals)):
        if i in fcs:
            vals[i] = fcs[i].evaluate(fr)
    if index is not None:
        return vals[index]
    return tuple(vals) if arr else vals[0]

def _tree(obj):
    yield obj
    for c in obj.children:
        yield from _tree(c)

# ---------------------------------------------------------------- pembuatan objek
FILM = None


def setup(film):
    global FILM
    FILM = film
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = film.res
    sc.render.fps = film.fps
    sc.frame_start, sc.frame_end = 1, film.f(film.total) - 1
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.eevee.taa_render_samples = 16
    sc.render.film_transparent = False
    cam_data = bpy.data.cameras.new('Kamera')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = max(film.W, film.H)
    cam_data.clip_start, cam_data.clip_end = 0.1, 200
    cam = bpy.data.objects.new('Kamera', cam_data)
    cam.location = (0, 0, 100)
    film.col.objects.link(cam)
    sc.camera = cam
    film.cam = cam
    return film


def _link(obj, parent=None):
    FILM.col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def grup(x=0, y=0, z=None, nama='grup', parent=None):
    """Empty sebagai induk; animasikan grup untuk menggerakkan semua anaknya."""
    e = bpy.data.objects.new(nama, None)
    e.empty_display_size = 0.3
    e.location = (x, y, FILM.nz(z) if parent is None else (z or 0.0))
    return _link(e, parent)


def _finalize(obj, x, y, z, parent, rot=0, alpha=1.0):
    obj.location = (x, y, FILM.nz(z) if parent is None else (z if z is not None else 0.01))
    obj.rotation_euler.z = math.radians(rot)
    obj['mk_alpha'] = alpha
    return _link(obj, parent)


def poligon(pts, warna, x=0, y=0, z=None, parent=None, alpha=1.0, rot=0, nama='bentuk',
            tekstur=0.0, garis=None, tebal_garis=0.08, bayangan=False):
    """Bentuk datar dari daftar titik [(x,y),...] (boleh cekung).
    garis='#hex' menambah tepi (outline) di belakang; bayangan=True menambah bayangan jatuh."""
    me = bpy.data.meshes.new(nama)
    me.from_pydata([(px, py, 0) for px, py in pts], [], [list(range(len(pts)))])
    me.materials.append(mat(warna, alpha, tekstur))
    ob = _finalize(bpy.data.objects.new(nama, me), x, y, z, parent, rot, alpha)
    if garis:
        poligon(offset_pts(pts, tebal_garis), garis, 0, 0, -0.002, ob, alpha, nama=nama + '_garis')
    if bayangan:
        _bayangan(ob, pts if not garis else offset_pts(pts, tebal_garis))
    return ob


def _bayangan(ob, pts, dx=0.07, dy=-0.1, kuat=None):
    kuat = kuat if kuat is not None else (0.22 if FILM.cfg.get('palet') != 'malam' else 0.35)
    me = bpy.data.meshes.new('bayang')
    me.from_pydata([(px, py, 0) for px, py in pts], [], [list(range(len(pts)))])
    me.materials.append(mat(FILM.pal['bayang'], kuat))
    return _finalize(bpy.data.objects.new(ob.name + '_bayang', me), dx, dy, -0.004, ob, 0, kuat)


def offset_pts(pts, d):
    """Geser tepi poligon keluar sejauh d (untuk outline/stiker)."""
    n, out = len(pts), []
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sgn = 1 if area > 0 else -1
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        def nrm(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            return (dy / L * sgn, -dx / L * sgn)
        n1, n2 = nrm(p0, p1), nrm(p1, p2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        L = math.hypot(bx, by) or 1
        bx, by = bx / L, by / L
        cos = max(0.35, bx * n1[0] + by * n1[1])
        out.append((p1[0] + bx * d / cos, p1[1] + by * d / cos))
    return out

# -- generator titik
def pts_lingkaran(r, ry=None, n=64, a0=0, a1=360):
    ry = ry or r
    full = abs(a1 - a0) >= 360
    m = n if full else n + 1
    return [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(m)]


def pts_kotak(w, h, r=0.0, n=8):
    if r <= 0:
        return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    r = min(r, w / 2, h / 2)
    out = []
    for cx, cy, a in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0),
                      (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n)
            out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out


def pts_bintang(r1, r2, k=5, rot=90):
    return [((r1 if i % 2 == 0 else r2) * math.cos(math.radians(rot + 180 * i / k)),
             (r1 if i % 2 == 0 else r2) * math.sin(math.radians(rot + 180 * i / k))) for i in range(2 * k)]


def pts_sobek(w, h, kasar=0.08, rapat=0.18, seed=None, sisi='atas bawah'):
    """Persegi dengan tepi kertas sobek (gaya kolase)."""
    rnd = random.Random(seed if seed is not None else FILM.seed.random())
    def edge(x0, x1, y, on):
        n = max(2, int(abs(x1 - x0) / rapat))
        return [(x0 + (x1 - x0) * i / n, y + (rnd.uniform(-kasar, kasar) if on and 0 < i < n else 0)) for i in range(n + 1)]
    bawah = edge(-w / 2, w / 2, -h / 2, 'bawah' in sisi)
    atas = edge(w / 2, -w / 2, h / 2, 'atas' in sisi)
    return bawah + atas


def lingkaran(r, warna, x=0, y=0, ry=None, **kw):
    return poligon(pts_lingkaran(r, ry), warna, x, y, nama=kw.pop('nama', 'lingkaran'), **kw)


def kotak(w, h, warna, x=0, y=0, r=0.0, **kw):
    return poligon(pts_kotak(w, h, r), warna, x, y, nama=kw.pop('nama', 'kotak'), **kw)


def segitiga(w, h, warna, x=0, y=0, **kw):
    """Segitiga dengan alas di y=0 dan puncak di y=h (cocok untuk gunung, pohon cemara)."""
    return poligon([(-w / 2, 0), (w / 2, 0), (0, h)], warna, x, y, nama=kw.pop('nama', 'segitiga'), **kw)

# ---------------------------------------------------------------- garis (kurva ber-bevel)
def garis(pts, warna, tebal=0.06, x=0, y=0, z=None, parent=None, tutup=False, alpha=1.0,
          putus=None, nama='garis'):
    """Garis/kurva tebal. putus=(panjang_strip, jarak) untuk garis putus-putus.
    Gunakan gambar(obj, t, dur) untuk animasi 'digambar'."""
    cu = bpy.data.curves.new(nama, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = tebal / 2
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = 'SPLINE'
    segs = [pts]
    if putus:
        segs = _dash(pts, *putus)
    for s in segs:
        sp = cu.splines.new('POLY')
        sp.points.add(len(s) - 1)
        for i, (px, py) in enumerate(s):
            sp.points[i].co = (px, py, 0, 1)
        sp.use_cyclic_u = tutup
    cu.materials.append(mat(warna, alpha))
    ob = _finalize(bpy.data.objects.new(nama, cu), x, y, z, parent, 0, alpha)
    ob.scale.z = 0.01   # pipihkan tabung bevel agar tidak 'menonjol' menutupi lapisan di atasnya
    return ob


def _dash(pts, on, off):
    out, cur, pos, draw = [], [pts[0]], 0.0, True
    seg_left = on
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = 0.0
        while L - d > 1e-6:
            step = min(seg_left, L - d); d += step; seg_left -= step
            p = (a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L)
            if draw:
                cur.append(p)
            if seg_left <= 1e-6:
                if draw and len(cur) > 1:
                    out.append(cur)
                draw = not draw; seg_left = on if draw else off; cur = [p]
    if draw and len(cur) > 1:
        out.append(cur)
    return out


def panah(p1, p2, warna, tebal=0.07, kepala=0.28, lengkung=0.0, **kw):
    """Panah dari p1 ke p2. lengkung>0 membuat busur. Kepala panah = anak objek 'kepala'."""
    n = 24
    mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    cx, cy = mx - dy * lengkung, my + dx * lengkung
    pts = [((1 - t) ** 2 * p1[0] + 2 * (1 - t) * t * cx + t * t * p2[0],
            (1 - t) ** 2 * p1[1] + 2 * (1 - t) * t * cy + t * t * p2[1]) for t in (i / n for i in range(n + 1))]
    g = garis(pts, warna, tebal, nama='panah', **{k: v for k, v in kw.items() if k in ('z', 'parent', 'alpha', 'putus')})
    ang = math.degrees(math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0]))
    h = poligon([(0, 0), (-kepala, kepala * 0.6), (-kepala, -kepala * 0.6)], warna, p2[0], p2[1], 0.001, g,
                rot=ang, nama='kepala')
    h['mk_head'] = True
    return g


def lingkar_coret(x, y, r, warna, tebal=0.07, **kw):
    """Lingkaran coretan tangan (untuk menandai sesuatu), lebih dari satu putaran sedikit."""
    rnd = random.Random(int(x * 100 + y * 7))
    pts = [((r + rnd.uniform(-0.03, 0.03) * r) * math.cos(math.radians(a)),
            (r * 0.95 + rnd.uniform(-0.03, 0.03) * r) * math.sin(math.radians(a))) for a in range(100, 100 + 380, 8)]
    return garis(pts, warna, tebal, x, y, nama='coretan', **kw)

# ---------------------------------------------------------------- teks
def teks(isi, x=0, y=0, ukuran=0.6, warna=None, font='judul', rata='CENTER', z=None, parent=None,
         alpha=1.0, rot=0, garis=None, tebal_garis=0.04, bayangan=False, lebar=None, nama='teks'):
    """Objek teks. rata: LEFT/CENTER/RIGHT. lebar=angka -> teks dibungkus dalam kotak selebar itu."""
    cu = bpy.data.curves.new(nama, 'FONT')
    cu.body = str(isi)
    cu.size = ukuran
    cu.align_x = rata
    cu.align_y = 'CENTER'
    fnt = FILM.font(font)
    if fnt:
        cu.font = fnt
    if lebar:
        cu.text_boxes[0].width = lebar
        cu.text_boxes[0].x = {'LEFT': 0, 'CENTER': -lebar / 2, 'RIGHT': -lebar}[rata]
    cu.materials.append(mat(warna or FILM.pal['teks'], alpha))
    ob = _finalize(bpy.data.objects.new(nama, cu), x, y, z, parent, rot, alpha)
    if garis or bayangan:
        cu2 = cu.copy(); cu2.offset = tebal_garis if garis else 0
        cu2.materials.clear(); cu2.materials.append(mat(garis or FILM.pal['bayang'], alpha if garis else 0.3))
        dup = _finalize(bpy.data.objects.new(nama + '_garis', cu2), 0 if garis else 0.04, 0 if garis else -0.05,
                        -0.003, ob, 0, alpha if garis else 0.3)
        dup['mk_follow_text'] = ob.name
    return ob


def ukur(ob):
    """(lebar, tinggi) objek setelah dievaluasi."""
    bpy.context.view_layer.update()
    return ob.dimensions.x, ob.dimensions.y


def _bounds(ob):
    bpy.context.view_layer.update()
    xs = [v[0] for v in ob.bound_box]; ys = [v[1] for v in ob.bound_box]
    return min(xs), max(xs), min(ys), max(ys)


def hud():
    """Lapisan 'layar' yang menempel pada kamera: anak-anaknya tetap di posisi & ukuran layar yang sama
    walau kamera bergeser atau zoom (pakai driver ekspresi sederhana, tanpa skrip Python)."""
    if getattr(FILM, 'hud_obj', None):
        return FILM.hud_obj
    e = bpy.data.objects.new('LAYAR', None)
    FILM.col.objects.link(e)
    e.parent = FILM.cam
    e.location = (0, 0, -32)
    base = max(FILM.W, FILM.H)
    for i in range(3):
        d = e.driver_add('scale', i).driver
        d.type = 'SCRIPTED'
        v = d.variables.new(); v.name = 's'; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'CAMERA'; v.targets[0].id = FILM.cam.data; v.targets[0].data_path = 'ortho_scale'
        d.expression = f's / {base}'
    FILM.hud_obj = e
    return e


def di_layar(obj):
    """Tempelkan objek (label, kartu) ke layar seperti judul: posisinya dalam koordinat layar."""
    x, y = obj.location.x, obj.location.y
    obj.parent = hud(); obj.location = (x, y, 0.5 + FILM.nz() * 0.001)
    return obj


def judul(isi, x=None, y=None, ukuran=0.78, sorot=(), gaya=None, rata='LEFT', z=None, parent=None,
          warna=None, nama='judul', layar=True):
    """Judul satu baris dengan kata tertentu disorot kotak berwarna.
    layar=True: judul menempel di layar (ikut kamera, ukurannya tetap walau kamera zoom/geser).
    x/y default = pojok kiri atas sesuai orientasi. sorot: daftar kata yang disorot (mis. ['ikut', 'kita?']). gaya: 'kotak' | 'potongan' (huruf
    potongan majalah, cocok untuk kolase) | 'stiker'. Animasikan dengan muncul_judul()."""
    pal = FILM.pal
    x = -FILM.W / 2 + 0.6 if x is None else x
    y = FILM.H / 2 - 0.85 if y is None else y
    gaya = gaya or {'kolase': 'potongan', 'stiker': 'stiker'}.get(FILM.cfg.get('palet'), 'kotak')
    root = grup(x, y, z, nama, parent)
    if layar and parent is None:
        root.parent = hud(); root.location = (x, y, 1.0 + FILM.nz() * 0.001)
    root['mk_judul'] = True
    sorot_set = {s.lower() for s in sorot}
    cx, sp = 0.0, ukuran * 0.28
    rnd = random.Random(len(isi))
    items = []
    if gaya == 'potongan':
        warna_k = [pal['kartu'], pal['aksen'], pal['aksen2'], '#f2c14e', '#fbf3e2', pal['gelap']]
        for ch in isi:
            if ch == ' ':
                cx += ukuran * 0.45; continue
            bg = rnd.choice(warna_k)
            fg = '#fbf3e2' if bg in (pal['aksen'], pal['aksen2'], pal['gelap']) else pal['teks']
            t = teks(ch.upper(), 0, 0, ukuran * rnd.uniform(0.95, 1.15), fg, 'judul', 'CENTER', 0.02, root)
            w, h = ukur(t)
            box = kotak(max(w, ukuran * 0.5) + 0.16, ukuran * 1.05, bg, 0, 0, 0, z=0.01, parent=root, bayangan=True)
            t.parent = box; t.location = (0, ukuran * 0.02, 0.01)
            bw = max(w, ukuran * 0.5) + 0.16
            box.location.x = cx + bw / 2; box.rotation_euler.z = math.radians(rnd.uniform(-7, 7))
            box.location.y = rnd.uniform(-0.05, 0.05)
            cx += bw + 0.04
            items.append(box)
    else:
        for kata in isi.split(' '):
            hl = kata.lower() in sorot_set
            fg = pal['sorot_teks'] if hl else (warna or pal['teks'])
            t = teks(kata, 0, 0, ukuran, fg, 'judul', 'LEFT', 0.02, root,
                     garis='#ffffff' if gaya == 'stiker' else None, tebal_garis=0.05)
            x0, x1, y0, y1 = _bounds(t)
            w = x1 - x0
            t.location.x = cx - x0
            if hl:
                pad = ukuran * 0.14
                box = poligon(pts_kotak(w + 2 * pad, ukuran * 0.95, ukuran * 0.08), pal['sorot'], 0, 0, 0.005, root,
                              nama='sorot', rot=rnd.uniform(-1.5, 1.5) if gaya != 'kotak' else 0)
                # origin di tepi kiri agar bisa 'disapu' dari kiri ke kanan
                box.data.transform(__import__('mathutils').Matrix.Translation(((w + 2 * pad) / 2, 0, 0)))
                box.location = (cx - pad, 0.0, 0.005)
                box['mk_sapu'] = True
            items.append(t)
            cx += w + sp
    if rata == 'CENTER':
        for o in root.children:
            o.location.x -= cx / 2
    root['mk_lebar'] = cx
    return root


def muncul_judul(j, t, per_kata=0.07, dur=0.35):
    """Animasi judul: kata/huruf muncul bergantian, lalu kotak sorot disapu."""
    kids = sorted([c for c in j.children if not c.get('mk_sapu')], key=lambda o: o.location.x)
    for i, c in enumerate(kids):
        muncul(c, t + i * per_kata, dur, dari=(0, -0.25))
    for c in j.children:
        if c.get('mk_sapu'):
            sapu(c, t + len(kids) * per_kata * 0.6, 0.35)
    tampil(j, t, None)


def label(isi, x, y, gaya='tag', warna=None, ukuran=0.4, z=None, parent=None, rot=None, nama='label'):
    """Label kecil. gaya: 'tag' (kertas putih + strip warna, gaya Everest) | 'pita' (pita merah,
    gaya stiker) | 'tangan' (tulisan tangan berwarna tanpa kotak) | 'pil' (kapsul gelap)."""
    pal = FILM.pal
    rnd = random.Random(hash(isi) & 0xffff)
    root = grup(x, y, z, nama, parent)
    if gaya == 'tangan':
        teks(isi, 0, 0, ukuran * 1.15, warna or pal['aksen2'], 'tangan', 'CENTER', 0.01, root)
        root.rotation_euler.z = math.radians(rot if rot is not None else rnd.uniform(-4, 4))
        return root
    fg = {'tag': pal['teks'] if FILM.cfg.get('palet') != 'malam' else '#26324a', 'pita': '#ffffff',
          'pil': pal['teks']}[gaya]
    bg = {'tag': '#ffffff', 'pita': warna or pal['aksen'], 'pil': pal['kartu']}[gaya]
    t = teks(isi, 0, 0, ukuran, fg, 'tangan' if gaya == 'pita' else 'teks', 'CENTER', 0.02, root)
    w, h = ukur(t)
    w = max(w, ukuran)
    kotak(w + ukuran * 0.9, ukuran * 1.5, bg, 0, 0, 0.04 if gaya == 'tag' else ukuran * 0.2, z=0.01, parent=root,
          bayangan=True, garis=pal['kartu_garis'] if gaya == 'pil' else None, tebal_garis=0.03)
    if gaya == 'tag':
        kotak(0.07, ukuran * 1.1, warna or pal['aksen'], -(w + ukuran * 0.9) / 2 + 0.14, 0, z=0.015, parent=root)
    root.rotation_euler.z = math.radians(rot if rot is not None else (rnd.uniform(-3, 3) if gaya != 'pil' else 0))
    return root


def kartu_angka(angka, satuan='', keterangan='', x=0, y=0, ukuran=0.7, gaya=None, z=None, parent=None,
                lebar=None, nama='kartu'):
    """Kartu berisi angka besar (mis. '384.400' 'km'). Teks angka bisa dihitung naik dengan hitung().
    PENTING: isi `angka` dengan nilai AKHIR (terpanjang) agar tata letak & satuan pas; hitung() lalu
    mengubah tampilan awalnya.
    Mengembalikan grup; objek angka tersedia di grup['mk_angka']. gaya: 'gelap' | 'terang' | 'kalender'."""
    pal = FILM.pal
    gaya = gaya or ('gelap' if FILM.cfg.get('palet') == 'malam' else 'terang')
    root = grup(x, y, z, nama, parent)
    fg = pal['angka'] if gaya == 'gelap' else pal['teks']
    bg = pal['kartu'] if gaya == 'gelap' else '#ffffff'
    ay = -0.15 if keterangan else 0.0
    a = teks(angka, 0, ay, ukuran, fg, 'judul', 'LEFT', 0.02, root, nama='angka')
    w, h = ukur(a)
    s = None
    if satuan:
        s = teks(satuan, 0, ay - ukuran * 0.12, ukuran * 0.55, fg, 'judul', 'LEFT', 0.02, root, nama='satuan')
    sw = ukur(s)[0] + 0.12 if s else 0
    total = lebar or (w + sw + 0.7)
    a.location.x = -total / 2 + 0.35
    if s:
        s.location.x = a.location.x + w + 0.12
    hgt = ukuran * 1.5 + (0.55 if keterangan else 0)
    if gaya == 'kalender' and keterangan:
        teks(keterangan.upper(), 0, hgt / 2 - 0.16, 0.17, '#ffffff', 'teks', 'CENTER', 0.03, root, nama='ket')
    elif keterangan:
        teks(keterangan, -total / 2 + 0.35, hgt / 2 - 0.34, 0.34, fg if gaya == 'gelap' else pal['teks'], 'tangan', 'LEFT',
             0.02, root, nama='ket')
    if gaya == 'kalender':
        kotak(total, hgt, '#ffffff', 0, 0, 0.08, z=0.0, parent=root, bayangan=True)
        kotak(total, 0.32, pal['aksen'], 0, hgt / 2 - 0.16, z=0.01, parent=root)
    else:
        kotak(total, hgt, bg, 0, 0, 0.12, z=0.0, parent=root, bayangan=True,
              garis=pal['kartu_garis'] if gaya == 'gelap' else None, tebal_garis=0.035)
    root['mk_angka'] = a.name
    return root


def wajah(parent, ukuran=1.0, ekspresi='senang', x=0, y=0, warna_mata='#2b2b33', pipi='#ff8f8f', z=0.02):
    """Wajah lucu (mata, pipi, mulut) ditempel ke objek induk.
    ekspresi: senang | tidur | kaget | keren (kacamata hitam) | datar."""
    g = grup(x, y, z, 'wajah', parent)
    s = ukuran
    if ekspresi == 'tidur':
        for sx in (-1, 1):
            garis(pts_lingkaran(0.09 * s, n=10, a0=200, a1=340), warna_mata, 0.035 * s, sx * 0.2 * s, 0.08 * s, 0.01, g)
    elif ekspresi == 'keren':
        for sx in (-1, 1):
            poligon(pts_kotak(0.36 * s, 0.22 * s, 0.09 * s), '#1b1b22', sx * 0.22 * s, 0.1 * s, 0.01, g)
        kotak(0.2 * s, 0.04 * s, '#1b1b22', 0, 0.16 * s, z=0.01, parent=g)
    else:
        for sx in (-1, 1):
            e = lingkaran(0.065 * s, warna_mata, sx * 0.2 * s, 0.1 * s, ry=0.085 * s if ekspresi != 'kaget' else 0.1 * s,
                          z=0.01, parent=g)
            lingkaran(0.022 * s, '#ffffff', 0.02 * s, 0.03 * s, z=0.001, parent=e)
            e['mk_mata'] = True
    for sx in (-1, 1):
        lingkaran(0.09 * s, pipi, sx * 0.34 * s, -0.06 * s, ry=0.06 * s, z=0.005, parent=g, alpha=0.6)
    if ekspresi == 'kaget':
        lingkaran(0.06 * s, warna_mata, 0, -0.13 * s, ry=0.075 * s, z=0.01, parent=g)
    elif ekspresi == 'datar':
        garis([(-0.08 * s, -0.12 * s), (0.08 * s, -0.12 * s)], warna_mata, 0.035 * s, z=0.01, parent=g)
    else:
        garis(pts_lingkaran(0.11 * s, 0.08 * s, n=12, a0=200, a1=340), warna_mata, 0.035 * s, 0, -0.06 * s, 0.01, g)
    return g


def kedip(wajah_grup, t):
    """Mata berkedip sekali pada waktu t."""
    for e in wajah_grup.children:
        if e.get('mk_mata'):
            kf(e, 'scale', t, 1.0, index=1); kf(e, 'scale', t + 0.06, 0.1, index=1); kf(e, 'scale', t + 0.14, 1.0, index=1)

# ---------------------------------------------------------------- latar & dekorasi
def latar(warna=None, warna2=None, x=0, y=0, tekstur=0.04, vinyet=0.35, lebar=None, tinggi=None, nama='latar'):
    """Latar layar penuh dengan gradasi vertikal (warna bawah -> warna2 atas), serat dan vinyet.
    Buat satu per adegan; atur waktunya dengan tampil()."""
    pal = FILM.pal
    w, h = lebar or FILM.W * 1.6, tinggi or FILM.H * 1.6
    me = bpy.data.meshes.new(nama)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [[0, 1, 2, 3]])
    m = mat(warna or pal['bg'], 1.0, tekstur, skala_tekstur=3)
    nt = m.node_tree
    c1 = nt.nodes['Warna']
    c2 = nt.nodes.new('ShaderNodeRGB'); c2.outputs[0].default_value = hex2lin(warna2 or pal['bg2'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -FILM.H / 2; mr.inputs['From Max'].default_value = FILM.H / 2
    nt.links.new(sep.outputs['Y'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    A = [s for s in mx.inputs if s.name == 'A' and s.type == 'RGBA'][0]
    B = [s for s in mx.inputs if s.name == 'B' and s.type == 'RGBA'][0]
    R = [s for s in mx.outputs if s.name == 'Result' and s.type == 'RGBA'][0]
    nt.links.new(mr.outputs[0], mx.inputs[0])
    nt.links.new(c1.outputs[0], A); nt.links.new(c2.outputs[0], B)
    # sambungkan hasil gradasi ke tempat Warna sebelumnya dipakai
    for l in list(nt.links):
        if l.from_node == c1 and l.to_socket not in (A,):
            to = l.to_socket; nt.links.remove(l); nt.links.new(R, to)
    # vinyet
    if vinyet > 0:
        em = nt.nodes['Emission'] if 'Emission' in nt.nodes else [n for n in nt.nodes if n.type == 'EMISSION'][0]
        src = em.inputs['Color'].links[0].from_socket
        vec = nt.nodes.new('ShaderNodeVectorMath'); vec.operation = 'LENGTH'
        sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'MULTIPLY'
        sc.inputs[1].default_value = (2 / FILM.W, 2 / FILM.H, 0)
        nt.links.new(tc.outputs['Object'], sc.inputs[0]); nt.links.new(sc.outputs[0], vec.inputs[0])
        mr2 = nt.nodes.new('ShaderNodeMapRange')
        mr2.inputs['From Min'].default_value = 0.6; mr2.inputs['From Max'].default_value = 1.5
        mr2.inputs['To Min'].default_value = 1.0; mr2.inputs['To Max'].default_value = 1 - vinyet
        nt.links.new(vec.outputs['Value'], mr2.inputs['Value'])
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        A2 = [s for s in mul.inputs if s.name == 'A' and s.type == 'RGBA'][0]
        B2 = [s for s in mul.inputs if s.name == 'B' and s.type == 'RGBA'][0]
        R2 = [s for s in mul.outputs if s.name == 'Result' and s.type == 'RGBA'][0]
        nt.links.new(src, A2); nt.links.new(mr2.outputs[0], B2); nt.links.new(R2, em.inputs['Color'])
    me.materials.append(m)
    return _finalize(bpy.data.objects.new(nama, me), x, y, -50, None)


def bintang_langit(n=80, warna='#ffffff', seed=3, x=0, y=0, area=None, z=-49, parent=None, gaya='titik'):
    """Bintang tersebar. gaya: 'titik' | 'kilau' (bintang 4 sudut, gaya stiker)."""
    rnd = random.Random(seed)
    W, H = area or (FILM.W * 1.3, FILM.H * 1.3)
    g = grup(x, y, z, 'bintang', parent)
    for i in range(n):
        px, py = rnd.uniform(-W / 2, W / 2), rnd.uniform(-H / 2, H / 2)
        if gaya == 'kilau':
            r = rnd.uniform(0.06, 0.11)
            poligon(pts_bintang(r, r * 0.3, 4), warna, px, py, 0, g, alpha=rnd.uniform(0.5, 0.9), nama='kilau')
        else:
            lingkaran(rnd.uniform(0.012, 0.035), warna, px, py, z=0, parent=g, alpha=rnd.uniform(0.4, 1), nama='b')
    return g


def tekstur_kertas(kuat=0.06, z=60):
    """Lapisan butiran kertas tipis di atas seluruh layar (dipasang sekali untuk seluruh video)."""
    w, h = FILM.W * 1.6, FILM.H * 1.6
    me = bpy.data.meshes.new('serat')
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [[0, 1, 2, 3]])
    m = mat('#000000', kuat)
    nt = m.node_tree
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 40; nz.inputs['Detail'].default_value = 10
    em = [n for n in nt.nodes if n.type == 'EMISSION'][0]
    nt.links.new(nz.outputs['Fac'], em.inputs['Color'])
    me.materials.append(m)
    ob = _finalize(bpy.data.objects.new('serat', me), 0, 0, z, None, 0, kuat)
    ob.parent = FILM.cam; ob.location = (0, 0, -40)
    return ob


def gunung(x, y, w, h, warna='#8d99b8', salju=True, warna_salju='#f4f6fa', z=None, parent=None, bayangan=False):
    g = grup(x, y, z, 'gunung', parent)
    poligon([(-w / 2, 0), (w / 2, 0), (w * 0.04, h), (-w * 0.04, h * 0.98)], warna, 0, 0, 0, g, bayangan=bayangan)
    poligon([(0, 0), (w / 2, 0), (w * 0.04, h)], '#000000', 0, 0, 0.002, g, alpha=0.12)
    if salju:
        s = 0.32
        poligon([(-w / 2 * s - w * 0.04 * (1 - s), h * (1 - s)), (-w * 0.12, h * 0.62), (0, h * 0.7),
                 (w * 0.1, h * 0.6), (w / 2 * s + w * 0.04 * (1 - s), h * (1 - s)), (w * 0.04, h), (-w * 0.04, h * 0.98)],
                warna_salju, 0, 0, 0.004, g)
    return g


def pohon(x, y, ukuran=1.0, jenis='bulat', warna='#3f8f6b', batang='#6b4a35', z=None, parent=None, garis=None):
    """Pohon kartun. jenis: 'bulat' | 'cemara'."""
    g = grup(x, y, z, 'pohon', parent)
    s = ukuran
    kotak(0.12 * s, 0.5 * s, batang, 0, 0.25 * s, z=0, parent=g, garis=garis, tebal_garis=0.04)
    if jenis == 'cemara':
        for i, (w, h, yy) in enumerate(((0.9, 0.7, 0.35), (0.72, 0.6, 0.65), (0.5, 0.5, 0.95))):
            poligon([(-w / 2 * s, 0), (w / 2 * s, 0), (0, h * s)], warna, 0, yy * s, 0.01 + i * 0.001, g,
                    garis=garis, tebal_garis=0.04)
    else:
        lingkaran(0.42 * s, warna, 0, 0.85 * s, z=0.01, parent=g, garis=garis, tebal_garis=0.04)
        lingkaran(0.12 * s, '#ffffff', -0.15 * s, 1.0 * s, z=0.012, parent=g, alpha=0.18)
    return g


def rumah(x, y, ukuran=1.0, warna='#3b4a8a', atap='#2b3770', jendela='#ffd23f', z=None, parent=None):
    g = grup(x, y, z, 'rumah', parent)
    s = ukuran
    kotak(1.0 * s, 0.7 * s, warna, 0, 0.35 * s, z=0, parent=g)
    poligon([(-0.6 * s, 0.7 * s), (0.6 * s, 0.7 * s), (0, 1.1 * s)], atap, 0, 0, 0.001, g)
    for jx in (-0.25, 0.25):
        kotak(0.18 * s, 0.18 * s, jendela, jx * s, 0.4 * s, z=0.002, parent=g)
    return g


def awan(x, y, ukuran=1.0, warna='#ffffff', alpha=1.0, z=None, parent=None, bayangan=False):
    g = grup(x, y, z, 'awan', parent)
    s = ukuran
    for cx, cy, r in ((-0.45, 0, 0.3), (0, 0.12, 0.42), (0.45, 0, 0.3)):
        lingkaran(r * s, warna, cx * s, cy * s, z=0, parent=g, alpha=alpha, bayangan=bayangan)
    kotak(1.0 * s, 0.3 * s, warna, 0, -0.12 * s, 0.14 * s, z=0.001, parent=g, alpha=alpha)
    return g


def mobil(x, y, ukuran=1.0, warna='#e8503a', z=None, parent=None, garis=None, lampu=True):
    """Mobil sedan tampak samping menghadap kanan. Roda diberi tanda mk_roda (lihat jalan_mobil)."""
    g = grup(x, y, z, 'mobil', parent)
    s = ukuran
    poligon(pts_kotak(2.0 * s, 0.45 * s, 0.14 * s), warna, 0, 0.42 * s, 0, g, garis=garis, tebal_garis=0.05)
    poligon([(-0.6 * s, 0.6 * s), (0.45 * s, 0.6 * s), (0.25 * s, 0.98 * s), (-0.42 * s, 0.98 * s)], warna, 0, 0, 0.001, g,
            garis=garis, tebal_garis=0.05)
    poligon([(-0.5 * s, 0.64 * s), (-0.1 * s, 0.64 * s), (-0.1 * s, 0.92 * s), (-0.38 * s, 0.92 * s)], '#bfe3f2', 0, 0, 0.002, g)
    poligon([(-0.02 * s, 0.64 * s), (0.36 * s, 0.64 * s), (0.2 * s, 0.92 * s), (-0.02 * s, 0.92 * s)], '#bfe3f2', 0, 0, 0.002, g)
    kotak(0.12 * s, 0.07 * s, '#ffe9a8', 0.95 * s, 0.48 * s, z=0.003, parent=g)
    if lampu:
        poligon([(1.0 * s, 0.5 * s), (2.4 * s, 0.75 * s), (2.4 * s, 0.2 * s)], '#fff3c4', 0, 0, -0.001, g, alpha=0.25)
    for wx in (-0.55, 0.6):
        r = lingkaran(0.2 * s, '#26262e', wx * s, 0.2 * s, z=0.004, parent=g, garis=garis, tebal_garis=0.03)
        lingkaran(0.08 * s, '#d8d8de', 0, 0, z=0.001, parent=r)
        kotak(0.03 * s, 0.14 * s, '#26262e', 0, 0, z=0.002, parent=r)
        r['mk_roda'] = True
    return g


def jalan(y=-4.3, tinggi=1.6, warna='#2e3247', strip='#e9e3cf', z=None, panjang=None, nama='jalan'):
    """Jalan raya horizontal dengan marka putus-putus (grup marka = anak bernama 'marka')."""
    L = panjang or FILM.W * 3
    g = grup(0, y, z, nama)
    kotak(L, tinggi, warna, 0, 0, z=0, parent=g)
    m = grup(0, 0, 0.01, 'marka', g)
    n = int(L / 1.4)
    for i in range(n):
        kotak(0.6, 0.08, strip, -L / 2 + i * 1.4, 0, z=0, parent=m)
    return g


def jalan_mobil(mobil_grup, t0, t1, dari_x, ke_x, putar_roda=True):
    """Mobil bergerak lurus (linear) + roda berputar."""
    my = nilai(mobil_grup, 'location', t0, 1)
    geser(mobil_grup, t0, t1 - t0, ke=(ke_x, my), dari=(dari_x, my), ease='LINEAR')
    if putar_roda:
        dist = ke_x - dari_x
        for o in _tree(mobil_grup):
            if o.get('mk_roda'):
                kf(o, 'rotation_euler', t0, 0.0, 'LINEAR', index=2)
                kf(o, 'rotation_euler', t1, -dist / (0.2 * mobil_grup.scale.x), 'LINEAR', index=2)


def gulir(obj, t0, t1, kecepatan=-3.0):
    """Gerak linear terus-menerus (efek paralaks: pohon/marka lewat). kecepatan unit/detik."""
    x0 = nilai(obj, 'location', t0, 0)
    kf(obj, 'location', t0, x0, 'LINEAR', index=0)
    kf(obj, 'location', t1, x0 + kecepatan * (t1 - t0), 'LINEAR', index=0)


def gambar_png(path, x=0, y=0, tinggi=3.0, z=None, parent=None, alpha=1.0, bingkai=None, nama='gambar'):
    """Tempel gambar (PNG/JPG) sebagai bidang datar. bingkai='#ffffff' -> bingkai foto polaroid."""
    img = bpy.data.images.load(os.path.abspath(path), check_existing=True)
    w = tinggi * img.size[0] / max(1, img.size[1])
    me = bpy.data.meshes.new(nama)
    me.from_pydata([(-w / 2, -tinggi / 2, 0), (w / 2, -tinggi / 2, 0), (w / 2, tinggi / 2, 0), (-w / 2, tinggi / 2, 0)],
                   [], [[0, 1, 2, 3]])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    m = mat('#ffffff', alpha)
    nt = m.node_tree
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img
    em = [n for n in nt.nodes if n.type == 'EMISSION'][0]
    nt.links.new(tx.outputs['Color'], em.inputs['Color'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    av = nt.nodes['Alpha']; mix = [n for n in nt.nodes if n.type == 'MIX_SHADER'][0]
    nt.links.new(av.outputs[0], mul.inputs[0]); nt.links.new(tx.outputs['Alpha'], mul.inputs[1])
    nt.links.new(mul.outputs[0], mix.inputs[0])
    me.materials.append(m)
    ob = _finalize(bpy.data.objects.new(nama, me), x, y, z, parent, 0, alpha)
    if bingkai:
        b = 0.15
        kotak(w + 2 * b, tinggi + 2 * b + 0.5, bingkai, 0, -0.25, z=-0.002, parent=ob, bayangan=True)
    return ob

# ---------------------------------------------------------------- animasi
def tampil(obj, t0, t1=None):
    """Objek (dan anaknya) hanya terlihat dari t0 sampai t1 (None = sampai akhir video)."""
    for o in _tree(obj):
        if t0 > 0.001:
            kf(o, 'hide_render', 0, True, 'CONSTANT'); kf(o, 'hide_viewport', 0, True, 'CONSTANT')
        kf(o, 'hide_render', t0, False, 'CONSTANT'); kf(o, 'hide_viewport', t0, False, 'CONSTANT')
        if t1 is not None:
            kf(o, 'hide_render', t1, True, 'CONSTANT'); kf(o, 'hide_viewport', t1, True, 'CONSTANT')


def adegan(sh, *objs, sebelum=0.0, sesudah=0.0):
    """Batasi objek-objek agar hanya tampil selama shot sh (ditambah kelonggaran)."""
    for o in objs:
        tampil(o, max(0, sh.t0 - sebelum), sh.t1 + sesudah)


def _alpha_nodes(obj):
    for o in _tree(obj):
        for slot in o.material_slots:
            if slot.material and 'Alpha' in slot.material.node_tree.nodes:
                yield o, slot.material.node_tree.nodes['Alpha'].outputs[0]


def pudar(obj, t, dur=0.4, dari=0.0, ke=1.0, ease='SINE'):
    """Animasi transparansi (0 = tak terlihat, 1 = penuh) untuk objek beserta anaknya."""
    for o, sock in _alpha_nodes(obj):
        base = o.get('mk_alpha', 1.0)
        kf(sock, 'default_value', t, base * dari, ease, 'EASE_IN_OUT')
        kf(sock, 'default_value', t + dur, base * ke, ease, 'EASE_IN_OUT')


def muncul(obj, t, dur=0.45, gaya='pop', dari=None, skala=None):
    """Animasi masuk. gaya: 'pop' (membesar memantul) | 'pudar' | 'geser' (dari=(dx,dy) relatif)."""
    s = skala or nilai(obj, 'scale', t)
    if gaya == 'pudar':
        pudar(obj, t, dur)
    elif gaya == 'pop' and dari is None:
        kf(obj, 'scale', t, (0, 0, 0), 'BACK', 'EASE_OUT')
        kf(obj, 'scale', t + dur, s, 'BEZIER')
    else:
        dx, dy = dari or (0, -0.6)
        loc = nilai(obj, 'location', t)
        kf(obj, 'location', t, (loc[0] + dx, loc[1] + dy, loc[2]), 'BACK' if gaya == 'pop' else 'EXPO', 'EASE_OUT')
        kf(obj, 'location', t + dur, loc, 'BEZIER')
        pudar(obj, t, dur * 0.6)
    if t > 0.001:
        tampil(obj, t, None)


def hilang(obj, t, dur=0.3, gaya='pop'):
    """Animasi keluar. gaya: 'pop' (mengecil) | 'pudar'."""
    if gaya == 'pop':
        s = nilai(obj, 'scale', t)
        kf(obj, 'scale', t, s, 'BACK', 'EASE_IN')
        kf(obj, 'scale', t + dur, (0, 0, 0), 'BEZIER')
    else:
        pudar(obj, t, dur, 1.0, 0.0)
    for o in _tree(obj):
        kf(o, 'hide_render', t + dur, True, 'CONSTANT'); kf(o, 'hide_viewport', t + dur, True, 'CONSTANT')


def geser(obj, t, dur, ke, dari=None, ease='CUBIC', arah='EASE_IN_OUT'):
    """Pindahkan obj ke (x,y) dalam dur detik."""
    if dari is not None:
        kf(obj, 'location', t, dari[0], ease, arah, 0); kf(obj, 'location', t, dari[1], ease, arah, 1)
    else:
        x0, y0 = nilai(obj, 'location', t, 0), nilai(obj, 'location', t, 1)
        kf(obj, 'location', t, x0, ease, arah, 0); kf(obj, 'location', t, y0, ease, arah, 1)
    kf(obj, 'location', t + dur, ke[0], ease, arah, 0); kf(obj, 'location', t + dur, ke[1], ease, arah, 1)


def skala(obj, t, dur, ke, ease='BACK', arah='EASE_OUT'):
    s0 = nilai(obj, 'scale', t)
    ke = (ke, ke, ke) if isinstance(ke, (int, float)) else ke
    kf(obj, 'scale', t, s0, ease, arah); kf(obj, 'scale', t + dur, ke, ease, arah)


def putar(obj, t, dur, derajat, ease='CUBIC', arah='EASE_IN_OUT'):
    r0 = nilai(obj, 'rotation_euler', t, 2)
    kf(obj, 'rotation_euler', t, r0, ease, arah, 2)
    kf(obj, 'rotation_euler', t + dur, r0 + math.radians(derajat), ease, arah, 2)


def gambar(obj, t, dur=0.6, ease='CUBIC'):
    """Garis/kurva tampak 'digambar' dari awal ke akhir. Kepala panah muncul di akhir."""
    for o in _tree(obj):
        if o.type == 'CURVE':
            kf(o.data, 'bevel_factor_end', t, 0.0, ease, 'EASE_IN_OUT')
            kf(o.data, 'bevel_factor_end', t + dur, 1.0, ease, 'EASE_IN_OUT')
        if o.get('mk_head'):
            s = nilai(o, 'scale', t)
            kf(o, 'scale', t + dur * 0.85, (0, 0, 0), 'BACK', 'EASE_OUT'); kf(o, 'scale', t + dur * 0.85 + 0.25, s)
    tampil(obj, t, None)


def sapu(obj, t, dur=0.35):
    """Skala x 0->1 (cocok untuk kotak sorot yang origin-nya di tepi kiri)."""
    s = nilai(obj, 'scale', t)
    kf(obj, 'scale', t, (0, s[1], s[2]), 'EXPO', 'EASE_OUT')
    kf(obj, 'scale', t + dur, s)


def ayun(obj, t0, t1, amp=0.08, periode=2.0, sumbu='y', fase=0.0):
    """Gerak melayang naik-turun (idle) dari t0 ke t1."""
    idx = {'x': 0, 'y': 1}[sumbu]
    base = nilai(obj, 'location', t0, idx)
    t, sgn = t0 + fase, 1
    kf(obj, 'location', t0, base, 'SINE', 'EASE_IN_OUT', idx)
    while t + periode / 2 <= t1:
        t += periode / 2
        kf(obj, 'location', t, base + sgn * amp, 'SINE', 'EASE_IN_OUT', idx)
        sgn = -sgn


def goyang(obj, t0, t1, derajat=4, periode=1.2):
    """Bergoyang miring kiri-kanan (idle)."""
    r0, t, sgn = nilai(obj, 'rotation_euler', t0, 2), t0, 1
    kf(obj, 'rotation_euler', t0, r0, 'SINE', 'EASE_IN_OUT', 2)
    while t + periode / 2 <= t1:
        t += periode / 2
        kf(obj, 'rotation_euler', t, r0 + sgn * math.radians(derajat), 'SINE', 'EASE_IN_OUT', 2)
        sgn = -sgn


def denyut(obj, t, dur=0.35, kuat=1.15):
    """Membesar sesaat lalu kembali (untuk penekanan)."""
    s = nilai(obj, 'scale', t)
    kf(obj, 'scale', t, s, 'SINE', 'EASE_OUT')
    kf(obj, 'scale', t + dur * 0.4, tuple(v * kuat for v in s), 'SINE', 'EASE_IN_OUT')
    kf(obj, 'scale', t + dur, s, 'SINE', 'EASE_IN_OUT')


def guncang(obj, t, dur=0.4, amp=0.12):
    x0, n = nilai(obj, 'location', t, 0), 8
    for i in range(n + 1):
        kf(obj, 'location', t + dur * i / n, x0 + (amp * (1 - i / n) * (1 if i % 2 else -1) if 0 < i < n else 0),
           'SINE', 'EASE_IN_OUT', 0)


def hitung(obj, t0, t1, dari, ke, desimal=0, awalan='', akhiran=''):
    """Angka pada objek teks (atau grup kartu_angka) menghitung naik dari `dari` ke `ke`.
    Format Indonesia: titik ribuan, koma desimal."""
    if obj.get('mk_angka'):
        obj = bpy.data.objects[obj['mk_angka']]
    obj['mk_count'] = json.dumps(dict(f0=FILM.f(t0), f1=FILM.f(t1), v0=dari, v1=ke, d=desimal, pre=awalan, suf=akhiran))
    obj.data.body = awalan + fmt_angka(dari, desimal) + akhiran


def ketik(obj, t0, t1):
    """Efek mesin ketik: huruf muncul satu per satu dari t0 ke t1."""
    obj['mk_type'] = json.dumps(dict(f0=FILM.f(t0), f1=FILM.f(t1), s=obj.data.body))


def fmt_angka(v, d=0):
    s = f"{abs(v):,.{d}f}".replace(',', '#').replace('.', ',').replace('#', '.')
    return ('-' if v < 0 else '') + s


def kamera(t, dur, x=None, y=None, zoom=None, ease='CUBIC', arah='EASE_IN_OUT'):
    """Gerak kamera. zoom=2 berarti memperbesar 2x (pandangan lebih sempit)."""
    cam = FILM.cam
    base = max(FILM.W, FILM.H)
    if x is not None or y is not None:
        geser(cam, t, dur, (nilai(cam, 'location', t, 0) if x is None else x, nilai(cam, 'location', t, 1) if y is None else y),
              ease=ease, arah=arah)
    if zoom is not None:
        kf(cam.data, 'ortho_scale', t, nilai(cam.data, 'ortho_scale', t), ease, arah)
        kf(cam.data, 'ortho_scale', t + dur, base / zoom, ease, arah)


def transisi(t, gaya='sapu', warna=None, dur=0.6):
    """Transisi antar-adegan yang menutup layar sekitar waktu t (biasanya sh.t1 / awal shot berikutnya).
    gaya: 'sapu' (blok warna menyapu dari kiri ke kanan) | 'pudar' (fade lewat warna) | 'lingkaran'."""
    warna = warna or FILM.pal['gelap']
    W, H = FILM.W * 1.5, FILM.H * 1.5
    if gaya == 'sapu':
        b = kotak(W, H, warna, 0, 0, z=0, parent=FILM.cam, nama='transisi')
        b.location = (-W, 0, -30)
        b.rotation_euler.z = math.radians(-6)
        kf(b, 'location', t - dur / 2, -W, 'CUBIC', 'EASE_IN_OUT', 0)
        kf(b, 'location', t, 0, 'CUBIC', 'EASE_IN_OUT', 0)
        kf(b, 'location', t + dur / 2, W, 'CUBIC', 'EASE_IN_OUT', 0)
        tampil(b, t - dur / 2, t + dur / 2 + 0.05)
    elif gaya == 'lingkaran':
        b = lingkaran(max(W, H) * 0.6, warna, 0, 0, z=0, parent=FILM.cam, nama='transisi')
        b.location = (0, 0, -30)
        kf(b, 'scale', t - dur / 2, (0, 0, 0), 'CUBIC', 'EASE_IN'); kf(b, 'scale', t, (1, 1, 1), 'CUBIC', 'EASE_OUT')
        kf(b, 'scale', t + dur / 2, (0, 0, 0))
        tampil(b, t - dur / 2, t + dur / 2 + 0.05)
    else:
        b = kotak(W, H, warna, 0, 0, z=0, parent=FILM.cam, nama='transisi', alpha=1.0)
        b.location = (0, 0, -30)
        pudar(b, t - dur / 2, dur / 2, 0, 1); pudar(b, t, dur / 2, 1, 0)
        tampil(b, t - dur / 2, t + dur / 2 + 0.05)
    return b


def partikel_jatuh(t0, t1, n=40, warna='#ffffff', r=(0.02, 0.05), kecepatan=0.8, seed=5, z=30, alpha=0.8):
    """Butiran jatuh perlahan (salju/debu) sepanjang t0..t1."""
    rnd = random.Random(seed)
    g = grup(0, 0, z, 'partikel')
    H = FILM.H + 1
    for i in range(n):
        p = lingkaran(rnd.uniform(*r), warna, rnd.uniform(-FILM.W / 2, FILM.W / 2), 0, z=0, parent=g, alpha=alpha)
        dur = H / (kecepatan * rnd.uniform(0.7, 1.3))
        start = t0 - rnd.uniform(0, dur)
        tt, y = start, rnd.uniform(-H / 2, H / 2)
        while tt < t1:
            y_end = -H / 2
            dt = (y - y_end) / (H / dur)
            kf(p, 'location', max(tt, 0), y - (max(tt, 0) - tt) * H / dur, 'LINEAR', index=1)
            kf(p, 'location', tt + dt, y_end, 'CONSTANT', index=1)
            tt += dt; y = H / 2
    tampil(g, t0, t1)
    return g

# ---------------------------------------------------------------- runtime (teks dinamis)
RUNTIME = r'''
import bpy, json
def _fmt(v, d):
    s = f"{abs(v):,.{d}f}".replace(',', '#').replace('.', ',').replace('#', '.')
    return ('-' if v < 0 else '') + s
def mk_runtime(scene, *a):
    f = scene.frame_current
    for o in scene.objects:
        if 'mk_count' in o:
            d = json.loads(o['mk_count'])
            u = min(1, max(0, (f - d['f0']) / max(1, d['f1'] - d['f0'])))
            u = 1 - (1 - u) ** 3
            o.data.body = d['pre'] + _fmt(d['v0'] + (d['v1'] - d['v0']) * u, d['d']) + d['suf']
        if 'mk_type' in o:
            d = json.loads(o['mk_type'])
            u = min(1, max(0, (f - d['f0']) / max(1, d['f1'] - d['f0'])))
            o.data.body = d['s'][:round(len(d['s']) * u)] or ' '
        if 'mk_follow_text' in o and o.parent:
            o.data.body = o.parent.data.body
for h in list(bpy.app.handlers.frame_change_pre):
    if getattr(h, '__name__', '') == 'mk_runtime':
        bpy.app.handlers.frame_change_pre.remove(h)
bpy.app.handlers.frame_change_pre.append(mk_runtime)
'''


def pasang_runtime():
    txt = bpy.data.texts.get('mk_runtime.py') or bpy.data.texts.new('mk_runtime.py')
    txt.clear(); txt.write(RUNTIME); txt.use_module = True
    exec(compile(RUNTIME, 'mk_runtime.py', 'exec'), {})

# ---------------------------------------------------------------- bake teks dinamis
def _fmt_frame(d, f):
    u = min(1, max(0, (f - d['f0']) / max(1, d['f1'] - d['f0'])))
    if 's' in d:  # ketik
        return d['s'][:round(len(d['s']) * u)] or ' '
    u = 1 - (1 - u) ** 3
    return d['pre'] + fmt_angka(d['v0'] + (d['v1'] - d['v0']) * u, d['d']) + d['suf']


def _own_action(o):
    ad = o.animation_data
    if ad and ad.action:
        slot = ad.action_slot
        ad.action = ad.action.copy()
        try:
            if ad.action_slot is None and slot is not None:
                ad.action_slot = ad.action.slots[0]
        except Exception:
            pass


def _set_visibility(o, hidden_at, f_start, f_end):
    """Tulis ulang kunci hide_render/hide_viewport o sesuai fungsi hidden_at(frame)."""
    _own_action(o)
    ad = o.animation_data
    if ad and ad.action:
        try:
            from bpy_extras import anim_utils
            fcs = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves
        except Exception:
            fcs = ad.action.fcurves
        for fc in [fc for fc in fcs if fc.data_path in ('hide_render', 'hide_viewport')]:
            fcs.remove(fc)
    prev = None
    for f in range(f_start, f_end + 1):
        h = hidden_at(f)
        if h != prev:
            for p in ('hide_render', 'hide_viewport'):
                setattr(o, p, h)
                o.keyframe_insert(p, frame=f)
            prev = h


def _hidden_fn(o):
    fc = next((fc for fc in _fcurves(o) if fc.data_path == 'hide_render'), None)
    if fc is None:
        v = o.hide_render
        return lambda f: v
    return lambda f: fc.evaluate(f) > 0.5


def bake_teks():
    """Ubah teks dinamis (hitung/ketik) menjadi salinan teks yang bergantian tampil, supaya
    scene.blend bisa dirender langsung di Blender tanpa skrip/handler apa pun."""
    sc = bpy.context.scene
    fs, fe = sc.frame_start, sc.frame_end
    for o in [o for o in sc.objects if 'mk_count' in o or 'mk_type' in o]:
        d = json.loads(o.get('mk_count') or o.get('mk_type'))
        segs = []
        for f in range(fs, fe + 1):
            s = _fmt_frame(d, f)
            if segs and segs[-1][2] == s:
                segs[-1][1] = f
            else:
                segs.append([f, f, s])
        trees = [list(_tree(o))]
        hid = [{id(n): _hidden_fn(n) for n in trees[0]}]
        base_fns = [_hidden_fn(n) for n in trees[0]]
        for _ in segs[1:]:
            copies = {}
            for n in trees[0]:
                c = n.copy(); c.data = n.data.copy()
                for k in ('mk_count', 'mk_type'):
                    if k in c:
                        del c[k]
                FILM.col.objects.link(c)
                if n is not o:
                    c.parent = copies[n.parent.name]
                copies[n.name] = c
            trees.append([copies[n.name] for n in trees[0]])
        for (a, b, s), tree in zip(segs, trees):
            for n, base in zip(tree, base_fns):
                if n.type == 'FONT':
                    n.data.body = s
                _set_visibility(n, (lambda f, base=base, a=a, b=b: base(f) or not (a <= f <= b)), fs, fe)
        for k in ('mk_count', 'mk_type'):
            if k in o:
                del o[k]
