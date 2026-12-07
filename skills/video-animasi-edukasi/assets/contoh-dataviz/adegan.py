# Harapan hidup Indonesia 1970–2024 — gaya dataviz (portrait 9:16).
# Data: data.json (Bank Dunia SP.DYN.LE00.IN, dari UN World Population Prospects, CC BY 4.0).
# Rancangan: rancangan.md. Satu titik per tahun; warna = perubahan dari tahun sebelumnya (biru naik, merah turun).
import json, os
D = dict((int(k), v) for k, v in json.load(open(os.path.join(PROYEK, 'data.json')))['data'])
S = {k: film.shot(k) for k in film.order}
w = lambda sid, kata, ke=1: S[sid].word(kata, ke)
TH = sorted(D)

# ------------------------------------------------------------------ tata letak (meter, kertas di z=0)
# Plot tinggi untuk layar portrait: 0,165 x 0,21. Gambaran utuh = lebar bingkai 0,205 (plot mengisi ±85 %).
dv.kertas()
G = dv.Grafik((0.0, 0.0), 0.165, 0.21, (1968, 2028), (50, 74))
P = dv.pensil(dv.BIRU)
UTUH = dict(cx=0.08, cy=0.094, h=dv.tinggi_lebar(0.205))

delta = lambda x: D[x] - D[x - 1] if x - 1 in D else 0.0
WARNA = lambda x, y: dv.warna_nilai(delta(x), 0.0, 2.0) if x - 1 in D else dv.TINTA   # titik awal: tinta
NADA = lambda x, y: dv.nada_dari(y, (52, 72))
pt = lambda x: G.p(x, D[x])

# ------------------------------------------------------------------ jadwal titik: ritme = data
waktu = {1970: w('s01', 'sembilan')}
def jadwal(th0, th1, t0, t1, cepat=1.0):
    """Tahun th0..th1 tiba antara t0 dan t1; cepat > 1 = makin rapat ke ujung (percepatan)."""
    n = th1 - th0
    for i, th in enumerate(range(th0, th1 + 1)):
        u = i / max(1, n)
        waktu[th] = t0 + (t1 - t0) * (u ** (1 / cepat))
jadwal(1971, 1980, w('s02', 'naik'), w('s02', 'Pelan') - 0.05)            # tenang, satu per ketukan
jadwal(1981, 2002, w('s02', 'Pelan') + 0.25, w('s02', 'berhenti') + 0.5, 1.5)   # makin rapat
waktu[2003] = w('s03', 'Sampai')
waktu[2004] = w('s03', 'empat')                                          # jatuh (tsunami)
waktu[2005] = w('s03', 'saja')                                           # pulih
jadwal(2006, 2018, w('s04', 'naik'), w('s04', 'tujuh'), 1.4)
waktu[2019] = w('s04', 'tahun')
waktu[2020] = w('s05', 'Dua')                                            # pandemi
waktu[2021] = w('s05', 'berturut-turut') + 0.35
waktu[2022] = w('s06', 'Sekarang')
waktu[2023] = w('s06', 'Sekarang') + 0.4
waktu[2024] = w('s06', 'satu')

# ------------------------------------------------------------------ s01: satu titik, satu kehidupan
X70 = pt(1970)
dv._pensil_kunci(0.0, (0.045, -0.022, 0.02))                              # pensil masuk dari kanan bawah
dv.catatan('lahir 1970: 53 tahun', (0.016, 0.0125), w('s01', 'diperkirakan'), ke=X70, ukuran=0.0078)
G.sumbu_y(w('s01', 'tahun', 2), [50, 55, 60, 65, 70], satuan='tahun', dur=0.9, ukuran=0.006)
G.sumbu_x(w('s01', 'tahun', 2) + 0.35, [1970, 1980, 1990, 2000, 2010, 2020], dur=1.0, ukuran=0.006)
t_judul = w('s01', 'tahun', 2) + 0.75
dv.judul('Harapan hidup', (-0.004, 0.251), t_judul, ukuran=0.019,
         sub='Indonesia, umur rata-rata saat lahir|per tahun: biru naik, merah turun')
dv.teks('Sumber: Bank Dunia / UN World Population Prospects (CC BY 4.0)', (0.163, 0.0045), 0.0031,
        dv.ABU, rata='RIGHT', t=t_judul + 0.8)

# ------------------------------------------------------------------ seluruh deret, tiap tahun bernada
PENTING = (1970, 2004, 2005, 2019, 2020, 2021, 2022, 2024)
T = G.deret([(x, D[x]) for x in TH], [waktu[x] for x in TH], WARNA, NADA, r=0.00125, keras=0.2,
            penting=PENTING)

# ------------------------------------------------------------------ s03: tsunami (pensil merah)
dv.pensil_ganti(w('s03', 'dua') - 0.05, dv.MERAH)
dv.catatan('2004: tsunami Aceh', (0.056, 0.108), w('s03', 'Tsunami'), ke=pt(2004), warna=dv.MERAH,
           coret='ombak')

# ------------------------------------------------------------------ s04: bangkit, 70 tahun (pensil biru)
dv.pensil_ganti(w('s04', 'Lalu'), dv.BIRU)
dv.catatan('2019: 70 tahun', (0.072, 0.196), w('s04', 'pada'), ke=pt(2019))

# ------------------------------------------------------------------ s05: pandemi (hening sebelumnya)
dv.pensil_ganti(w('s05', 'pandemi'), dv.MERAH)
dv.catatan('pandemi: -2,8 tahun', (0.084, 0.084), w('s05', 'berturut-turut') + 0.6, ke=pt(2021), warna=dv.MERAH)

# ------------------------------------------------------------------ s06: sekarang 71, kurung +18 tahun
dv.pensil_ganti(w('s06', 'Sekarang') - 0.2, dv.BIRU)
X24 = pt(2024)
tb = w('s06', 'Delapan')
xk = X24[0] + 0.0085
acuan = sn.garis_putus([(X70[0] + 0.003, X70[1], dv.Z_GRID), (xk, X70[1], dv.Z_GRID)], 0.0004,
                       dv.M(dv.BIRU), panjang=0.0025, jarak=0.002)
sn.gambar(acuan, tb - 0.25, 0.7)
kurung = sn.garis([(xk - 0.002, X70[1], dv.Z_TINTA), (xk, X70[1], dv.Z_TINTA), (xk, X24[1], dv.Z_TINTA),
                   (xk - 0.002, X24[1], dv.Z_TINTA)], 0.0006, dv.M(dv.BIRU))
sn.gambar(kurung, tb + 0.3, 0.6)
dv.catatan('+18 tahun', (0.108, 0.062), tb + 0.75, ukuran=0.0105, coret='bintang')
sn.denyut(T[1970], w('s06', 'bayi'), 0.5, 1.8)
sn.bunyi(w('s06', 'bayi'), f'plonk@{NADA(1970, D[1970]):.0f}', 0.4)

# ------------------------------------------------------------------ s07: bisa jatuh -> selalu bangkit
tj = w('s07', 'jatuh')
for i, x in enumerate((2004, 2020, 2021)):
    sn.denyut(T[x], tj + 0.18 * i, 0.45, 1.9)
    sn.bunyi(tj + 0.18 * i, f'plonk@{NADA(x, D[x]):.0f}', 0.35)
for i, x in enumerate((2005, 2022)):
    sn.denyut(T[x], w('s07', 'bangkit') + 0.2 * i, 0.45, 1.8)
dv._pensil_kunci(tj + 0.6, (X24[0] + 0.012, X24[1] - 0.02, 0.004))       # pensil menunggu dekat 2024
# jurus akhir: sel kosong 2025 — nilai berikutnya belum diketahui
kol, _ = G.sel_kosong(2025, w('s07', 'ini'), '2025', dur=0.8)
X25 = G.p(2025, 72.5)
dv.catatan('2025 ?', (X25[0] - 0.011, 0.2165), w('s07', 'selalu'), ukuran=0.0085)
dv.pensil_keluar(w('s07', 'lagi') + 0.3, (0.24, -0.1, 0.05))

# ------------------------------------------------------------------ kamera
ATAS = 0.213       # bingkai dekat di sisi kiri tidak boleh memotong judul/subjudul/satuan (mulai y 0,215)
def K(t, cx, cy, h, **kw):
    bw, bh = dv.bingkai(h)
    if h < UTUH['h'] * 0.9 and cx - bw / 2 < 0.12:
        cy = min(cy, ATAS - bh / 2)
    dv.kamera(t, cx, cy, h, **kw)
def ikut(x, t, lebar=0.11, kanan=0.6, naik=0.58):
    """Ikuti pensil: tanda terbaru di `kanan` lebar dan `naik` tinggi bingkai (di atas pita keterangan)."""
    h = dv.tinggi_lebar(lebar)
    bw, bh = dv.bingkai(h)
    X, Y, _ = pt(x)
    K(t, X - (kanan - 0.5) * bw, Y - (naik - 0.5) * bh, h)

# s01: sangat dekat titik 1970, lalu menyusuri catatan, lalu mundur ke gambaran utuh saat sumbu tumbuh
K(0.0, X70[0] + 0.006, X70[1] - 0.004, dv.tinggi_lebar(0.042))
K(w('s01', 'sembilan'), X70[0] + 0.008, X70[1] - 0.005, dv.tinggi_lebar(0.046))
K(w('s01', 'rata-rata'), X70[0] + 0.034, X70[1] - 0.006, dv.tinggi_lebar(0.08))
K(w('s01', 'tahun', 2) + 0.15, X70[0] + 0.045, X70[1] + 0.008, dv.tinggi_lebar(0.11))
K(t_judul + 0.35, UTUH['cx'], UTUH['cy'], UTUH['h'])
K(w('s02', 'naik') - 0.35, UTUH['cx'] + 0.001, UTUH['cy'] - 0.001, UTUH['h'] * 0.985)
# s02: dorong masuk dan ikuti pensil; makin cepat, makin mundur
ikut(1972, w('s02', 'naik') + 0.35, 0.1)
ikut(1980, w('s02', 'Pelan'), 0.11)
ikut(1996, waktu[1996], 0.13)
ikut(2002, waktu[2002] + 0.3, 0.13)
# s03: dorong cepat ke tsunami, lalu catatan
ikut(2003, w('s03', 'empat') - 0.15, 0.12)
ikut(2004, w('s03', 'empat') + 0.12, 0.085, 0.45, 0.62)
K(w('s03', 'Tsunami') + 0.3, 0.1, 0.125, dv.tinggi_lebar(0.09))
K(w('s03', 'saja') + 0.2, 0.102, 0.13, dv.tinggi_lebar(0.095))
# s04: naik lagi, ikuti pensil sampai 70
ikut(2008, w('s04', 'naik') + 0.4, 0.11)
ikut(2019, w('s04', 'tahun'), 0.1, 0.62, 0.6)
K(w('s04', 'belas') + 0.3, 0.115, 0.15, dv.tinggi_lebar(0.095))
# s05 (sesudah hening): dorong cepat ke pandemi, lalu catatan
K(w('s05', 'pandemi'), 0.125, 0.165, dv.tinggi_lebar(0.1))
ikut(2020, w('s05', 'Dua') + 0.1, 0.075, 0.55, 0.55)
K(w('s05', 'garisnya') + 0.3, 0.106, 0.12, dv.tinggi_lebar(0.105))
K(w('s05', 'tahun', 2) + 0.4, 0.107, 0.121, dv.tinggi_lebar(0.103))
# s06: sekarang 71 (dekat), lalu mundur ke gambaran utuh untuk +18 tahun
ikut(2022, w('s06', 'Sekarang') + 0.1, 0.08, 0.5, 0.55)
ikut(2024, w('s06', 'tahun'), 0.085, 0.45, 0.55)
K(tb + 0.3, UTUH['cx'], UTUH['cy'], UTUH['h'])
K(w('s06', 'puluh', 2), UTUH['cx'] + 0.002, UTUH['cy'] + 0.002, UTUH['h'] * 0.985)
# s07: JURUS BLENDER — kamera turun menyapu kertas, melihat sepanjang garis (DOF nyata)
X04, X21 = pt(2004), pt(2021)
arah = (X24[0] - X04[0], X24[1] - X04[1])
dv.kamera_rendah(w('s07', 'Garisnya') + 0.2, X04, arah, jarak=0.07, tinggi=0.03, f=40)
dv.kamera_rendah(w('s07', 'jatuh') + 0.3, (X04[0] + 0.02, X04[1] + 0.02, 0), arah, jarak=0.068,
                 tinggi=0.026, f=36)
dv.kamera_rendah(w('s07', 'Tapi') - 0.05, X21, arah, jarak=0.07, tinggi=0.028, f=40)
# naik kembali ke atas kertas, mendarat di sel kosong 2025
K(w('s07', 'ini') + 0.15, 0.172, 0.176, dv.tinggi_lebar(0.07))
K(film.total + 0.5, 0.172, 0.177, dv.tinggi_lebar(0.066))
K(film.total + 2.0, 0.172, 0.178, dv.tinggi_lebar(0.063))
