"""Bandingkan tiga kelompok pada satu skala memakai keping kayu identik."""

import json
from pathlib import Path

data = json.loads((Path(PROYEK) / "data.json").read_text(encoding="utf-8"))
pembuka, pengukuran, hasil = (film.shot(sid) for sid in film.order)
unit = data["nilai_per_keping"]
kelompok = data["kelompok"]
if len(kelompok) != 3 or unit <= 0 or any(
    not 0 <= k["nilai"] <= data["penyebut"] or k["nilai"] % unit for k in kelompok
):
    raise ValueError("Contoh ini memerlukan tiga nilai dalam kelipatan nilai_per_keping.")

film.cam.data.type = "ORTHO"
film.cam.data.ortho_scale = 4.40
film.cam.data.shift_y = 0.0
film.cam.data.dof.use_dof = False

sn.kamera(0, (1.25, -8.0, 3.05), (0, 0, 0.75))
sn.kamera(pengukuran.t0, (0.2, -8.2, 2.35), (0, 0, 0.75))
sn.kamera(hasil.t0, (0, -8.1, 0.88), (0, 0, 0.88))
sn.kamera(film.total, (0, -8.1, 0.88), (0, 0, 0.88))

alas = sn.bahan("#dcd4bc", kasar=0.8)
tinta_gelap = sn.bahan_aksen("#243b38")
tinta = sn.bahan_aksen("#f5efda")
rel = sn.bahan_aksen("#75938d")
bantuan = sn.bahan_aksen("#405956")
kayu = sn.bahan("#53a79b", kasar=0.41)
aksen = sn.bahan("#e58043", kasar=0.40)

sn.tata_cahaya(pusat=(0, 0, 0.7), kunci=1300, isi=270, warna_kunci="#fff3df", warna_isi="#d3eeff")
studio = sn.bahan("#233a38", kasar=0.9, emisi=0.22)
sn.kotak((16, 16, 0.08), (0, 0, -0.26), studio, nama="permukaan")
sn.kotak((16, 0.1, 8), (0, 1.0, -2), studio, nama="latar_studio")
sn.kotak((1.81, 0.78, 0.18), (0.05, -0.08, -0.18), alas, bevel=0.025, nama="pelat_nol")

# Setiap keping menambah tinggi yang sama, diukur dari garis nol.
jumlah_keping_terbesar = max(k["nilai"] // unit for k in kelompok)
skala_maks = max(3, 3 * math.ceil(jumlah_keping_terbesar / 3))
tinggi_sumbu = 1.43
tinggi_keping = tinggi_sumbu / skala_maks
posisi_x = (-0.42, 0.10, 0.62)
batas_sumbu = -0.78
sn.garis([(batas_sumbu, 0.15, 0), (batas_sumbu, 0.15, tinggi_sumbu)], 0.009, rel, datar=False, nama="sumbu")
for banyak in range(0, skala_maks + 1, skala_maks // 3):
    z = banyak * tinggi_keping
    sn.garis([(batas_sumbu, 0.15, z), (0.84, 0.15, z)], 0.009 if banyak == 0 else 0.005,
             rel if banyak == 0 else bantuan, datar=False, nama=f"garis_skala_{banyak * unit}")
    sn.teks3d(str(banyak * unit), (batas_sumbu - 0.055, 0.14, z), 0.108, tinta,
              font=sn.MONO, rata="RIGHT", rot=(90, 0, 0), nama=f"skala_{banyak * unit}")

for i_kelompok, (k, x) in enumerate(zip(kelompok, posisi_x)):
    nama, nilai = k["nama"], k["nilai"]
    waktu = pembuka.word("ramai") if i_kelompok == 0 else pengukuran.word(nama)
    banyak = nilai // unit
    # Bevel memperlihatkan sambungan tanpa menambah tinggi tumpukan.
    for i in range(banyak):
        keping = sn.kotak((0.35, 0.28, tinggi_keping), (x, -0.16, i * tinggi_keping),
                          aksen if i_kelompok == 2 else kayu, bevel=0.014, nama=f"keping_{nama.lower()}_{i + 1:02d}")
        sn.jatuh(keping, waktu + i * 0.095, tinggi=0.20, dur=0.28, ease="QUAD", arah="EASE_IN")
    mendarat = waktu + (banyak - 1) * 0.095 + 0.28 if banyak else waktu
    if banyak:
        sn.bunyi(mendarat, "tik", 0.45)
    angka = sn.teks3d(str(nilai), (x, -0.19, banyak * tinggi_keping + 0.12),
                      0.17, tinta, font=sn.DIN, rot=(90, 0, 0), nama=f"nilai_{nama.lower()}")
    mk.tampil(angka, mendarat)
    label = sn.teks3d(nama, (x, -0.49, -0.10), 0.14, tinta_gelap, font=sn.DIN, rot=(90, 0, 0),
                      nama=f"kelompok_{nama.lower()}")
    label.visible_shadow = False

# Di sudut depan yang sama, sambungkan tinggi awal dan akhir agar selisih terbaca langsung.
selisih = kelompok[-1]["nilai"] - kelompok[0]["nilai"]
bawah, atas = (k["nilai"] / unit * tinggi_keping for k in (kelompok[0], kelompok[-1]))
kurung = sn.garis([(0.87, -0.30, bawah), (0.94, -0.30, bawah), (0.94, -0.30, atas),
                   (0.87, -0.30, atas)], 0.010, tinta, datar=False, nama="kurung_selisih")
mk.tampil(kurung, hasil.word("melampaui"))

# Teks HUD anak kamera ortografis, di atas data dan jauh dari kapsi bawah.
def teks_hud(isi, y, ukuran, warna, nama):
    obj = sn.teks3d(isi, (0, y, -1.0), ukuran, warna, font=sn.DIN, parent=film.cam, nama=nama)
    obj.visible_shadow = False
    return obj


teks_hud(f"Ilustrasi · per {data['penyebut']} pengunjung", 1.02, 0.155, tinta, "penyebut")
legenda = teks_hud(f"1 keping = {unit} orang", 0.80, 0.125, tinta, "legenda")
mk.tampil(legenda, pembuka.t0, hasil.t0)
ringkasan = teks_hud(f"Sore - pagi: {selisih} orang", 0.80, 0.15, tinta, "selisih")
mk.tampil(ringkasan, hasil.t0)
