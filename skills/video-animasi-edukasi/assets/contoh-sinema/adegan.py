# QGIS untuk kesehatan masyarakat — versi diorama 3D sinematik (portrait 9:16).
# Satu set meja kerja: peta Snow 1854 (kiri), laptop QGIS (kanan belakang),
# peta desa berlapis (kanan depan). Kamera terus meluncur di antara ketiganya.
R = random.Random(11)
S = {k: film.shot(k) for k in film.order}
rad = math.radians

# ---------------------------------------------------------------- meja, cahaya, properti
sn.kotak((30, 30, 0.1), (0, 0, -0.1), sn.bahan_kayu(), nama='meja')
sn.tata_cahaya(pusat=(1.6, -0.8, 0), kunci=1400, isi=200)
# lilin (cahaya hangat berkedip) + botol tinta
lilin = sn.grup((-1.95, 1.45, 0), nama='lilin')
sn.silinder(0.07, 0.32, m=sn.bahan('#f1e6cf', 0.6), parent=lilin)
sn.silinder(0.11, 0.02, m=sn.bahan('#a9824a', 0.3, logam=1.0), parent=lilin)
api = sn.bola(0.022, (0, 0, 0.37), sn.bahan('#ffb347', emisi=40, unik=True), parent=lilin, skala=(1, 1, 2.2))
lampu_lilin = sn.cahaya('POINT', (-1.95, 1.45, 0.42), 9, '#ffae5c', ukuran=0.03, nama='api')
for i in range(int(film.total * 3)):
    t = i / 3
    kf = mk.kf
    kf(lampu_lilin.data, 'energy', t, 7.5 + R.uniform(-1.6, 1.6), 'SINE', 'EASE_IN_OUT')
sn.silinder(0.09, 0.16, (-1.45, 1.7, 0), sn.bahan('#1c2430', 0.08, kaca=0.6, lapis=1), r2=0.06)
sn.silinder(0.035, 0.06, (-1.45, 1.7, 0.16), sn.bahan('#2b1d14', 0.6))
# pensil & cangkir di dekat peta desa / laptop
pensil = sn.grup((4.55, -3.3, 0.022), (0, 0, 28), nama='pensil')
sn.silinder(0.022, 0.75, (0, 0, 0), sn.bahan('#e8b730', 0.5), n=6, rot=(0, 90, 0), parent=pensil)
sn.silinder(0.022, 0.09, (0.75, 0, 0), sn.bahan('#e3c9a0', 0.8), n=6, r2=0.004, rot=(0, 90, 0), parent=pensil)
sn.silinder(0.2, 0.36, (4.7, 0.05, 0), sn.bahan('#e9e4da', 0.25, lapis=0.8))
sn.silinder(0.17, 0.01, (4.7, 0.05, 0.33), sn.bahan('#2a160b', 0.15))

# ================================================================ BABAK 1: peta John Snow
TINTA = sn.bahan('#3a2a1e', 0.9)
peta = sn.grup((0, 0, 0.004), nama='peta_snow')
sn.kotak((3.1, 2.4, 0.003), (0, 0, -0.003), sn.bahan_kertas('#e4cfa6', tua=True), rot=(0, 0, -1.5), parent=peta, nama='kertas_snow')
sn.garis([(-1.47, -1.13), (1.47, -1.13), (1.47, 1.13), (-1.47, 1.13)], 0.008, TINTA, (0, 0, 0.001), peta, tutup=True)
jalan_v = [-1.0, -0.42, 0.55, 1.05]
jalan_h = [-0.62, 0.12, 0.66]
for x in jalan_v:
    sn.garis([(x - 0.03, -1.05), (x + 0.03, 1.05)], 0.05, sn.bahan('#d6bf93', 0.9), (0, 0, 0.0005), peta)
for y in jalan_h:
    sn.garis([(-1.4, y - 0.02), (1.4, y + 0.02)], 0.05 if y != 0.12 else 0.07, sn.bahan('#d6bf93', 0.9), (0, 0, 0.0006), peta)
sn.teks3d('BROAD  STREET', (-0.75, 0.125, 0.002), 0.045, TINTA, rot=(0, 0, 0.8), parent=peta, jarak_huruf=1.2)
sn.teks3d('SOHO  ·  LONDON  1854', (-1.38, 1.0, 0.002), 0.07, TINTA, rata='LEFT', parent=peta, jarak_huruf=1.15)
sn.teks3d('peta kematian akibat kolera', (-1.38, 0.9, 0.002), 0.04, TINTA, font=sn.SERIF_I, rata='LEFT', parent=peta)

POMPA = (0.12, 0.12)
rumah_snow = []
xs = [-1.4] + jalan_v + [1.4]
ys = [-1.05] + jalan_h + [1.05]
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        x0, x1, y0, y1 = xs[i] + 0.07, xs[i + 1] - 0.07, ys[j] + 0.07, ys[j + 1] - 0.07
        if x1 - x0 < 0.15 or y1 - y0 < 0.15:
            continue
        if i == 0 and j == len(ys) - 2:
            continue                                   # pojok judul peta
        for yy, hadap in ((y0 + 0.05, 0), (y1 - 0.05, 180)):
            x = x0 + 0.06
            while x < x1 - 0.06:
                w = R.uniform(0.09, 0.13)
                h = R.uniform(0.055, 0.095)
                warna = R.choice(['#d9c7a8', '#cdb48f', '#e0d2b8', '#c7a98a'])
                rm = sn.rumah3d((x + w / 2, yy, 0), w, 0.09, h, warna, R.choice(['#6e4a3c', '#5c4a42', '#7a5240']),
                                rot=hadap, parent=peta, nyala=2.5, cerobong=R.random() < 0.4)
                rm['d'] = math.dist((x, yy), POMPA)
                rumah_snow.append(rm)
                x += w + 0.015

s = S['s01']
urut = sorted(rumah_snow, key=lambda r: r.location.y - r.location.x * 0.3)
for k, rm in enumerate(urut):
    sn.tumbuh(rm, 0.2 + 2.6 * k / len(urut), 0.6, sumbu='z')
# jendela padam satu per satu saat "meninggal"
t_mati = s.word('meninggal')
dekat = sorted(rumah_snow, key=lambda r: r['d'])
for k, rm in enumerate(dekat[:int(len(dekat) * 0.6)]):
    sn.nyala_bahan(rm['mat_jendela'], t_mati - 1.2 + 2.0 * k / len(dekat), 0.3, 0.0)

# pompa Broad Street
pompa = sn.grup((POMPA[0], POMPA[1], 0), parent=peta, nama='pompa')
BESI = sn.bahan('#2f4a3c', 0.4, logam=0.6)
sn.kotak((0.05, 0.05, 0.02), m=BESI, parent=pompa, bevel=0.004)
sn.silinder(0.016, 0.17, (0, 0, 0.02), BESI, parent=pompa)
sn.bola(0.022, (0, 0, 0.19), BESI, parent=pompa)
sn.silinder(0.006, 0.05, (0, -0.012, 0.12), BESI, rot=(90, 0, 0), parent=pompa)
gagang = sn.grup((0, 0.01, 0.17), parent=pompa, nama='gagang')
sn.kotak((0.006, 0.09, 0.006), (0, 0.045, 0), BESI, parent=gagang)
gagang.rotation_euler = (rad(-20), 0, 0)
pompa.scale = (1.2, 1.2, 1.2)
_cp = sn.pts_lingkaran(0.34, 64, cx=POMPA[0], cy=POMPA[1])
cincin_pompa = sn.garis(_cp + [_cp[0]], 0.012,
                        sn.bahan(sn.EMAS, 0.3, emisi=6, unik=True), (0, 0, 0.004), peta, tutup=False, nama='cincin_pompa')
lampu_pompa = sn.cahaya('POINT', (POMPA[0], POMPA[1] - 0.05, 0.3), 0, '#ffcf73', ukuran=0.05, nama='lampu_pompa')

# s02: tumpukan kematian (balok hitam bertumpuk di depan rumah, makin dekat pompa makin tinggi)
s = S['s02']
t0, t1 = s.word('menandai'), s.t1 - 0.2
balok = []
for rm in rumah_snow:
    n = int(round(12 * math.exp(-rm['d'] / 0.33) + (R.random() < 0.25)))
    if rm['d'] > 1.0:
        n = 1 if R.random() < 0.12 else 0
    fy = -1 if rm.rotation_euler.z < 1 else 1
    for k in range(n):
        b = sn.kotak((0.06, 0.022, 0.011), (rm.location.x + R.uniform(-0.015, 0.015),
                     rm.location.y + fy * (0.08 + 0.001 * k), 0.014 * k),
                     sn.bahan('#15100c', 0.6), parent=peta, nama='mati')
        balok.append((rm['d'] + R.uniform(0, 0.4), k, b))
balok.sort(key=lambda x: (x[0], x[1]))
for i, (d, k, b) in enumerate(balok):
    tt = t0 + (t1 - t0) * (i / len(balok)) ** 0.85
    sn.jatuh(b, tt, 0.12, 0.22, ease='QUAD')

# s03: pola terlihat -> cincin emas & pompa menyala
s = S['s03']
sn.gambar(cincin_pompa, s.word('berkumpul'), 1.2)
sn.nyala_cahaya(lampu_pompa, s.word('pompa'), 0.6, 3.5)
sn.denyut(pompa, s.word('pompa'), 0.5, 1.3)

# s04: gagang dicopot -> wabah mereda -> jendela menyala lagi
s = S['s04']
tg = s.word('dicopot')
sn.gerak(gagang, tg, 0.9, (0.25, 0.02, 0.0), ease='QUAD', arah='EASE_IN')
sn.putar(gagang, tg, 0.9, (-20, 75, 160))
tm = s.word('mereda')
for i, (d, k, b) in enumerate(sorted(balok, key=lambda x: -x[1])):
    sn.susut(b, tm + 1.6 * i / len(balok), 0.25)
sn.nyala_cahaya(lampu_pompa, s.word('menyelamatkan'), 1.0, 1.2)
for k, rm in enumerate(dekat[:int(len(dekat) * 0.6)]):
    sn.nyala_bahan(rm['mat_jendela'], s.word('menyelamatkan') - 0.3 + 1.5 * k / len(dekat), 0.3, 2.5)

# ================================================================ BABAK 2: laptop QGIS
LAP = (3.2, 0.95)
laptop = sn.grup((LAP[0], LAP[1], 0), (0, 0, -14), nama='laptop')
ALU = sn.bahan('#b8bcc3', 0.32, logam=0.85)
sn.kotak((1.3, 0.9, 0.035), m=ALU, parent=laptop, bevel=0.012)
sn.kotak((1.12, 0.4, 0.002), (0, 0.14, 0.035), sn.bahan('#24262b', 0.6), parent=laptop)
sn.kotak((0.42, 0.26, 0.001), (0, -0.25, 0.035), sn.bahan('#a9adb4', 0.25, logam=0.8), parent=laptop)
engsel = sn.grup((0, 0.44, 0.05), parent=laptop, nama='engsel')
sn.kotak((1.3, 0.028, 0.88), (0, 0.012, 0), ALU, parent=engsel, bevel=0.012, nama='tutup')
sn.kotak((1.24, 0.002, 0.82), (0, -0.002, 0.03), sn.bahan('#0d0f12', 0.2), parent=engsel)
layar = sn.grup((0, -0.0035, 0.44), (90, 0, 0), parent=engsel, nama='layar')
engsel.rotation_euler = (rad(90), 0, 0)


def ui(w, h, x, y, warna, z=0.0004, emisi=1.2):
    return sn.bidang(w, h, (x, y, z), sn.bahan(warna, 0.5, emisi=emisi), parent=layar)


ui(1.2, 0.76, 0, 0, '#1d2127', z=0.0001)
ui(1.2, 0.05, 0, 0.355, '#3b414b')
for i in range(9):
    ui(0.03, 0.03, -0.56 + i * 0.045, 0.355, R.choice(['#7fb069', '#e9c46a', '#5aa9e6', '#d8dde3']), z=0.0007)
sn.teks3d('QGIS', (0.5, 0.355, 0.0008), 0.032, sn.bahan('#a5d46a', 0.5, emisi=2), parent=layar)
ui(0.27, 0.69, -0.455, -0.03, '#2a3038')
for i, c in enumerate(['#e2463c', '#5aa9e6', '#8a6fd1', '#7fb069']):
    ui(0.03, 0.03, -0.555, 0.27 - i * 0.07, c, z=0.0007)
    ui(0.17, 0.016, -0.43, 0.27 - i * 0.07, '#8b939e', z=0.0007)
ui(0.91, 0.69, 0.145, -0.03, '#e9eef0')
# isi kanvas peta: desa berwarna, sungai, jalan, titik kasus
for pts, c in (([(-0.25, 0.25), (0.15, 0.3), (0.2, -0.05), (-0.2, -0.1)], '#bfe3c0'),
               ([(0.2, -0.05), (0.55, 0.0), (0.58, -0.33), (0.15, -0.35)], '#f6d7a7'),
               ([(-0.2, -0.1), (0.15, -0.35), (-0.25, -0.35)], '#cfd8f6')):
    sn.prisma(pts, 0.0002, (0, 0, 0.0008), sn.bahan(c, 0.6, emisi=1.0), parent=layar)
sn.garis([(-0.3, 0.05), (0.0, 0.1), (0.3, 0.02), (0.58, 0.1)], 0.014, sn.bahan('#5aa9e6', 0.4, emisi=1.4), (0, 0, 0.0012), layar)
sn.garis([(0.05, 0.3), (0.0, -0.35)], 0.008, sn.bahan('#9aa3ad', 0.5, emisi=1.0), (0, 0, 0.0012), layar)
for _ in range(14):
    sn.cakram(0.011, (R.uniform(-0.2, 0.15), R.uniform(-0.3, 0.0), 0.0016), sn.bahan('#e2463c', 0.4, emisi=2.5), parent=layar)
cahaya_layar = sn.cahaya('AREA', (LAP[0] - 0.05, LAP[1] - 0.6, 0.5), 0, '#cfe3ff', ukuran=0.8,
                          lihat=(LAP[0], LAP[1] - 1.5, 0), nama='cahaya_layar', bayang=False, kilau=0)
for o in list(mk._tree(layar)):
    if o.type in ('MESH', 'FONT', 'CURVE'):
        o.visible_shadow = False

s = S['s05']
ta = s.word('ada')
sn.putar(engsel, ta - 0.4, 1.3, (-14, 0, 0), ease='BACK', arah='EASE_OUT')
sn.nyala_cahaya(cahaya_layar, ta + 0.4, 0.6, 35)
sn.pudar(layar, ta - 0.1, 0.6, ke=1.0, dari=0.0)

# s06: tiga label melayang keluar dari layar
s = S['s06']
tag_info = [('gratis', 'gratis', (-0.4, -0.05, 1.08)), ('sumber terbuka', 'sumber', (0.1, -0.15, 0.94)),
            ('bahasa Indonesia', 'bahasa', (0.35, -0.05, 0.8))]
for teks, kata, (dx, dy, z) in tag_info:
    ang = rad(-14)
    px = LAP[0] + dx * math.cos(ang) - dy * math.sin(ang)
    py = LAP[1] + dx * math.sin(ang) + dy * math.cos(ang)
    tg_ = sn.grup((px, py, z), nama='tag')
    c = tg_.constraints.new('DAMPED_TRACK'); c.target = film.cam; c.track_axis = 'TRACK_Z'
    lebar = 0.06 + 0.032 * len(teks)
    sn.kotak((lebar, 0.1, 0.025), (0, 0, -0.015), sn.bahan('#f6efe2', 0.35, lapis=0.6), parent=tg_, bevel=0.03, pusat_bawah=False)
    sn.cakram(0.014, (-lebar / 2 + 0.045, 0, 0.0135), sn.bahan(sn.EMAS, 0.3, emisi=4), parent=tg_)
    sn.teks3d(teks, (-lebar / 2 + 0.075, -0.004, 0.0135), 0.053, sn.bahan('#26201a', 0.6), rata='LEFT', parent=tg_)
    tt = s.word(kata)
    sn.tumbuh(tg_, tt - 0.1, 0.5)
    sn.ayun(tg_, tt + 0.4, S['s07'].t0 + 1.0, 0.015, 2.2)
    sn.susut(tg_, S['s07'].t0 + 0.6 + 0.1 * len(teks) / 10, 0.35)

# ================================================================ BABAK 3: peta desa berlapis
V = (3.0, -2.3)
desa = sn.grup((V[0], V[1], 0), nama='desa')
alas = sn.kotak((2.5, 2.5, 0.004), (0, 0, 0), sn.bahan_kertas('#f4f1ea', 0.05), parent=desa, bevel=0.002, nama='alas_desa')
TINGGI = [0.45, 0.72, 0.99]         # posisi melayang lapisan (bawah -> atas: batas, jalan, titik)
lapis = []
for i in range(3):
    g = sn.grup((0, 0, TINGGI[i]), parent=desa, nama=f'lapis{i}')
    sn.kotak((2.3, 2.3, 0.006), (0, 0, -0.006), sn.bahan('#eaf4ff', 0.12, alpha=0.16, unik=True), parent=g, nama='kaca')
    sn.garis([(-1.15, -1.15), (1.15, -1.15), (1.15, 1.15), (-1.15, 1.15)], 0.008,
             sn.bahan('#ffffff', 0.3, emisi=1.5, unik=True), (0, 0, 0), g, tutup=True, datar=False)
    lapis.append(g)
# lapisan 1: batas desa
DESA = {
    'A': ([(-1.05, 0.2), (-0.15, 0.35), (0.05, 1.05), (-1.05, 1.05)], '#9fd3a8'),
    'B': ([(-0.15, 0.35), (1.05, 0.25), (1.05, 1.05), (0.05, 1.05)], '#f3cf8e'),
    'C': ([(-1.05, 0.2), (-0.15, 0.35), (0.1, -0.2), (-0.2, -1.05), (-1.05, -1.05)], '#a9c1ef'),
    'D': ([(-0.15, 0.35), (1.05, 0.25), (1.05, -1.05), (-0.2, -1.05), (0.1, -0.2)], '#e7b3c0'),
}
for k, (pts, c) in DESA.items():
    sn.prisma(pts, 0.002, (0, 0, 0.0005), sn.bahan(c, 0.7, alpha=0.65, unik=True), parent=lapis[0])
    sn.garis(pts, 0.012, sn.bahan('#3d4657', 0.6, unik=True), (0, 0, 0.003), lapis[0], tutup=True)
# lapisan 2: jalan & sungai
sungai = [(-1.15, -0.55), (-0.6, -0.4), (-0.1, -0.6), (0.4, -0.3), (0.8, -0.45), (1.15, -0.3)]
sn.garis(sungai, 0.07, sn.bahan('#4f9ad8', 0.15, emisi=0.6, unik=True), (0, 0, 0.001), lapis[1])
for pts in ([(-1.15, 0.6), (0.0, 0.5), (1.15, 0.7)], [(0.55, 1.15), (0.5, 0.0), (0.65, -1.15)],
            [(-0.7, 1.15), (-0.55, -0.2), (-0.8, -1.15)], [(-0.55, -0.2), (0.5, 0.05)]):
    sn.garis(pts, 0.028, sn.bahan('#5a5e66', 0.6, unik=True), (0, 0, 0.0012), lapis[1])
# lapisan 3: titik rumah pasien (dua kelompok padat + beberapa sebaran)
KLASTER = [((-0.35, -0.2), 0.22, 9), ((0.45, -0.62), 0.16, 5)]
kasus = []
for (cx, cy), r, n in KLASTER:
    for _ in range(n):
        a, d = R.uniform(0, 6.28), r * math.sqrt(R.random())
        kasus.append((cx + d * math.cos(a), cy + d * math.sin(a)))
kasus += [(-0.8, 0.7), (0.3, 0.75), (0.85, 0.1), (-0.9, -0.8)]
for x, y in kasus:
    sn.silinder(0.028, 0.004, (x, y, 0.0005), sn.bahan('#e2463c', 0.4, emisi=1.2, unik=True), parent=lapis[2])

s = S['s07']
for g, kata in zip(lapis, ('batas', 'jalan', 'titik')):
    tt = s.word(kata) - 0.3
    sn.pudar(g, tt, 0.6, ke=1.0, dari=0.0)
    p = tuple(g.location)
    sn.gerak(g, tt, 0.9, p, dari=(p[0], p[1], p[2] + 0.25), ease='CUBIC', arah='EASE_OUT')
    sn.ayun(g, tt + 0.9, s.t1 - 1.6, 0.02, 2.6)
sn.pudar(alas, s.t0, 1.0, ke=1.0, dari=0.0)
# menyatu turun ke meja
td = s.t1 - 1.6
for i, g in enumerate(lapis):
    sn.gerak(g, td + 0.12 * (2 - i), 1.4, (0, 0, 0.012 + 0.008 * i), ease='CUBIC', arah='EASE_IN_OUT')
    sn.pudar([c for c in g.children if c.name.startswith('kaca')][0], td + 1.2, 0.6, ke=0.35)      # kaca makin bening setelah menyatu

# ---- diorama desa tumbuh (s08)
s = S['s08']
PKM = (0.5, 0.6)
pkm = sn.grup((PKM[0], PKM[1], 0.03), (0, 0, -8), parent=desa, nama='puskesmas')
sn.kotak((0.36, 0.22, 0.13), m=sn.bahan('#f7f7f4', 0.6), parent=pkm, bevel=0.006)
sn.kotak((0.4, 0.26, 0.015), (0, 0, 0.13), sn.bahan('#2f8f6b', 0.5), parent=pkm, bevel=0.004)
salib = sn.grup((0, -0.112, 0.08), parent=pkm, nama='salib')
HIJAU = sn.bahan('#3ddc84', 0.4, emisi=3, unik=True)
sn.kotak((0.05, 0.004, 0.016), (0, 0, -0.008), HIJAU, parent=salib)
sn.kotak((0.016, 0.004, 0.05), (0, 0, -0.025), HIJAU, parent=salib)
for jx in (-0.12, 0.12):
    sn.kotak((0.05, 0.004, 0.035), (jx, -0.112, 0.04), sn.bahan('#a8d8f0', 0.15, emisi=0.8), parent=pkm)
lab_pkm = sn.teks3d('Puskesmas', (PKM[0] + V[0], PKM[1] + V[1], 0.3), 0.055, sn.bahan('#ffffff', 0.5, emisi=1.5),
                    hadap_kamera=True)
rumah_desa = []
for _ in range(30):
    while True:
        x, y = R.uniform(-1.05, 1.05), R.uniform(-1.05, 1.05)
        if math.dist((x, y), PKM) > 0.3 and all(math.dist((x, y), (q.location.x, q.location.y)) > 0.13 for q in rumah_desa):
            break
    rm = sn.rumah3d((x, y, 0.03), 0.07, 0.06, 0.055, '#fbf8f2', R.choice(['#d9643a', '#c4553a', '#8c4a3a']),
                    rot=R.uniform(-20, 20), parent=desa, jendela=None)
    rumah_desa.append(rm)
for _ in range(16):
    x, y = R.uniform(-1.1, 1.1), R.uniform(-1.1, 1.1)
    pt = sn.pohon3d((x, y, 0.03), R.uniform(0.07, 0.1), parent=desa)
    sn.tumbuh(pt, s.t0 + R.uniform(0, 1.5), 0.5)
sn.tumbuh(pkm, s.t0 - 0.2, 0.7, sumbu='z')
sn.tumbuh(lab_pkm, s.word('puskesmas'), 0.4)
sn.susut(lab_pkm, S['s09'].t0 + 1.5, 0.3)
for k, rm in enumerate(sorted(rumah_desa, key=lambda r: r.location.y)):
    sn.tumbuh(rm, s.t0 + 1.6 * k / len(rumah_desa), 0.5, sumbu='z')
# pin kasus DBD
pins = []
for k, (x, y) in enumerate(kasus):
    p = sn.pin((x, y, 0.03), '#e2463c', 0.13, parent=desa)
    sn.tumbuh(p, s.word('demam') + 0.12 * k, 0.4)
    pins.append(p)
# nyamuk terbang melintas
nyamuk = sn.grup((0, 0, 0), nama='nyamuk')
sn.bola(0.012, (0, 0, 0), sn.bahan('#1b1b1f', 0.4), parent=nyamuk, skala=(2.2, 1, 1))
for sy in (-1, 1):
    sy_ = sn.grup((0, 0, 0.006), parent=nyamuk)
    sn.bola(0.016, (0, sy * 0.018, 0), sn.bahan('#dfe9ff', 0.1, alpha=0.4), parent=sy_, skala=(1.2, 1.4, 0.15))
    sn.kepak(sy_, s.t0, S['s09'].t0 + 1.5, 40, 0.06, sumbu=0)
jalur = [(V[0] - 1.6 + i * 0.25, V[1] - 0.9 + 0.35 * math.sin(i * 0.9), 0.35 + 0.08 * math.cos(i * 1.3)) for i in range(14)]
sn.terbang(nyamuk, s.t0, S['s09'].t0 + 1.5, jalur)
mk.tampil(nyamuk, s.t0, S['s09'].t0 + 1.5)

# ---- s09 peta panas
s = S['s09']
panas = []
for (cx, cy), r, n in KLASTER:
    b = sn.cakram(1.0, (cx, cy, 0.034), sn.bahan_gradasi(kuat=3), parent=desa, nama='panas')
    b.scale = (r * 2.3, r * 2.3, 1)          # gradasi bulat dihitung di koordinat objek (radius 1)
    b.visible_shadow = False
    panas.append((b, r * 2.3))
for k, (b, r) in enumerate(panas):
    sn.tumbuh(b, s.word('peta') + 0.3 * k, 1.2, sumbu='xy', ease='CUBIC')
for p in pins:
    sn.skala(p, s.word('peta') + 0.4, 0.6, 0.75)

# ---- s10 radius 100 m
s = S['s10']
P = KLASTER[0][0]
radius = sn.grup((P[0], P[1], 0.045), parent=desa, nama='radius')
sn.garis(sn.pts_lingkaran(1.0, 96), 0.012, sn.bahan(sn.EMAS, 0.3, emisi=8, unik=True), parent=radius, tutup=True, datar=False)
sn.cakram(1.0, (0, 0, -0.002), sn.bahan(sn.EMAS, 0.4, alpha=0.18, emisi=0.5, unik=True), parent=radius)
radius.scale = (0.42, 0.42, 1)
sn.tumbuh(radius, s.word('radius'), 1.1, sumbu='xy', ease='CUBIC', arah='EASE_OUT')
for b, r in panas:
    sn.pudar(b, s.word('radius'), 0.8, ke=0.35)
lab100 = sn.teks3d('100 m', (P[0] + V[0] - 0.2, P[1] + V[1] - 0.3, 0.08), 0.07, sn.bahan(sn.EMAS, 0.3, emisi=4),
                   font=sn.SERIF_I, hadap_kamera=True)
sn.tumbuh(lab100, s.word('seratus'), 0.45)
sn.susut(lab100, S['s11'].t0 + 0.3, 0.3)
t_cek = s.word('rumah', ke=2)
dalam = [rm for rm in rumah_desa if math.dist((rm.location.x, rm.location.y), P) < 0.42]
for k, rm in enumerate(dalam):
    cek = sn.grup((rm.location.x + V[0], rm.location.y + V[1], 0.17), nama='centang')
    c = cek.constraints.new('DAMPED_TRACK'); c.target = film.cam; c.track_axis = 'TRACK_Z'
    sn.cakram(0.035, (0, 0, -0.002), sn.bahan('#2fbf71', 0.4, emisi=2), parent=cek)
    sn.garis([(-0.016, 0.0), (-0.004, -0.013), (0.018, 0.014)], 0.008, sn.bahan('#ffffff', 0.4, emisi=2),
             (0, 0, 0.001), cek, datar=False)
    sn.tumbuh(cek, t_cek + 0.2 * k, 0.4)
    sn.susut(cek, S['s11'].t0 + 0.2, 0.3)
sn.susut(radius, S['s11'].t0 + 0.2, 0.6, ease='CUBIC')

# ---- s11 jarak ke puskesmas
s = S['s11']
DTUJU = [((0.05, 0.85), '1,2 km', 0.25), ((-0.75, 0.0), '4,8 km', 0.4), ((-0.85, -0.9), '9,5 km', 0.6)]
pk = (PKM[0], PKM[1], 0.1)
for k, ((x, y), lab, h) in enumerate(DTUJU):
    tt = s.word('jauh') + 0.5 * k
    a = sn.garis(sn.busur((x, y, 0.06), pk, h), 0.018, sn.bahan(sn.EMAS, 0.3, emisi=6, unik=True), parent=desa,
                 datar=False, nama='busur')
    sn.gambar(a, tt, 0.9)
    mid = sn.busur((x, y, 0.06), pk, h)[20]
    lb = sn.teks3d(lab, (mid[0] + V[0], mid[1] + V[1], mid[2] + 0.09), 0.1,
                   sn.bahan('#ffffff' if k < 2 else '#ff6b5b', 0.4, emisi=2.5), hadap_kamera=True)
    sn.tumbuh(lb, tt + 0.6, 0.4)
    titik = sn.cakram(0.06, (x, y, 0.04), sn.bahan('#ff6b5b' if k == 2 else sn.EMAS, 0.4, emisi=4, unik=True),
                      parent=desa)
    sn.tumbuh(titik, tt, 0.35)
    if k == 2:
        for i in range(5):
            sn.denyut(titik, s.word('puskesmas') + 0.6 * i, 0.5, 1.6)
sn.denyut(pkm, s.word('merata'), 0.6, 1.15)

# ---- s12 penutup: semua terlihat, pompa & zona merah menyala bersamaan
s = S['s12']
tl = s.word('lihat')
sn.nyala_cahaya(lampu_pompa, tl, 0.6, 4.0)
sn.denyut(pompa, tl, 0.6, 1.3)
for b, r in panas:
    sn.pudar(b, tl, 0.6, ke=1.0)
sn.denyut(salib, s.word('bertindak'), 0.6, 1.6)

# ================================================================ kamera (selalu bergerak)
K = sn.kamera
K(0.0, (-1.05, -1.55, 0.42), (-0.45, -0.3, 0.06), lens=40, f=2.0)
K(5.0, (-0.6, -1.5, 0.55), (-0.15, -0.12, 0.06))
K(S['s01'].t1, (-0.2, -1.6, 0.95), (0.05, 0.0, 0.03))
K(13.0, (0.15, -1.5, 1.35), (0.1, 0.05, 0.0), f=2.8)
K(S['s02'].t1, (0.35, -1.25, 1.2), (0.12, 0.1, 0.02))
K(20.5, (0.38, -0.8, 0.62), (0.12, 0.12, 0.08), lens=50, f=2.0)
K(S['s03'].t1, (0.3, -0.58, 0.44), (0.12, 0.12, 0.09))
K(26.5, (0.5, -0.62, 0.4), (0.14, 0.12, 0.07))
K(S['s04'].t1 - 0.3, (0.4, -1.7, 1.6), (0.3, 0.1, 0.0), lens=40, f=2.8)
K(33.5, (2.0, -1.7, 1.25), (3.0, 0.75, 0.3))
K(S['s05'].t1, (2.55, -1.15, 0.85), (3.15, 0.8, 0.5), lens=45)
K(42.5, (2.6, -1.45, 1.0), (3.15, 0.75, 0.72))
K(S['s06'].t1 - 0.2, (2.4, -1.9, 1.35), (3.0, -0.9, 0.6), lens=40)
K(50.5, (1.5, -6.3, 3.3), (3.0, -2.3, 0.55))
K(55.0, (1.9, -6.1, 3.0), (3.0, -2.3, 0.6))
K(S['s07'].t1, (2.6, -4.7, 2.2), (3.0, -2.3, 0.05), f=2.8)
K(61.0, (2.45, -4.15, 1.3), (2.95, -2.2, 0.05), lens=45)
K(S['s08'].t1, (2.7, -3.95, 1.6), (3.0, -2.35, 0.0))
K(67.5, (2.8, -3.7, 2.1), (2.85, -2.5, 0.0))
K(S['s09'].t1, (2.5, -3.55, 1.4), (2.65, -2.55, 0.03))
K(76.0, (2.35, -3.45, 1.1), (2.65, -2.5, 0.04), lens=50)
K(S['s10'].t1, (2.9, -3.95, 1.9), (2.85, -2.35, 0.0), lens=40)
K(85.0, (3.25, -3.95, 2.1), (2.85, -2.2, 0.1))
K(S['s11'].t1, (3.45, -4.2, 2.45), (2.85, -2.1, 0.05))
K(93.5, (2.9, -5.6, 4.3), (1.8, -0.75, 0.0), lens=35, f=4.0)
K(film.total, (2.5, -6.3, 5.7), (1.7, -0.6, 0.0))
