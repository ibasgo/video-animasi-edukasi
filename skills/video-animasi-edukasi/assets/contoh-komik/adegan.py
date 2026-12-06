# Typhoid Mary — gaya komik-noir (portrait 9:16)
# Set: A x=0 rumah Oyster Bay · B x=20 dapur · C x=40 papan detektif · D x=60 tangan & makanan · E x=80 pulau
R = random.Random(11)
S = {k: film.shot(k) for k in film.order}
rad = math.radians
K = sn.kamera
KM = sn.bahan_komik
PUTIH, ABU, GELAP = KM('#f4efe6'), KM('#b9b2a6'), KM('#6d6860')
ORANYE = sn.bahan_aksen(sn.KUNING)   # aksen kuning (acuan noir)
MERAH = sn.bahan_aksen('#d1361f')
HITAM = sn.bahan_aksen('#141414')
KUNING = sn.bahan_aksen('#ffd27a', 1.5)

ld = bpy.data.lights.new('matahari', 'SUN'); ld.energy = 3.2; ld.angle = rad(1.5)
lo = bpy.data.objects.new('matahari', ld); film.col.objects.link(lo)
lo.rotation_euler = (rad(52), rad(0), rad(-38))


def orang(pos, s=1.0, m=PUTIH, topi=None, nama='orang'):
    g = sn.grup(pos, nama=nama)
    sn.silinder(0.07 * s, 0.2 * s, (0, 0, 0), m, n=20, parent=g, r2=0.05 * s)
    sn.bola(0.055 * s, (0, 0, 0.26 * s), m, parent=g)
    if topi == 'fedora':
        sn.silinder(0.085 * s, 0.008 * s, (0, 0, 0.29 * s), HITAM, n=24, parent=g)
        sn.silinder(0.05 * s, 0.05 * s, (0, 0, 0.295 * s), HITAM, n=24, parent=g)
    elif topi == 'koki':
        sn.silinder(0.045 * s, 0.07 * s, (0, 0, 0.3 * s), PUTIH, n=20, parent=g)
        sn.bola(0.055 * s, (0, 0, 0.385 * s), PUTIH, parent=g)
    return g


def potong(t, lama, baru):
    """Potong ke panel berikutnya: tahan posisi lama sampai t, lalu lompat."""
    mk.kf(film.cam, 'location', t - 0.04, lama[0], 'CONSTANT')
    mk.kf(film.fokus, 'location', t - 0.04, lama[1], 'CONSTANT')
    K(t, *baru)


# ================================================================ A: rumah Oyster Bay (s01, s07)
s = S['s01']
sn.kotak((3.4, 2.6, 0.05), (0, 0.2, -0.05), ABU)
rumah = sn.grup((0, 0.5, 0), nama='rumah')
sn.kotak((1.5, 0.8, 0.75), (0, 0, 0), PUTIH, parent=rumah)
sn.prisma([(-0.85, 0), (0.85, 0), (0, 0.45)], 0.9, (0, 0.45, 0.75), GELAP, parent=rumah, rot=(90, 0, 0))
sn.kotak((0.2, 0.02, 0.36), (0, -0.405, 0), HITAM, parent=rumah)
jendela = []
for x in (-0.55, -0.3, 0.3, 0.55):
    for z in (0.12, 0.45):
        if abs(x) < 0.4 and z < 0.3:
            continue
        jendela.append(sn.kotak((0.14, 0.02, 0.16), (x, -0.405, z), KUNING, parent=rumah))
sn.bola(0.22, (1.5, 3.2, 2.3), sn.bahan_aksen('#efe9dd', 1.2), nama='bulan')
pion, sakit = [], []
for i in range(11):
    p = orang((-1.0 + i * 0.2, -0.55, 0), 1.0)
    pion.append(p)
    sn.tumbuh(p, 0.3 + i * 0.07, 0.35)
    o = orang((-1.0 + i * 0.2, -0.55, 0), 1.06, ORANYE, nama='sakit')
    sakit.append(o)
idx_sakit = [0, 2, 3, 6, 8, 9]
te = s.word('enam')
for k, i in enumerate(idx_sakit):
    sn.tumbuh(sakit[i], te + k * 0.15, 0.3)
    sn.susut(pion[i], te + k * 0.15 + 0.05, 0.12)   # jangan menumpuk dua benda berimpit (z-fighting = kedip)
    sn.susut(sakit[i], S['s02'].t0, 0.05)
sn.sfx('UHUK!', (0.75, -0.75, 0.75), s.word('terserang'), 0.22, t_akhir=s.t1 - 0.2)
K(0.0, (-2.4, -5.0, 1.7), (0, 0.2, 0.45), lens=40)
K(te, (-1.1, -3.2, 0.95), (0, -0.4, 0.3))
K(s.t1 - 0.05, (-0.7, -2.7, 0.7), (0, -0.5, 0.25))
lama = ((-0.7, -2.7, 0.7), (0, -0.5, 0.25))

# ================================================================ B: dapur (s02)
s = S['s02']
X = 20
sn.kotak((3.0, 2.4, 0.05), (X, 0.3, -0.05), GELAP)
sn.kotak((1.6, 0.9, 0.06), (X, 0, 0.7), PUTIH)
for dx in (-0.7, 0.7):
    for dy in (-0.35, 0.35):
        sn.kotak((0.06, 0.06, 0.7), (X + dx, dy, 0), ABU)
gelas = sn.silinder(0.07, 0.22, (X - 0.4, -0.1, 0.76), PUTIH, n=24)
piring = sn.silinder(0.2, 0.02, (X + 0.15, -0.05, 0.76), PUTIH, n=32)
makan = sn.bola(0.09, (X + 0.15, -0.05, 0.83), ABU)
sn.garis([(X, 0, 2.6), (X, 0, 1.95)], 0.01, HITAM, datar=False)
sn.silinder(0.25, 0.18, (X, 0, 1.8), HITAM, n=24, r2=0.05)
sn.bola(0.07, (X, 0, 1.78), KUNING)
sn.tumbuh(gelas, s.word('airnya'), 0.35); sn.denyut(gelas, s.word('bersih'), 0.4, 1.2)
sn.tumbuh(piring, s.word('makanannya'), 0.3); sn.tumbuh(makan, s.word('makanannya') + 0.15, 0.3)
soper = orang((X - 1.0, -0.55, 0), 2.6, topi='fedora', nama='soper')
sn.tumbuh(soper, s.word('penyelidik'), 0.4)
mary = orang((X + 1.0, 0.45, 0), 2.6, GELAP, topi='koki', nama='mary')
sn.tumbuh(mary, s.word('benang') - 0.3, 0.4)
benang = sn.garis([(X - 0.9, -0.5, 0.75), (X, -0.2, 1.05), (X + 0.95, 0.4, 0.8)], 0.012, MERAH, datar=False)
sn.gambar(benang, s.word('benang'), 0.9)
sn.sfx('!', (X + 1.0, 0.45, 1.35), s.word('juru'), 0.35)
sn.balon('Saya|sehat kok!', (X + 0.4, 0.45, 1.3), s.word('juru') + 0.7, s.t1 - 0.15, ukuran=0.065, ekor=(0.45, -0.75))
potong(s.t0, lama, ((X - 1.6, -3.4, 1.7), (X, 0, 0.85)))
K(s.word('penyelidik'), (X - 1.3, -2.9, 1.3), (X - 0.4, 0, 0.75))
K(s.word('juru'), (X - 0.2, -2.8, 1.35), (X + 0.6, 0.2, 0.75))
K(s.t1 - 0.05, (X + 0.1, -2.5, 1.25), (X + 0.8, 0.3, 0.75))
lama = ((X + 0.1, -2.5, 1.25), (X + 0.8, 0.3, 0.75))

# ================================================================ C: papan detektif (s03)
s = S['s03']
X = 40
sn.kotak((2.6, 0.06, 1.8), (X, 0.3, 1.2), GELAP, pusat_bawah=False)
pusat = sn.kotak((0.5, 0.02, 0.36), (X, 0.25, 1.2), PUTIH, pusat_bawah=False)
sn.teks3d('MARY', (X, 0.23, 1.22), 0.1, HITAM, font=sn.DIN, rot=(90, 0, 0))
sn.teks3d('MALLON', (X, 0.23, 1.1), 0.08, HITAM, font=sn.DIN, rot=(90, 0, 0))
sn.tumbuh(pusat, s.word('namanya'), 0.3)
tahun = [('1900', -0.85, 1.75), ('1901', 0.85, 1.75), ('1902', -0.95, 1.2), ('1904', 0.95, 1.2),
         ('1906', -0.8, 0.65), ('1906', 0.8, 0.65)]
tb = s.word('bekerja')
for k, (th, dx, z) in enumerate(tahun):
    c = sn.grup((X + dx, 0.25, z), nama='kartu')
    sn.kotak((0.34, 0.02, 0.24), (0, 0, 0), PUTIH, parent=c, pusat_bawah=False)
    sn.teks3d(th, (0, -0.02, -0.03), 0.08, HITAM, font=sn.DIN, rot=(90, 0, 0), parent=c)
    sn.bola(0.025, (0, -0.02, 0.1), ORANYE, parent=c)
    ta = tb - 0.3 + k * 0.28
    sn.tumbuh(c, ta, 0.3)
    tali = sn.garis([(X + dx, 0.22, z + 0.1), (X, 0.22, 1.3)], 0.01, MERAH, datar=False)
    sn.gambar(tali, ta + 0.2, 0.5)
cap = sn.teks3d('SEHAT?', (X, 0.2, 0.86), 0.16, ORANYE, font=sn.DIN, rot=(90, 8, 0), tebal=0.01)
sn.tumbuh(cap, s.word('padahal'), 0.3, ease='BACK')
potong(s.t0, lama, ((X - 0.4, -3.6, 1.5), (X, 0.3, 1.2)))
K(s.t1 - 0.05, (X + 0.2, -2.6, 1.3), (X, 0.3, 1.2))
lama = ((X + 0.2, -2.6, 1.3), (X, 0.3, 1.2))

# ================================================================ D: tangan & makanan (s04)
s = S['s04']
X = 60
sn.kotak((3.0, 2.4, 0.05), (X, 0.3, -0.05), GELAP)
mangkuk = sn.silinder(0.42, 0.22, (X + 0.25, 0, 0), PUTIH, n=40, r2=0.3)
for k in range(3):
    sn.bola(0.14, (X + 0.1 + k * 0.15, R.uniform(-0.08, 0.08), 0.24), PUTIH)
for k in range(4):
    sn.bola(0.06, (X + 0.05 + k * 0.12, -0.15, 0.3), ORANYE, skala=(1.6, 0.8, 0.6))
tangan = sn.grup((X - 0.55, -0.1, 0.85), rot=(0, rad(25), 0), nama='tangan')
sn.kotak((0.42, 0.14, 0.36), (0, 0, 0), PUTIH, parent=tangan, pusat_bawah=False, bevel=0.03)
for k in range(4):
    sn.silinder(0.04, 0.24, (-0.15 + k * 0.1, 0, 0.17), PUTIH, n=16, parent=tangan)
sn.tumbuh(tangan, s.t0 + 0.2, 0.4)
sn.ayun(tangan, s.t0 + 0.7, s.t1, amp=0.03)
tt = s.word('tangan')
bakteri = []
for k in range(16):
    p0 = (X - 0.55 + R.uniform(-0.18, 0.18), -0.2, 0.85 + R.uniform(-0.15, 0.15))
    b = sn.bola(0.022, p0, ORANYE, skala=(1, 1, 2.2))
    b.rotation_euler = (rad(R.uniform(0, 90)), rad(R.uniform(0, 90)), 0)
    sn.tumbuh(b, s.word('bakteri') + k * 0.04, 0.25)
    ta = tt + k * 0.06
    mk.kf(b, 'location', ta, p0, 'SINE', 'EASE_IN_OUT')
    mk.kf(b, 'location', ta + 0.5, (X - 0.1, -0.2, 0.75), 'SINE', 'EASE_IN_OUT')
    mk.kf(b, 'location', ta + 1.0, (X + 0.1 + R.uniform(-0.15, 0.25), R.uniform(-0.12, 0.05), 0.32), 'QUAD', 'EASE_OUT')
    bakteri.append(b)
potong(s.t0, lama, ((X - 1.2, -3.0, 1.5), (X - 0.2, 0, 0.6)))
K(s.word('bakteri'), (X - 1.0, -1.6, 1.1), (X - 0.5, -0.1, 0.8))
K(tt + 0.6, (X - 0.4, -2.0, 1.0), (X - 0.1, 0, 0.5))
K(s.t1 - 0.05, (X - 0.2, -2.2, 0.95), (X + 0.1, 0, 0.4))
sn.label(bakteri[0], 'Salmonella Typhi', s.word('bakteri') + 0.3, sub='bakteri penyebab tifoid', naik=1,
         t_akhir=tt)
lama = ((X - 0.2, -2.2, 0.95), (X + 0.1, 0, 0.4))

# ================================================================ E: pulau North Brother (s05, s06)
s = S['s05']
X = 80
sn.kotak((8.0, 8.0, 0.02), (X, 1.0, -0.06), KM('#8a929a'))
sn.silinder(0.95, 0.12, (X, 0, -0.05), ABU, n=48)
rs_pulau = sn.kotak((0.9, 0.5, 0.45), (X + 0.15, 0.25, 0.07), PUTIH)
for k in range(4):
    sn.kotak((0.1, 0.02, 0.12), (X - 0.15 + k * 0.2, -0.005, 0.25), HITAM)
sn.kotak((2.2, 2.2, 0.16), (X - 2.4, -1.4, -0.05), ABU)
rsb = sn.kotak((0.8, 0.6, 0.85), (X - 2.6, -1.0, 0.1), PUTIH)
salib = sn.grup((X - 2.6, -1.31, 0.75), nama='salib')
sn.kotak((0.2, 0.02, 0.06), (0, 0, 0), MERAH, parent=salib, pusat_bawah=False)
sn.kotak((0.06, 0.02, 0.2), (0, 0, 0), MERAH, parent=salib, pusat_bawah=False)
sn.tumbuh(rsb, s.word('rumah') - 0.6, 0.4, sumbu='z', ease='CUBIC'); sn.tumbuh(salib, s.word('rumah'), 0.3)
jendela_rs = [sn.kotak((0.12, 0.02, 0.14), (X - 2.85 + k * 0.25, -1.31, 0.35), KUNING) for k in range(3)]
for j in jendela_rs:
    sn.tumbuh(j, s.word('rumah') - 0.2, 0.2)
m2 = orang((X - 0.3, -0.45, 0.07), 1.3, GELAP, topi='koki', nama='mary_pulau')
sn.tumbuh(m2, s.t0 + 0.3, 0.3)
td = s.word('dilepas')
mk.kf(m2, 'location', td, (X - 0.3, -0.45, 0.07), 'CUBIC', 'EASE_IN_OUT')
mk.kf(m2, 'location', td + 1.6, (X - 2.0, -1.6, 0.11), 'CUBIC', 'EASE_IN_OUT')
sn.sfx('WABAH!', (X - 2.6, -1.5, 1.35), s.word('wabah'), 0.28)
for k in range(5):
    o = orang((X - 3.1 + k * 0.22, -2.2, 0.11), 1.0, ORANYE, nama='pasien')
    sn.tumbuh(o, s.word('wabah') + 0.2 + k * 0.1, 0.25)
potong(s.t0, lama, ((X - 0.8, -4.6, 2.4), (X - 0.2, -0.1, 0.2)))
K(td, (X - 1.6, -4.8, 2.2), (X - 1.0, -0.6, 0.25))
K(s.t1 - 0.4, (X - 2.4, -4.6, 1.8), (X - 2.3, -1.2, 0.45))
s = S['s06']
K(s.t0 + 1.2, (X - 0.4, -5.6, 2.6), (X - 0.8, -0.4, 0.7))
K(s.t1 - 0.05, (X - 0.6, -5.2, 2.4), (X - 0.8, -0.4, 0.8))
lama = ((X - 0.6, -5.2, 2.4), (X - 0.8, -0.4, 0.8))
a = sn.teks3d('26 TAHUN', (X - 0.6, -0.9, 1.45), 0.32, ORANYE, font=sn.DIN, tebal=0.03, hadap_kamera=True)
sn.tumbuh(a, s.word('dua'), 0.4)
b = sn.teks3d('51 KASUS', (X - 1.0, -0.9, 0.95), 0.32, MERAH, font=sn.DIN, tebal=0.03, hadap_kamera=True)
sn.tumbuh(b, s.word('lima'), 0.4)
sn.denyut(b, s.word('dikaitkan'), 0.4, 1.12)

# ================================================================ s07: kembali ke rumah (gema pembuka)
s = S['s07']
potong(s.t0, lama, ((-0.7, -2.7, 0.75), (0, -0.5, 0.25)))
K(film.total, (-2.6, -5.6, 1.9), (0, 0.15, 0.45))
tm = s.word('menularkan')
sn.tumbuh(sakit[5], tm, 0.35)
sn.denyut(pion[5], tm, 0.4, 1.3)
for j in jendela:
    sn.denyut(j, s.word('adil'), 0.5, 1.15)
