#!/usr/bin/env python3
"""Buat narasi suara per shot + timing.json + subtitle.srt dari naskah.json.

Pemakaian:  python3 tts.py <folder_proyek> [--mesin edge|gemini|elevenlabs|say] [--ulang]
            python3 tts.py --suara-elevenlabs      (daftar suara di akun ElevenLabs Anda)

Mesin suara:
  edge   : suara neural Microsoft (id-ID-GadisNeural / id-ID-ArdiNeural), natural.
           Butuh internet dan paket `edge-tts` (sudah ada di .venv skill). Memberi waktu per kata.
  gemini : Gemini TTS dari Google AI Studio. Suara ekspresif + bisa diberi arahan gaya bicara.
           Butuh API key di variabel lingkungan GEMINI_API_KEY (dibuat pengguna di aistudio.google.com).
           Waktu per kata diperkirakan.
  elevenlabs : ElevenLabs (paling natural; waktu per huruf PRESISI dari server).
           Butuh API key di ELEVENLABS_API_KEY (dibuat pengguna di elevenlabs.io) dan
           "eleven_voice" (voice_id) di naskah. Paket gratis: wajib atribusi, non-komersial.
  say    : suara bawaan macOS (Damayanti), offline, lebih kaku. Waktu per kata diperkirakan.
Default 'auto' = edge bila terpasang, selain itu say. Gemini hanya dipakai bila dipilih.
"""
import json, os, re, subprocess, sys, wave, array, shutil, asyncio

SR = 48000


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"Gagal: {' '.join(cmd)}\n{r.stderr[-800:]}")
    return r.stdout


def to_wav(src, dst):
    sh(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-sample_fmt', 's16', dst])


def wav_dur(p):
    with wave.open(p) as w:
        return w.getnframes() / w.getframerate()


def trim_silence(p):
    """Buang hening di awal/akhir agar waktu shot rapat."""
    tmp = p + '.trim.wav'
    sh(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-af',
        'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
        'silenceremove=start_periods=1:start_threshold=-45dB,areverse', tmp])
    os.replace(tmp, p)


def have_edge():
    try:
        import edge_tts  # noqa
        return True
    except ImportError:
        return False


async def _edge(text, voice, rate, pitch, mp3):
    import edge_tts
    try:
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary='WordBoundary')
    except TypeError:
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    words = []
    with open(mp3, 'wb') as f:
        async for ch in comm.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                words.append(dict(text=ch['text'], start=ch['offset'] / 1e7, dur=ch['duration'] / 1e7))
    return words


def gen_edge(text, cfg, out_wav):
    mp3 = out_wav[:-4] + '.mp3'
    words = asyncio.run(_edge(text, cfg.get('edge_voice', 'id-ID-GadisNeural'), cfg.get('laju', '+0%'),
                              cfg.get('nada', '+0Hz'), mp3))
    to_wav(mp3, out_wav); os.remove(mp3)
    # edge memberi offset relatif terhadap audio asli; ukur hening di awal agar sinkron setelah trim
    lead = leading_silence(out_wav)
    trim_silence(out_wav)
    for w in words:
        w['start'] = max(0.0, w['start'] - lead)
    return words


def leading_silence(p):
    out = subprocess.run(['ffmpeg', '-i', p, '-af', 'silencedetect=noise=-45dB:d=0.02', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    m = re.search(r'silence_start: (-?[\d.]+)\s*\n.*?silence_end: ([\d.]+)', out)
    if m and float(m.group(1)) <= 0.01:
        return float(m.group(2))
    return 0.0


GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'


def gemini_key():
    k = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not k:
        raise SystemExit(
            "GEMINI_API_KEY belum diatur. Buat API key di https://aistudio.google.com/apikey lalu simpan di Mac:\n"
            "  echo 'export GEMINI_API_KEY=\"KUNCI_ANDA\"' >> ~/.zshrc   (lalu buka terminal baru)\n"
            "Jangan tempel kunci ke chat.")
    return k


def gen_gemini(text, cfg, out_wav):
    import urllib.request, urllib.error, base64, time
    model = cfg.get('gemini_model', 'gemini-2.5-flash-preview-tts')
    voice = cfg.get('gemini_voice', 'Kore')
    gaya = cfg.get('gemini_gaya', 'Bacakan dalam bahasa Indonesia dengan nada ramah, jelas, dan penuh rasa ingin tahu, '
                                  'seperti narator video sains untuk anak muda')
    body = json.dumps({
        'contents': [{'parts': [{'text': f'{gaya}:\n{text}'}]}],
        'generationConfig': {'responseModalities': ['AUDIO'],
                             'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}},
    }).encode()
    req = urllib.request.Request(GEMINI_URL.format(model=model), data=body, method='POST',
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': gemini_key()})
    for coba in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='replace')[:600]
            if e.code in (429, 500, 503) and coba < 4:
                tunggu = 15 * (coba + 1)
                print(f"  [gemini] {e.code}, coba lagi dalam {tunggu} detik (kuota/server sibuk)...")
                time.sleep(tunggu); continue
            hint = {404: f"Model '{model}' tidak ditemukan. Cek nama model TTS terbaru di AI Studio dan isi "
                         "\"gemini_model\" di naskah.json.",
                    400: "Permintaan ditolak; periksa nama suara (gemini_voice) atau teks.",
                    403: "API key ditolak / belum aktif.", 429: "Kuota habis. Tunggu atau cek batas di AI Studio."}
            raise SystemExit(f"Gemini TTS gagal ({e.code}). {hint.get(e.code, '')}\n{msg}")
    try:
        part = next(p for p in data['candidates'][0]['content']['parts'] if 'inlineData' in p)['inlineData']
    except (KeyError, IndexError, StopIteration):
        raise SystemExit(f"Gemini tidak mengembalikan audio: {json.dumps(data)[:600]}")
    raw = base64.b64decode(part['data'])
    mime = part.get('mimeType', 'audio/L16;rate=24000')
    rate = int(re.search(r'rate=(\d+)', mime).group(1)) if 'rate=' in mime else 24000
    pcm = out_wav[:-4] + '.pcm'
    open(pcm, 'wb').write(raw)
    if 'wav' in mime:
        os.replace(pcm, out_wav[:-4] + '.src.wav'); to_wav(out_wav[:-4] + '.src.wav', out_wav)
        os.remove(out_wav[:-4] + '.src.wav')
    else:
        sh(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(rate), '-ac', '1', '-i', pcm,
            '-ac', '1', '-ar', str(SR), '-sample_fmt', 's16', out_wav])
        os.remove(pcm)
    trim_silence(out_wav)
    return estimate_words(text, wav_dur(out_wav))


ELEVEN_API = 'https://api.elevenlabs.io/v1'


# Berkas lokal (.env, .venv) dicari di folder skill dulu, lalu di ~/.config/video-animasi-edukasi.
# Folder kedua berguna bila skill dipasang sebagai plugin (folder plugin bisa terganti saat update).
SKILL_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CONFIG_DIR = os.path.expanduser('~/.config/video-animasi-edukasi')


def _lokal(*bagian):
    for d in (SKILL_DIR, CONFIG_DIR):
        p = os.path.join(d, *bagian)
        if os.path.exists(p):
            return p
    return None


def eleven_key():
    k = os.environ.get('ELEVENLABS_API_KEY') or os.environ.get('XI_API_KEY')
    env = _lokal('.env')
    if not k and env:
        for baris in open(env):
            nama, _, nilai = baris.strip().partition('=')
            if nama.replace('export ', '').strip() == 'ELEVENLABS_API_KEY' and nilai.strip():
                k = nilai.strip().strip('"\'')
    if not k:
        raise SystemExit(
            "ELEVENLABS_API_KEY belum diatur. Jalankan:\n"
            "  npx -y @elevenlabs/cli@latest onboard connect --env-path ~/.config/video-animasi-edukasi/.env\n"
            "atau simpan di ~/.zshrc: export ELEVENLABS_API_KEY=\"KUNCI_ANDA\" (lalu buka terminal baru)\n"
            "Jangan tempel kunci ke chat.")
    return k


def _eleven(path, body=None):
    import urllib.request, urllib.error
    req = urllib.request.Request(ELEVEN_API + path, data=json.dumps(body).encode() if body is not None else None,
                                 method='POST' if body is not None else 'GET',
                                 headers={'Content-Type': 'application/json', 'xi-api-key': eleven_key()})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def daftar_suara_eleven():
    data = _eleven('/voices')
    print("Suara di akun ElevenLabs Anda (salin voice_id ke \"eleven_voice\" di naskah.json):")
    for v in data.get('voices', []):
        lab = v.get('labels') or {}
        info = ', '.join(f"{k}={lab[k]}" for k in ('language', 'accent', 'gender', 'age', 'use_case') if lab.get(k))
        print(f"  {v['voice_id']}  {v.get('name', '')}  [{v.get('category', '')}]  {info}")
    print("Suara berbahasa Indonesia bisa ditambahkan dari Voice Library (elevenlabs.io/app/voice-library,\n"
          "filter Language: Indonesian) -> 'Add to my voices', lalu jalankan perintah ini lagi.")


def gen_elevenlabs(text, cfg, out_wav):
    import urllib.error, base64, time
    voice = cfg.get('eleven_voice')
    if not voice:
        daftar_suara_eleven()
        raise SystemExit("\nIsi \"eleven_voice\" (voice_id) di bagian \"suara\" naskah.json, lalu jalankan lagi.")
    model = cfg.get('eleven_model', 'eleven_multilingual_v2')
    vs = dict(stability=0.5, similarity_boost=0.75, style=0.0, use_speaker_boost=True, speed=1.0)
    vs.update(cfg.get('eleven_settings', {}))
    body = dict(text=text, model_id=model, voice_settings=vs)
    if model != 'eleven_multilingual_v2':
        body['language_code'] = cfg.get('eleven_bahasa', 'id')
    for k in ('_sebelum', '_sesudah'):          # konteks kalimat tetangga: intonasi antar-shot lebih nyambung
        if cfg.get(k) and model in ('eleven_multilingual_v2', 'eleven_turbo_v2_5', 'eleven_flash_v2_5'):
            body['previous_text' if k == '_sebelum' else 'next_text'] = cfg[k]
    if 'seed' in cfg:
        body['seed'] = cfg['seed']
    for coba in range(5):
        try:
            data = _eleven(f"/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", body)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='replace')[:600]
            if e.code in (429, 500, 502, 503) and coba < 4:
                tunggu = 10 * (coba + 1)
                print(f"  [elevenlabs] {e.code}, coba lagi dalam {tunggu} detik...")
                time.sleep(tunggu); continue
            hint = {401: "API key ditolak / izin text-to-speech belum aktif di kunci itu.",
                    402: "Kredit/kuota habis atau fitur butuh paket berbayar.",
                    404: "voice_id tidak ditemukan. Jalankan: python3 tts.py --suara-elevenlabs",
                    422: f"Permintaan tidak valid (cek eleven_model '{model}' / eleven_settings).",
                    429: "Terlalu banyak permintaan / kuota habis."}
            raise SystemExit(f"ElevenLabs gagal ({e.code}). {hint.get(e.code, '')}\n{msg}")
    mp3 = out_wav[:-4] + '.mp3'
    open(mp3, 'wb').write(base64.b64decode(data['audio_base64']))
    to_wav(mp3, out_wav); os.remove(mp3)
    al = data.get('alignment') or data.get('normalized_alignment')
    words = []
    if al and al.get('characters'):
        cur, t0, t1, tag = '', None, 0.0, False
        for ch, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            if ch in '[]':                      # tag audio v3/v4 seperti [whispers] tidak diucapkan
                tag = ch == '['; continue
            if tag:
                continue
            if ch.isspace():
                if cur:
                    words.append(dict(text=cur, start=t0, dur=max(0.05, t1 - t0)))
                cur, t0 = '', None
            else:
                if t0 is None:
                    t0 = a
                cur += ch; t1 = b
        if cur:
            words.append(dict(text=cur, start=t0, dur=max(0.05, t1 - t0)))
        for w in words:
            w['text'] = re.sub(r'[^\w.,%-]', '', w['text'])
    lead = leading_silence(out_wav)
    trim_silence(out_wav)
    if not words:
        return estimate_words(text, wav_dur(out_wav))
    for w in words:
        w['start'] = max(0.0, w['start'] - lead)
    return words


def gen_say(text, cfg, out_wav):
    aiff = out_wav[:-4] + '.aiff'
    sh(['say', '-v', cfg.get('say_voice', 'Damayanti'), '-r', str(cfg.get('say_rate', 180)), '-o', aiff, text])
    to_wav(aiff, out_wav); os.remove(aiff)
    trim_silence(out_wav)
    return estimate_words(text, wav_dur(out_wav))


def estimate_words(text, dur):
    toks = text.split()
    wts = [len(re.sub(r'\W', '', t)) + 2 + (4 if re.search(r'[,.;:!?]$', t) else 0) for t in toks]
    tot, t, out = sum(wts) or 1, 0.0, []
    for tok, w in zip(toks, wts):
        d = dur * w / tot
        out.append(dict(text=re.sub(r'[^\w.,%-]', '', tok), start=t, dur=d * 0.85))
        t += d
    return out


def read_pcm(p):
    with wave.open(p) as w:
        a = array.array('h'); a.frombytes(w.readframes(w.getnframes()))
        return a


def srt_time(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def subtitle_chunks(narasi, a0, adur, max_kata=7):
    """Pecah narasi jadi potongan pendek; waktunya dibagi proporsional jumlah huruf."""
    parts = re.split(r'(?<=[.!?,;:])\s+', narasi.strip())
    chunks = []
    for p in parts:
        ws = p.split()
        for i in range(0, len(ws), max_kata):
            chunks.append(' '.join(ws[i:i + max_kata]))
    tot = sum(len(c) for c in chunks) or 1
    t, out = a0, []
    for c in chunks:
        d = adur * len(c) / tot
        out.append((t, t + d, c)); t += d
    return out


def main():
    # pakai venv skill (berisi edge-tts) bila python saat ini belum punya edge-tts
    venv_py = _lokal('.venv', 'Scripts', 'python.exe') if os.name == 'nt' else _lokal('.venv', 'bin', 'python')
    if not have_edge() and venv_py and not os.environ.get('MK_TTS_VENV'):
        os.environ['MK_TTS_VENV'] = '1'
        if os.name == 'nt':  # execv di Windows tidak menunggu proses baru; jalankan lalu teruskan kode keluarnya
            sys.exit(subprocess.run([venv_py] + sys.argv).returncode)
        os.execv(venv_py, [venv_py] + sys.argv)
    if '--suara-elevenlabs' in sys.argv:
        daftar_suara_eleven(); return
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    proj = os.path.abspath(sys.argv[1])
    cfg = json.load(open(os.path.join(proj, 'naskah.json')))
    suara = dict(cfg.get('suara', {}))
    if '--mesin' in sys.argv:
        suara['mesin'] = sys.argv[sys.argv.index('--mesin') + 1]
    mesin = suara.get('mesin', 'auto')
    if mesin == 'auto':
        mesin = 'edge' if have_edge() else 'say'
    if not shutil.which('ffmpeg'):
        raise SystemExit("ffmpeg belum terpasang. macOS: brew install ffmpeg  ·  Windows: winget install ffmpeg "
                         "(lalu buka terminal baru)")
    if mesin == 'say' and sys.platform != 'darwin':
        raise SystemExit("Mesin 'say' hanya ada di macOS. Pasang edge-tts (lihat README) atau pakai gemini/elevenlabs.")
    if mesin == 'edge' and not have_edge():
        raise SystemExit("Paket edge-tts belum terpasang. Pasang dengan: pip3 install edge-tts  (atau pakai --mesin say)")
    if mesin == 'gemini':
        gemini_key()   # berhenti lebih awal dengan petunjuk bila kunci belum diatur
    if mesin == 'elevenlabs':
        eleven_key()
    ulang = '--ulang' in sys.argv
    adir = os.path.join(proj, 'audio'); os.makedirs(adir, exist_ok=True)
    jeda_awal, jeda_akhir = cfg.get('jeda_awal', 0.35), cfg.get('jeda_akhir', 0.45)

    cache_p = os.path.join(adir, 'cache.json')
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    shots, t = [], 0.0
    ucap = [x.get('ucapan', x.get('narasi', '')).strip() for x in cfg['shots']]
    for idx, s in enumerate(cfg['shots']):
        sid, narasi = s['id'], s.get('narasi', '').strip()
        ucapan = s.get('ucapan', narasi)
        wav = os.path.join(adir, f'{sid}.wav')
        key = f"{mesin}|{json.dumps(suara, sort_keys=True)}|{ucapan}"
        words, adur = [], 0.0
        if ucapan:
            if ulang or cache.get(sid, {}).get('key') != key or not os.path.exists(wav):
                print(f"[tts:{mesin}] {sid}: {ucapan[:60]}...")
                gen = {'edge': gen_edge, 'gemini': gen_gemini, 'say': gen_say, 'elevenlabs': gen_elevenlabs}[mesin]
                sx = dict(suara)
                if mesin == 'elevenlabs':
                    sx['_sebelum'] = ucap[idx - 1] if idx > 0 else ''
                    sx['_sesudah'] = ucap[idx + 1] if idx + 1 < len(ucap) else ''
                words = gen(ucapan, sx, wav)
                cache[sid] = dict(key=key, words=words)
            words = cache[sid]['words']
            adur = wav_dur(wav)
        ja = s.get('jeda_awal', jeda_awal)
        jk = s.get('jeda_akhir', jeda_akhir)
        dur = max(s.get('durasi_min', 0), ja + adur + jk)
        a0 = t + ja
        shots.append(dict(id=sid, start=round(t, 3), dur=round(dur, 3), audio_start=round(a0, 3),
                          audio_dur=round(adur, 3), narasi=narasi,
                          words=[dict(text=w['text'], start=round(a0 + w['start'], 3), dur=round(w['dur'], 3)) for w in words]))
        t += dur
    json.dump(cache, open(cache_p, 'w'), ensure_ascii=False, indent=1)

    total = round(t + cfg.get('ekor', 0.6), 3)
    # gabungkan menjadi satu trek narasi
    buf = array.array('h', bytes(2 * int(total * SR + SR)))
    for s in shots:
        p = os.path.join(adir, f"{s['id']}.wav")
        if s['audio_dur'] > 0:
            pcm = read_pcm(p); o = int(s['audio_start'] * SR)
            buf[o:o + len(pcm)] = pcm
    buf = buf[:int(total * SR)]
    with wave.open(os.path.join(adir, 'narasi.wav'), 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(buf.tobytes())

    json.dump(dict(total=total, fps=cfg.get('fps', 30), mesin=mesin, shots=shots),
              open(os.path.join(proj, 'timing.json'), 'w'), ensure_ascii=False, indent=1)
    n, lines = 1, []
    for s in shots:
        if s['narasi'] and s['audio_dur'] > 0:
            for a, b, c in subtitle_chunks(s['narasi'], s['audio_start'], s['audio_dur']):
                lines += [str(n), f"{srt_time(a)} --> {srt_time(b)}", c, '']; n += 1
    open(os.path.join(proj, 'subtitle.srt'), 'w').write('\n'.join(lines))
    print(f"Selesai: {len(shots)} shot, total {total:.1f} detik, mesin={mesin}")
    for s in shots:
        print(f"  {s['id']}: {s['start']:6.2f}s  durasi {s['dur']:.2f}s  ({len(s['words'])} kata)")


if __name__ == '__main__':
    main()
