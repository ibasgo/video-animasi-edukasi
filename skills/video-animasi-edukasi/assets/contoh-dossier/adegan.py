# Typhoid Mary — gaya "berkas kasus" (dossier), portrait 9:16.
# Satu halaman berkas per shot, berjajar di kertas arsip (x = 1,6 m per halaman). Antarhalaman: sapu titik +
# kamera potong. Kamera ortografis lurus ke bawah, lapisan z tegas: tidak ada benda yang saling tembus/berkedip.
# Bingkai (zoom 1): x +-0,54, y +-0,96. Kapsi menempati bawah (y < -0,62 dari pusat kamera); HUD kiri atas.
S = {k: film.shot(k) for k in film.order}
w = lambda sid, kata, ke=1: S[sid].word(kata, ke)
X = [i * 1.6 for i in range(8)]
H = lambda i, x, y: (X[i] + x, y)
KASUS = 'BERKAS No. 1906-TM'

ds.kertas(pusat=(5.6, -1.55), ukuran=(14.6, 6.6))


def halaman(i, t, bab, cy=0.0, zoom=1.0):
    """Ganti halaman: sapu titik menutup layar tepat di t, kamera potong ke halaman i, HUD muncul."""
    if t > 0.5:
        ds.sapu(t)
        ds.kamera(t, X[i], cy, zoom, potong=True)
    else:
        ds.kamera(0.0, X[i], cy, zoom)
    ds.hud(H(i, -0.47, 0.865), KASUS, bab, t + 0.12)


def melayang(t0, t1, i, cy=0.0, z0=1.0, z1=1.04, dx=0.0):
    """Kamera tak pernah diam: dorong pelan di antara dua titik."""
    ds.kamera(t0, X[i] + dx, cy, z0, ease='SINE')
    ds.kamera(t1, X[i] + dx, cy, z1, ease='SINE')


# ================================================================== s01: wabah di Oyster Bay (halaman 0)
halaman(0, 0.0, 'BAB 1 / WABAH')
melayang(0.0, 2.9, 0, 0.0, 1.0, 1.03)
ds.judul('MUSIM PANAS', H(0, -0.46, 0.6), w('s01', 'Musim'), ukuran=0.1)
ds.angka('1906', H(0, -0.47, 0.06), w('s01', 'sembilan'), ukuran=0.44)
# turun ke rumah mewah
ds.kamera(3.55, X[0], -2.45, 1.0, ease='CUBIC')
melayang(3.55, 10.2, 0, -2.45, 1.0, 1.04)
ds.rumah(H(0, 0, -2.15), lebar=0.62, t=w('s01', 'rumah'))
oy = ds.teks('OYSTER BAY, NEW YORK', H(0, 0, -2.23), 0.03, ds.TINTA, ds.sn.MONO, 'CENTER')
ds.muncul(oy, w('s01', 'Oyster'), 0.3, bunyi='ketik')
# 11 penghuni: 6 + 5, enam di antaranya memerah dan bertermometer
pos11 = [(-0.375 + 0.15 * k, -2.35) for k in range(6)] + [(-0.3 + 0.15 * k, -2.53) for k in range(5)]
sakit = [0, 2, 3, 5, 7, 9]
t_org = w('s01', 'enam')
for k, (x, y) in enumerate(pos11):
    G, _, _ = ds.orang(H(0, x, y), ds.KOBALT, skala=1.0)
    ds.muncul(G, t_org + 0.07 * k, 0.3, bunyi='pop' if k % 3 == 0 else None, kuat=0.25)
t_sakit = w('s01', 'terserang')
for n, k in enumerate(sakit):
    x, y = pos11[k]
    G, _, _ = ds.orang(H(0, x, y), ds.MERAH, z=ds.Z_CETAK + 0.004)
    ds.muncul(G, t_sakit + 0.1 * n, 0.25, bunyi=None)
    ds.termometer(H(0, x + 0.055, y + 0.05), t_sakit + 0.1 * n + 0.15, skala=0.55)
ds.judul('6 DARI 11', H(0, -0.46, -2.88), w('s01', 'demam'), ukuran=0.08, bayang=ds.MERAH, font=ds.BULAT)
ds.cap('TIFOID', H(0, 0.3, -2.85), w('s01', 'tifoid'), rot=-9, ukuran=0.08)

# ================================================================== s02: penyelidikan (halaman 1)
t2 = w('s02', 'Airnya') - 0.3
halaman(1, t2, 'BAB 2 / PENYELIDIKAN')
melayang(t2, 19.1, 1, 0.0, 1.0, 1.035)
k1 = ds.kartu(H(1, -0.25, 0.42), (0.42, 0.4), w('s02', 'Airnya'), 'BUKTI 01', rot=-3)
ds.gelas((0, -0.02), parent=k1, skala=1.1, z=ds.Z_ATAS - ds.Z_KARTU)
ds.cap('BERSIH', H(1, -0.24, 0.32), w('s02', 'bersih') + 0.12, ds.KOBALT, rot=-10, ukuran=0.06, kilat_=0.15)
k2 = ds.kartu(H(1, 0.25, 0.42), (0.42, 0.4), w('s02', 'Makanannya'), 'BUKTI 02', rot=3)
ds.piring((0, -0.03), parent=k2, skala=1.15, z=ds.Z_ATAS - ds.Z_KARTU)
ds.cap('AMAN', H(1, 0.27, 0.32), w('s02', 'aman') + 0.1, ds.KOBALT, rot=7, ukuran=0.06, kilat_=0.15)
sop = ds.penyelidik(H(1, -0.24, -0.17), skala=0.68)
ds.naik(sop['grup'], w('s02', 'Lalu'), 0.5)
ds.boil(sop['dalam'], w('s02', 'Lalu'), S['s02'].t1)
ds.kedip(sop['mata'], [w('s02', 'sanitasi'), w('s02', 'satu') + 0.2])
ds.plat_nama('GEORGE SOPER', H(1, -0.24, -0.53), w('s02', 'George'), ukuran=0.036)
k3 = ds.kartu(H(1, 0.27, -0.2), (0.4, 0.44), w('s02', 'menemukan'), 'BUKTI 03', rot=2)
ds.bentuk(ds.elips(0.11, 0.08, 20, 0, 0, 0, math.pi), ds.TINTA, (0, -0.16), 0.0, parent=k3,
          z=ds.Z_ATAS - ds.Z_KARTU)
ds.bentuk(ds.elips(0.05, 0.055), ds.TINTA, (0, -0.03), 0.0, parent=k3, z=ds.Z_ATAS - ds.Z_KARTU)
ds.teks('?', (0.0, -0.07), 0.2, ds.KUNING, ds.BULAT, 'CENTER', z=ds.Z_ATAS - ds.Z_KARTU + 0.001, parent=k3)
# benang merah: paku 1 -> paku 2 -> paku 3
ds.tali([H(1, -0.25 - 0.01, 0.42 + 0.18), H(1, 0.25 + 0.01, 0.42 + 0.18), H(1, 0.27 - 0.007, -0.2 + 0.2)],
        w('s02', 'benang'), 0.45)
ds.kamera(w('s02', 'sang') - 0.25, X[1] + 0.2, -0.22, 1.55, ease='CUBIC')
ds.kamera(S['s02'].t1, X[1] + 0.21, -0.22, 1.6, ease='SINE')
ds.cap('TERSANGKA', H(1, 0.27, -0.33), w('s02', 'masak'), rot=-7, ukuran=0.055)

# ================================================================== s03: Mary Mallon (halaman 2)
t3 = w('s03', 'Namanya') - 0.25
halaman(2, t3, 'BAB 3 / TERSANGKA')
ds.pengukur_tinggi(H(2, 0, -0.15), 0.86, 0.95, t=t3 + 0.1)
mary = ds.mary(H(2, 0, 0.19), skala=0.85)
ds.naik(mary['grup'], w('s03', 'Namanya'), 0.45)
ds.boil(mary['dalam'], w('s03', 'Namanya'), S['s03'].t1)
ds.kedip(mary['mata'], [w('s03', 'pun') + 0.1, w('s03', 'ia', 2) + 0.05])
t_foto = w('s03', 'Mary')
ds.plat_nama('MARY MALLON', H(2, 0, -0.09), t_foto - 0.25, ukuran=0.055)
ds.kilat(t_foto, 0.45, 0.35)
ds.sn.bunyi(t_foto, 'jepret', 0.9)
melayang(t3, w('s03', 'Ke') - 0.1, 2, 0.0, 1.0, 1.04)
# riwayat kerja: 7 rumah tangga (1900-1907), semuanya kena tifoid
ds.kamera(w('s03', 'Ke') + 0.2, X[2], -2.45, 1.0, ease='CUBIC')
ds.kamera(w('s03', 'Padahal') - 0.3, X[2], -2.47, 1.03, ease='SINE')
ds.judul('7 RUMAH, 7 WABAH', H(2, -0.46, -1.77), w('s03', 'bekerja'), ukuran=0.07, bayang=ds.MERAH)
TAHUN = ['1900', '1901', '1902', '1904', '1906', '1906', '1907']
pos7 = [(-0.36 + 0.24 * k, -2.27) for k in range(4)] + [(-0.24 + 0.24 * k, -2.69) for k in range(3)]
for k, (x, y) in enumerate(pos7):
    ds.rumah(H(2, x, y), lebar=0.19, t=w('s03', 'Ke') + 0.3 + 0.1 * k)
    tt = ds.teks(TAHUN[k], H(2, x, y - 0.045), 0.026, ds.TINTA, ds.sn.MONO, 'CENTER')
    ds.muncul(tt, w('s03', 'Ke') + 0.4 + 0.1 * k, 0.25, bunyi=None)
    ds.termometer(H(2, x + 0.1, y + 0.1), w('s03', 'tifoid') + 0.13 * k, skala=0.5)
ds.kamera(w('s03', 'Padahal') + 0.25, X[2], 0.03, 1.08, ease='CUBIC')
ds.kamera(S['s03'].t1, X[2], 0.03, 1.12, ease='SINE')
ds.termometer(H(2, 0.33, 0.42), w('s03', 'tidak'), panas=False, skala=1.3)
ds.cap('TIDAK SAKIT', H(2, 0, -0.33), w('s03', 'sakit'), ds.KOBALT, rot=-6, ukuran=0.075)

# ================================================================== s04: pembawa tanpa gejala (halaman 3 & 4)
t4 = w('s04', 'Mary') - 0.35
halaman(3, t4, 'BAB 4 / PEMBAWA')
melayang(t4, w('s04', 'Bakteri') - 0.45, 3, 0.0, 1.0, 1.04)
m4 = ds.mary(H(3, 0, -0.02), skala=1.0)
ds.naik(m4['grup'], t4 + 0.15, 0.5)
ds.boil(m4['dalam'], t4, w('s04', 'Bakteri'))
ds.kedip(m4['mata'], [w('s04', 'adalah') + 0.2])
ds.judul('PEMBAWA', H(3, -0.46, 0.66), w('s04', 'pembawa'), ukuran=0.1)
ds.cap('TANPA GEJALA', H(3, 0, -0.32), w('s04', 'gejala'), rot=-8, ukuran=0.08, kuat=1.2)
# hentak masuk ke tangan Mary, lalu sapu ke halaman tangan besar
t_masuk = w('s04', 'Bakteri') - 0.45
ds.kamera(t_masuk + 0.3, X[3] + 0.215, -0.24, 2.6, ease='EXPO', arah='EASE_IN')
t5 = w('s04', 'Bakteri') - 0.1
ds.sapu(t5, ds.MERAH)
ds.kamera(t5, X[4], 0.02, 1.0, potong=True)
melayang(t5, S['s04'].t1, 4, 0.02, 1.0, 1.05)
tg = ds.tangan_besar(H(4, -0.15, 0.08), skala=1.3)
ds.judul('SALMONELLA TYPHI', H(4, -0.47, 0.8), w('s04', 'Salmonella'), ukuran=0.068, bayang=ds.MERAH)
rng = random.Random(7)
bak = []
for k in range(7):
    x, y = -0.15 + rng.uniform(-0.13, 0.11), 0.03 + rng.uniform(-0.12, 0.17)
    b = ds.bakteri(H(4, x, y), rot=rng.uniform(0, 180), skala=0.7, t=w('s04', 'Salmonella') + 0.09 * k)
    ds.sn.bunyi(w('s04', 'Salmonella') + 0.09 * k, 'pop', 0.2)
    bak.append(b)
# goyang hidup
for k, b in enumerate(bak):
    r0 = b.rotation_euler.z
    for j in range(int((S['s04'].t1 - w('s04', 'hidup')) / 0.5)):
        t = w('s04', 'hidup') + j * 0.5 + 0.07 * k
        mk.kf(b, 'rotation_euler', t, (0, 0, r0 + math.radians(8 if j % 2 else -8)), 'SINE', 'EASE_IN_OUT')
pr = ds.piring(H(4, 0.25, -0.43), skala=1.6)
ds.naik(pr, w('s04', 'berpindah'), 0.4)
ds.panah(H(4, 0.06, -0.12), H(4, 0.2, -0.3), w('s04', 'lewat'))
for k in (1, 3, 5):
    b = bak[k]
    p = tuple(b.location)
    tk = w('s04', 'makanan') + 0.08 * k
    mk.kf(b, 'location', tk, p, 'BACK', 'EASE_IN_OUT')
    mk.kf(b, 'location', tk + 0.45, (X[4] + 0.2 + 0.05 * (k - 3), -0.36 + 0.01 * k, ds.Z_ATAS + 0.004),
          'BACK', 'EASE_IN_OUT')
    mk.kf(b, 'scale', tk + 0.45, (0.5, 0.5, 0.5), 'BACK', 'EASE_IN_OUT')
ds.cap('TERCEMAR', H(4, 0.25, -0.2), w('s04', 'sajikan'), rot=6, ukuran=0.06)

# ================================================================== s05: isolasi dan nama lain (halaman 5)
t6 = w('s05', 'Tahun') - 0.3
halaman(5, t6, 'BAB 5 / ISOLASI')
melayang(t6, w('s05', 'Setelah') - 0.2, 5, 0.0, 1.0, 1.03)
ds.angka('1907', H(5, -0.47, 0.32), w('s05', 'sembilan'), ukuran=0.42)
air = ds.bentuk(ds.kotak_bulat(0.92, 0.42, 0.03), None, H(5, 0, -0.14), 0.007, z=ds.Z_PETA,
                bahan=ds.ht('#cfe0f2', ds.KOBALT, 0.12, 0.12, langkah=0.02))
ds.muncul(air, w('s05', 'diisolasi') - 0.2, 0.35, bunyi=None)
pulau = ds.bentuk([(-0.13, -0.03), (-0.06, -0.07), (0.07, -0.06), (0.14, -0.01), (0.1, 0.05), (0.0, 0.07),
                   (-0.1, 0.05)], ds.KUNING, H(5, 0.14, -0.16), 0.007, z=ds.Z_PETA + 0.002)
ds.muncul(pulau, w('s05', 'Pulau'), 0.35)
lp = ds.teks('PULAU NORTH BROTHER', H(5, 0.14, -0.29), 0.026, ds.TINTA, ds.sn.MONO, 'CENTER')
ds.muncul(lp, w('s05', 'North'), 0.3, bunyi='ketik')
m5 = ds.mary(H(5, 0.14, -0.1), skala=0.16, z=ds.Z_ATAS)
ds.naik(m5['grup'], w('s05', 'diisolasi'), 0.25)
ds.cap('DIISOLASI', H(5, -0.2, -0.09), w('s05', 'Brother'), rot=-10, ukuran=0.06)
# turun: dilepas, memasak lagi dengan nama lain
ds.kamera(w('s05', 'Setelah') + 0.25, X[5], -2.47, 1.0, ease='CUBIC')
melayang(w('s05', 'Setelah') + 0.25, S['s05'].t1, 5, -2.47, 1.0, 1.03)
ds.judul('1910: DILEPAS', H(5, -0.46, -1.71), w('s05', 'dilepas'), ukuran=0.08, font=ds.BULAT)
kn = ds.kartu(H(5, 0, -1.95), (0.8, 0.22), w('s05', 'memasak') - 0.1, 'NAMA', rot=-1)
ds.teks('MARY MALLON', (0, -0.05), 0.07, ds.TINTA, ds.BULAT, 'CENTER', z=ds.Z_ATAS - ds.Z_KARTU, parent=kn)
ds.redaksi(H(5, 0, -1.98), 0.68, 0.1, w('s05', 'nama'))
nb = ds.teks('MARY BROWN', H(5, 0, -2.21), 0.085, ds.MERAH, ds.TANGAN, 'CENTER', rot=math.radians(-3))
ds.muncul(nb, w('s05', 'lain'), 0.35, bunyi='ketik')
rs = ds.rumah(H(5, 0, -2.83), lebar=0.46, t=w('s05', 'rumah') - 0.15)
ds.bentuk([(-0.015, -0.05), (0.015, -0.05), (0.015, -0.015), (0.05, -0.015), (0.05, 0.015), (0.015, 0.015),
           (0.015, 0.05), (-0.015, 0.05), (-0.015, 0.015), (-0.05, 0.015), (-0.05, -0.015), (-0.015, -0.015)],
          ds.MERAH, (0, 0.33), 0.005, parent=rs, halus=False, z=0.004)
lr = ds.teks('RUMAH SAKIT BERSALIN, 1915', H(5, 0, -2.91), 0.026, ds.TINTA, ds.sn.MONO, 'CENTER')
ds.muncul(lr, w('s05', 'bersalin'), 0.3, bunyi='ketik')
for k, (x, y) in enumerate([(-0.33, -2.57), (0.33, -2.59), (-0.36, -2.77), (0.36, -2.77)]):
    ds.termometer(H(5, x, y), w('s05', 'wabah') + 0.12 * k, skala=0.7)
ds.cap('WABAH', H(5, 0.16, -2.51), w('s05', 'bersalin') + 0.35, rot=-8, ukuran=0.07)

# ================================================================== s06: 26 tahun, 51 kasus (halaman 6)
t7 = w('s06', 'Ia') - 0.3
halaman(6, t7, 'BAB 6 / ANGKA')
melayang(t7, w('s06', 'Sedikitnya') - 0.3, 6, 0.0, 1.0, 1.035)
ds.judul('DIISOLASI', H(6, -0.46, 0.68), w('s06', 'diisolasi'), ukuran=0.1)
ds.coret_tally(H(6, -0.42, 0.44), 26, w('s06', 'dua'), jeda=0.055, kolom=20, jarak=0.03)
ds.angka('26', H(6, -0.47, -0.02), w('s06', 'enam'), ukuran=0.36)
th = ds.teks('TAHUN', H(6, -0.06, 0.0), 0.085, ds.TINTA, ds.sn.DIN)
ds.muncul(th, w('s06', 'tahun'), 0.3)
ds.judul('WAFAT 1938', H(6, -0.46, -0.24), w('s06', 'sembilan'), ukuran=0.075, bayang=ds.MERAH, font=ds.BULAT)
ds.kamera(w('s06', 'Sedikitnya') + 0.1, X[6], -2.45, 1.0, ease='CUBIC')
melayang(w('s06', 'Sedikitnya') + 0.1, S['s06'].t1, 6, -2.45, 1.0, 1.03)
t_51 = w('s06', 'lima')
for k in range(51):
    r, c = divmod(k, 9)
    G, _, _ = ds.orang(H(6, -0.38 + 0.095 * c, -1.97 - 0.11 * r), ds.MERAH, skala=0.62)
    ds.muncul(G, t_51 + 0.022 * k, 0.22, bunyi='ketik' if k % 6 == 0 else None, kuat=0.3)
ds.angka('51', H(6, -0.47, -1.81), w('s06', 'kasus'), ukuran=0.3)
ks = ds.teks('KASUS', H(6, -0.1, -1.79), 0.085, ds.TINTA, ds.sn.DIN)
ds.muncul(ks, w('s06', 'kasus') + 0.2, 0.3)

# ================================================================== s07: dua pelajaran (halaman 7)
t8 = w('s07', 'Kasus') - 0.3
halaman(7, t8, 'BAB 7 / PELAJARAN')
melayang(t8, w('s07', 'pasiennya') - 0.2, 7, 0.0, 0.98, 1.0)
ds.judul('DUA PELAJARAN', H(7, -0.46, 0.66), w('s07', 'mengajarkan'), ukuran=0.09)
c1 = ds.kartu(H(7, 0, 0.32), (0.92, 0.32), w('s07', 'orang'), '01', rot=-1.5)
o1, _, _ = ds.orang((-0.32, -0.02), ds.KOBALT, skala=1.6, parent=c1, z=ds.Z_ATAS - ds.Z_KARTU)
ds.teks('TAMPAK SEHAT,', (-0.18, 0.01), 0.055, ds.TINTA, ds.sn.DIN, z=ds.Z_ATAS - ds.Z_KARTU, parent=c1)
ds.teks('BISA MENULAR', (-0.18, -0.07), 0.055, ds.MERAH, ds.sn.DIN, z=ds.Z_ATAS - ds.Z_KARTU, parent=c1)
for k, (x, y) in enumerate([(-0.4, 0.07), (-0.24, 0.06), (-0.37, -0.1)]):
    ds.bakteri((x, y), rot=40 * k, skala=0.3, parent=c1, z=ds.Z_ATAS - ds.Z_KARTU + 0.002,
               t=w('s07', 'menularkan') + 0.1 * k)
c2 = ds.kartu(H(7, 0, -0.1), (0.92, 0.32), w('s07', 'dan'), '02', rot=1.5)
ds.teks('KESEHATAN MASYARAKAT', (-0.15, 0.01), 0.04, ds.TINTA, ds.sn.DIN, z=ds.Z_ATAS - ds.Z_KARTU, parent=c2)
ds.teks('ADIL BAGI PASIEN', (-0.15, -0.07), 0.055, ds.KOBALT, ds.sn.DIN, z=ds.Z_ATAS - ds.Z_KARTU, parent=c2)
# timbangan
zt = ds.Z_ATAS - ds.Z_KARTU
ds.bentuk(ds.kotak_bulat(0.012, 0.15, 0.004), ds.TINTA, (-0.32, -0.015), 0, parent=c2, z=zt)
ds.bentuk(ds.kotak_bulat(0.22, 0.012, 0.004), ds.TINTA, (-0.32, 0.055), 0, parent=c2, z=zt + 0.0005)
ds.bentuk(ds.kotak_bulat(0.08, 0.012, 0.004), ds.TINTA, (-0.32, -0.09), 0, parent=c2, z=zt)
for x in (-0.42, -0.22):
    ds.bentuk(ds.elips(0.04, 0.02, 16, 0, 0, math.pi, 2 * math.pi), ds.KUNING, (x, -0.0), 0.005, parent=c2,
              z=zt + 0.001)
ds.cap('ADIL', H(7, 0.33, -0.2), w('s07', 'adil'), ds.KOBALT, rot=-9, ukuran=0.06, kilat_=0.15)
ds.plat_nama('MARY MALLON  1869-1938', H(7, 0, -0.46), w('s07', 'bagi'), ukuran=0.042)
ds.kamera(S['s07'].t1, X[7], -0.03, 1.02, ease='SINE')
