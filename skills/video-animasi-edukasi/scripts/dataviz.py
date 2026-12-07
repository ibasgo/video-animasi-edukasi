"""Gaya dataviz ("grafik bercerita") untuk Blender: grafik data NYATA digambar tanda demi tanda di kertas krem oleh
pensil merah-biru 3D, dengan catatan tulisan tangan yang disematkan ke angka. Dipakai di adegan.py sebagai `dv`
(naskah: "gaya": "dataviz"). Spesifikasi gaya: references/gaya/dataviz.md.

Satuan meter, kertas di z=0, kamera melihat ke bawah (kamera 2D: x, y, tinggi). Ukuran grafik seperti kertas A4
(lebar plot ±0,2 m), jadi pensil berukuran nyata (17,5 cm).

Ringkas:
    G = dv.Grafik((x0, y0), lebar, tinggi, (xmin, xmax), (ymin, ymax))
    G.sumbu_x(t, [1970, 1990, 2010]); G.sumbu_y(t, [50, 60, 70], satuan='tahun')
    G.garis_data(data, waktu)            # data [(x, y)], waktu [t per titik]: pensil ikut menggambar
    G.titik(x, y, t, warna)              # tanda data: pop + riak + nada (sonifikasi)
    dv.catatan('teks', pos, t, ke=G.p(x, y))   # tulisan tangan + garis penunjuk berakhir lingkaran terbuka
    dv.kamera(t, cx, cy, tinggi)         # kamera 2D
"""
import bpy, math, os, random
import sinema as sn
import motionkit as mk

HERE = os.path.dirname(os.path.abspath(__file__))
TANGAN = os.path.join(HERE, '..', 'assets', 'fonts', 'tangan.ttf')

KERTAS = '#f1e8d6'
TINTA = '#2b2620'
GRID = '#cbbda6'
BIRU = '#2c5a9c'      # pensil biru: kenangan, catatan manusia
MERAH = '#bf3a2b'     # pensil merah: rekor, peringatan
# ramp divergen (keluarga RdBu), dari rendah (merah) ke tinggi (biru)
RAMP = ['#b2182b', '#d6604d', '#f4a582', '#e9dccb', '#92c5de', '#4393c3', '#2166ac']

# lapisan z (m) di atas kertas: tidak ada dua permukaan sejajar berimpit (kedip)
Z_GRID, Z_TINTA, Z_TANDA, Z_TEKS, Z_TUTUP = 0.0002, 0.0005, 0.0008, 0.0010, 0.0014

_M = {}
PENSIL = None
_KERTAS_M = None
_PENSIL_KEY = []


def M(warna, kasar=0.95):
    if warna not in _M:
        _M[warna] = sn.bahan(warna, kasar)
    return _M[warna]


def warna_nilai(v, pusat, rentang):
    """Warna dari ramp divergen yang berpusat pada nilai acuan (mis. rata-rata periode acuan), simetris.
    Jujur: nilai dekat pusat tetap pucat."""
    u = max(-1.0, min(1.0, (v - pusat) / rentang))
    f = (u + 1) / 2 * (len(RAMP) - 1)
    i = min(int(f), len(RAMP) - 2); a = f - i
    c0, c1 = sn.hex2lin(RAMP[i]), sn.hex2lin(RAMP[i + 1])
    lin = [c0[k] * (1 - a) + c1[k] * a for k in range(3)]
    return '#' + ''.join(f'{round(sn._lin2srgb(x) * 255):02x}' for x in lin)


# ------------------------------------------------------------------ kertas
def bahan_kertas_dv(warna=KERTAS, grid=GRID, jarak=0.01, titik=0.00045):
    """Kertas krem: serat halus + kisi titik samar, keduanya menempel di DUNIA (posisi), jadi penutup tulisan
    tangan yang memakai bahan ini menyatu sempurna dengan kertas di bawahnya."""
    global _KERTAS_M
    if _KERTAS_M is not None:
        return _KERTAS_M
    m = bpy.data.materials.new('kertas_dv')
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = 1.0
    geo = N.new('ShaderNodeNewGeometry')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 6
    L.new(geo.outputs['Position'], nz.inputs['Vector'])
    # kisi titik: |fract(p/jarak) - 0.5| di bidang xy
    sk = N.new('ShaderNodeVectorMath'); sk.operation = 'MULTIPLY'
    sk.inputs[1].default_value = (1 / jarak, 1 / jarak, 0)
    L.new(geo.outputs['Position'], sk.inputs[0])
    fr = N.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'; L.new(sk.outputs[0], fr.inputs[0])
    sb = N.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (0.5, 0.5, 0)
    L.new(fr.outputs[0], sb.inputs[0])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(sb.outputs[0], ln.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = titik / jarak
    L.new(ln.outputs['Value'], lt.inputs[0])
    serat = N.new('ShaderNodeMixRGB'); serat.blend_type = 'MIX'
    serat.inputs['Color1'].default_value = sn.hex2lin(warna)
    c2 = sn.hex2lin(warna); serat.inputs['Color2'].default_value = (c2[0] * 0.93, c2[1] * 0.92, c2[2] * 0.9, 1)
    fac = N.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = 0.6
    L.new(nz.outputs['Fac'], fac.inputs[0]); L.new(fac.outputs[0], serat.inputs['Fac'])
    dot = N.new('ShaderNodeMixRGB'); dot.blend_type = 'MIX'
    L.new(lt.outputs[0], dot.inputs['Fac']); L.new(serat.outputs[0], dot.inputs['Color1'])
    dot.inputs['Color2'].default_value = sn.hex2lin(grid)
    L.new(dot.outputs[0], bs.inputs['Base Color'])
    _KERTAS_M = m
    return m


def kertas(lebar=1.0, tinggi=1.6, pusat=(0.1, 0.12)):
    o = sn.kotak((lebar, tinggi, 0.002), (pusat[0], pusat[1], -0.002), bahan_kertas_dv(), nama='kertas')
    return o


def setup_cahaya():
    """Satu matahari lembut dari kiri atas (bayangan pensil jatuh ke kanan bawah) + isi lembut."""
    ld = bpy.data.lights.new('matahari_dv', 'SUN'); ld.energy = 3.2; ld.angle = math.radians(4)
    lo = bpy.data.objects.new('matahari_dv', ld); bpy.context.scene.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(38), math.radians(-24), math.radians(-30))


def kamera(t, cx, cy, tinggi, lens=50):
    """Kamera 2D di atas kertas: pusat (cx, cy), tinggi = jarak ke kertas. Tinggi bingkai yang terlihat
    = tinggi * 36 / lens (potret)."""
    sn.kamera(t, (cx, cy - 0.03 * tinggi, tinggi), (cx, cy, 0), lens=lens)


def tinggi_untuk(tampak, lens=50):
    """Tinggi kamera agar `tampak` meter kertas (arah vertikal bingkai) terlihat."""
    return tampak * lens / 36


# ------------------------------------------------------------------ teks
def teks(isi, pos, ukuran=0.006, warna=TINTA, font=None, rata='LEFT', t=None, dur=0.25, z=Z_TEKS):
    o = sn.teks3d(isi, (pos[0], pos[1], z), ukuran, M(warna), font=font or sn.MONO, rata=rata)
    o.visible_shadow = False
    if t is not None:
        sn.tumbuh(o, t, dur, _bunyi=False)
    return o


def judul(isi, pos, t, ukuran=0.012, t_akhir=None):
    """Judul grafik di dunia (serif), di atas plot."""
    o = teks(isi, pos, ukuran, TINTA, font=sn.SERIF)
    tulis_pada(o, t, len(isi) * 0.035)
    if t_akhir:
        sn.susut(o, t_akhir, 0.3)
    return o


def tulis_pada(o, t, dur, pensil=True, goyang=True):
    """'Menuliskan' teks yang sudah ada dari kiri ke kanan: penutup berbahan kertas bergeser membuka.
    Pensil (bila ada) ikut menari di atas tinggi-x huruf."""
    bpy.context.view_layer.update()
    bb = [o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
    y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
    m = 0.002
    g = sn.grup((x1 + m, (y0 + y1) / 2, Z_TUTUP), nama='tutup')
    p = sn.kotak((x1 - x0 + 2 * m, y1 - y0 + 2 * m, 0.0003), (-(x1 - x0 + 2 * m) / 2, 0, 0), bahan_kertas_dv(),
                 parent=g, pusat_bawah=False, nama='tutup_kertas')
    p.visible_shadow = False
    mk.kf(g, 'scale', 0, (1, 1, 1), 'CONSTANT')
    mk.kf(g, 'scale', t, (1, 1, 1), 'LINEAR')
    mk.kf(g, 'scale', t + dur, (0.0001, 1, 1), 'LINEAR')
    sn.bunyi(t + 0.02, 'gores', 0.5 if dur > 0.5 else 0.3)
    if pensil and PENSIL is not None:
        n = max(2, int(dur / 0.07))
        rng = random.Random(int(t * 100))
        for i in range(n + 1):
            u = i / n
            z = 0.0 if not goyang else (0.0 if i % 2 else 0.0016)
            _pensil_kunci(t + dur * u, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * rng.uniform(0.2, 0.8), z))
        _pensil_kunci(t + dur + 0.15, (x1 + 0.006, y1 + 0.004, 0.006))
    return g


def catatan(isi, pos, t, ke=None, ukuran=0.0075, warna=BIRU, kecepatan=16, cincin=0.006):
    """Catatan tulisan tangan disematkan ke angka. pos = awal teks (kiri, tengah baris). ke = titik data
    (dunia): garis penunjuk bergoyang dari teks ke tanda, berakhir lingkaran TERBUKA di sekelilingnya.
    Biru = kenangan/catatan manusia; merah = rekor/peringatan. Kembalikan (teks, penunjuk)."""
    o = teks(isi, pos, ukuran, warna, font=TANGAN)
    dur = max(0.4, len(isi) / kecepatan)
    tulis_pada(o, t, dur)
    gp = None
    if ke is not None:
        bpy.context.view_layer.update()
        bb = [o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
        x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
        ym = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
        a = (x1 + 0.003, ym) if ke[0] > x1 else (x0 - 0.003, ym) if ke[0] < x0 else \
            ((x0 + x1) / 2, ym + (-0.007 if ke[1] < ym else 0.007))
        gp = penunjuk(a, ke, t + dur + 0.05, warna, cincin)
    return o, gp


def penunjuk(a, b, t, warna=BIRU, cincin=0.006, dur=0.55):
    """Garis bergoyang dari a ke dekat b, lalu lingkaran tak tertutup (±300°) di sekitar b."""
    rng = random.Random(int(t * 1000))
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    akhir = (b[0] - ux * cincin, b[1] - uy * cincin)
    pts = []
    n = 14
    for i in range(n + 1):
        u = i / n
        w = math.sin(u * math.pi) * 0.12 * d * 0.25 + rng.uniform(-0.0004, 0.0004)
        pts.append((a[0] + (akhir[0] - a[0]) * u - uy * w, a[1] + (akhir[1] - a[1]) * u + ux * w, Z_TINTA))
    a0 = math.atan2(-uy, -ux)
    for i in range(1, 25):
        ang = a0 + 2 * math.pi * 0.83 * i / 24
        r = cincin * (1 + rng.uniform(-0.06, 0.06))
        pts.append((b[0] + r * math.cos(ang), b[1] + r * math.sin(ang), Z_TINTA))
    o = sn.garis(pts, 0.0007, M(warna), nama='penunjuk')
    o.data.bevel_factor_mapping_end = 'SPLINE'
    sn.gambar(o, t, dur, ease='SINE')
    if PENSIL is not None:
        for i in range(0, len(pts), 3):
            _pensil_kunci(t + dur * i / (len(pts) - 1), (pts[i][0], pts[i][1], 0.0))
    return o


# ------------------------------------------------------------------ grafik
class Grafik:
    """Kotak plot tetap di dunia. p(x, y) mengubah nilai data ke posisi dunia."""

    def __init__(self, asal, lebar, tinggi, xr, yr):
        self.x0, self.y0 = asal
        self.w, self.h = lebar, tinggi
        self.xr, self.yr = xr, yr

    def p(self, x, y, z=Z_TANDA):
        return (self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w,
                self.y0 + (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h, z)

    def sumbu_x(self, t, ticks, dur=0.8, ukuran=0.0055, fmt=str, garis_bantu=False):
        """Sumbu x tumbuh dari kiri ke kanan; label tik muncul saat garis melewatinya."""
        o = sn.garis([(self.x0, self.y0, Z_TINTA), (self.x0 + self.w, self.y0, Z_TINTA)], 0.0008, M(TINTA),
                     nama='sumbu_x')
        sn.gambar(o, t, dur, ease='SINE')
        sn.bunyi(t, 'desis', 0.35)
        for v in ticks:
            x, _, _ = self.p(v, self.yr[0])
            u = (x - self.x0) / self.w
            tk = sn.garis([(x, self.y0, Z_TINTA), (x, self.y0 - 0.002, Z_TINTA)], 0.0006, M(TINTA), nama='tik')
            sn.tumbuh(tk, t + dur * u, 0.15, _bunyi=False)
            teks(fmt(v), (x, self.y0 - 0.0065), ukuran, TINTA, rata='CENTER', t=t + dur * u)
            if garis_bantu:
                gb = sn.garis([(x, self.y0, Z_GRID), (x, self.y0 + self.h, Z_GRID)], 0.0003, M(GRID))
                sn.gambar(gb, t + dur * u, 0.5)
        return o

    def sumbu_y(self, t, ticks, dur=0.8, ukuran=0.0055, satuan=None, fmt=str, garis_bantu=True):
        """Sumbu y tumbuh dari bawah; garis bantu pucat ke kanan. Munculkan saat narasi pertama kali menyebut
        satuannya."""
        o = sn.garis([(self.x0, self.y0, Z_TINTA), (self.x0, self.y0 + self.h, Z_TINTA)], 0.0008, M(TINTA),
                     nama='sumbu_y')
        sn.gambar(o, t, dur, ease='SINE')
        for v in ticks:
            _, y, _ = self.p(self.xr[0], v)
            u = (y - self.y0) / self.h
            teks(fmt(v), (self.x0 - 0.003, y), ukuran, TINTA, rata='RIGHT', t=t + dur * u)
            if garis_bantu:
                gb = sn.garis([(self.x0, y, Z_GRID), (self.x0 + self.w, y, Z_GRID)], 0.0003, M(GRID))
                sn.gambar(gb, t + dur * u, 0.6, ease='SINE')
        if satuan:
            teks(satuan, (self.x0 - 0.003, self.y0 + self.h + 0.008), ukuran * 0.95, TINTA, rata='LEFT',
                 t=t + dur)
        return o

    def garis_data(self, data, waktu, warna=TINTA, tebal=0.0009, pensil=True):
        """Garis deret waktu yang tergambar tepat melewati setiap titik pada waktunya (waktu[i] untuk data[i]).
        Pensil menempel di ujung garis."""
        pts = [self.p(x, y, Z_TINTA) for x, y in data]
        o = sn.garis(pts, tebal, M(warna), nama='garis_data')
        o.data.bevel_factor_mapping_end = 'RESOLUTION'
        n = len(pts) - 1
        mk.kf(o.data, 'bevel_factor_end', 0, 0.0, 'CONSTANT')
        for i, tw in enumerate(waktu):
            mk.kf(o.data, 'bevel_factor_end', tw, i / n, 'LINEAR')
        if pensil and PENSIL is not None:
            for (x, y, _), tw in zip(pts, waktu):
                _pensil_kunci(tw, (x, y, 0.0))
        return o

    def titik(self, x, y, t, warna=TINTA, r=0.0022, riak=True, nada=None, cincin=True):
        """Tanda data: piringan berwarna dengan cincin tinta tipis (nilai pucat tetap terlihat di krem),
        muncul dengan pop kecil + riak. nada = semiton untuk sonifikasi (lihat nada_dari)."""
        X, Y, _ = self.p(x, y)
        g = sn.grup((X, Y, Z_TANDA), nama='tanda')
        sn.cakram(r, (0, 0, 0), M(warna), parent=g, n=32)
        if cincin:
            ring = [(r * math.cos(a), r * math.sin(a), 0.00005) for a in
                    (2 * math.pi * k / 32 for k in range(33))]
            sn.garis(ring, 0.00045, M(TINTA), parent=g, nama='cincin')
        for c in g.children:
            c.visible_shadow = False
        sn.tumbuh(g, t, 0.22, _bunyi=False)
        if riak:
            rk = sn.garis([(1.6 * r * math.cos(a), 1.6 * r * math.sin(a), 0) for a in
                           (2 * math.pi * k / 32 for k in range(33))], 0.0003, sn.bahan(TINTA, 0.95),
                          pos=(X, Y, Z_TANDA), nama='riak')
            rk.visible_shadow = False
            sn.tumbuh(rk, t, 0.05, _bunyi=False)
            mk.kf(rk, 'scale', t + 0.45, (2.4, 2.4, 0.08), 'QUAD', 'EASE_OUT')
            sn.pudar(rk, t + 0.05, 0.4, ke=0.0)
        if nada is not None:
            sn.bunyi(t, f'plonk@{nada:.0f}', 0.45)
        else:
            sn.bunyi(t, 'tik', 0.4)
        if PENSIL is not None:
            _pensil_kunci(t - 0.14, (X, Y, 0.006))
            _pensil_kunci(t, (X, Y, 0.0))
            _pensil_kunci(t + 0.1, (X, Y, 0.0015))
        return g

    def batang(self, x, y, t, lebar=None, warna=TINTA, dur=0.45):
        """Batang dari garis dasar ke nilai y, tumbuh ke atas."""
        lebar = lebar or self.w * 0.06
        X, Y0, _ = self.p(x, self.yr[0]); _, Y1, _ = self.p(x, y)
        g = sn.grup((X, Y0, Z_TANDA), nama='batang')
        b = sn.kotak((lebar, Y1 - Y0, 0.0002), (0, (Y1 - Y0) / 2, 0), M(warna), parent=g, pusat_bawah=False)
        b.visible_shadow = False
        sn.tumbuh(g, t, dur, sumbu='y', ease='CUBIC', _bunyi=False)
        sn.bunyi(t, 'tik', 0.4)
        return g


def nada_dari(v, rentang, oktaf=2):
    """Nilai → semiton pada tangga pentatonik (rendah = nada rendah). Tren terdengar sebelum terbaca."""
    u = max(0.0, min(1.0, (v - rentang[0]) / (rentang[1] - rentang[0])))
    langkah = [0, 2, 4, 7, 9]
    k = int(round(u * (len(langkah) * oktaf)))
    return -12 + 12 * (k // len(langkah)) + langkah[k % len(langkah)]


# ------------------------------------------------------------------ pensil merah-biru
def pensil(warna_ujung=BIRU):
    """Pensil merah-biru nyata (heksagonal, kayu diserut, ujung grafit berwarna). Titik asal = ujung, badan
    condong ke kanan bawah. Hanya ujungnya yang masuk bingkai; bayangannya menjauh saat pensil terangkat."""
    global PENSIL
    g = sn.grup((0.5, -0.5, 0.05), rot=(74, 0, 32), nama='pensil')
    ujung = sn.bahan(warna_ujung, 0.6)
    ujung.name = 'pensil_ujung'
    kayu = sn.bahan('#d9b38a', 0.8)
    sn.silinder(0.00005, 0.003, (0, 0, 0), ujung, n=12, parent=g, r2=0.0011)     # grafit (r bawah, r2 atas)
    sn.silinder(0.0011, 0.013, (0, 0, 0.003), kayu, n=6, parent=g, r2=0.0037)     # kayu diserut
    badan_dekat = sn.bahan(warna_ujung, 0.45); badan_dekat.name = 'pensil_badan'
    sn.silinder(0.0037, 0.08, (0, 0, 0.016), badan_dekat, n=6, parent=g)
    sn.silinder(0.0037, 0.05, (0, 0, 0.096), sn.bahan(MERAH if warna_ujung == BIRU else BIRU, 0.45), n=6, parent=g)
    PENSIL = g
    return g


def _pensil_kunci(t, pos):
    _PENSIL_KEY.append((t, pos))


def pensil_keluar(t, ke=(0.45, -0.35, 0.05)):
    """Pensil pergi: menyerahkan cerita ke penonton."""
    _pensil_kunci(t, ke)


def pensil_ganti(t, warna):
    """Ganti mata pensil (biru ↔ merah) pada t: tanda pergantian makna (kenangan → peringatan)."""
    for nm in ('pensil_ujung', 'pensil_badan'):
        m = bpy.data.materials.get(nm)
        if m is None:
            continue
        bs = m.node_tree.nodes.get('Principled BSDF')
        inp = bs.inputs['Base Color']
        mk.kf(inp, 'default_value', t - 0.05, tuple(inp.default_value), 'CONSTANT')
        inp.default_value = sn.hex2lin(warna)
        mk.kf(inp, 'default_value', t, sn.hex2lin(warna), 'CONSTANT')
    sn.bunyi(t, 'tik', 0.6)


def selesai():
    """Panggil di akhir adegan: tulis semua kunci pensil (urut waktu, yang berdekatan < 1 frame dibuang)."""
    if PENSIL is None or not _PENSIL_KEY:
        return
    fps = bpy.context.scene.render.fps
    keys = sorted(_PENSIL_KEY, key=lambda k: k[0])
    hasil, f_akhir = [], -99
    for t, p in keys:
        f = round(t * fps)
        if f <= f_akhir:
            continue
        hasil.append((t, p)); f_akhir = f
    for t, p in hasil:
        mk.kf(PENSIL, 'location', t, p, 'SINE', 'EASE_IN_OUT')
    print(f'[dataviz] pensil: {len(hasil)} kunci gerak')
