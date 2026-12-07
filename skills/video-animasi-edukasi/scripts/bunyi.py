"""Lapisan suara: efek bunyi sintetis + musik latar + suasana, dicampur dengan narasi lalu dinormalkan.

Hanya butuh numpy (sudah ada di Python Blender) dan ffmpeg (untuk membaca mp3/m4a musik).
Ide sintesis dan "daftar kejadian berwaktu" dipelajari dari lemo-opuscar (core/audio/sfx.py, lisensi MIT,
(c) lemomo-ai); kodenya ditulis ulang di sini.

Alur (dipanggil build.py):
  kej = kumpulkan(cfg, timing, manual)        # kejadian dari kata sorot, sfx(), label, kamera, manual
  path = campur(proj, cfg, timing, kej)       # audio/efek.wav + audio/campuran.wav

Opsi naskah.json:
  "efek": true | false             efek bunyi otomatis (bawaan true)
  "volume_efek": 1.0               pengali keras efek
  "kepadatan_efek": 8              maksimum efek per menit (acuan Motionformat: median 4, gaya cepat 9-13)
  "musik": "musik/latar.mp3"       musik latar (diulang bila lebih pendek)
  "musik_db": -7                   musik saat narator diam, relatif ke narasi
  "ducking_db": 3.0                musik dikecilkan lagi saat narator bicara
  "suasana": "musik/hujan.mp3"     lapisan suasana (opsional), "suasana_db": -24
  "lufs": -15                      kekerasan akhir (YouTube menormalkan ke -14)
"""
import json, os, shutil, subprocess, wave
import numpy as np

SR = 48000
_RNG = np.random.default_rng(7)

# ------------------------------------------------------------------ sintesis
def _t(d):
    return np.arange(int(d * SR)) / SR


def _env(n, a, r, kurva=4.0):
    """Selubung serang-lepas eksponensial (a, r dalam detik)."""
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4))
    return e * np.exp(-kurva * np.maximum(0, t - a) / max(r, 1e-4))


def _saring(x, lo=None, hi=None, orde=4):
    """Lolos-pita lewat FFT (tanpa scipy). Respons Butterworth-ish, cukup untuk efek."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-6
    g = np.ones_like(f)
    if hi:
        g /= np.sqrt(1 + (f / hi) ** (2 * orde))
    if lo:
        g /= np.sqrt(1 + (lo / f) ** (2 * orde))
    return np.fft.irfft(X * g, n)


def _sapuan(d, f0, f1, lebar=0.35, naik=True):
    """Derau dengan pita yang bergeser (whoosh/riser): diproses per blok 20 ms."""
    n = int(d * SR); x = _RNG.standard_normal(n); out = np.zeros(n)
    blk = int(0.02 * SR)
    for i in range(0, n, blk):
        p = i / n
        fc = f0 * (f1 / f0) ** p
        seg = x[max(0, i - blk): i + 2 * blk]
        y = _saring(seg, fc * (1 - lebar), fc * (1 + lebar), 3)
        out[i:i + blk] = y[min(i, blk): min(i, blk) + len(out[i:i + blk])]
    return out


def _norm(x, puncak):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * puncak


def _nada(fs, d, a=0.004, r=0.6, harm=(1, 0.5, 0.25), inharm=1.0):
    t = _t(d); y = np.zeros_like(t)
    for f in fs:
        for k, amp in enumerate(harm, 1):
            y += amp * np.sin(2 * np.pi * f * (k ** inharm) * t) * np.exp(-k * 1.2 * t / d)
    return y * _env(len(t), a, r)


def sintesis(jenis, nada=0):
    """Satu efek, mono float. nada = geser semiton (variasi agar tidak monoton)."""
    k = 2 ** (nada / 12)
    if jenis == 'whoosh':          # lewat cepat: pita derau naik lalu turun, puncak di tengah
        d = 0.55; n = int(d * SR)
        y = _sapuan(d, 500 * k, 3200 * k, 0.45)
        e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2.2
        return _norm(y * e, 0.42)
    if jenis == 'desis':           # gerak kamera pelan: whoosh lembut dan panjang
        d = 1.1; n = int(d * SR)
        y = _sapuan(d, 300 * k, 1400 * k, 0.5)
        e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
        return _norm(y * e, 0.22)
    if jenis == 'impact':          # hentakan: sapuan sinus 110->40 Hz + derau tumbukan + ekor
        d = 1.2; t = _t(d)
        f = 40 * k + 80 * k * np.exp(-t * 18)
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.002, 0.45, 5)
        klik = _saring(_RNG.standard_normal(len(t)), 300, 4000) * _env(len(t), 0.001, 0.05, 6)
        ekor = _saring(_RNG.standard_normal(len(t)), 80, 900) * _env(len(t), 0.005, 0.8, 5) * 0.25
        return _norm(sub + 0.5 * klik + ekor, 0.7)
    if jenis == 'riser':           # naik 1,6 dtk menuju puncak (letakkan sebelum kejadian)
        d = 1.6; t = _t(d); n = len(t)
        y = _sapuan(d, 250 * k, 4500 * k, 0.3)
        f = 180 * k * (6 ** (t / d))
        ton = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
        e = (t / d) ** 2.5
        e[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
        return _norm((y + ton) * e, 0.35)
    if jenis == 'stinger':         # nada bel singkat (akor kuint) untuk kata kunci
        f0 = 523.25 * k
        y = _nada([f0, f0 * 1.5, f0 * 2], 1.4, 0.003, 0.9, (1, 0.35, 0.12), 1.002)
        return _norm(y, 0.26)
    if jenis == 'ding':            # notifikasi/angka muncul
        f0 = 1318.5 * k
        return _norm(_nada([f0, f0 * 2.01], 0.9, 0.002, 0.5, (1, 0.3)), 0.2)
    if jenis == 'pop':             # benda muncul
        d = 0.12; t = _t(d)
        f = 300 * k + 900 * k * np.exp(-t * 60)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(len(t), 0.001, 0.05, 5)
        return _norm(y, 0.2)
    if jenis == 'tik':             # label/garis penunjuk
        d = 0.06; t = _t(d)
        y = _saring(_RNG.standard_normal(len(t)), 2500 * k, 7000) * _env(len(t), 0.0005, 0.015, 5)
        y += 0.5 * np.sin(2 * np.pi * 1800 * k * t) * _env(len(t), 0.0005, 0.02, 5)
        return _norm(y, 0.16)
    if jenis == 'boom':            # dentuman besar (penutup, pengungkapan)
        return _norm(sintesis('impact', nada - 5) + 0.6 * _saring(sintesis('impact', nada - 12), None, 300), 0.8)
    if jenis == 'plonk':           # sonifikasi data: sinus + FM pendek (kayu); nada = nilai data
        d = 0.42; t = _t(d); n = len(t); f = 523.25 * k
        ind = 1.2 * np.exp(-t * 18)
        y = np.sin(2 * np.pi * f * t + ind * np.sin(2 * np.pi * f * 2 * t))
        return _norm(y * _env(n, 0.003, 0.4, 5.0), 0.3)
    if jenis == 'gores':           # pena/kapur menggores (garis tergambar): derau tinggi berdenyut tak teratur
        d = 0.7; t = _t(d); n = len(t)
        y = _saring(_RNG.standard_normal(n), 1800 * k, 6500 * k)
        mod = np.abs(np.sin(2 * np.pi * (9 + 3 * np.sin(2 * np.pi * 1.3 * t)) * t)) ** 1.5
        return _norm(y * mod * _env(n, 0.02, 0.6, 2.5), 0.12)
    if jenis == 'cap':             # cap karet menghantam: dentum bernada turun + klik kayu (+ derak kertas)
        d = 0.9; t = _t(d); n = len(t)
        f = 55 * k + 140 * k * np.exp(-t * 26)
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.001, 0.32, 6)
        klik = _saring(_RNG.standard_normal(n), 900, 5000) * _env(n, 0.0005, 0.03, 6)
        derak = _saring(_RNG.standard_normal(n), 2000, 9000) * _env(n, 0.002, 0.18, 4) * 0.25
        return _norm(sub + 0.7 * klik + derak, 0.75)
    if jenis == 'jepret':          # rana kamera: dua klik mekanis + desis pendek
        d = 0.28; t = _t(d); n = len(t)
        y = _saring(_RNG.standard_normal(n), 1500 * k, 8000) * _env(n, 0.0005, 0.02, 6)
        b = int(0.09 * SR)
        y[b:] += 0.8 * _saring(_RNG.standard_normal(n - b), 1200 * k, 7000) * _env(n - b, 0.0005, 0.03, 6)
        return _norm(y, 0.35)
    if jenis == 'kertas':          # kertas/berkas digeser: derau lebar berselubung lembut
        d = 0.45; t = _t(d); n = len(t)
        y = _saring(_RNG.standard_normal(n), 700 * k, 6000)
        e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.4 * (0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 23 * t)))
        return _norm(y * e, 0.16)
    if jenis == 'ketik':           # tuts mesin tik: klik logam pendek
        d = 0.07; t = _t(d); n = len(t)
        y = _saring(_RNG.standard_normal(n), 1800 * k, 9000) * _env(n, 0.0003, 0.012, 6)
        y += 0.4 * np.sin(2 * np.pi * 2600 * k * t) * _env(n, 0.0003, 0.01, 6)
        return _norm(y, 0.13)
    raise ValueError(f'jenis efek tidak dikenal: {jenis}')


# ------------------------------------------------------------------ suasana sintetis (lapisan latar)
def suasana(nama, n):
    """Bunyi latar panjang n sampel: hujan, detak (jam), ruang (room tone), mesin (dengung AC), kota, angin.
    Gabungkan dengan '+', mis. 'hujan+detak'."""
    out = np.zeros(n)
    t = np.arange(n) / SR
    for nm in nama.split('+'):
        nm = nm.strip()
        if nm == 'hujan':
            y = _saring(_RNG.standard_normal(n), 400, 7000, 2) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * t))
            tetes = np.zeros(n)
            for a in _RNG.integers(0, max(1, n - 2000), int(n / SR * 25)):
                L = int(SR * 0.012)
                tetes[a:a + L] += _RNG.standard_normal(L) * np.exp(-np.arange(L) / (L / 5)) * _RNG.uniform(0.3, 1)
            y = y + 0.6 * _saring(tetes, 1500, 8000, 2)
            out += _norm(y, 0.5)
        elif nm == 'detak':
            y = np.zeros(n)
            for i, a in enumerate(range(int(0.5 * SR), n - 4000, SR)):
                s_ = sintesis('tik', nada=0 if i % 2 else -5)
                y[a:a + len(s_)] += s_
            out += _norm(y, 0.35)
        elif nm == 'ruang':
            y = _saring(_RNG.standard_normal(n), 40, 400, 2)
            out += _norm(y - y.mean(), 0.35)
        elif nm == 'mesin':
            y = sum(np.sin(2 * np.pi * f * t) / k_ for k_, f in enumerate((100, 200, 300, 600), 1))
            y = y * 0.3 + _saring(_RNG.standard_normal(n), 80, 1200, 2)
            out += _norm(y, 0.4)
        elif nm in ('kota', 'angin'):
            y = _saring(_RNG.standard_normal(n), 60, 700 if nm == 'kota' else 1500, 2)
            y *= 0.6 + 0.4 * np.sin(2 * np.pi * (0.05 if nm == 'kota' else 0.11) * t + 1.3)
            out += _norm(y, 0.45)
        else:
            raise ValueError(f'suasana tidak dikenal: {nm}')
    p = min(n, int(1.5 * SR))
    out[:p] *= np.linspace(0, 1, p); out[-p:] *= np.linspace(1, 0, p)
    return out


SUASANA_GAYA = {'dataviz': 'ruang', 'dossier': 'ruang', 'komik': 'hujan+detak', 'termal': 'mesin', 'isometrik': 'ruang', 'sinema': 'ruang'}


# prioritas (tinggi menang) dan jarak minimum ke efek lain (detik)
PRIORITAS = {'manual': 9, 'cap': 8, 'jepret': 5, 'kertas': 2, 'ketik': 1, 'gores': 2, 'plonk': 3, 'boom': 7, 'impact': 6, 'riser': 6, 'stinger': 5, 'whoosh': 4, 'ding': 4,
             'desis': 2, 'tik': 2, 'pop': 1}
GESER = {'riser': -1.6, 'whoosh': -0.25, 'desis': -0.45}   # puncak bunyi jatuh tepat di kejadian


# ------------------------------------------------------------------ kejadian
def _norm_kata(s):
    return ''.join(c for c in s.lower() if c.isalnum())


def kejadian_naskah(cfg, timing):
    """Kata sorot *...* di kapsi -> stinger pada kata pertama tiap frasa sorot (maks 1 per shot)
    + riser menjelang shot terakhir (puncak/penutup)."""
    out = []
    shots = {s['id']: s for s in cfg['shots']}
    for sd in timing['shots']:
        kap = shots[sd['id']].get('kapsi') or ''
        frasa, dalam = [], False
        for w in kap.split():
            if w.startswith('*') and not dalam:
                frasa.append(_norm_kata(w)); dalam = True
            if w.rstrip('.,:;?!').endswith('*'):
                dalam = False
        for f in frasa[:1] if frasa else []:
            for w in sd.get('words', []):
                nw = _norm_kata(w['text'])
                if nw and f and (nw.startswith(f[:5]) or f.startswith(nw[:5])):
                    out.append((w['start'], 'stinger', 1.0)); break
    if len(timing['shots']) > 2:
        last = timing['shots'][-1]
        out.append((last['audio_start'], 'riser', 0.8))
    return out


def pilih(kej, durasi, per_menit=8, jarak=0.7):
    """Saring kejadian: prioritas tinggi dulu, jaga jarak minimum dan batas kepadatan."""
    maks = max(2, int(round(per_menit * durasi / 60)))
    urut = sorted(kej, key=lambda e: (-PRIORITAS.get(e[1] if len(e) < 4 or not e[3] else 'manual', 0), e[0]))
    pilih_, n_auto = [], 0
    for e in urut:
        t, j, kuat = e[0], e[1], e[2]
        manual = len(e) > 3 and e[3]
        if not manual and n_auto >= maks:
            continue
        g = jarak * (0.35 if j in ('pop', 'tik') else 1.0)
        if not manual and any(abs(t - p[0]) < g for p in pilih_):
            continue
        pilih_.append((t, j, kuat, manual))
        n_auto += 0 if manual else 1
    return sorted(pilih_)


def susun(kej, durasi, gain=1.0):
    """Render daftar kejadian ke satu trek mono."""
    y = np.zeros(int((durasi + 2) * SR))
    for i, (t, j, kuat, _) in enumerate(kej):
        if '@' in j:                       # 'plonk@7' = jenis dengan nada tetap (semiton), mis. sonifikasi
            j, nd = j.split('@'); s = sintesis(j, nada=float(nd))
        else:
            s = sintesis(j, nada=[0, 2, -2, 3, -3][i % 5] if j in ('pop', 'tik', 'stinger', 'ding') else 0)
        a = int(max(0, t + GESER.get(j, 0)) * SR)
        b = min(len(y), a + len(s))
        y[a:b] += s[:b - a] * kuat * gain
    return y[:int(durasi * SR)]


# ------------------------------------------------------------------ audio I/O dan pengukuran
def ffmpeg():
    for p in (shutil.which('ffmpeg'), '/opt/homebrew/bin/ffmpeg', '/usr/local/bin/ffmpeg',
              os.path.expanduser('~/.local/bin/ffmpeg')):
        if p and os.path.exists(p):
            return p
    return None


def baca(path, n=None):
    """Baca audio apa pun -> mono float SR (wav 16-bit dibaca langsung, lainnya lewat ffmpeg)."""
    try:
        with wave.open(path) as w:
            if w.getframerate() == SR and w.getsampwidth() == 2:
                y = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
                y = y.reshape(-1, w.getnchannels()).mean(1)
                return y
    except (wave.Error, EOFError):
        pass
    ff = ffmpeg()
    if not ff:
        raise RuntimeError('ffmpeg tidak ditemukan (dibutuhkan untuk membaca ' + os.path.basename(path) + ')')
    raw = subprocess.run([ff, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def tulis(path, y, kanal=1):
    y = np.clip(y, -1, 1)
    d = (y * 32767).astype(np.int16)
    if kanal == 2:
        d = np.repeat(d[:, None], 2, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(kanal); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())


def lufs(y):
    """Kekerasan terintegrasi BS.1770 (K-weighting lewat FFT, gating -70/-10). Mono."""
    if len(y) < SR * 0.4:
        return -70.0
    f = np.fft.rfftfreq(len(y), 1 / SR) + 1e-6
    # rak bernada tinggi +4 dB di atas ~1,5 kHz dan lolos-atas 38 Hz (pendekatan magnitudo filter K)
    shelf = 1 + (10 ** (4 / 20) - 1) / (1 + (1500 / f) ** 2)
    hp = 1 / np.sqrt(1 + (38 / f) ** 4)
    k = np.fft.irfft(np.fft.rfft(y) * shelf * hp, len(y))
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    ms = np.array([np.mean(k[i:i + blk] ** 2) for i in range(0, len(k) - blk, hop)]) + 1e-12
    l = -0.691 + 10 * np.log10(ms)
    ms = ms[l > -70]
    if not len(ms):
        return -70.0
    rel = -0.691 + 10 * np.log10(ms.mean()) - 10
    ms2 = ms[(-0.691 + 10 * np.log10(ms)) > rel]
    return float(-0.691 + 10 * np.log10(ms2.mean()))


def _halus(x, w):
    w = min(len(x), max(1, int(w)))
    return np.convolve(x, np.ones(w) / w, 'same')


def selubung_bicara(nar, n):
    """1 saat narator bicara, 0 saat diam (halus: serang 60 ms, lepas 350 ms)."""
    hop = int(0.01 * SR)
    m = len(nar) // hop
    if m == 0 or not np.any(nar):
        return np.zeros(n)
    r = np.sqrt(np.mean(nar[:m * hop].reshape(m, hop) ** 2, 1))
    on = (20 * np.log10(r + 1e-9) > 20 * np.log10(r.max() + 1e-9) - 32).astype(float)
    # tahan 350 ms setelah bicara (lepas), lalu haluskan
    tahan = np.convolve(on, np.ones(35), 'full')[:m] > 0
    e = _halus(tahan.astype(float), 8)
    e = np.interp(np.arange(n) / hop, np.arange(m), e, right=0)
    return np.clip(e, 0, 1)


def ulang(y, n, silang=1.0):
    """Ulang musik sampai panjang n dengan silang-pudar; pudar keluar 2 dtk di akhir."""
    if not len(y) or not n:
        return np.zeros(n)
    c = min(int(silang * SR), len(y) // 2)
    if len(y) >= n:
        out = y[:n].copy()
    elif c <= 0:
        out = np.resize(y, n)
    else:
        out = y.copy()
        while len(out) < n:
            a = out[-c:] * np.linspace(1, 0, c) + y[:c] * np.linspace(0, 1, c)
            out = np.concatenate([out[:-c], a, y[c:]])
        out = out[:n]
    p = min(n, int(2.0 * SR))
    out[-p:] *= np.linspace(1, 0, p) ** 1.5
    p = min(n, int(0.3 * SR))
    out[:p] *= np.linspace(0, 1, p)
    return out


def pembatas(y, plafon=0.89):
    """Pembatas puncak sederhana dengan lookahead 5 ms dan lepas 80 ms."""
    blk = int(0.005 * SR)
    m = (len(y) + blk - 1) // blk
    p = np.pad(np.abs(y), (0, m * blk - len(y))).reshape(m, blk).max(1)
    g = np.minimum(1, plafon / (p + 1e-9))
    g = np.minimum(g, np.concatenate([g[1:], [1]]))        # lookahead satu blok
    for i in range(1, m):                                  # lepas perlahan
        g[i] = min(g[i], g[i - 1] + (1 - g[i - 1]) * 0.06)
    return y * np.interp(np.arange(len(y)) / blk, np.arange(m), g)


# ------------------------------------------------------------------ campuran akhir
def _path(proj, p):
    p = os.path.expanduser(p)
    return p if os.path.isabs(p) else os.path.join(proj, p)


def campur(proj, cfg, timing, kej):
    """Tulis audio/efek.wav dan audio/campuran.wav; kembalikan path campuran + ringkasan."""
    nar = baca(os.path.join(proj, 'audio', 'narasi.wav'))
    ekor = cfg.get('_ekor', 0)                 # kartu penutup (sinema._merek): musik lanjut + ding
    n = max(len(nar), int((timing['total'] + ekor) * SR))
    if ekor:
        kej = list(kej) + [(timing['total'] + 0.1, 'ding', 0.8, True)]
    nar = np.pad(nar, (0, n - len(nar)))
    pas = lambda x: np.pad(x[:n], (0, max(0, n - len(x))))     # samakan panjang (pembulatan detik -> sampel)
    l_nar = lufs(nar)
    info = {'lufs_narasi': round(l_nar, 1)}
    campuran = nar.copy()

    if not cfg.get('efek', True):
        kej = [e for e in kej if len(e) > 3 and e[3]]
    if kej:
        dipilih = pilih(kej, timing['total'], cfg.get('kepadatan_efek', 18 if cfg.get('gaya') == 'komik' else 12))
        ef = pas(susun(dipilih, n / SR, cfg.get('volume_efek', 1.0)))
        tulis(os.path.join(proj, 'audio', 'efek.wav'), ef)
        campuran += ef
        info['efek'] = [(round(t, 2), j) for t, j, _, _ in dipilih]
        json.dump({'efek': info['efek']}, open(os.path.join(proj, 'audio', 'efek.json'), 'w'), indent=0)

    bicara = pas(selubung_bicara(nar, n))
    # hening: musik & suasana turun ke ~-30 dB di jeda narasi sebelum shot kunci (bawaan: shot terakhir), supaya
    # bunyi pertama sesudahnya terasa. "hening": ["s05", 41.2] (id shot atau detik), [] = mati.
    sh = timing['shots']
    sunyi = np.ones(n)
    for h in cfg.get('hening', [sh[-1]['id']] if len(sh) > 2 else []):
        if isinstance(h, str):
            i = next((k for k, x in enumerate(sh) if x['id'] == h), None)
            if not i:
                continue
            a0 = sh[i - 1]['audio_start'] + sh[i - 1]['audio_dur'] + 0.08
            a1 = sh[i]['audio_start'] - 0.04
        else:
            a0, a1 = h - 0.5, h
        i0 = max(0, int(a0 * SR))
        i1 = min(n, int(a1 * SR))
        if i1 - i0 < int(0.25 * SR):
            continue
        r = int(0.12 * SR)
        env = np.full(i1 - i0, 0.03)
        env[:r] = np.linspace(1, 0.03, r); env[-r:] = np.linspace(0.03, 1, r)
        sunyi[i0:i1] = np.minimum(sunyi[i0:i1], env)
        info.setdefault('hening', []).append(round(a0, 2))
    for kunci, db0, duck in (('musik', cfg.get('musik_db', -7), cfg.get('ducking_db', 3.0)),
                             ('suasana', cfg.get('suasana_db', -22), 0)):
        p = cfg.get(kunci, SUASANA_GAYA.get(cfg.get('gaya')) if kunci == 'suasana' else None)
        if not p:
            continue
        if kunci == 'suasana' and all(x.strip() in ('hujan', 'detak', 'ruang', 'mesin', 'kota', 'angin')
                                      for x in p.split('+')):
            m = suasana(p, n)                      # bunyi latar sintetis, tanpa file
        else:
            p = _path(proj, p)
            if not os.path.exists(p):
                print(f'[bunyi] PERINGATAN: {kunci} tidak ditemukan: {p}')
                continue
            m = ulang(baca(p), n)
        m = pas(m)
        g = 10 ** ((l_nar + db0 - lufs(m)) / 20)
        m = m * g * 10 ** (-duck * bicara / 20) * sunyi
        campuran += m
        info[kunci] = f'{os.path.basename(str(p))} ({db0} dB, ducking {duck} dB)'

    target = cfg.get('lufs', -15)
    # file ditulis stereo (dua kanal identik): BS.1770 menjumlah daya kanal, jadi +3 dB dari ukuran mono
    campuran *= 10 ** ((target - 3.01 - lufs(campuran)) / 20)
    campuran = pembatas(campuran)
    info['lufs_akhir'] = round(lufs(campuran) + 3.01, 1)
    out = os.path.join(proj, 'audio', 'campuran.wav')
    tulis(out, campuran, 2)
    return out, info
