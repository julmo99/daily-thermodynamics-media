"""Chatterbox voice clone TTS with take selection (rebuilt 15.12.2026).
Set REF, EXAG, CFG, SPEED from the scenes file. tts(text, path) -> float32 mono @ 24 kHz."""
import os, hashlib, subprocess, tempfile
import numpy as np
import soundfile as sf

REF = '/home/claude/voicemale/ref_am_michael.wav'
EXAG, CFG, SPEED = 0.55, 0.5, 1.24
TAKES = 3
SR = 24000
_M = {}

def _model():
    if 'm' not in _M:
        import torch
        torch.set_num_threads(2)
        from chatterbox.tts import ChatterboxTTS
        _M['m'] = ChatterboxTTS.from_pretrained(device='cpu')
    return _M['m']

def _trim(a, thr=0.02):
    env = np.abs(a); m = env.max() + 1e-9
    idx = np.where(env > thr * m)[0]
    if len(idx) == 0: return a
    i0 = max(0, idx[0] - int(0.03 * SR)); i1 = min(len(a), idx[-1] + int(0.06 * SR))
    return a[i0:i1]

def _speed(a, sp):
    if abs(sp - 1) < 1e-3: return a
    with tempfile.TemporaryDirectory() as td:
        sf.write(f'{td}/i.wav', a, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{td}/i.wav', '-filter:a', f'atempo={sp}', '-ar', str(SR), f'{td}/o.wav'], check=True)
        b, _ = sf.read(f'{td}/o.wav', dtype='float32')
    return b

def _score(a, text):
    """lower is better: duration plausibility + no long internal silences + no clipping/garbage tail"""
    dur = len(a) / SR
    words = len(text.split())
    exp = (0.30 * words + 0.06 * len(text)) / 2 / SPEED + 0.15
    pen = abs(np.log(max(dur, 0.1) / exp)) * 2
    hop = int(0.01 * SR); r = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a) - hop, hop)])
    sil = r < 0.02 * (r.max() + 1e-9); run = 0; worst = 0
    for v in sil:
        run = run + 1 if v else 0; worst = max(worst, run)
    if worst > 45: pen += (worst - 45) / 20
    return pen

def tts(text, path=None):
    key = hashlib.md5(f'{text}|{REF}|{EXAG}|{CFG}|{SPEED}'.encode()).hexdigest()[:16]
    d = os.environ.get('OUT', '.') + '/wav_cb'; os.makedirs(d, exist_ok=True)
    fp = f'{d}/{key}.wav'
    if os.path.exists(fp):
        a, _ = sf.read(fp, dtype='float32'); return a
    import torch
    m = _model(); best = None
    for k in range(TAKES):
        torch.manual_seed(1000 + k * 17)
        wav = m.generate(text, audio_prompt_path=REF, exaggeration=EXAG, cfg_weight=CFG)
        a = wav.squeeze().cpu().numpy().astype(np.float32)
        if m.sr != SR:
            import librosa; a = librosa.resample(a, orig_sr=m.sr, target_sr=SR)
        a = _trim(_speed(_trim(a), SPEED))
        sc = _score(a, text)
        if best is None or sc < best[0]: best = (sc, a)
        if sc < 0.35: break
    a = best[1] / (np.abs(best[1]).max() + 1e-9) * 0.9
    sf.write(fp, a, SR)
    return a
