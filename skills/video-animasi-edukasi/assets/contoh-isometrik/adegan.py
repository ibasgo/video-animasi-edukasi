# Kok masker N95 bisa menyaring virus? — gaya isometrik teknis (portrait 9:16)
# Set 1 (asal): masker melayang. Set 2 (x = 30): dunia mikro serat filter (×200).
import bmesh, mathutils
R = random.Random(5)
S = {k: film.shot(k) for k in film.order}
rad = math.radians
M = (30.0, 0.0, 0.0)            # pusat dunia mikro

sn.tata_cahaya_studio(kunci=3.5)
sn.tata_cahaya_studio(pusat=M, kunci=3.0)


# ---------------------------------------------------------------- masker (lapisan kubah)
def kubah(nama, w=1.6, h=1.15, cembung=0.38, dy=0.0, tebal=0.025, warna='#f2f4f5', kasar=0.9, n=28):
    bm = bmesh.new()
    vs = {}
    for i in range(n + 1):
        for j in range(n + 1):
            u, v = i / n * 2 - 1, j / n * 2 - 1
            # bentuk mangkuk elips; sudut dibulatkan
            if u * u + v * v > 1.0:
                k = 1 / math.sqrt(u * u + v * v); u, v = u * k, v * k
            x, z = u * w / 2, v * h / 2
            y = -cembung * max(0.0, 1 - u * u - v * v) ** 0.8 + dy
            vs[i, j] = bm.verts.new((x, y, z))
    for i in range(n):
        for j in range(n):
            try:
                bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(sn.bahan(warna, kasar))
    o = sn._link(bpy.data.objects.new(nama, me))
    so = o.modifiers.new('tebal', 'SOLIDIFY'); so.thickness = tebal; so.offset = 0
    return o


masker = sn.grup((0, 0, 0), nama='masker')
luar = kubah('lapis_luar', dy=-0.03, cembung=0.33, warna='#f4f2ee'); luar.parent = masker
filt = kubah('lapis_filter', dy=0.0, cembung=0.33, warna='#8fc1e6', kasar=0.7); filt.parent = masker
dalam = kubah('lapis_dalam', dy=0.03, cembung=0.33, warna='#efe3c8'); dalam.parent = masker
for o_, dy_ in ((luar, -0.03), (filt, 0.0), (dalam, 0.03)):
    pts = [(0.8 * math.cos(a), dy_, 0.575 * math.sin(a)) for a in [k / 48 * 2 * math.pi for k in range(49)]]
    sn.garis(pts, 0.045, sn.bahan('#dcdad4' if o_ is not filt else '#6fa6d3', 0.8), parent=o_, datar=False, nama='tepi')
klip = sn.kotak((0.45, 0.03, 0.025), (0, -0.05, 0.52), sn.bahan('#c9ced6', 0.25, logam=1.0), bevel=0.008,
                parent=masker, nama='klip_hidung')
tali = sn.grup((0, 0, 0), parent=masker, nama='tali')
for z in (0.32, -0.3):
    pts = [(0.82 * math.cos(a), 0.35 + 0.75 * math.sin(a), z) for a in [rad(d) for d in range(-10, 191, 10)]]
    t_ = sn.garis(pts, 0.035, sn.bahan('#3d7fd1', 0.6), parent=tali, datar=False, nama='tali_karet')
# jahitan tepi (titik-titik kecil di keliling)
for k in range(40):
    a = k / 40 * 2 * math.pi
    sn.bola(0.008, (0.8 * math.cos(a) * 0.985, -0.045, 0.575 * math.sin(a) * 0.985), sn.bahan('#b8c2cc', 0.6), parent=luar)
masker.rotation_euler = (0, 0, rad(40))
sn.teks3d('N95', (0.0, -0.36, -0.28), 0.09, sn.bahan('#7d8792', 0.6), font=sn.DIN, rot=(90, 0, 0), parent=luar)
# titik jangkar label di permukaan tiap lapisan
jk_luar = sn.grup((-0.56, -0.22, 0.17), parent=luar, nama='jk')
jk_filt = sn.grup((0.5, -0.21, 0.2), parent=filt, nama='jk')
jk_dalam = sn.grup((0.55, -0.15, -0.22), parent=dalam, nama='jk')

s = S['s01']
sn.tumbuh(masker, 0.1, 0.8)
sn.putar(masker, 0.1, s.t1 + 1.0, (0, 0, 62), ease='SINE')
# udara menembus masker di s01
sn.aliran((0, -2.2, 0), (0, 1.6, 0), S['s01'].word('menyaring'), S['s01'].t1, n=50, jari=0.45, periode=1.6,
          panjang=0.12, tebal=0.01)

# ---------------------------------------------------------------- s02: dibongkar
s = S['s02']
tb = s.word('rahasianya')
bag = [(luar, (0, -0.8, 0.0)), (klip, (0, -1.2, 0.3)), (dalam, (0, 0.8, 0.0)), (tali, (0, 1.5, 0.0))]
sn.bongkar(bag, tb, 1.2, jeda=0.12)

# ================================================================ kamera (kunci dulu sebelum label!)
K = sn.kamera
K(0.0, (-4.2, -4.6, 2.6), (0, 0, 0.0), lens=50)
K(S['s01'].t1, (-3.4, -5.0, 1.9), (0, 0, 0.05))
K(S['s02'].word('masker'), (-6.2, -3.4, 2.4), (0, 0.1, 0.0), lens=50)
K(S['s02'].t1 - 1.1, (-5.6, -3.0, 2.1), (0, 0.1, 0.0))
# menyelam ke lapisan filter, lalu "potong" ke dunia mikro
t_selam = S['s02'].t1 - 0.05
K(t_selam, (-0.18, -0.55, 0.08), (0.0, -0.3, 0.0), lens=55)
mk.kf(film.cam, 'location', t_selam, (-0.18, -0.55, 0.08), 'CONSTANT')
mk.kf(film.fokus, 'location', t_selam, (0.0, -0.3, 0.0), 'CONSTANT')
K(S['s03'].t0, (M[0] - 4.6, -8.6, 3.2), (M[0], 0, 0), lens=50)
K(S['s03'].t1, (M[0] - 3.6, -7.6, 2.3), (M[0], 0, 0))
K(S['s04'].t0 + 2.0, (M[0] - 8.4, -4.4, 1.6), (M[0], 0.1, 0))
t_balik = S['s04'].t1 - 0.05
K(t_balik, (M[0] - 8.0, -3.8, 1.3), (M[0], 0.3, 0))
mk.kf(film.cam, 'location', t_balik, (M[0] - 8.0, -3.8, 1.3), 'CONSTANT')
mk.kf(film.fokus, 'location', t_balik, (M[0], 0.3, 0), 'CONSTANT')
K(S['s05'].t0, (-2.8, -3.6, 1.4), (0, 0, 0.0), lens=50)
K(film.total, (-4.4, -5.2, 2.6), (0, 0.1, 0.0))

# ---------------------------------------------------------------- label s02
tl = s.word('masker') + 0.3
t_hapus = S['s02'].t1 - 0.9
sn.label(jk_luar, 'Lapisan luar', tl, sub='spunbond, tahan cipratan', naik=1, t_akhir=t_hapus)
sn.label(jk_filt, 'Lapisan filter', tl + 0.5, sub='meltblown, bermuatan listrik', naik=1, t_akhir=t_hapus)
sn.label(jk_dalam, 'Lapisan dalam', tl + 1.0, sub='lembut di kulit', naik=-1, t_akhir=t_hapus)
sn.nyala(filt, tl + 0.5, 0.5, ke=0.6)
# kembali utuh untuk s05 (saat kamera ada di dunia mikro, tidak terlihat)
sn.rakit(bag, S['s04'].t0, 1.0, jeda=0.05)
sn.nyala(filt, S['s04'].t0, 0.3, ke=0.0)

# ================================================================ dunia mikro: serat filter
mikro = sn.grup(M, nama='mikro')
SERAT = sn.bahan('#a9c8de', 0.4, lapis=0.5)
serat = []
for k in range(44):
    p = (R.uniform(-0.9, 0.9), R.uniform(-0.4, 0.4), R.uniform(-1.1, 1.1))
    ang = R.uniform(0, 180)
    r_ = R.choice([0.025, 0.03, 0.04, 0.06, 0.08])
    c = sn.silinder(r_, 2.4, (0, 0, -1.2), SERAT, n=16, parent=None, nama='serat')
    piv = sn.grup(p, parent=mikro, nama='serat_g')     # serat tidur di bidang x-z (aliran sepanjang y)
    piv.rotation_euler = (rad(R.uniform(-12, 12)), rad(ang), 0)
    c.parent = piv
    serat.append(piv)
# muatan listrik: kilau kecil di serat
muatan = []
for k in range(36):
    p = (R.uniform(-0.85, 0.85), R.uniform(-0.35, 0.35), R.uniform(-1.05, 1.05))
    m_ = sn.bola(0.018, p, sn.bahan('#ffd166', 0.3, emisi=12), parent=mikro, nama='muatan')
    muatan.append(m_)
s = S['s03']
for k, g in enumerate(serat):
    sn.tumbuh(g, s.t0 + 0.6 * k / len(serat), 0.6, sumbu='z', ease='CUBIC', arah='EASE_OUT')
for k, m_ in enumerate(muatan):
    tt = s.word('listrik') + 0.05 * k
    sn.tumbuh(m_, tt, 0.3)
    for i in range(6):
        sn.denyut(m_, tt + 0.5 + i * 1.1 + R.uniform(0, 0.4), 0.4, 1.8)
sn.label((M[0] + 0.2, -0.3, 0.9), 'Serat polipropilena', s.word('serat') + 0.4, sub='tebal ±1-10 mikron',
         arah=-1, naik=1, t_akhir=S['s03'].t1)

# ---------------------------------------------------------------- s04: partikel tertangkap
s = S['s04']
t0 = s.t0
sn.aliran((M[0], -3.0, 0), (M[0], 3.0, 0), t0, s.t1, n=80, jari=1.2, periode=1.4, panjang=0.18, tebal=0.012,
          emisi=4, seed=8)
MERAH = sn.bahan('#ff5a4e', 0.35, emisi=3)
JINGGA = sn.bahan('#ff9f43', 0.35, emisi=3)
tb_ = s.word('besar')
for k in range(6):
    x, z = R.uniform(-0.8, 0.8), R.uniform(-1.0, 1.0)
    b = sn.bola(0.09, (M[0] + x, -3.2, z), MERAH, parent=None, nama='partikel_besar')
    ta = tb_ + 0.25 * k
    mk.kf(b, 'location', ta, (M[0] + x, -3.2, z), 'QUAD', 'EASE_IN')
    mk.kf(b, 'location', ta + 1.1, (M[0] + x, -0.42, z), 'BACK', 'EASE_OUT')
    mk.tampil(b, ta, film.total)
tk_ = s.word('kecil')
for k in range(10):
    x, z = R.uniform(-0.8, 0.8), R.uniform(-1.0, 1.0)
    target = min(muatan, key=lambda m_: (m_.location.x - x) ** 2 + (m_.location.z - z) ** 2)
    tx, ty, tz = target.location
    o = sn.bola(0.04, (M[0] + x, -3.2, z), JINGGA, nama='partikel_kecil')
    ta = tk_ + 0.2 * k
    jal = [(M[0] + x + R.uniform(-0.15, 0.15), -3.2 + i * 0.6, z + R.uniform(-0.15, 0.15)) for i in range(4)]
    for i, p in enumerate(jal):
        mk.kf(o, 'location', ta + i * 0.35, p, 'SINE', 'EASE_IN_OUT')
    mk.kf(o, 'location', ta + 1.4 + 0.5, (M[0] + tx + 0.03, ty - 0.03, tz + 0.03), 'CUBIC', 'EASE_IN')
    mk.tampil(o, ta, film.total)
    sn.denyut(target, ta + 1.9, 0.4, 2.0)
sn.label((M[0] - 0.6, -0.45, 0.3), 'Partikel besar', tb_ + 1.2, sub='menabrak serat (impaksi)', naik=1,
         t_akhir=s.t1)
sn.label((M[0] + 0.5, -0.2, 1.2), 'Partikel kecil', tk_ + 1.8, sub='ditarik muatan listrik', naik=1,
         t_akhir=s.t1)

# ---------------------------------------------------------------- s05: kembali ke masker utuh
s = S['s05']
sn.aliran((0, -2.2, 0), (0, 1.6, 0), s.t0, film.total, n=50, jari=0.45, periode=1.6, panjang=0.12, tebal=0.01, seed=4)
for k in range(12):
    x, z = R.uniform(-0.5, 0.5), R.uniform(-0.35, 0.35)
    o = sn.bola(0.025, (x, -2.0, z), MERAH, nama='partikel_tertahan')
    ta = s.t0 + 0.3 + 0.25 * k
    yb = -0.38 * max(0.0, 1 - (x / 0.8) ** 2 - (z / 0.575) ** 2) ** 0.8 - 0.06
    mk.kf(o, 'location', ta, (x, -2.0, z), 'QUAD', 'EASE_OUT')
    mk.kf(o, 'location', ta + 0.8, (x, yb, z), 'QUAD', 'EASE_OUT')
    mk.tampil(o, ta, film.total)
sn.label(jk_luar, 'Serat menjebak partikel', s.word('seratnya'), sub='bukan lubang yang kecil', naik=1)
