# Harapan hidup Indonesia 1970–2024 — gaya dataviz (portrait 9:16).
# Data: data.json (Bank Dunia SP.DYN.LE00.IN, dari UN World Population Prospects, CC BY 4.0).
# Rancangan: rancangan.md. Satu titik per tahun; warna = perubahan dari tahun sebelumnya (biru naik, merah turun).
import json, os
D = dict((int(k), v) for k, v in json.load(open(os.path.join(PROYEK, 'data.json')))['data'])
S = {k: film.shot(k) for k in film.order}
w = lambda sid, kata, ke=1: S[sid].word(kata, ke)
TH = sorted(D)

# ------------------------------------------------------------------ tata letak (meter, kertas di z=0)
# Plot tinggi untuk layar portrait: 0,165 x 0,21. Bingkai utuh menyertakan judul, sumbu, dan catatan.
dv.kertas()
G = dv.Grafik((0.0, 0.0), 0.165, 0.21, (1968, 2028), (50, 74))
dv.pensil(dv.BIRU, skala=0.50, sudut=82)
BATAS_UTUH = (-0.026, -0.017, 0.181, 0.268)
AMBANG_BINGKAI_DEKAT = 0.9 * dv.tinggi_lebar(0.205)

delta = lambda x: D[x] - D[x - 1] if x - 1 in D else 0.0
WARNA = lambda x, y: dv.warna_nilai(delta(x), 0.0, 2.0) if x - 1 in D else dv.TINTA   # titik awal: tinta
NADA = lambda x, y: dv.nada_dari(y, (52, 72))
pt = lambda x: G.p(x, D[x])

# ------------------------------------------------------------------ jadwal titik: ritme = data
waktu = {1970: 0.0}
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
BATAS_PEMBUKA = (X70[0] - 0.004, X70[1] - 0.008, X70[0] + 0.072, X70[1] + 0.033)
t_akhir_pembuka = w('s01', 'diperkirakan')
for objek in (
    dv.teks('INDONESIA · 1970', (X70[0] + 0.010, X70[1] + 0.022), 0.006, dv.ABU),
    dv.teks(f'{D[1970]:.0f} tahun', (X70[0] + 0.010, X70[1] + 0.008), 0.012,
            dv.TINTA, font=sn.SERIF_B),
):
    mk.tampil(objek, 0.0, t_akhir_pembuka)
dv._pensil_kunci(0.0, (X70[0] + 0.014, X70[1] - 0.008, 0.005))
dv._pensil_kunci(w('s01', 'sembilan'), X70)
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
T = G.deret([(x, D[x]) for x in TH], [waktu[x] for x in TH], WARNA, NADA, r=0.00125, keras=0.0,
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
selisih_pandemi = f'{D[2019] - D[2021]:.1f}'.replace('.', ',')
dv.catatan(f'pandemi: -{selisih_pandemi} tahun', (0.084, 0.084),
           w('s05', 'berturut-turut') + 0.6, ke=pt(2021), warna=dv.MERAH)

# Gambar sisipan memisahkan tiga nilai yang menjawab pertanyaan tentang pandemi.
t_fokus = w('s05', 'garisnya')
t_turun = w('s05', 'turun')
BATAS_PANDEMI = (0.578, 0.017, 0.785, 0.231)
fokus = dv.Grafik((0.609, 0.08), 0.137, 0.087, (2019, 2021), (66, 72))
dv.teks('Pandemi', (0.602, 0.205), 0.023, font=sn.SERIF_B)
dv.teks('HARAPAN HIDUP INDONESIA', (0.603, 0.185), 0.0077, dv.ABU)
fokus.sumbu_x(t_fokus, [2019, 2020, 2021], dur=0.25, ukuran=0.0085)
fokus.sumbu_y(t_fokus, [66, 68, 70, 72], dur=0.25, ukuran=0.008, satuan='tahun')
titik_fokus = [t_fokus + 0.08, t_turun, t_turun + 0.45]
tahun_fokus = (2019, 2020, 2021)
fokus.garis_data([(tahun, D[tahun]) for tahun in tahun_fokus], titik_fokus,
                 warna=dv.MERAH, tebal=0.0015, pensil=False)
for tahun, waktu_fokus in zip(tahun_fokus, titik_fokus):
    fokus.titik(tahun, D[tahun], waktu_fokus, dv.MERAH, r=0.0026, riak=False, keras=0, pensil=False)
    if tahun != 2020:
        x, y, _ = fokus.p(tahun, D[tahun])
        rata = 'CENTER'
        if tahun == 2019:
            x += 0.009
            rata = 'LEFT'
        dv.teks(f'{D[tahun]:.2f}'.replace('.', ','), (x, y + 0.009), 0.0105, dv.TINTA,
                font=sn.DIN, rata=rata, t=waktu_fokus)
dv.teks(f'Turun {selisih_pandemi} tahun', (0.602, 0.035), 0.020, dv.MERAH,
        font=sn.SERIF_B, t=titik_fokus[-1])
sn.bunyi(titik_fokus[-1], 'tik', 0.36)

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
t_penutup = w('s07', 'bangkit') + 0.25
ringkasan = dv.teks(f'{D[1970]:.0f} ke {D[2024]:.0f} tahun', (-0.002, -0.031), 0.015,
                    dv.TINTA, font=sn.SERIF_B)
mk.tampil(ringkasan, t_penutup)

# ------------------------------------------------------------------ kamera
ATAS = 0.213       # bingkai dekat di sisi kiri tidak boleh memotong judul/subjudul/satuan (mulai y 0,215)
def K(t, cx, cy, h, **kw):
    bw, bh = dv.bingkai(h)
    if h < AMBANG_BINGKAI_DEKAT and cx - bw / 2 < 0.12:
        cy = min(cy, ATAS - bh / 2)
    dv.kamera(t, cx, cy, h, **kw)
def ikut(x, t, lebar=0.11, kanan=0.6, naik=0.58):
    """Ikuti pensil: tanda terbaru di `kanan` lebar dan `naik` tinggi bingkai (di atas pita keterangan)."""
    h = dv.tinggi_lebar(lebar)
    bw, bh = dv.bingkai(h)
    X, Y, _ = pt(x)
    K(t, X - (kanan - 0.5) * bw, Y - (naik - 0.5) * bh, h)

# s01: sangat dekat titik 1970, lalu menyusuri catatan, lalu mundur ke gambaran utuh saat sumbu tumbuh
dv.kamera_muat(0.0, BATAS_PEMBUKA)
dv.kamera_muat(w('s01', 'sembilan'), BATAS_PEMBUKA)
K(w('s01', 'rata-rata'), X70[0] + 0.034, X70[1] - 0.006, dv.tinggi_lebar(0.08))
K(w('s01', 'tahun', 2) + 0.15, X70[0] + 0.045, X70[1] + 0.008, dv.tinggi_lebar(0.11))
dv.kamera_muat(t_judul + 0.35, BATAS_UTUH)
dv.kamera_muat(w('s02', 'naik') - 0.35, BATAS_UTUH)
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
# s05: potong dari grafik utama ke pembesaran tiga titik ketika penurunan disebut.
satu_frame = 1 / film.fps
dv.kamera_muat(w('s05', 'pandemi'), BATAS_UTUH)
dv.kamera_muat(t_fokus - satu_frame, BATAS_UTUH)
dv.kamera_muat(t_fokus, BATAS_PANDEMI)
dv.kamera_muat(S['s06'].t0 - satu_frame, BATAS_PANDEMI)
# s06: sekarang 71 (dekat), lalu mundur ke gambaran utuh untuk +18 tahun
dv.kamera_muat(S['s06'].t0, BATAS_UTUH)
ikut(2022, w('s06', 'Sekarang') + 0.1, 0.08, 0.5, 0.55)
ikut(2024, w('s06', 'tahun'), 0.085, 0.45, 0.55)
dv.kamera_muat(tb + 0.3, BATAS_UTUH)
dv.kamera_muat(w('s06', 'puluh', 2), BATAS_UTUH)
# s07: JURUS BLENDER — kamera turun menyapu kertas, melihat sepanjang garis (DOF nyata)
X04, X21 = pt(2004), pt(2021)
arah = (X24[0] - X04[0], X24[1] - X04[1])
dv.kamera_rendah(w('s07', 'Garisnya') + 0.2, X04, arah, jarak=0.07, tinggi=0.03, f=40)
dv.kamera_rendah(w('s07', 'jatuh') + 0.3, (X04[0] + 0.02, X04[1] + 0.02, 0), arah, jarak=0.068,
                 tinggi=0.026, f=36)
dv.kamera_rendah(w('s07', 'Tapi') - 0.05, X21, arah, jarak=0.07, tinggi=0.028, f=40)
# Naik ke sel kosong, lalu kembali ke keseluruhan grafik dan tahan hasil perbandingan.
K(w('s07', 'ini') + 0.15, 0.172, 0.176, dv.tinggi_lebar(0.07))
BATAS_PENUTUP = (BATAS_UTUH[0], -0.037, BATAS_UTUH[2], BATAS_UTUH[3])
dv.kamera_muat(t_penutup + 0.42, BATAS_PENUTUP)
dv.kamera_muat(film.total, BATAS_PENUTUP)
