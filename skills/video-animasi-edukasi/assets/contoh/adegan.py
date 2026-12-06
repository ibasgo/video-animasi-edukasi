# Contoh adegan.py — 3 shot, palet 'malam'. Jalankan tts.py lalu build.py (lihat SKILL.md).
pal = film.pal
s1, s2, s3 = film.shot('s01'), film.shot('s02'), film.shot('s03')

# ---------- S01: jalan malam
bg = mk.latar(); mk.adegan(s1, bg, sesudah=0.3)
st = mk.bintang_langit(70); mk.adegan(s1, st, sesudah=0.3)
bulan = mk.lingkaran(0.9, '#f6e7a6', 5.5, 2.4, garis=None)
mk.lingkaran(0.15, '#e2cf86', 0.35, 0.3, z=0.003, parent=bulan); mk.lingkaran(0.1, '#e2cf86', -0.4, -0.35, z=0.003, parent=bulan)
w = mk.wajah(bulan, 1.3, 'senang', y=-0.05)
mk.adegan(s1, bulan, sesudah=0.3); mk.muncul(bulan, s1.at(0.2)); mk.ayun(bulan, s1.t0, s1.t1, 0.08, 2.4); mk.kedip(w, s1.at(1.6))
for i, x in enumerate(range(-12, 14, 5)):
    gu = mk.gunung(x + 1.5, -3.5, 4.5, 2.2 + (i % 2) * 0.8, '#3c4c8f', salju=True, warna_salju='#c9cfe6')
    mk.adegan(s1, gu, sesudah=0.3)
rumput = mk.kotak(40, 1.2, '#26346e', 0, -3.4); mk.adegan(s1, rumput, sesudah=0.3)
pohons = mk.grup(0, -3.0)
for i in range(14):
    mk.pohon(-12 + i * 2.1, 0, 0.9 + 0.2 * (i % 2), 'cemara' if i % 3 else 'bulat', '#2f7a63', parent=pohons)
mk.adegan(s1, pohons, sesudah=0.3); mk.gulir(pohons, s1.t0, s1.t1 + 0.3, -1.5)
j = mk.jalan(-4.6, 1.4); mk.adegan(s1, j, sesudah=0.3)
marka = next(c for c in j.children if c.name.startswith('marka'))
mk.gulir(marka, s1.t0, s1.t1 + 0.3, -6)   # marka jalan melaju -> kesan mobil bergerak
car = mk.mobil(-1.0, -4.65, 1.1, '#e8503a'); mk.adegan(s1, car, sesudah=0.3)
mk.ayun(car, s1.t0, s1.t1, 0.02, 0.35)
judul = mk.judul('Secepat apa cahaya?', sorot=['cahaya?'])
mk.adegan(s1, judul, sesudah=0.3); mk.muncul_judul(judul, s1.word('Secepat'))
mk.transisi(s1.t1, 'sapu')

# ---------- S02: kartu angka
bg2 = mk.latar(pal['gelap'], pal['bg']); mk.adegan(s2, bg2, sebelum=0.3, sesudah=0.3)
st2 = mk.bintang_langit(50, seed=9); mk.adegan(s2, st2, sebelum=0.3, sesudah=0.3)
k = mk.kartu_angka('300.000', 'km', 'dalam 1 detik', 0, 0.3, 1.1)
mk.adegan(s2, k, sebelum=0.3); mk.muncul(k, s2.word('cahaya'))
mk.hitung(k, s2.word('menempuh'), s2.word('kilometer', akhir=True), 0, 300000)
lb = mk.label('kecepatan cahaya', -3.2, 2.2, 'tangan', rot=-5); mk.adegan(s2, lb); mk.muncul(lb, s2.word('Dalam'))
ar = mk.panah((-3.2, 1.8), (-2.2, 1.0), pal['aksen2'], lengkung=0.3); mk.adegan(s2, ar); mk.gambar(ar, s2.word('Dalam') + 0.2, 0.5)
pil = mk.label('± 1 detik', 0, -2.0, 'pil'); mk.adegan(s2, pil); mk.muncul(pil, s2.word('detik'))
mk.transisi(s2.t1, 'lingkaran', pal['bg'])

# ---------- S03: bumi
bg3 = mk.latar(); mk.adegan(s3, bg3, sebelum=0.3)
st3 = mk.bintang_langit(70, seed=11); mk.adegan(s3, st3, sebelum=0.3)
bumi = mk.lingkaran(1.6, '#3d8fd6', 0, -0.2, garis='#ffffff', tebal_garis=0.08)
mk.poligon([(-0.9, 0.3), (-0.2, 0.9), (0.3, 0.4), (-0.1, -0.3), (-0.7, -0.4)], '#5cbf6a', 0, 0, 0.002, bumi)
mk.poligon([(0.5, -0.4), (1.2, 0.1), (1.1, -0.9), (0.6, -1.1)], '#5cbf6a', 0, 0, 0.002, bumi)
mk.wajah(bumi, 1.6, 'kaget', y=-0.1)
mk.adegan(s3, bumi, sebelum=0.3); mk.muncul(bumi, s3.t0)
orbit = mk.garis(mk.pts_lingkaran(2.4, 2.1, 64, 90, 450), pal['sorot'], 0.06, 0, -0.2, putus=(0.2, 0.15))
mk.adegan(s3, orbit); mk.gambar(orbit, s3.word('mengelilingi'), 1.2)
x75 = mk.label('7,5 x', 3.6, 1.6, 'pita'); mk.adegan(s3, x75); mk.muncul(x75, s3.word('tujuh'))
co = mk.lingkar_coret(3.6, 1.6, 0.9, pal['aksen']); mk.adegan(s3, co); mk.gambar(co, s3.word('kali'), 0.5)
mk.goyang(bumi, s3.t0 + 0.5, s3.t1, 5, 1.5)
mk.tekstur_kertas(0.05)
