"""part_a: framework head (rebuilt 15.12.2026). Concatenate: part_a + <scenes> + part_b + <sfx> + part_c."""
import sys, os, math, random, subprocess, json, pickle, hashlib
import wave as wavmod
sys.path.insert(0, '/home/claude/fw'); sys.path.insert(0, '/home/claude')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from micro_rich import (rich, rich_parts, font, s, B, ease, easeio, prog, lerp, lerpc, clamp, BG, WHITE, YELLOW, ORANGE, CYAN,
                        GREEN, GREY, FB, FS, W, H, S, FPS, si, CUR)

OUT = os.environ.get('OUT') or os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'out')
os.makedirs(OUT, exist_ok=True)
SR = 24000
ASR = 44100
LEAD, GAP, TAIL = 0.12, 0.08, 0.2
DY = 130
RED = (240, 70, 60)
TIM, WORDS, CHUNKS, ENV = [], [], [], []
EXTRA = {}

def mouth_at(t):
    env = ENV[CUR[0]]; k = int(t * FPS)
    return float(env[k]) if 0 <= k < len(env) else 0.0

# ====================================================================== text alignment
PUN = '.,!?:;…'
def split_phr(text):
    P = [[]]
    for w in text.split():
        if w in ('–', '—'):
            if P[-1]: P.append([])
            continue
        P[-1].append(w)
        if w.replace('*', '')[-1] in PUN: P.append([])
    return [p for p in P if p]

SYL = {'cm': 4, 'km': 4, '#1': 3, '#2': 3, '#3': 3, '×': 1, '2.45': 6, '300,000': 4, '1–2': 3, '12': 2, '20': 2,
       '3': 1, '6': 1, 'USDA': 4}
def syl(w):
    w0 = w.replace('*', '').strip(PUN + '"\'')
    if w0 in SYL: return SYL[w0]
    if any(ch.isdigit() for ch in w0): return 1.2 * sum(ch.isdigit() for ch in w0)
    g = 0; prev = False
    for ch in w0.lower():
        v = ch in 'aeiouy'
        if v and not prev: g += 1
        prev = v
    if w0.lower().endswith('e') and g > 1: g -= 1
    return max(1, g)

def gaps_of(a):
    hop = int(0.01 * SR); n = len(a) // hop
    r = np.array([np.sqrt(np.mean(a[k * hop:(k + 1) * hop] ** 2)) for k in range(n)])
    sil = r < 0.03 * r.max()
    out = []; k = 0
    while k < n:
        if sil[k]:
            j = k
            while j < n and sil[j]: j += 1
            if k > 3 and j < n - 3 and (j - k) >= 6: out.append((k * 0.01, j * 0.01))
            k = j
        else: k += 1
    return out

def align(tts_text, cap_text, a, t0):
    """returns list of words: (text, emph, ts, te, phrase_idx, phrase_end)"""
    tp, cp = split_phr(tts_text), split_phr(cap_text)
    assert len(tp) == len(cp), (tts_text, cap_text, len(tp), len(cp))
    dur = len(a) / SR
    wts = [sum(syl(w) for w in p) + 0.8 for p in tp]
    cum = np.cumsum(wts) / sum(wts)
    gaps = gaps_of(a); used = -1; bounds = [(0.0, None)]
    for j in range(len(tp) - 1):
        exp_t = cum[j] * dur
        best = None
        for gi, (g0, g1) in enumerate(gaps):
            if gi <= used: continue
            dd = abs((g0 + g1) / 2 - exp_t)
            if dd < 0.22 * dur and (best is None or dd < best[0]): best = (dd, gi)
        if best:
            used = best[1]; g0, g1 = gaps[used]
            bounds[-1] = (bounds[-1][0], g0); bounds.append((g1, None))
        else:
            bounds[-1] = (bounds[-1][0], exp_t); bounds.append((exp_t, None))
    bounds[-1] = (bounds[-1][0], dur)
    words = []
    for pi, (p, (ps, pe)) in enumerate(zip(cp, bounds)):
        ww = [syl(w) for w in p]; tot = sum(ww); acc = 0.0
        for k, w in enumerate(p):
            emph = '*' in w
            ts = ps + (pe - ps) * acc / tot; acc += ww[k]; te = ps + (pe - ps) * acc / tot
            words.append([w.replace('*', '').replace('~', ' '), emph, t0 + ts, t0 + te, pi, k == len(p) - 1])
    # carry emphasis across *multi word* spans
    inside = False; raw = [w for p in cp for w in p]
    for k, w in enumerate(raw):
        if w.startswith('*'): inside = True
        if inside: words[k][1] = True
        if w.replace(PUN, '').rstrip(PUN).endswith('*') or w.endswith('*'): inside = False
        if w.endswith('*.') or w.endswith('*,') or w.endswith('*!') or w.endswith('*?'): inside = False
    return words

def chunks_of(words, size=68, maxw=820):
    f = font(FB, size); out = []; cur = []; cw = 0
    for k, w in enumerate(words):
        wl = f.getlength(w[0]) / S + 0.28 * size
        if cur and (len(cur) >= 3 or cw + wl > maxw):
            out.append(cur); cur = []; cw = 0
        cur.append(k); cw += wl
        if w[5] and len(cur) >= 1: out.append(cur); cur = []; cw = 0
    if cur: out.append(cur)
    # merge single-word chunks into previous where possible
    res = []
    for ch in out:
        if res and len(ch) == 1 and len(res[-1]) < 3 and not words[res[-1][-1]][5]:
            res[-1] = res[-1] + ch
        else: res.append(ch)
    return res

# ====================================================================== TTS plan

def plan():
    os.makedirs(f'{OUT}/wav', exist_ok=True)
    tim, clips, env_all, words_all = [], [], [], []
    for i, (fn, parts) in enumerate(SCRIPT):
        t = 0.25 if i == 0 else LEAD
        segs = []; pieces = []; wsc = []
        for tt, ct in parts:
            a = tts(tt, f'{OUT}/wav/{abs(hash(tt)) % 10**10}.wav')
            segs.append((t, t + len(a) / SR)); clips.append((i, t, a)); pieces.append((t, a))
            wsc.append(align(tt, ct, a, t))
            t += len(a) / SR + GAP
        dur = t - GAP + TAIL + EXTRA.get(fn.__name__, 0)
        tim.append((dur, segs)); words_all.append(wsc)
        n = int(dur * FPS) + 2; env = np.zeros(n, np.float32); hop = SR // FPS
        for t0, a in pieces:
            for k in range(n):
                j = int((k / FPS - t0) * SR)
                if 0 <= j < len(a): env[k] = max(env[k], np.sqrt(np.mean(a[j:j + hop] ** 2)))
        nz = env[env > 0]
        env_all.append(np.clip(env / (np.percentile(nz, 90) + 1e-6), 0, 1) if len(nz) else env)
    return tim, clips, env_all, words_all

def seg(k): return TIM[CUR[0]][1][k][0]
def seg_end(k): return TIM[CUR[0]][1][k][1]
def wt(k, word, end=False, nth=0):
    c = 0
    for w in WORDS[CUR[0]][k]:
        if word.lower() in w[0].lower():
            if c == nth: return w[3] if end else w[2]
            c += 1
    raise KeyError(word)

# ====================================================================== overlays / camera
TQ = []; CAMS = {}
def title(d, txt, t, t0=-1.0, y=150, size=62):
    TQ.append((txt, t, t0, y, size))

def cam_reset(t, dur):
    CAMS.clear()
    CAMS.update(z=1.0 + 0.035 * t / max(dur, 0.1), cx=540, cy=900, sx=0.0, sy=0.0, flash=0.0, fcol=WHITE, vig=0.0, vcol=RED)

def punch(t, t0, amt=0.08, cx=None, cy=None, rise=0.1, hold=0.9):
    """quick zoom punch that eases back. returns strength"""
    if t < t0: return 0.0
    u = (t - t0)
    k = ease(u / rise) if u < rise else max(0.0, 1 - easeio((u - rise) / hold))
    CAMS['z'] += amt * k
    if cx is not None:
        CAMS['cx'] = lerp(CAMS['cx'], cx, min(1, k * 1.0)); CAMS['cy'] = lerp(CAMS['cy'], cy, min(1, k * 1.0))
    return k

def zoom_to(t, t0, t1, z, cx, cy):
    k = easeio(prog(t, t0, t1))
    CAMS['z'] += (z - 1) * k; CAMS['cx'] = lerp(CAMS['cx'], cx, k); CAMS['cy'] = lerp(CAMS['cy'], cy, k)
    return k

def shake(t, t0, amp=14, dec=0.35):
    if t < t0 or t > t0 + dec: return
    e = (1 - (t - t0) / dec) ** 2
    CAMS['sx'] += amp * e * math.sin((t - t0) * 90); CAMS['sy'] += amp * e * math.cos((t - t0) * 77)

def flash(t, t0, a=0.7, dec=0.25, col=WHITE):
    if t0 <= t <= t0 + dec:
        CAMS['flash'] = max(CAMS['flash'], a * (1 - (t - t0) / dec)); CAMS['fcol'] = col

def vignette(a, col):
    CAMS['vig'] = max(CAMS['vig'], a); CAMS['vcol'] = col

_VIG = {}
def vig_mask():
    if 'm' not in _VIG:
        yy, xx = np.mgrid[0:H * S:4, 0:W * S:4].astype(np.float32)
        r = np.sqrt(((xx - W * S / 2) / (W * S / 2)) ** 2 + ((yy - H * S / 2) / (H * S / 2)) ** 2)
        m = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.5
        _VIG['m'] = Image.fromarray((m * 255).astype(np.uint8), 'L').resize((W * S, H * S), Image.BILINEAR)
    return _VIG['m']

# --- karaoke captions (drawn in final coordinates)
CAP_Y = 1535
def draw_caps(d, t):
    i = CUR[0]; segs = TIM[i][1]; W_ = WORDS[i]
    k = 0
    for j in range(len(segs)):
        if t >= segs[j][0] - 0.12: k = j
    words = W_[k]; chs = CHUNKS[i][k]
    if t > segs[k][1] + 0.35 and k == len(segs) - 1: return
    cur = 0
    for ci, ch in enumerate(chs):
        if t >= words[ch[0]][2] - 0.06: cur = ci
    ch = chs[cur]
    t_on = words[ch[0]][2] - 0.06
    pop = ease(prog(t, t_on, t_on + 0.09)) if not (cur == 0 and k == 0 and i == 0) else 1.0
    size = 68 * (0.86 + 0.14 * pop)
    f = font(FB, int(round(size))); sp = f.getlength(' ')
    items = [(words[j], f.getlength(words[j][0])) for j in ch]
    tw = sum(l for _, l in items) + sp * (len(items) - 1)
    bw, bh = tw / S + 64, size * 1.25 + 34
    d.rounded_rectangle(B(540 - bw / 2, CAP_Y - bh / 2, 540 + bw / 2, CAP_Y + bh / 2), s(34), fill=(18, 25, 44))
    x = s(540) - tw / 2
    for w, l in items:
        active = w[2] - 0.04 <= t
        now = w[2] - 0.04 <= t < w[3] + 0.05
        col = YELLOW if now else (ORANGE if w[1] else WHITE)
        if not active: col = lerpc((18, 25, 44), WHITE if not w[1] else ORANGE, 0.55)
        yoff = -s(5) if now else 0
        d.text((x, s(CAP_Y) + yoff), w[0], font=f, fill=col, anchor='lm', stroke_width=si(2), stroke_fill=(10, 14, 26))
        x += l + sp

# ====================================================================== shared drawing helpers
_C = {}
def plain_bg(t=0.0, tint=(0, 0, 0)):
    key = ('plain', tint)
    if key not in _C:
        c = Image.new('RGBA', (s(W), s(H)), BG + (255,)); d = ImageDraw.Draw(c)
        for y in range(0, H, 8):
            d.rectangle(B(0, y, W, y + 8), fill=lerpc((24, 34, 60), (10, 15, 28), y / H))
        lay = Image.new('RGBA', c.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        random.seed(3)
        for _ in range(16):
            x, y, r = random.uniform(0, W), random.uniform(150, 1300), random.uniform(60, 170)
            col = random.choice([(255, 190, 110), (110, 170, 255), (255, 140, 120)])
            for k in range(6, 0, -1):
                rr = r * k / 6; dd.ellipse(B(x - rr, y - rr, x + rr, y + rr), fill=col + (5,))
        c.alpha_composite(lay)
        if tint != (0, 0, 0): c.alpha_composite(Image.new('RGBA', c.size, tint + (40,)))
        _C[key] = c
    c = _C[key].copy(); d = ImageDraw.Draw(c)
    random.seed(4)
    for _ in range(45):
        x0, y0, v, ph = random.uniform(0, W), random.uniform(100, 1300), random.uniform(10, 30), random.uniform(0, 6.3)
        x = (x0 + v * t) % W; y = y0 + 15 * math.sin(ph + t * 0.7)
        r = 2 + 2 * (0.5 + 0.5 * math.sin(ph * 3 + t * 2))
        d.ellipse(B(x - r, y - r, x + r, y + r), fill=(110, 130, 175))
    return c

def stamp(c, text, x, y, col, p, ang=-10, size=110, outline=True):
    """rubber-stamp text: p 0..1 pop"""
    if p <= 0.01: return
    sc = 1.0 + 0.7 * (1 - ease(p))
    f = font(FB, int(size * sc))
    tw = f.getlength(text); th = size * sc * 1.25
    im = Image.new('RGBA', (int(tw + s(60)), int(s(th) + s(40))), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = int(255 * clamp(p * 3))
    if outline:
        d.rounded_rectangle([s(8), s(8), im.size[0] - s(8), im.size[1] - s(8)], s(20), outline=col + (a,), width=si(10))
    d.text((im.size[0] / 2, im.size[1] / 2), text, font=f, fill=col + (a,), anchor='mm')
    im = im.rotate(ang, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(im, (int(s(x) - im.size[0] / 2), int(s(y) - im.size[1] / 2)))

def pill(d, x, y, txt, col, a=1.0, size=40, tcol=None):
    if a <= 0.01: return
    f = font(FB, size); tw = f.getlength(txt) / S
    sc = 0.6 + 0.4 * ease(a)
    w, h = (tw + 44) * sc, (size + 30) * sc
    d.rounded_rectangle(B(x - w / 2, y - h / 2, x + w / 2, y + h / 2), s(h / 2), fill=lerpc(BG, col, clamp(a * 1.5)))
    d.text((s(x), s(y)), txt, font=font(FB, max(8, int(size * sc))), fill=lerpc(col, tcol or WHITE, clamp(a * 1.5)), anchor='mm')

def lerp_lut(stops, n=256):
    xs = np.array([p for p, _ in stops]); cs = np.array([c for _, c in stops], np.float32)
    v = np.linspace(0, 1, n)
    return np.stack([np.interp(v, xs, cs[:, k]) for k in range(3)], 1).astype(np.float32)

FIRE = lerp_lut([(0, (22, 26, 44)), (0.25, (90, 30, 80)), (0.5, (200, 60, 50)), (0.75, (255, 150, 50)), (1, (255, 240, 190))])
FOODL = lerp_lut([(0, (70, 120, 225)), (0.3, (130, 120, 170)), (0.55, (215, 95, 60)), (0.8, (250, 120, 45)), (1, (255, 205, 95))])
def cmap(v, lut):
    idx = np.clip((v * 255).astype(np.int32), 0, 255)
    return lut[idx]


# ====================================================================== sound library (synthesised, 44.1 kHz)
RNG = np.random.default_rng(7)
def _t(d): return np.arange(int(d * ASR)) / ASR
def _bp(x, lo, hi, order=2):
    import scipy.signal as sg
    b, a = sg.butter(order, [lo / (ASR / 2), min(0.99, hi / (ASR / 2))], 'band'); return sg.lfilter(b, a, x)
def _lp(x, hi, order=2):
    import scipy.signal as sg
    b, a = sg.butter(order, hi / (ASR / 2), 'low'); return sg.lfilter(b, a, x)
def _hp(x, lo, order=2):
    import scipy.signal as sg
    b, a = sg.butter(order, lo / (ASR / 2), 'high'); return sg.lfilter(b, a, x)
def _env(t, a, d): return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.maximum(t - a, 0) / max(d, 1e-4))
def _norm(x, p=0.9):
    m = np.max(np.abs(x)) + 1e-9; return x / m * p

def s_whoosh(d=0.45):
    t = _t(d); n = RNG.standard_normal(len(t)); u = t / d
    env = np.sin(np.pi * u) ** 2
    f = 300 + 2500 * np.sin(np.pi * u)
    out = np.zeros_like(t); seg = 512
    for k in range(0, len(t), seg):
        fc = f[k]; out[k:k + seg] = _bp(n[k:k + seg + 1024], max(80, fc * 0.5), fc * 1.6)[:len(out[k:k + seg])]
    return _norm(out * env, 0.6)
def s_tick(d=0.06):
    t = _t(d); return _norm(_hp(RNG.standard_normal(len(t)), 2500) * np.exp(-t / 0.006) + 0.6 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t / 0.01), 0.5)
def s_click(d=0.08):
    t = _t(d); return _norm(_bp(RNG.standard_normal(len(t)), 1500, 6000) * np.exp(-t / 0.008) + 0.5 * np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.015), 0.7)
def s_pop(d=0.18):
    t = _t(d); f = 900 * np.exp(-t / 0.03) + 250
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / ASR) * np.exp(-t / 0.05), 0.6)
def s_stamp(d=0.5):
    t = _t(d); body = np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.09)
    hit = _lp(RNG.standard_normal(len(t)), 2500) * np.exp(-t / 0.025)
    return _norm(body * 0.9 + hit * 0.6, 0.85)
def s_boom(d=1.6):
    t = _t(d); f = 55 * np.exp(-t / 0.6) + 32
    sub = np.sin(2 * np.pi * np.cumsum(f) / ASR) * np.exp(-t / 0.45)
    rum = _lp(RNG.standard_normal(len(t)), 300) * np.exp(-t / 0.35)
    return _norm(sub + 0.5 * rum, 0.9)
def s_ding(d=1.4):
    t = _t(d); x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dd) for f, a, dd in ((1320, 1, 0.5), (1980, 0.5, 0.3), (2640, 0.25, 0.2)))
    return _norm(x * np.clip(t / 0.003, 0, 1), 0.5)
def s_ding2(d=1.8):
    t = _t(d); x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dd) for f, a, dd in ((880, 1, 0.7), (1320, 0.6, 0.5), (1760, 0.3, 0.4)))
    x2 = np.roll(x, int(0.12 * ASR)) * 0.7; x2[:int(0.12 * ASR)] = 0
    return _norm(x + x2, 0.5)
def s_riser(d=1.2):
    t = _t(d); u = t / d; f = 200 + 1800 * u ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / ASR) * 0.3
    n = _hp(RNG.standard_normal(len(t)), 1500) * 0.5
    return _norm((tone + n) * u ** 2, 0.6)
def s_ice(d=0.6):
    t = _t(d); x = np.zeros_like(t)
    for k in range(6):
        t0 = RNG.uniform(0, 0.3); f = RNG.uniform(2500, 6000); tt = np.maximum(t - t0, 0)
        x += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.03) * (t >= t0)
    return _norm(x, 0.4)
def s_air(d=4.0):
    t = _t(d); env = np.clip(t / 0.8, 0, 1) * np.clip((d - t) / 0.8, 0, 1)
    x = _bp(RNG.standard_normal(len(t)), 60, 500) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * t))
    return _norm(env * x, 0.5)
def s_roar(d=3.0):
    t = _t(d); env = np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    x = _lp(RNG.standard_normal(len(t)), 700) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t + RNG.uniform(0, 6)))
    cr = _hp(RNG.standard_normal(len(t)), 3000) * (RNG.random(len(t)) > 0.997) * 3
    return _norm(env * (x + 0.3 * cr), 0.7)
def s_whoomp(d=1.2):
    t = _t(d); env = np.clip(t / 0.04, 0, 1) * np.exp(-t / 0.35)
    x = _lp(RNG.standard_normal(len(t)), 900) + 0.8 * np.sin(2 * np.pi * (60 + 40 * np.exp(-t / 0.1)) * t)
    return _norm(env * x, 0.9)
def s_sizzle(d=2.0):
    t = _t(d); env = np.clip(t / 0.05, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    cr = _hp(RNG.standard_normal(len(t)), 2500) * (0.5 + 0.5 * (RNG.random(len(t)) > 0.97))
    return _norm(env * cr, 0.45)
def s_crackle(d=2.0):
    t = _t(d); x = np.zeros_like(t); n = int(d * 40)
    for k in range(n):
        i0 = int(RNG.uniform(0, len(t) - 400)); L = 300
        x[i0:i0 + L] += _hp(RNG.standard_normal(L), 1500) * np.exp(-np.arange(L) / 60) * RNG.uniform(0.3, 1)
    return _norm(x, 0.5)
def s_hiss(d=1.5):
    t = _t(d); env = np.clip(t / 0.02, 0, 1) * np.exp(-t / (d * 0.45))
    return _norm(env * _hp(RNG.standard_normal(len(t)), 3500), 0.6)
def s_splash(d=0.7):
    t = _t(d); env = np.clip(t / 0.005, 0, 1) * np.exp(-t / 0.12)
    x = _bp(RNG.standard_normal(len(t)), 400, 6000) * env
    for k in range(5):
        t0 = RNG.uniform(0.02, 0.3); f = RNG.uniform(600, 1400); tt = np.maximum(t - t0, 0)
        x += 0.3 * np.sin(2 * np.pi * f * (1 + 2 * tt) * tt) * np.exp(-tt / 0.04) * (t >= t0)
    return _norm(x, 0.7)
def s_drip(d=0.25):
    t = _t(d); f = 700 + 1400 * t / d
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / ASR) * np.exp(-t / 0.05), 0.4)
def s_heart(d=0.5):
    t = _t(d); x = np.sin(2 * np.pi * 50 * t) * np.exp(-t / 0.06); t2 = np.maximum(t - 0.18, 0)
    x += 0.7 * np.sin(2 * np.pi * 45 * t2) * np.exp(-t2 / 0.06) * (t > 0.18)
    return _norm(x, 0.8)
def s_slowmo(d=1.2):
    """deep reverse-swell used when time slows down"""
    t = _t(d); u = t / d; f = 400 * (1 - 0.8 * u)
    x = _lp(RNG.standard_normal(len(t)), 600) * u ** 1.5 + 0.4 * np.sin(2 * np.pi * np.cumsum(f) / ASR) * u
    return _norm(x * np.clip((d - t) / 0.08, 0, 1), 0.6)
SND = dict(whoosh=s_whoosh, tick=s_tick, click=s_click, pop=s_pop, stamp=s_stamp, boom=s_boom, ding=s_ding, ding2=s_ding2,
           riser=s_riser, ice=s_ice, air=s_air, roar=s_roar, whoomp=s_whoomp, sizzle=s_sizzle, crackle=s_crackle,
           hiss=s_hiss, splash=s_splash, drip=s_drip, heart=s_heart, slowmo=s_slowmo)
