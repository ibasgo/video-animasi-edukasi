# Diorama meja sinematik — spesifikasi gaya (`"gaya": "sinema"`, bawaan)

> Dunia miniatur di atas meja kayu yang difilmkan seperti makro: cahaya hangat, bayangan lembut, latar buram, dan
> kamera yang tidak pernah berhenti meluncur di satu set yang terus berubah. Teks narasi serif muncul kata demi kata
> di kiri atas.

## 1. Inti, dan yang bukan

- **Satu set, terus berubah**: benda tumbuh dari meja, bergeser, dan berganti. Tidak ada "ganti layar".
- **Miniatur**: DOF dangkal (f/2–2,8 pada benda berukuran cm), lensa 35–50, kamera rendah di dekat meja.
- **Cahaya hangat satu arah** dan bayangan lembut. Latar gelap atau buram.
- **Narasi serif** kata demi kata, kata kunci miring emas.

Bukan isometrik teknis (ada meja dan DOF), bukan render produk (bendanya mainan dan bercerita), dan bukan 2D datar.

## 2. Bahan dan render

- EEVEE dengan `sn.tata_cahaya` (kunci hangat, isi dingin lembut) dan `sn.cahaya(..., kilau=0)` agar lampu area tidak
  tampak di meja mengilap.
- Bahan: `bahan_kayu`, `bahan_kertas`, warna matte. Logam dan kaca hanya untuk benda khusus.
- Motion blur di kualitas penuh/ultra.

## 3. Logika warna

- Dasar hangat (kayu, krem, oranye redup), satu warna dingin sebagai lawan (biru air, hijau daun).
- Emas untuk kata kunci dan satu benda yang paling penting.
- Benda yang muncul paling akhir boleh paling jenuh. Jangan semua benda sama terangnya.

## 4. Huruf dan teks

- Narasi serif (Georgia/Gelasio) kata demi kata di kiri atas. `kapsi` boleh lebih pendek dari ucapan; `*kata*` =
  emas miring.
- Label di set: `sn.label` atau `teks3d(..., hadap_kamera=True)` dekat titik lihat kamera. Angka besar boleh menjadi
  benda 3D di meja.
- Waktu baca ≥ max(1,8 dtk, ucapan + 0,6).

## 5. Kualitas gerak

- `tumbuh` (BACK) untuk benda kecil; `tumbuh(sumbu='z', ease='CUBIC')` untuk bangunan yang naik dari meja.
- Benda bergerak dengan lengkung (gerak + sedikit putaran). Tidak ada yang meluncur kaku.
- Gerak hidup bawaan mati untuk gaya ini (`"hidup": true` untuk menyalakannya). Ganti dengan aksi kecil yang
  bermakna: asap, air, roda, orang berjalan.

## 6. Tata bahasa kamera

| Gerak | Makna | Bisa untuk |
|---|---|---|
| Luncuran rendah menyusuri meja | perjalanan | rute; urutan; proses |
| Dorong ke satu benda dengan fokus pindah | detail yang menentukan | angka; tokoh; bukti |
| Naik tinggi menunjukkan seluruh meja | skala, ringkasan | penutup; perbandingan |
| Mengitari benda | memperkenalkan | benda utama |
| Fokus pindah tanpa gerak | dua hal berkaitan | sebab-akibat; dulu-sekarang |

- Kunci kamera tiap 3–6 dtk. `mulus_kamera` menjaga luncuran tanpa henti.
- Jangan menaruh kamera di antara benda melayang.

## 7. Palet suara

- **Musik**: ringan dan hangat (marimba, pizzicato, gitar nilon).
- **Suasana**: ruang (otomatis), atau suasana tempat cerita (`kota`, `angin`, `hujan`).
- **Efek**: pop saat benda tumbuh, desis pada luncuran jauh, stinger pada kata kunci.
- **Hening**: sebelum pengungkapan skala.

## 8. Jurus khas

- **Denah jadi bangunan.** Garis 2D di kertas naik menjadi 3D. Cocok untuk: rencana kota; rumah sakit baru; peta
  wabah.
- **Pengungkapan skala.** Kamera mundur, dan miniatur ternyata ada di atas sesuatu yang lain. Cocok untuk: satu desa
  di atas peta negara; satu sel di ujung jari.
- **Set berganti di tempat.** Benda lama tenggelam ke meja, benda baru tumbuh di tempat yang sama. Cocok untuk:
  dulu-sekarang; sebelum-sesudah.
- **Cahaya sebagai waktu.** Matahari bergerak, bayangan memanjang, dan lampu rumah menyala. Cocok untuk: sehari di
  puskesmas; musim.

## 9. Jebakan medium

- Benda gepeng berbayang → `tumbuh` menyembunyikannya.
- Lampu area tampak sebagai kotak di meja → `kilau=0`.
- DOF terlalu dangkal membuat teks 3D buram → letakkan di bidang fokus.
- Render terlama di antara semua gaya → tawarkan kualitas `cepat` dulu.

## 10. Mesin

- `scripts/sinema.py`: primitif (`kotak`, `silinder`, `rumah3d`, `pohon3d`, `pin`), animasi (`tumbuh`, `gerak`,
  `gambar`, `nyala`), `kamera`, `tata_cahaya`.
- Contoh: `assets/contoh-sinema/` (QGIS).

## 11. Ruang variasi

- **Struktur**:
  - satu set berubah dari masa lalu ke kini;
  - perjalanan menyusuri meja dari titik A ke B;
  - pertanyaan di awal, lalu jawaban dibangun benda demi benda.
- **Pembuka**:
  - meja kosong lalu benda pertama jatuh;
  - sangat dekat pada satu detail;
  - pandangan atas seluruh meja.
- **Penutup**:
  - mundur ke skala besar;
  - satu benda tersisa di meja;
  - lampu dimatikan.
