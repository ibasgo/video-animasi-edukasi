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
import array
import asyncio
import base64
import errno
import json
import os
import re
import shutil
import subprocess
import sys
import wave
from tempfile import TemporaryDirectory
from urllib.error import HTTPError, URLError

from validasi import nama_aman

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


def audio_base64(data, mesin):
    try:
        raw = base64.b64decode(data, validate=True)
    except (TypeError, ValueError):
        raw = b''
    if not raw:
        raise SystemExit(f"{mesin} tidak mengembalikan audio yang valid.")
    return raw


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
    from aiohttp import ClientError, ClientResponseError
    from edge_tts.exceptions import EdgeTTSException, NoAudioReceived

    mp3 = out_wav[:-4] + '.mp3'
    try:
        words = asyncio.run(_edge(text, cfg.get('edge_voice', 'id-ID-GadisNeural'), cfg.get('laju', '+0%'),
                                  cfg.get('nada', '+0Hz'), mp3))
    except ClientResponseError as e:
        raise SystemExit(f"Edge TTS gagal (HTTP {e.status}). Periksa akses ke speech.platform.bing.com.") from None
    except (ClientError, TimeoutError) as e:
        raise SystemExit(f"Edge TTS gagal terhubung ({type(e).__name__}). Periksa jaringan dan proxy.") from None
    except NoAudioReceived:
        raise SystemExit("Edge TTS tidak mengembalikan audio. Periksa suara, laju, dan teks ucapan.") from None
    except EdgeTTSException:
        raise SystemExit("Edge TTS mengembalikan respons audio yang tidak valid atau terputus.") from None
    except ValueError:
        raise SystemExit("Pengaturan Edge TTS tidak valid. Periksa edge_voice, laju, dan nada.") from None
    if os.path.getsize(mp3) == 0:
        raise SystemExit("Edge TTS tidak mengembalikan audio.")
    to_wav(mp3, out_wav); os.remove(mp3)
    # edge memberi offset relatif terhadap audio asli; ukur hening di awal agar sinkron setelah trim
    lead = leading_silence(out_wav)
    trim_silence(out_wav)
    if not words:
        print("[tts:edge] Waktu per kata tidak tersedia. Sinkronisasi menggunakan perkiraan.")
        return estimate_words(text, wav_dur(out_wav))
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
    import urllib.request, time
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
        except HTTPError as e:
            e.close()
            if e.code in (429, 500, 503) and coba < 4:
                tunggu = 15 * (coba + 1)
                print(f"  [gemini] {e.code}, coba lagi dalam {tunggu} detik (kuota/server sibuk)...")
                time.sleep(tunggu); continue
            hint = {404: f"Model '{model}' tidak ditemukan. Cek nama model TTS terbaru di AI Studio dan isi "
                         "\"gemini_model\" di naskah.json.",
                    400: "Permintaan ditolak; periksa nama suara (gemini_voice) atau teks.",
                    403: "API key ditolak / belum aktif.", 429: "Kuota habis. Tunggu atau cek batas di AI Studio."}
            raise SystemExit(f"Gemini TTS gagal (HTTP {e.code}). {hint.get(e.code, '')}") from None
        except (URLError, TimeoutError):
            raise SystemExit("Gemini TTS gagal terhubung. Periksa jaringan dan proxy.") from None
        except ValueError:
            raise SystemExit("Gemini TTS mengembalikan respons yang tidak valid.") from None
    try:
        part = next(p for p in data['candidates'][0]['content']['parts'] if 'inlineData' in p)['inlineData']
        raw = audio_base64(part['data'], 'Gemini TTS')
        mime = part.get('mimeType', 'audio/L16;rate=24000').lower()
    except (KeyError, IndexError, StopIteration, TypeError, AttributeError):
        raise SystemExit("Gemini TTS tidak mengembalikan audio yang valid.") from None
    pcm = out_wav[:-4] + '.pcm'
    open(pcm, 'wb').write(raw)
    if mime.split(';', 1)[0] in ('audio/wav', 'audio/x-wav', 'audio/wave'):
        os.replace(pcm, out_wav[:-4] + '.src.wav'); to_wav(out_wav[:-4] + '.src.wav', out_wav)
        os.remove(out_wav[:-4] + '.src.wav')
    elif mime.split(';', 1)[0] in ('audio/l16', 'audio/pcm'):
        matched_rate = re.search(r'rate=(\d+)', mime)
        rate = int(matched_rate.group(1)) if matched_rate else 24000
        sh(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(rate), '-ac', '1', '-i', pcm,
            '-ac', '1', '-ar', str(SR), '-sample_fmt', 's16', out_wav])
        os.remove(pcm)
    else:
        raise SystemExit("Gemini TTS mengembalikan format audio yang belum didukung.")
    trim_silence(out_wav)
    return estimate_words(text, wav_dur(out_wav))


ELEVEN_API = 'https://api.elevenlabs.io/v1'
ELEVEN_MODEL_DEFAULT = 'eleven_multilingual_v2'
ELEVEN_MODEL_KONTEKS = {ELEVEN_MODEL_DEFAULT, 'eleven_turbo_v2_5', 'eleven_flash_v2_5'}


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
    import urllib.request
    req = urllib.request.Request(ELEVEN_API + path, data=json.dumps(body).encode() if body is not None else None,
                                 method='POST' if body is not None else 'GET',
                                 headers={'Content-Type': 'application/json', 'xi-api-key': eleven_key()})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            response = json.load(r)
    except HTTPError:
        raise
    except (URLError, TimeoutError):
        raise SystemExit("ElevenLabs gagal terhubung. Periksa jaringan dan proxy.") from None
    except ValueError:
        raise SystemExit("ElevenLabs mengembalikan respons yang tidak valid.") from None
    if not isinstance(response, dict):
        raise SystemExit("ElevenLabs mengembalikan respons yang tidak valid.")
    return response


def daftar_suara_eleven():
    try:
        data = _eleven('/voices')
    except HTTPError as e:
        e.close()
        raise SystemExit(f"Gagal mengambil daftar suara ElevenLabs (HTTP {e.code}). Periksa izin API key.") from None
    print("Suara di akun ElevenLabs Anda (salin voice_id ke \"eleven_voice\" di naskah.json):")
    for v in data.get('voices', []):
        lab = v.get('labels') or {}
        info = ', '.join(f"{k}={lab[k]}" for k in ('language', 'accent', 'gender', 'age', 'use_case') if lab.get(k))
        print(f"  {v['voice_id']}  {v.get('name', '')}  [{v.get('category', '')}]  {info}")
    print("Suara berbahasa Indonesia bisa ditambahkan dari Voice Library (elevenlabs.io/app/voice-library,\n"
          "filter Language: Indonesian) -> 'Add to my voices', lalu jalankan perintah ini lagi.")


def gen_elevenlabs(text, cfg, out_wav):
    import time
    voice = cfg.get('eleven_voice')
    if not voice:
        daftar_suara_eleven()
        raise SystemExit("\nIsi \"eleven_voice\" (voice_id) di bagian \"suara\" naskah.json, lalu jalankan lagi.")
    model = cfg.get('eleven_model', ELEVEN_MODEL_DEFAULT)
    vs = dict(stability=0.5, similarity_boost=0.75, style=0.0, use_speaker_boost=True, speed=1.0)
    vs.update(cfg.get('eleven_settings', {}))
    body = dict(text=text, model_id=model, voice_settings=vs)
    if model != ELEVEN_MODEL_DEFAULT:
        body['language_code'] = cfg.get('eleven_bahasa', 'id')
    for k in ('_sebelum', '_sesudah'):          # konteks kalimat tetangga: intonasi antar-shot lebih nyambung
        if cfg.get(k) and model in ELEVEN_MODEL_KONTEKS:
            body['previous_text' if k == '_sebelum' else 'next_text'] = cfg[k]
    if 'seed' in cfg:
        body['seed'] = cfg['seed']
    for coba in range(5):
        try:
            data = _eleven(f"/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128", body)
            break
        except HTTPError as e:
            e.close()
            if e.code in (429, 500, 502, 503) and coba < 4:
                tunggu = 10 * (coba + 1)
                print(f"  [elevenlabs] {e.code}, coba lagi dalam {tunggu} detik...")
                time.sleep(tunggu); continue
            hint = {401: "API key ditolak / izin text-to-speech belum aktif di kunci itu.",
                    402: "Kredit/kuota habis atau fitur butuh paket berbayar.",
                    404: "voice_id tidak ditemukan. Jalankan: python3 tts.py --suara-elevenlabs",
                    422: f"Permintaan tidak valid (cek eleven_model '{model}' / eleven_settings).",
                    429: "Terlalu banyak permintaan / kuota habis."}
            raise SystemExit(f"ElevenLabs gagal (HTTP {e.code}). {hint.get(e.code, '')}") from None
    mp3 = out_wav[:-4] + '.mp3'
    open(mp3, 'wb').write(audio_base64(data.get('audio_base64'), 'ElevenLabs'))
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


def durasi_pcm(wav):
    """Durasi cache atau hasil sintesis yang bisa langsung digabungkan."""
    try:
        with wave.open(wav) as w:
            frames = w.getnframes()
            if frames and (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, SR):
                w.setpos(frames - 1)
                if len(w.readframes(1)) == 2:
                    return frames / SR
    except (FileNotFoundError, EOFError, wave.Error):
        pass
    return 0.0


def buat_narasi(proj, cfg, suara, mesin, ulang, gen):
    ids = {'narasi', 'campuran'}
    for shot in cfg['shots']:
        sid = shot.get('id')
        if not nama_aman(sid) or sid.casefold() in ids:
            raise SystemExit(f"ID shot {sid!r} harus unik, aman, dan bukan nama keluaran audio.")
        ids.add(sid.casefold())
    adir = os.path.join(proj, 'audio')
    os.makedirs(adir, exist_ok=True)
    # Pertahankan berkas kunci. Kunci dilepas saat berkas ditutup, termasuk setelah proses gagal.
    with open(os.path.join(adir, '.tts.lock'), 'ab') as kunci:
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(kunci.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(kunci.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as e:
            if e.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise SystemExit("Sintesis untuk proyek ini sedang berjalan. Tunggu hingga selesai.") from None
            raise
        with TemporaryDirectory(prefix='.tts-', dir=adir) as audio_tmp, \
             TemporaryDirectory(prefix='.tts-', dir=proj) as proyek_tmp:
            susun_narasi(proj, adir, cfg, suara, mesin, ulang, gen, audio_tmp, proyek_tmp)


def susun_narasi(proj, adir, cfg, suara, mesin, ulang, gen, audio_tmp, proyek_tmp):
    jeda_awal, jeda_akhir = cfg.get('jeda_awal', 0.35), cfg.get('jeda_akhir', 0.45)
    cache_p = os.path.join(adir, 'cache.json')
    cache = {}
    if os.path.exists(cache_p):
        with open(cache_p, encoding='utf-8') as f:
            cache = json.load(f)
    shots, t = [], 0.0
    wav_shots, terbitkan = {}, {}
    ucap = [x.get('ucapan', x.get('narasi', '').strip()) for x in cfg['shots']]
    for idx, s in enumerate(cfg['shots']):
        sid, narasi = s['id'], s.get('narasi', '').strip()
        ucapan = ucap[idx]
        words, adur = [], 0.0
        if ucapan.strip():
            sx = suara
            if mesin == 'elevenlabs' and suara.get('eleven_model', ELEVEN_MODEL_DEFAULT) in ELEVEN_MODEL_KONTEKS:
                sebelum = ucap[idx - 1].strip() if idx > 0 else ''
                sesudah = ucap[idx + 1].strip() if idx + 1 < len(ucap) else ''
                if sebelum or sesudah:
                    sx = dict(suara, _sebelum=sebelum, _sesudah=sesudah)
            key = f"{mesin}|{json.dumps(sx, sort_keys=True)}|{ucapan}"
            wav = os.path.join(adir, f'{sid}.wav')
            if not ulang and cache.get(sid, {}).get('key') == key:
                adur = durasi_pcm(wav)
            if adur:
                words = cache[sid]['words']
            else:
                temp_wav = os.path.join(audio_tmp, f'{sid}.wav')
                print(f"[tts:{mesin}] {sid}: {ucapan[:60]}...")
                words = gen(ucapan, sx, temp_wav)
                adur = durasi_pcm(temp_wav)
                if not adur:
                    raise SystemExit(f"Shot {sid} tidak memiliki audio 48 kHz mono yang dapat dipakai.")
                cache[sid] = dict(key=key, words=words)
                terbitkan[temp_wav] = wav
                wav = temp_wav
            tempo = float(cfg.get('tempo_suara', 1.0))   # percepat/perlambat audio jadi tanpa sintesis ulang
            if abs(tempo - 1.0) > 1e-3:
                wt = os.path.join(audio_tmp, f'{sid}_x{tempo:g}.wav')
                sh(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-af', f'atempo={tempo}', '-ac', '1',
                    '-ar', str(SR), '-sample_fmt', 's16', wt])
                words = [dict(w, start=w['start'] / tempo, dur=w['dur'] / tempo) for w in words]
                adur = durasi_pcm(wt)
                wav = wt
            wav_shots[sid] = wav
            if mesin == 'edge':
                # Penanda akhir dari layanan dapat mencakup ekor yang sudah dipangkas.
                # Terapkan juga pada cache lama dengan mempertahankan waktu mulai kata.
                words = [
                    dict(w, dur=min(w['dur'], adur - w['start'])) if 0 <= w['start'] <= adur else w
                    for w in words
                ]
        ja = s.get('jeda_awal', jeda_awal)
        jk = s.get('jeda_akhir', jeda_akhir)
        dur = max(s.get('durasi_min', 0), ja + adur + jk)
        a0 = t + ja
        shots.append(dict(id=sid, start=round(t, 3), dur=round(dur, 3), audio_start=round(a0, 3),
                          audio_dur=round(adur, 3), narasi=narasi, ucapan=ucapan,
                          words=[dict(text=w['text'], start=round(a0 + w['start'], 3), dur=round(w['dur'], 3)) for w in words]))
        t += dur

    total = round(t + cfg.get('ekor', 0.6), 3)
    buf = array.array('h', bytes(2 * int(total * SR + SR)))
    for s in shots:
        if s['audio_dur'] > 0:
            pcm = read_pcm(wav_shots[s['id']])
            o = int(s['audio_start'] * SR)
            buf[o:o + len(pcm)] = pcm
    buf = buf[:int(total * SR)]
    narasi_tmp = os.path.join(audio_tmp, 'narasi.wav')
    with wave.open(narasi_tmp, 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(buf.tobytes())

    timing_tmp = os.path.join(proyek_tmp, 'timing.json')
    with open(timing_tmp, 'w', encoding='utf-8') as f:
        json.dump(dict(total=total, fps=cfg.get('fps', 30), mesin=mesin, shots=shots),
                  f, ensure_ascii=False, indent=1)
    n, lines = 1, []
    for s in shots:
        if s['narasi'] and s['audio_dur'] > 0:
            for a, b, c in subtitle_chunks(s['narasi'], s['audio_start'], s['audio_dur']):
                lines += [str(n), f"{srt_time(a)} --> {srt_time(b)}", c, '']; n += 1
    subtitle_tmp = os.path.join(proyek_tmp, 'subtitle.srt')
    with open(subtitle_tmp, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    cache_tmp = os.path.join(audio_tmp, 'cache.json')
    with open(cache_tmp, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=1)

    # Jangan mengganti artefak lama jika salah satu shot atau penyusunan akhir gagal.
    terbitkan.update({narasi_tmp: os.path.join(adir, 'narasi.wav'),
                      timing_tmp: os.path.join(proj, 'timing.json'),
                      subtitle_tmp: os.path.join(proj, 'subtitle.srt'), cache_tmp: cache_p})
    for sumber, tujuan in terbitkan.items():
        os.replace(sumber, tujuan)
    print(f"Selesai: {len(shots)} shot, total {total:.1f} detik, mesin={mesin}")
    for s in shots:
        print(f"  {s['id']}: {s['start']:6.2f}s  durasi {s['dur']:.2f}s  ({len(s['words'])} kata)")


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
    with open(os.path.join(proj, 'naskah.json'), encoding='utf-8') as f:
        cfg = json.load(f)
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
    gen = {'edge': gen_edge, 'gemini': gen_gemini, 'say': gen_say, 'elevenlabs': gen_elevenlabs}.get(mesin)
    if gen is None:
        raise SystemExit("Mesin tidak dikenal. Pilih auto, edge, gemini, elevenlabs, atau say.")
    buat_narasi(proj, cfg, suara, mesin, '--ulang' in sys.argv, gen)


if __name__ == '__main__':
    main()
