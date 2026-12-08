"""Gaya dataviz ("grafik bercerita") untuk Blender: grafik data NYATA digambar tanda demi tanda di kertas krem oleh
pensil merah-biru 3D, dengan catatan tulisan tangan yang disematkan ke angka. Dipakai di adegan.py sebagai `dv`
(naskah: "gaya": "dataviz"). Spesifikasi gaya: references/gaya/dataviz.md.

Satuan meter, kertas di z=0, kamera melihat ke bawah (kamera 2D: x, y, tinggi). Ukuran grafik seperti kertas A4
(lebar plot ±0,2 m), jadi pensil berukuran nyata (17,5 cm).

Ringkas:
    G = dv.Grafik((x0, y0), lebar, tinggi, (xmin, xmax), (ymin, ymax))
    G.sumbu_x(t, [1970, 1990, 2010]); G.sumbu_y(t, [50, 60, 70], satuan='tahun')
    T = G.deret(data, waktu, warna_fn, nada_fn)   # SETIAP nilai: garis + titik berwarna bernada, pensil ikut
    G.titik(x, y, t, warna)              # satu tanda data: pop + riak + nada (sonifikasi)
    G.sel_kosong(2025, t, '2025')        # kolom putus-putus untuk nilai yang belum diketahui
    dv.judul('Judul', pos, t, sub='apa yang diukur|kode warna')
    dv.catatan('teks', pos, t, ke=G.p(x, y))   # tulisan tangan + garis penunjuk berakhir lingkaran terbuka
    dv.kamera(t, cx, cy, dv.tinggi_lebar(0.2))    # kamera 2D (0,2 m kertas memenuhi lebar bingkai)
    dv.kamera_muat(t, (xmin, ymin, xmax, ymax))   # jaga grafik dan label dalam zona baca
    dv.kamera_rendah(t, titik, arah)     # jurus Blender: menyapu kertas sepanjang deret, DOF nyata
"""
import bpy, math, os, random
import sinema as sn
import motionkit as mk

HERE = os.path.dirname(os.path.abspath(__file__))
TANGAN = os.path.join(HERE, '..', 'assets', 'fonts', 'tangan.ttf')

KERTAS = '#f6f1e6'    # krem sangat terang (dirender persis: view transform Standard, lihat setup_cahaya)
TINTA = '#2b2723'     # sumbu, garis deret
ABU = '#6e665c'       # angka tik, keterangan kecil
GRID = '#e0d7c6'      # kisi titik kertas
BANTU = '#ddd5c7'     # garis bantu horizontal
BIRU = '#2f5d8a'      # pensil biru: kenangan, catatan manusia
MERAH = '#a8283a'     # pensil merah: rekor, peringatan
# ramp divergen (keluarga RdBu) dari rendah ke tinggi: merah tua -> pucat (pusat) -> biru tua.
# Untuk data "panas = buruk" (suhu) pakai warna_nilai(..., balik=True).
RAMP = ['#7a0f1e', '#b2182b', '#d6604d', '#f4a582', '#fddbc7', '#f2eee8', '#d1e5f0', '#92c5de', '#4393c3',
        '#2166ac', '#123f73']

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


def warna_nilai(v, pusat, rentang, balik=False):
    """Warna dari ramp divergen yang berpusat pada nilai acuan yang bermakna (rata-rata periode acuan, atau 0
    untuk perubahan tahunan), simetris. Jujur: nilai dekat pusat tetap pucat. Ujung ramp (merah/biru tua)
    hanya untuk nilai di luar rentang."""
    u = max(-1.0, min(1.0, (v - pusat) / rentang))
    if balik:
        u = -u
    f = (u + 1) / 2 * (len(RAMP) - 1)
    i = min(int(f), len(RAMP) - 2); a = f - i
    c0, c1 = sn.hex2lin(RAMP[i]), sn.hex2lin(RAMP[i + 1])
    lin = [c0[k] * (1 - a) + c1[k] * a for k in range(3)]
    return '#' + ''.join(f'{round(sn._lin2srgb(x) * 255):02x}' for x in lin)


# ------------------------------------------------------------------ kertas
def bahan_kertas_dv(warna=KERTAS, grid=GRID, jarak=0.005, titik=0.00026):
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
    c2 = sn.hex2lin(warna); serat.inputs['Color2'].default_value = (c2[0] * 0.95, c2[1] * 0.94, c2[2] * 0.92, 1)
    fac = N.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = 0.45
    L.new(nz.outputs['Fac'], fac.inputs[0]); L.new(fac.outputs[0], serat.inputs['Fac'])
    dot = N.new('ShaderNodeMixRGB'); dot.blend_type = 'MIX'
    L.new(lt.outputs[0], dot.inputs['Fac']); L.new(serat.outputs[0], dot.inputs['Color1'])
    dot.inputs['Color2'].default_value = sn.hex2lin(grid)
    L.new(dot.outputs[0], bs.inputs['Base Color'])
    _KERTAS_M = m
    return m


def kertas(lebar=3.0, tinggi=3.0, pusat=(0.1, 0.12)):
    o = sn.kotak((lebar, tinggi, 0.002), (pusat[0], pusat[1], -0.002), bahan_kertas_dv(), nama='kertas')
    return o


# kertas = matahari * cos(kemiringan) + dunia ~= 1,0, sehingga warna hex kertas terender persis (Standard).
# Bayangan pensil = dunia / total ~= 45 %: pucat, pendek, tajam, tidak pernah menjadi noda abu-abu.
CAHAYA_MATAHARI, CAHAYA_DUNIA = 1.75, 0.45     # matahari: radiansi = E * albedo / pi


def setup_cahaya():
    """Matahari hampir tegak (bayangan pensil pendek dan tajam) + dunia terang (bayangan pucat). View transform
    Standard: warna kertas, tinta, dan ramp tampil persis seperti hex-nya (AgX membuat krem menjadi kuning
    kusam)."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    w = sc.world
    try:
        nt = w.node_tree; N = nt.nodes
        bg = N['Background']
        bg.inputs[0].default_value = (1, 1, 1, 1)
        bg.inputs[1].default_value = CAHAYA_DUNIA
        # yang TERLIHAT kamera (cakrawala pada kamera_rendah) = krem kertas, bukan abu-abu
        bg2 = N.new('ShaderNodeBackground')
        bg2.inputs[0].default_value = sn.hex2lin(KERTAS); bg2.inputs[1].default_value = 1.0
        lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
        out = [n for n in N if n.type == 'OUTPUT_WORLD'][0]
        nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
        nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(bg2.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
    except Exception as ex:
        print('[dataviz] dunia:', ex)
    ld = bpy.data.lights.new('matahari_dv', 'SUN'); ld.energy = CAHAYA_MATAHARI; ld.angle = math.radians(1.5)
    lo = bpy.data.objects.new('matahari_dv', ld); sc.collection.objects.link(lo)
    lo.rotation_euler = (math.radians(12), math.radians(-9), math.radians(-30))


# Zona aman Reels/Shorts: kapsi duduk di 21-34 % dari bawah (1/5 bawah tertutup UI aplikasi). Adegan ditata seolah
# konten mengisi 20-100 % tinggi bingkai; kamera() memetakannya ke 35-98,5 %: bingkai x SKALA_AMAN, pusat turun
# GESER_AMAN x tinggi bingkai asal.
SKALA_AMAN, GESER_AMAN = 1.25, 0.106


def kamera(t, cx, cy, tinggi, lens=50, f=64):
    """Kamera 2D di atas kertas: pusat (cx, cy), tinggi = jarak ke kertas. Tinggi bingkai yang terlihat
    = tinggi * 36 / lens (potret). f=64: seluruh kertas tajam (DOF hanya untuk kamera_rendah)."""
    cy -= GESER_AMAN * tinggi * 36 / lens
    tinggi *= SKALA_AMAN
    _kunci(t, (cx, cy, tinggi), (0.0, 0.0, 0.0), (cx, cy, 0.0), lens, f)


def kamera_muat(t, batas, *, area=None, lens=50, f=64):
    """Muat batas kertas (xmin, ymin, xmax, ymax) pada kamera tegak lurus.

    Area layar memakai urutan yang sama, dalam 0–1 dari kiri bawah.
    Isi batas dengan grafik, angka, dan legenda yang harus terbaca bersama.
    """
    x0, y0, x1, y1 = batas
    if not all(math.isfinite(v) for v in batas) or x0 >= x1 or y0 >= y1:
        raise ValueError("batas harus berupa persegi panjang positif di bidang kertas")
    cam = sn.FILM.cam.data
    if cam.type != 'PERSP' or cam.shift_x != 0 or cam.shift_y != 0:
        raise ValueError("kamera_muat memerlukan kamera perspektif tanpa lens shift")
    if not math.isfinite(lens) or lens <= 0:
        raise ValueError("lens harus positif")
    r = bpy.context.scene.render
    rasio = (r.resolution_x * r.pixel_aspect_x) / (r.resolution_y * r.pixel_aspect_y)
    if area is None:
        area = (0.08, 0.37, 0.85, 0.92) if rasio < 1 else (0.06, 0.16, 0.94, 0.92)
    kiri, bawah, kanan, atas = area
    if not (0 <= kiri < kanan <= 1 and 0 <= bawah < atas <= 1):
        raise ValueError("area harus berupa persegi panjang dalam koordinat layar 0–1")

    bingkai_h = max((x1 - x0) / ((kanan - kiri) * rasio), (y1 - y0) / (atas - bawah))
    bingkai_w = bingkai_h * rasio
    cx = (x0 + x1) / 2 - ((kiri + kanan) / 2 - 0.5) * bingkai_w
    cy = (y0 + y1) / 2 - ((bawah + atas) / 2 - 0.5) * bingkai_h

    fit = cam.sensor_fit
    horizontal = fit == 'HORIZONTAL' or (fit == 'AUTO' and rasio >= 1)
    sensor = cam.sensor_height if fit == 'VERTICAL' else cam.sensor_width
    tinggi = bingkai_h * (rasio if horizontal else 1) * lens / sensor
    _kunci(t, (cx, cy, tinggi), (0.0, 0.0, 0.0), (cx, cy, 0.0), lens, f)


def tinggi_untuk(tampak, lens=50):
    """Tinggi kamera agar `tampak` meter kertas (arah vertikal bingkai) terlihat."""
    return tampak * lens / 36


def _kunci(t, pos, rot, lihat, lens, f):
    """Kamera dataviz dikunci langsung (lokasi + rotasi), tanpa constraint track-to: kamera yang melihat lurus
    ke bawah tidak pernah terpelintir. Objek Fokus hanya untuk titik fokus DOF."""
    cam, fok = sn.FILM.cam, sn.FILM.fokus
    sn.kf(cam, 'location', t, pos)
    sn.kf(cam, 'rotation_euler', t, rot)
    sn.kf(fok, 'location', t, lihat)
    sn.kf(cam.data, 'lens', t, lens)
    sn.kf(cam.data.dof, 'aperture_fstop', t, f)


def kamera_rendah(t, lihat, arah=(1, 0.35), jarak=0.07, tinggi=0.02, f=5.6, lens=50):
    """Jurus Blender: kamera turun hampir menyapu kertas dan melihat sepanjang deret, dengan depth of field
    nyata (garis menjadi 'jalan' di lanskap kertas, pensil berdiri di kejauhan). lihat = titik fokus (dunia),
    arah = arah pandang di bidang kertas (bagian atas layar = arah itu). Kamera berputar dan menukik dari
    kamera 2D; kembali dengan dv.kamera."""
    d = math.hypot(*arah)
    ux, uy = arah[0] / d, arah[1] / d
    pos = (lihat[0] - ux * jarak, lihat[1] - uy * jarak, tinggi)
    rot = (math.atan2(jarak, tinggi), 0.0, math.atan2(-ux, uy))
    _kunci(t, pos, rot, (lihat[0], lihat[1], 0.0), lens, f)


def tinggi_lebar(lebar, lens=50, rasio=None):
    """Tinggi kamera agar `lebar` meter kertas memenuhi LEBAR bingkai (portrait: lebar = 9/16 tinggi)."""
    if rasio is None:
        r = bpy.context.scene.render
        rasio = r.resolution_x / r.resolution_y
    tampak = lebar / rasio if rasio < 1 else lebar
    return tinggi_untuk(tampak, lens)


def bingkai(tinggi, lens=50):
    """(lebar, tinggi) kertas yang terlihat pada tinggi kamera ini."""
    r = bpy.context.scene.render
    v = tinggi * 36 / lens
    rasio = r.resolution_x / r.resolution_y
    return (v * rasio, v) if rasio < 1 else (v, v / rasio)


# ------------------------------------------------------------------ teks
def _bbox(o):
    """Kotak batas dunia (x0, x1, y0, y1) sebuah objek beserta semua anaknya."""
    import mathutils
    bpy.context.view_layer.update()
    xs, ys = [], []
    for n in [o] + list(o.children_recursive):
        if n.type in ('FONT', 'MESH', 'CURVE'):
            for c in n.bound_box:
                v = n.matrix_world @ mathutils.Vector(c)
                xs.append(v.x); ys.append(v.y)
    return min(xs), max(xs), min(ys), max(ys)


_LEBAR = {}


def _lebar_teks(isi, ukuran, font):
    """Lebar teks (m) termasuk spasi di ujung, diukur lewat objek sementara."""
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


def teks_tangan(isi, pos, ukuran=0.0085, warna=BIRU, miring=-1.5, acak=1.0, z=Z_TEKS):
    """Tulisan tangan yang hidup: tiap huruf objek sendiri dengan putaran ±1,7°, garis dasar ±2,5 % dan
    ukuran ±3 % acak (tetap sama tiap build), seluruh baris sedikit miring. pos = kiri, tengah baris."""
    rng = random.Random(hash(isi) & 0xffff)
    g = sn.grup((pos[0], pos[1], z), rot=(0, 0, miring), nama='tangan')
    m = M(warna)
    for i, ch in enumerate(isi):
        if ch == ' ':
            continue
        x = _lebar_teks(isi[:i], ukuran, TANGAN)
        k = 1 + rng.uniform(-0.03, 0.03) * acak
        o = sn.teks3d(ch, (x, rng.uniform(-0.025, 0.025) * ukuran * acak, 0), ukuran * k, m, font=TANGAN,
                      rata='LEFT', rot=(0, 0, rng.uniform(-1.7, 1.7) * acak), parent=g, nama='huruf')
        o.visible_shadow = False
    return g


def coretan(jenis, pos, t, ukuran=0.006, warna=BIRU, dur=0.5):
    """Coretan kecil tangan di samping catatan: 'hati', 'ombak', 'bintang', 'panah' (ke kanan), 'centang',
    'silang'."""
    x, y = pos
    u = ukuran
    if jenis == 'hati':
        pts = []
        for k in range(41):
            a = 2 * math.pi * k / 40
            hx = 16 * math.sin(a) ** 3
            hy = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
            pts.append((x + hx / 34 * u, y + hy / 34 * u, Z_TINTA))
    elif jenis == 'ombak':
        pts = [(x + i / 36 * 2.6 * u, y + 0.28 * u * (1 if (i // 6) % 2 == 0 else -1) *
                abs(math.sin(i / 6 * math.pi)), Z_TINTA) for i in range(37)]
    elif jenis == 'bintang':
        pts = []
        for k in range(11):
            r = u * (0.5 if k % 2 == 0 else 0.22)
            a = math.pi / 2 + k * math.pi / 5
            pts.append((x + r * math.cos(a), y + r * math.sin(a), Z_TINTA))
    elif jenis == 'centang':
        pts = [(x, y, Z_TINTA), (x + 0.45 * u, y - 0.45 * u, Z_TINTA), (x + 1.3 * u, y + 0.7 * u, Z_TINTA)]
    elif jenis == 'silang':
        pts = [(x, y + 0.5 * u, Z_TINTA), (x + u, y - 0.5 * u, Z_TINTA), (x + 0.5 * u, y, Z_TINTA),
               (x + u, y + 0.5 * u, Z_TINTA), (x, y - 0.5 * u, Z_TINTA)]
    else:      # panah
        pts = [(x, y, Z_TINTA), (x + 1.6 * u, y, Z_TINTA), (x + 1.2 * u, y + 0.35 * u, Z_TINTA),
               (x + 1.6 * u, y, Z_TINTA), (x + 1.2 * u, y - 0.35 * u, Z_TINTA)]
    o = sn.garis(pts, 0.0004 * u / 0.006 + 0.0002, M(warna), nama='coretan')
    o.visible_shadow = False
    sn.gambar(o, t, dur, ease='SINE')
    if PENSIL is not None:
        for i in range(0, len(pts), 4):
            _pensil_kunci(t + dur * i / max(1, len(pts) - 1), (pts[i][0], pts[i][1], 0.0))
    return o


def teks(isi, pos, ukuran=0.006, warna=TINTA, font=None, rata='LEFT', t=None, dur=0.25, z=Z_TEKS):
    o = sn.teks3d(isi, (pos[0], pos[1], z), ukuran, M(warna), font=font or sn.MONO, rata=rata)
    o.visible_shadow = False
    if t is not None:
        sn.tumbuh(o, t, dur, _bunyi=False)
    return o


def judul(isi, pos, t, ukuran=0.016, t_akhir=None, sub=None, ukuran_sub=None, pensil=False):
    """Judul grafik di dunia: serif BESAR (±6 % tinggi bingkai pada gambaran utuh) di atas plot, dengan
    subjudul mono kecil abu di bawahnya (satuan dan cara membaca grafik). Judul 'dicetak' cepat, tanpa pensil."""
    o = teks(isi, pos, ukuran, TINTA, font=sn.SERIF_B if hasattr(sn, 'SERIF_B') else sn.SERIF)
    tulis_pada(o, t, min(0.9, len(isi) * 0.03), pensil=pensil, bunyi=False)
    sn.bunyi(t, 'desis', 0.25)
    hasil = [o]
    if sub:
        us = ukuran_sub or ukuran * 0.36
        for i, baris in enumerate(sub.split('|')):
            so = teks(baris, (pos[0] + 0.0003, pos[1] - ukuran * 0.78 - i * us * 1.45), us, ABU)
            tulis_pada(so, t + 0.35 + 0.15 * i, 0.6, pensil=False, bunyi=False)
            hasil.append(so)
    if t_akhir:
        for h in hasil:
            sn.susut(h, t_akhir, 0.3)
    return o


def tulis_pada(o, t, dur, pensil=True, goyang=True, bunyi=True):
    """'Menuliskan' teks (atau grup huruf) yang sudah ada dari kiri ke kanan: penutup berbahan kertas bergeser
    membuka. Pensil (bila ada) ikut menari di atas tinggi-x huruf."""
    x0, x1, y0, y1 = _bbox(o)
    m = 0.0012
    g = sn.grup((x1 + m, (y0 + y1) / 2, Z_TUTUP), nama='tutup')
    p = sn.kotak((x1 - x0 + 2 * m, y1 - y0 + 2 * m, 0.0003), (-(x1 - x0 + 2 * m) / 2, 0, 0), bahan_kertas_dv(),
                 parent=g, pusat_bawah=False, nama='tutup_kertas')
    p.visible_shadow = False
    mk.kf(g, 'scale', 0, (1, 1, 1), 'CONSTANT')
    mk.kf(g, 'scale', t, (1, 1, 1), 'LINEAR')
    mk.kf(g, 'scale', t + dur, (0.0001, 1, 1), 'LINEAR')
    if bunyi:
        sn.bunyi(t + 0.02, 'gores', 0.5 if dur > 0.5 else 0.3)
    if pensil and PENSIL is not None:
        n = max(2, int(dur / 0.07))
        rng = random.Random(int(t * 100))
        for i in range(n + 1):
            u = i / n
            z = 0.0 if not goyang else (0.0 if i % 2 else 0.0012)
            _pensil_kunci(t + dur * u, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * rng.uniform(0.2, 0.8), z))
        _pensil_kunci(t + dur + 0.15, (x1 + 0.004, y1 + 0.003, 0.004))
    return g


def catatan(isi, pos, t, ke=None, ukuran=0.0085, warna=BIRU, kecepatan=14, cincin=None, coret=None):
    """Catatan tulisan tangan disematkan ke angka. pos = awal teks (kiri, tengah baris). ke = titik data
    (dunia): garis penunjuk bergoyang dari teks ke tanda, berakhir lingkaran TERBUKA di sekelilingnya.
    Biru = kenangan/catatan manusia; merah = rekor/peringatan. coret = 'hati'/'ombak'/'bintang' di ujung teks.
    Kembalikan (teks, penunjuk)."""
    o = teks_tangan(isi, pos, ukuran, warna)
    dur = max(0.4, len(isi) / kecepatan)
    tulis_pada(o, t, dur)
    x0, x1, y0, y1 = _bbox(o)
    ym = (y0 + y1) / 2
    if coret:
        coretan(coret, (x1 + ukuran * 0.75, ym), t + dur + 0.02, ukuran * 0.8, warna, 0.35)
    gp = None
    if ke is not None:
        cincin = cincin or max(0.0026, ukuran * 0.42)
        dx = ukuran * 0.35
        a = (x1 + dx, ym) if ke[0] > x1 else (x0 - dx, ym) if ke[0] < x0 else \
            ((x0 + x1) / 2, (y0 - dx) if ke[1] < ym else (y1 + dx))
        gp = penunjuk(a, ke, t + dur + (0.4 if coret else 0.05), warna, cincin)
    return o, gp


def penunjuk(a, b, t, warna=BIRU, cincin=0.004, dur=0.5):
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
        w = math.sin(u * math.pi) * 0.12 * d * 0.25 + rng.uniform(-0.00015, 0.00015)
        pts.append((a[0] + (akhir[0] - a[0]) * u - uy * w, a[1] + (akhir[1] - a[1]) * u + ux * w, Z_TINTA))
    a0 = math.atan2(-uy, -ux)
    for i in range(1, 25):
        ang = a0 + 2 * math.pi * 0.83 * i / 24
        r = cincin * (1 + rng.uniform(-0.06, 0.06))
        pts.append((b[0] + r * math.cos(ang), b[1] + r * math.sin(ang), Z_TINTA))
    o = sn.garis(pts, 0.00045, M(warna), nama='penunjuk')
    o.visible_shadow = False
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

    def sumbu_x(self, t, ticks, dur=0.8, ukuran=0.0055, fmt=str, garis_bantu=False, tebal_tik=None):
        """Sumbu x tumbuh dari kiri ke kanan; label tik muncul saat garis melewatinya."""
        o = sn.garis([(self.x0, self.y0, Z_TINTA), (self.x0 + self.w, self.y0, Z_TINTA)], 0.0006, M(TINTA),
                     nama='sumbu_x')
        sn.gambar(o, t, dur, ease='SINE')
        sn.bunyi(t, 'desis', 0.35)
        for v in ticks:
            x, _, _ = self.p(v, self.yr[0])
            u = (x - self.x0) / self.w
            tk = sn.garis([(x, self.y0, Z_TINTA), (x, self.y0 - ukuran * 0.35, Z_TINTA)], 0.0005, M(TINTA),
                          nama='tik')
            sn.tumbuh(tk, t + dur * u, 0.15, _bunyi=False)
            tebal = tebal_tik and v in tebal_tik
            teks(fmt(v), (x, self.y0 - ukuran * 1.2), ukuran, TINTA if tebal else ABU, rata='CENTER',
                 t=t + dur * u)
            if garis_bantu:
                gb = sn.garis([(x, self.y0, Z_GRID), (x, self.y0 + self.h, Z_GRID)], 0.0003, M(BANTU))
                sn.gambar(gb, t + dur * u, 0.5)
        return o

    def sumbu_y(self, t, ticks, dur=0.8, ukuran=0.0055, satuan=None, fmt=str, garis_bantu=True, kanan=False,
                warna=None, label=None):
        """Sumbu y tumbuh dari bawah; garis bantu pucat ke kanan. Munculkan saat narasi pertama kali menyebut
        satuannya. kanan=True: sumbu kedua di sisi kanan plot (label tik di kanan, tanpa garis bantu), warna =
        warna label tik (samakan dengan deretnya). Kembalikan (sumbu, [label tik])."""
        X = self.x0 + self.w if kanan else self.x0
        o = sn.garis([(X, self.y0, Z_TINTA), (X, self.y0 + self.h, Z_TINTA)], 0.0006, M(TINTA), nama='sumbu_y')
        sn.gambar(o, t, dur, ease='SINE')
        lbl = []
        for v in ticks:
            _, y, _ = self.p(self.xr[0], v)
            u = (y - self.y0) / self.h
            lbl.append(teks(fmt(v), (X + ukuran * 0.6 * (1 if kanan else -1), y), ukuran, warna or ABU,
                            rata='LEFT' if kanan else 'RIGHT', t=t + dur * u))
            if garis_bantu and not kanan and abs(y - self.y0) > 1e-6:
                gb = sn.garis([(self.x0, y, Z_GRID), (self.x0 + self.w, y, Z_GRID)], 0.0003, M(BANTU))
                sn.gambar(gb, t + dur * u, 0.6, ease='SINE')
        if satuan:
            teks(satuan, (X + ukuran * 0.6 * (-1 if not kanan else 1), self.y0 + self.h + ukuran * 1.4),
                 ukuran * 0.95, warna or ABU, rata='RIGHT' if kanan else 'LEFT', t=t + dur)
        o['label'] = len(lbl)
        self._label_y = lbl
        return o

    def garis_data(self, data, waktu, warna=TINTA, tebal=0.0007, pensil=True):
        """Garis deret waktu yang tergambar tepat melewati setiap titik pada waktunya (waktu[i] untuk data[i]).
        Pensil menempel di ujung garis."""
        pts = [self.p(x, y, Z_TINTA) for x, y in data]
        o = sn.garis(pts, tebal, M(warna), nama='garis_data')
        o.visible_shadow = False
        o.data.bevel_factor_mapping_end = 'RESOLUTION'
        n = len(pts) - 1
        mk.kf(o.data, 'bevel_factor_end', 0, 0.0, 'CONSTANT')
        for i, tw in enumerate(waktu):
            mk.kf(o.data, 'bevel_factor_end', tw, i / n, 'LINEAR')
        if pensil and PENSIL is not None:
            for (x, y, _), tw in zip(pts, waktu):
                _pensil_kunci(tw, (x, y, 0.0))
        return o

    def titik(self, x, y, t, warna=TINTA, r=0.0013, riak=True, nada=None, cincin=True, keras=0.45,
              pensil=True, z=Z_TANDA):
        """Tanda data: piringan berwarna dengan cincin tinta tipis (nilai pucat tetap terlihat di krem),
        mendarat dengan pop kecil (×1,5) + riak. nada = semiton untuk sonifikasi (lihat nada_dari)."""
        X, Y, _ = self.p(x, y)
        g = sn.grup((X, Y, z), nama='tanda')
        sn.cakram(r, (0, 0, 0), M(warna), parent=g, n=28)
        if cincin:
            ring = [(r * math.cos(a), r * math.sin(a), 0.00005) for a in
                    (2 * math.pi * k / 28 for k in range(29))]
            sn.garis(ring, max(0.00022, r * 0.2), M(TINTA), parent=g, nama='cincin')
        for c in g.children:
            c.visible_shadow = False
        if t > 0.01:
            mk.kf(g, 'scale', 0, (0, 0, 0), 'CONSTANT')
            mk.kf(g, 'scale', t - 0.001, (0, 0, 0), 'QUAD', 'EASE_OUT')
            mk.kf(g, 'scale', t + 0.08, (1.5, 1.5, 1), 'SINE', 'EASE_IN_OUT')
            mk.kf(g, 'scale', t + 0.25, (1, 1, 1), 'SINE', 'EASE_IN_OUT')
        if riak:
            rk = sn.garis([(1.6 * r * math.cos(a), 1.6 * r * math.sin(a), 0) for a in
                           (2 * math.pi * k / 32 for k in range(33))], max(0.0002, r * 0.15), sn.bahan(TINTA, 0.95),
                          pos=(X, Y, Z_TANDA), nama='riak')
            rk.visible_shadow = False
            sn.tumbuh(rk, t, 0.05, _bunyi=False)
            mk.kf(rk, 'scale', t + 0.45, (2.4, 2.4, 0.08), 'QUAD', 'EASE_OUT')
            sn.pudar(rk, t + 0.05, 0.4, ke=0.0)
        if keras > 0:
            if nada is not None:
                sn.bunyi(t, f'plonk@{nada:.0f}', keras)
            else:
                sn.bunyi(t, 'tik', keras)
        if pensil and PENSIL is not None:
            _pensil_kunci(t - 0.12, (X, Y, 0.003))
            _pensil_kunci(t, (X, Y, 0.0))
            _pensil_kunci(t + 0.08, (X, Y, 0.001))
        return g

    def deret(self, data, waktu, warna, nada=None, r=0.0013, keras=0.22, penting=(), tebal=0.0007):
        """SELURUH deret: garis tinta tergambar tepat melewati setiap titik pada waktunya, dan SETIAP nilai
        mendarat sebagai tanda berwarna bernada (satu titik per tahun). warna/nada: fungsi (x, y) -> nilai.
        penting = x yang diberi riak dan nada lebih keras. Ritme mengikuti `waktu`: makin rapat makin cepat.
        Kembalikan {x: tanda}."""
        self.garis_data(data, waktu, tebal=tebal, pensil=True)
        hasil = {}
        for (x, y), tw in zip(data, waktu):
            pen = x in penting
            hasil[x] = self.titik(x, y, tw, warna(x, y), r=r * (1.15 if pen else 1), riak=pen,
                                  nada=nada(x, y) if nada else None, keras=0.45 if pen else keras, pensil=False)
        return hasil

    def sel_kosong(self, x, t, label=None, lebar=None, warna=BIRU, dur=0.9):
        """Jurus "sel kosong berikutnya": kolom putus-putus untuk nilai yang BELUM diketahui, dengan label
        tahun di bawahnya. Kembalikan (kolom, label)."""
        lebar = lebar or self.w / (self.xr[1] - self.xr[0]) * 1.4
        X, _, _ = self.p(x, self.yr[0])
        a, b = self.y0 + 0.0015, self.y0 + self.h
        pts = [(X - lebar / 2, a, Z_TINTA), (X - lebar / 2, b, Z_TINTA), (X + lebar / 2, b, Z_TINTA),
               (X + lebar / 2, a, Z_TINTA), (X - lebar / 2, a, Z_TINTA)]
        kol = sn.garis_putus(pts, 0.0004, M(warna), panjang=0.0018, jarak=0.0014)
        for c in kol.children:
            c.visible_shadow = False
        sn.gambar(kol, t, dur, ease='SINE')
        lb = None
        if label:
            lb = teks(label, (X, self.y0 - 0.0055 * 1.2), 0.0055, TINTA, rata='CENTER', t=t + dur * 0.8)
        if PENSIL is not None:
            for i, p in enumerate(pts):
                _pensil_kunci(t + dur * i / 4, (p[0], p[1], 0.0))
        return kol, lb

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
def pensil(warna_ujung=BIRU, skala=0.62, *, sudut=68):
    """Pensil merah-biru nyata (heksagonal, kayu diserut, ujung grafit berwarna). Titik asal = ujung, badan
    condong ke kanan. Sudut yang lebih dekat ke 90 derajat membuat badan lebih mendatar di kamera atas.
    Cek lintasan badan dan bayangan terhadap kapsi pada gambar akhir."""
    global PENSIL
    g = sn.grup((0.5, -0.5, 0.05), rot=(72, 0, sudut), nama='pensil')
    g.scale = (skala, skala, skala)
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
