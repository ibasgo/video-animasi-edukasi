# Harapan hidup Indonesia 1970–2024 — gaya dataviz (portrait). Data: data.json (Bank Dunia / UN WPP, CC BY 4.0).
import json, os
D = dict(json.load(open(os.path.join(PROYEK, 'data.json')))['data'])
S = {k: film.shot(k) for k in film.order}
w = lambda sid, kata, ke=1: S[sid].word(kata, ke)

dv.kertas(0.9, 1.4, (0.1, 0.1))
G = dv.Grafik((0.0, 0.0), 0.2, 0.22, (1968, 2026), (50, 75))
P = dv.pensil(dv.BIRU)
NADA = lambda v: dv.nada_dari(v, (52, 72))
WARNA = lambda v: dv.warna_nilai(v, 62, 10)

# ---- judul & sumber (ditulis saat masih dekat, terlihat saat kamera mundur)
dv.judul('Angka harapan hidup, Indonesia', (-0.01, 0.255), 0.3)
dv.teks('Sumber: Bank Dunia (UN World Population Prospects)', (-0.01, -0.017), 0.0042, dv.TINTA, t=6.0)

# ---- s01: satu tanda = satu fakta
G.titik(1970, D[1970], w('s01', 'sembilan'), WARNA(D[1970]), r=0.0028, nada=NADA(D[1970]))
X70 = G.p(1970, D[1970])
dv.catatan('lahir 1970: 53 tahun', (X70[0] + 0.012, X70[1] + 0.022), w('s01', 'diperkirakan'), ke=X70)
G.sumbu_y(w('s01', 'tahun', 2), [50, 55, 60, 65, 70, 75], satuan='tahun', dur=0.9)
G.sumbu_x(w('s01', 'tahun', 2) + 0.4, [1970, 1980, 1990, 2000, 2010, 2020], dur=1.0)

# ---- jadwal garis: tiap tahun punya waktu tibanya
waktu = {1970: w('s01', 'sembilan')}
def rentang(th0, th1, t0, t1):
    for i, th in enumerate(range(th0, th1 + 1)):
        waktu[th] = t0 + (t1 - t0) * i / max(1, th1 - th0)
rentang(1971, 2002, w('s02', 'tahun'), w('s02', 'berhenti'))
waktu[2003] = w('s03', 'Sampai'); waktu[2004] = w('s03', 'empat')
waktu[2005] = w('s03', 'tahun')
rentang(2006, 2019, w('s04', 'naik'), w('s04', 'puluh'))
waktu[2020] = w('s05', 'Dua'); waktu[2021] = w('s05', 'berturut-turut')
waktu[2022] = w('s06', 'Sekarang'); waktu[2023] = w('s06', 'Sekarang') + 0.45; waktu[2024] = w('s06', 'tujuh')
th = sorted(D)
G.garis_data([(y, D[y]) for y in th], [waktu[y] for y in th])
for y in th[1:]:
    if y % 2 == 0 and y not in (2004, 2020, 2024):
        sn.bunyi(waktu[y], f'plonk@{NADA(D[y]):.0f}', 0.22)       # sonifikasi tipis di sepanjang garis

# ---- s03: tsunami (pensil merah)
dv.pensil_ganti(w('s03', 'dua') - 0.1, dv.MERAH)
G.titik(2004, D[2004], waktu[2004], WARNA(D[2004]), nada=NADA(D[2004]))
X04 = G.p(2004, D[2004])
dv.catatan('tsunami Aceh', (X04[0] - 0.045, X04[1] - 0.03), w('s03', 'Tsunami'), ke=X04, warna=dv.MERAH)

# ---- s04: naik lagi sampai 70 (pensil biru)
dv.pensil_ganti(w('s04', 'Lalu'), dv.BIRU)
G.titik(2019, D[2019], waktu[2019], WARNA(D[2019]), nada=NADA(D[2019]))
X19 = G.p(2019, D[2019])
dv.catatan('70 tahun', (X19[0] - 0.05, X19[1] + 0.018), w('s04', 'pada'), ke=X19)

# ---- s05: pandemi (hening sebelumnya, pensil merah, dua tanda lambat)
dv.pensil_ganti(w('s05', 'pandemi'), dv.MERAH)
for y in (2020, 2021):
    G.titik(y, D[y], waktu[y], WARNA(D[y]), r=0.0026, nada=NADA(D[y]))
X21 = G.p(2021, D[2021])
dv.catatan('pandemi: -2,8 tahun', (X21[0] - 0.068, X21[1] - 0.026), w('s05', 'garisnya'), ke=X21, warna=dv.MERAH)

# ---- s06: bangkit, lalu kurung +18 tahun pada gambaran utuh
dv.pensil_ganti(w('s06', 'Sekarang') - 0.15, dv.BIRU)
G.titik(2024, D[2024], waktu[2024], WARNA(D[2024]), r=0.003, nada=NADA(D[2024]))
X24 = G.p(2024, D[2024])
tb = w('s06', 'Delapan')
acuan = sn.garis_putus([(X70[0], X70[1], dv.Z_GRID), (X24[0] + 0.006, X70[1], dv.Z_GRID)], 0.0005,
                       dv.M(dv.BIRU), panjang=0.004, jarak=0.003)
sn.gambar(acuan, tb - 0.2, 0.6)
kurung = sn.garis([(X24[0] + 0.006, X70[1] + 0.001, dv.Z_TINTA), (X24[0] + 0.006, X24[1] - 0.004, dv.Z_TINTA)],
                  0.0008, dv.M(dv.BIRU))
sn.gambar(kurung, tb + 0.3, 0.6)
dv.catatan('+18 tahun', (X24[0] - 0.026, (X70[1] + X24[1]) / 2), tb + 0.5, ukuran=0.0095)
t_bayi = w('s06', 'bayi')
g70 = G.titik(1970, D[1970], t_bayi, WARNA(D[1970]), r=0.0034, riak=True, nada=NADA(D[1970]), cincin=True)

# ---- s07: dua kali jatuh berdenyut, lalu pensil pergi dan kamera mendekat ke 2024
for y in (2004, 2021):
    rk = G.titik(y, D[y], w('s07', 'jatuh') + (0.25 if y == 2021 else 0), WARNA(D[y]), r=0.0034, nada=NADA(D[y]))
dv.pensil_keluar(w('s07', 'bangkit') - 0.2, (0.32, -0.12, 0.06))
G.titik(2024, D[2024], w('s07', 'bangkit'), WARNA(D[2024]), r=0.0042, nada=NADA(D[2024]) + 12)

# ---- pensil: masuk dari kanan bawah
dv._pensil_kunci(0.0, (0.25, -0.1, 0.05))

# ---- kamera 2D
K = dv.kamera
ikut = lambda th_, t_, h_=0.3, dy=0.0: K(t_, G.p(th_, D[th_])[0], G.p(th_, D[th_])[1] + dy, h_)
K(0.0, X70[0] + 0.02, X70[1] + 0.012, 0.17)
K(w('s01', 'hidup'), X70[0] + 0.026, X70[1] + 0.014, 0.18)
K(w('s01', 'tahun', 2) + 1.2, 0.05, 0.07, 0.36)
ikut(1978, w('s02', 'naik'), 0.32)
ikut(1998, w('s02', 'berhenti'), 0.32)
ikut(2004, w('s03', 'Tsunami'), 0.26, -0.01)
ikut(2006, w('s03', 'saja'), 0.27)
ikut(2016, w('s04', 'tujuh'), 0.3)
ikut(2019, w('s05', 'Kemudian'), 0.3)
ikut(2020, w('s05', 'pandemi') + 0.25, 0.21, -0.01)         # dorong cepat
ikut(2021, w('s05', 'tiga'), 0.2, -0.014)
ikut(2022, w('s06', 'tujuh'), 0.2)
K(w('s06', 'Delapan') - 0.1, 0.105, 0.09, dv.tinggi_untuk(0.43))   # gambaran utuh
K(w('s07', 'Tapi'), 0.106, 0.092, dv.tinggi_untuk(0.42))
K(film.total + 1.6, X24[0] - 0.014, X24[1] - 0.01, 0.2)
