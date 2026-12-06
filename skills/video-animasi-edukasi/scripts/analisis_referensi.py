#!/usr/bin/env python3
"""Bedah video referensi: potongan gambar, narasi, musik, dan efek bunyi.

Pakai lingkungan analisis (Python 3.12 + demucs, faster-whisper, scenedetect, librosa, pyloudnorm):
  ~/.config/video-animasi-edukasi/analisis/.venv/bin/python analisis_referensi.py <folder berisi *.mp4>

Hasil di <folder>/analisis/:
  <nama>.json        angka per video (potongan, narasi per kata, efek bunyi, musik, kekerasan suara)
  <nama>_kontak.jpg  lembar kontak: satu frame di setiap potongan gambar
  ringkasan.csv      satu baris per video
Audio/frame hanya untuk analisis lokal; jangan dipakai ulang di video sendiri.
"""
import csv, glob, json, os, subprocess, sys
import numpy as np


def sh(cmd):
    subprocess.run(cmd, check=True, capture_output=True)


def potongan(path):
    from scenedetect import detect, ContentDetector
    sc = detect(path, ContentDetector(threshold=27.0, min_scene_len=6))
    return [s[0].get_seconds() for s in sc[1:]]


def pisah(wav, out):
    """Demucs 2 stem: vocals (narator) vs no_vocals (musik + efek bunyi)."""
    nama = os.path.splitext(os.path.basename(wav))[0]
    d = os.path.join(out, 'htdemucs', nama)
    if not os.path.exists(os.path.join(d, 'vocals.wav')):
        import torch
        dev = 'mps' if torch.backends.mps.is_available() else 'cpu'
        sh([sys.executable, '-m', 'demucs', '--two-stems', 'vocals', '-n', 'htdemucs', '-d', dev, '-o', out, wav])
    return os.path.join(d, 'vocals.wav'), os.path.join(d, 'no_vocals.wav')


_WH = None


def transkrip(vocals):
    global _WH
    from faster_whisper import WhisperModel
    if _WH is None:
        _WH = WhisperModel('small', device='cpu', compute_type='int8')
    import librosa
    y16, _ = librosa.load(vocals, sr=16000, mono=True)       # array, bukan path: hindari beda versi PyAV
    segs, info = _WH.transcribe(y16.astype(np.float32), word_timestamps=True, vad_filter=True)
    kata = []
    for s in segs:
        for w in s.words or []:
            kata.append({'w': w.word.strip(), 't0': round(w.start, 3), 't1': round(w.end, 3)})
    return kata, info.language


def lufs(y, sr):
    import pyloudnorm as pyln
    try:
        return round(pyln.Meter(sr).integrated_loudness(y), 1)
    except Exception:
        return None


def db(x):
    return 20 * np.log10(max(x, 1e-9))


def jenis_efek(seg, sr):
    """Tebak jenis efek bunyi dari ciri spektral (kasar): pop/klik, whoosh, impact, riser, lain."""
    import librosa
    if len(seg) < 256:
        return 'pendek'
    rms = librosa.feature.rms(y=seg, frame_length=512, hop_length=128)[0]
    cen = librosa.feature.spectral_centroid(y=seg, sr=sr, n_fft=1024, hop_length=128)[0]
    flat = float(np.mean(librosa.feature.spectral_flatness(y=seg, n_fft=1024, hop_length=128)))
    act = rms > rms.max() * 0.25
    dur = act.sum() * 128 / sr
    pk = int(np.argmax(rms)); n = len(rms)
    c = float(np.median(cen[act])) if act.any() else float(np.median(cen))
    naik = pk > 0.7 * n and dur > 0.5
    if naik:
        return 'riser'
    if dur < 0.12:
        return 'pop/klik' if c > 1500 else 'ketuk'
    if c < 900 and pk < 0.3 * n:
        return 'impact/boom'
    if flat > 0.08 and dur >= 0.15:
        return 'whoosh/noise'
    return 'nada/lainnya'


def efek_bunyi(nv, sr, vocals_y):
    """Cari transien kuat di trek tanpa vokal yang menonjol di atas dasar musiknya."""
    import librosa
    hop = 256
    env = librosa.onset.onset_strength(y=nv, sr=sr, hop_length=hop)
    rms = librosa.feature.rms(y=nv, frame_length=2048, hop_length=hop)[0]
    base = np.median(rms) + 1e-9
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='frames',
                                    pre_max=6, post_max=6, delta=np.percentile(env, 90) * 0.5, wait=8)
    out = []
    for f in on:
        a, b = f, min(len(rms) - 1, f + int(0.6 * sr / hop))
        loncat = db(rms[a:b + 1].max()) - db(base)
        if loncat < 6:          # kurang menonjol: kemungkinan ketukan musik biasa
            continue
        t = f * hop / sr
        seg = nv[int(t * sr): int((t + 1.2) * sr)]
        out.append({'t': round(t, 2), 'naik_db': round(float(loncat), 1), 'jenis': jenis_efek(seg, sr)})
    return out


def musik(nv, sr, vocals_y, kata):
    import librosa
    hop = 512
    rn = librosa.feature.rms(y=nv, hop_length=hop)[0]
    rv = librosa.feature.rms(y=vocals_y, hop_length=hop)[0][:len(rn)]
    t = np.arange(len(rn)) * hop / sr
    bicara = np.zeros(len(rn), bool)
    for w in kata:
        bicara[(t >= w['t0']) & (t <= w['t1'])] = True
    m_bicara = float(np.median(rn[bicara])) if bicara.any() else 0
    m_diam = float(np.median(rn[~bicara])) if (~bicara).any() else 0
    v_bicara = float(np.median(rv[bicara[:len(rv)]])) if bicara.any() else 0
    try:
        tempo = float(np.atleast_1d(librosa.beat.beat_track(y=nv, sr=sr)[0])[0])
    except Exception:
        tempo = None
    ada = db(m_bicara) - db(v_bicara) > -40
    return {'ada_musik': bool(ada), 'tempo_bpm': round(tempo, 1) if tempo else None,
            'musik_vs_suara_db': round(db(m_bicara) - db(v_bicara), 1),
            'ducking_db': round(db(m_diam) - db(m_bicara), 1)}


def narasi(kata, dur):
    if not kata:
        return {}
    gap = [kata[i + 1]['t0'] - kata[i]['t1'] for i in range(len(kata) - 1)]
    jeda = [g for g in gap if g > 0.25]
    bicara = sum(w['t1'] - w['t0'] for w in kata)
    return {'kata': len(kata), 'kata_per_menit': round(len(kata) / (dur / 60), 1),
            'kata_per_menit_bicara': round(len(kata) / ((kata[-1]['t1'] - kata[0]['t0']) / 60), 1),
            'mulai_bicara_s': kata[0]['t0'], 'jeda_n': len(jeda),
            'jeda_median_s': round(float(np.median(jeda)), 2) if jeda else 0,
            'jeda_maks_s': round(max(jeda), 2) if jeda else 0, 'porsi_bicara': round(bicara / dur, 2)}


def kontak(path, cuts, out):
    ts = [0.3] + [c + 0.15 for c in cuts]
    ts = ts[:40]
    d = out + '_f'
    os.makedirs(d, exist_ok=True)
    for i, t in enumerate(ts):
        sh(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', path, '-frames:v', '1',
            '-vf', 'scale=180:-1', os.path.join(d, f'{i:03d}.jpg')])
    kol = 8
    bar = (len(ts) + kol - 1) // kol
    sh(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(d, '%03d.jpg'), '-vf',
        f'tile={kol}x{bar}', '-frames:v', '1', out + '_kontak.jpg'])
    for f in glob.glob(os.path.join(d, '*.jpg')):
        os.remove(f)
    os.rmdir(d)


def dekat(ts, ref, tol):
    if not ts:
        return 0.0
    ref = np.array(ref) if len(ref) else np.array([-99.0])
    return round(float(np.mean([np.min(np.abs(ref - t)) <= tol for t in ts])), 2)


def analisis(path, outdir):
    import librosa
    nama = os.path.splitext(os.path.basename(path))[0]
    js = os.path.join(outdir, nama + '.json')
    if os.path.exists(js):
        return json.load(open(js))
    wav = os.path.join(outdir, 'wav', nama + '.wav')
    os.makedirs(os.path.dirname(wav), exist_ok=True)
    sh(['ffmpeg', '-y', '-loglevel', 'error', '-i', path, '-ac', '1', '-ar', '44100', wav])
    y, sr = librosa.load(wav, sr=44100, mono=True)
    dur = len(y) / sr
    cuts = potongan(path)
    voc, nov = pisah(wav, os.path.join(outdir, 'stem'))
    yv, _ = librosa.load(voc, sr=sr, mono=True)
    yn, _ = librosa.load(nov, sr=sr, mono=True)
    kata, bahasa = transkrip(voc)
    sfx = efek_bunyi(yn, sr, yv)
    jenis = {}
    for e in sfx:
        jenis[e['jenis']] = jenis.get(e['jenis'], 0) + 1
    hasil = {
        'video': nama, 'durasi_s': round(dur, 1), 'bahasa': bahasa,
        'potongan': {'n': len(cuts), 'per_menit': round(len(cuts) / (dur / 60), 1),
                     'shot_median_s': round(float(np.median(np.diff([0] + cuts + [dur]))), 2), 't': [round(c, 2) for c in cuts]},
        'kekerasan_lufs': {'total': lufs(y, sr), 'suara': lufs(yv, sr), 'tanpa_suara': lufs(yn, sr)},
        'narasi': narasi(kata, dur),
        'musik': musik(yn, sr, yv, kata),
        'efek_bunyi': {'n': len(sfx), 'per_menit': round(len(sfx) / (dur / 60), 1), 'jenis': jenis,
                       'dekat_potongan_0.2s': dekat([e['t'] for e in sfx], cuts, 0.2),
                       'dekat_awal_kata_0.15s': dekat([e['t'] for e in sfx], [w['t0'] for w in kata], 0.15),
                       'daftar': sfx},
        'transkrip': ' '.join(w['w'] for w in kata),
        'kata_waktu': kata,
    }
    json.dump(hasil, open(js, 'w'), ensure_ascii=False, indent=1)
    kontak(path, cuts, os.path.join(outdir, nama))
    return hasil


def main():
    folder = os.path.abspath(sys.argv[1])
    outdir = os.path.join(folder, 'analisis')
    os.makedirs(outdir, exist_ok=True)
    baris = []
    for p in sorted(glob.glob(os.path.join(folder, '*.mp4'))):
        print('[analisis]', os.path.basename(p), flush=True)
        h = analisis(p, outdir)
        n, m, e, k = h['narasi'], h['musik'], h['efek_bunyi'], h['kekerasan_lufs']
        baris.append([h['video'], h['durasi_s'], h['bahasa'], h['potongan']['per_menit'], h['potongan']['shot_median_s'],
                      n.get('kata_per_menit_bicara'), n.get('jeda_median_s'), n.get('porsi_bicara'),
                      m['ada_musik'], m['tempo_bpm'], m['musik_vs_suara_db'], m['ducking_db'],
                      e['per_menit'], e['dekat_potongan_0.2s'], e['dekat_awal_kata_0.15s'],
                      json.dumps(e['jenis'], ensure_ascii=False), k['total'], k['suara'], k['tanpa_suara']])
    with open(os.path.join(outdir, 'ringkasan.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['video', 'durasi_s', 'bahasa', 'potongan_per_menit', 'shot_median_s', 'kpm_bicara', 'jeda_median_s',
                    'porsi_bicara', 'ada_musik', 'tempo_bpm', 'musik_vs_suara_db', 'ducking_db', 'sfx_per_menit',
                    'sfx_dekat_potongan', 'sfx_dekat_kata', 'jenis_sfx', 'lufs_total', 'lufs_suara', 'lufs_tanpa_suara'])
        w.writerows(baris)
    print('[analisis] selesai:', os.path.join(outdir, 'ringkasan.csv'))


if __name__ == '__main__':
    main()
