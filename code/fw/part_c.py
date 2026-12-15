# ====================================================================== part_c: plan, audio mix, main
def _save_plan():
    with open(f'{OUT}/plan.pkl', 'wb') as f: pickle.dump(dict(TIM=TIM, WORDS=WORDS, ENV=ENV), f)
def _load_plan():
    with open(f'{OUT}/plan.pkl', 'rb') as f: P = pickle.load(f)
    TIM[:] = P['TIM']; WORDS[:] = P['WORDS']; ENV[:] = P['ENV']
    CHUNKS[:] = [[chunks_of(ws) for ws in W_] for W_ in WORDS]

def _resamp(a, sr0, sr1):
    import scipy.signal as sg
    from math import gcd
    g = gcd(sr0, sr1); return sg.resample_poly(a, sr1 // g, sr0 // g).astype(np.float32)

def _wav(path, a, sr):
    a = np.clip(a, -1, 1); b = (a * 32767).astype(np.int16)
    with wavmod.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b.tobytes())

def music(total, drops):
    """calm pulsing bed: minor pad + soft kick + hats, 96 bpm"""
    t = np.arange(int(total * ASR)) / ASR; out = np.zeros_like(t)
    bpm = 96; beat = 60 / bpm
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 196.0, 246.94)]
    bar = 4 * beat
    for k in range(int(total / bar) + 1):
        t0 = k * bar; i0 = int(t0 * ASR); i1 = min(len(t), int((t0 + bar) * ASR))
        if i0 >= len(t): break
        tt = t[i0:i1] - t0; env = np.clip(tt / 0.4, 0, 1) * np.clip((bar - tt) / 0.4, 0, 1)
        for f in chords[k % 4]:
            out[i0:i1] += 0.05 * env * (np.sin(2 * np.pi * f / 2 * tt) + 0.3 * np.sin(2 * np.pi * f * tt + 0.3))
        out[i0:i1] += 0.07 * env * np.sin(2 * np.pi * chords[k % 4][0] / 4 * tt)
    for k in range(int(total / beat) + 1):
        t0 = k * beat; i0 = int(t0 * ASR)
        if i0 >= len(t): break
        L = min(int(0.3 * ASR), len(t) - i0); tt = np.arange(L) / ASR
        out[i0:i0 + L] += 0.22 * np.sin(2 * np.pi * (48 + 60 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.12)
        j0 = int((t0 + beat / 2) * ASR)
        if j0 + 2000 < len(t):
            out[j0:j0 + 2000] += 0.03 * _hp(RNG.standard_normal(2000), 6000) * np.exp(-np.arange(2000) / 300)
    g = np.ones_like(t)
    for a, b in drops:
        i0, i1 = int(max(0, a) * ASR), int(b * ASR)
        if i1 <= i0: continue
        g[i0:i1] = 0.0
        f = int(0.05 * ASR)
        g[max(0, i0 - f):i0] = np.minimum(g[max(0, i0 - f):i0], np.linspace(1, 0, len(g[max(0, i0 - f):i0])))
        g[i1:i1 + f] = np.minimum(g[i1:i1 + f], np.linspace(0, 1, len(g[i1:i1 + f])))
    return out * g * 0.55

def mix_bed():
    total = sum(d for d, _ in TIM) + 6
    bed_sfx = np.zeros(int(total * ASR), np.float32); drops = []
    off = 0.0
    fn = globals().get('sfx_events')
    for i in range(len(SCRIPT)):
        if fn:
            E, D = fn(i)
            for (tt, name, g, kw) in E:
                a = SND[name](**kw).astype(np.float32) * g * 0.6
                j = int((off + max(0.0, tt)) * ASR)
                if j >= len(bed_sfx): continue
                L = min(len(a), len(bed_sfx) - j); bed_sfx[j:j + L] += a[:L]
            drops += [(off + a, off + b) for a, b in D]
        off += TIM[i][0]
    m = music(total, drops)
    _wav(f'{OUT}/bed.wav', np.tanh((bed_sfx + m) * 1.1) * 0.9, ASR)

def plan_all():
    os.environ['OUT'] = OUT
    TIM.clear(); WORDS.clear(); ENV.clear()
    clips = []
    for i, (fn, parts) in enumerate(SCRIPT):
        t = 0.25 if i == 0 else LEAD
        segs = []; pieces = []; wsc = []
        for tt, ct in parts:
            a = tts(tt, None)
            segs.append((t, t + len(a) / SR)); pieces.append((t, a))
            wsc.append(align(tt, ct, a, t))
            t += len(a) / SR + GAP
        dur = t - GAP + TAIL + EXTRA.get(fn.__name__, 0)
        TIM.append((dur, segs)); WORDS.append(wsc); clips.append(pieces)
        n = int(dur * FPS) + 2; env = np.zeros(n, np.float32); hop = SR // FPS
        for t0, a in pieces:
            for k in range(n):
                j = int((k / FPS - t0) * SR)
                if 0 <= j < len(a): env[k] = max(env[k], np.sqrt(np.mean(a[j:j + hop] ** 2)))
        nz = env[env > 0]
        ENV.append(np.clip(env / (np.percentile(nz, 90) + 1e-6), 0, 1) if len(nz) else env)
        print(i, fn.__name__, round(dur, 2), [(round(a, 2), round(b, 2)) for a, b in segs], flush=True)
    total = sum(d for d, _ in TIM)
    v = np.zeros(int((total + 1) * SR), np.float32); off = 0.0
    for i, pieces in enumerate(clips):
        for t0, a in pieces:
            j = int((off + t0) * SR); v[j:j + len(a)] += a
        off += TIM[i][0]
    _wav(f'{OUT}/voice.wav', v, SR)
    _save_plan()
    CHUNKS[:] = [[chunks_of(ws) for ws in W_] for W_ in WORDS]
    mix_bed()
    print('total', total)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'plan': plan_all()
    else:
        _load_plan()
        if cmd == 'mix': mix_bed()
        elif cmd == 'test':
            for arg in sys.argv[2:]:
                i, t = arg.split(':'); frame(int(i), float(t)).save(f'{OUT}/test_{i}_{t}.png')
        elif cmd == 'dur': print(round(sum(d for d, _ in TIM), 2))
        else: render_scene(int(cmd))
