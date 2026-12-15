import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.55, 0.5, 1.24
import cv2
# ====================================================================== Simulated: door open vs. no lid (2D CFD)
NXc, NYc = 480, 240
PW, PH = 1080, 540
PA_Y, PB_Y = 190, 760
COLD = (90, 200, 255)
REDW = (255, 80, 70)
GOOD = (120, 235, 110)

_D = {}
def simdata():
    if 'up' not in _D:
        for k, f in (('up', 'uph.bin'), ('chest', 'chesth.bin')):
            a = np.fromfile('/home/claude/curtain/' + f, np.uint8)
            n = len(a) // (NXc * NYc * 3); _D[k] = a[:n * NXc * NYc * 3].reshape(n, 3, NYc, NXc)
        # interior masks for the readout
        jj, ii = np.mgrid[0:NYc, 0:NXc]; x = (ii + 0.5) * 0.01; y = (jj + 0.5) * 0.01
        _D['m_up'] = (x > 1.08) & (x < 1.9) & (y > 0.1) & (y < 1.82)
        _D['m_chest'] = (x > 1.08) & (x < 2.32) & (y > 0.1) & (y < 0.9)
        for k in ('up', 'chest'):
            d = _D[k]; m = _D['m_' + k] & (d[0, 0] != 255)
            T = d[:, 0][:, m].astype(np.float32) / 4 - 20
            _D['pct_' + k] = np.clip((20 - T.mean(1)) / 38, 0, 1) * 100
        tur = cv2.applyColorMap(np.arange(256, dtype=np.uint8).reshape(256, 1), cv2.COLORMAP_TURBO)[:, 0, ::-1]
        _D['lut'] = tur.astype(np.uint8)
    return _D

SIM_FPS = 25
def field(k, st):
    D = simdata(); d = D[k]; f = clamp(st * SIM_FPS, 0, len(d) - 1.001)
    i0 = int(f); a = f - i0
    T = d[i0, 0].astype(np.float32) * (1 - a) + d[i0 + 1, 0].astype(np.float32) * a
    sol = d[0, 0] == 255
    T = T / 4 - 20; T[sol] = 20
    u = (d[i0, 1].view(np.int8).astype(np.float32) * (1 - a) + d[i0 + 1, 1].view(np.int8).astype(np.float32) * a) / 200
    v = (d[i0, 2].view(np.int8).astype(np.float32) * (1 - a) + d[i0 + 1, 2].view(np.int8).astype(np.float32) * a) / 200
    pct = D['pct_' + k][i0] * (1 - a) + D['pct_' + k][i0 + 1] * a
    return T, u, v, sol, pct

def panel_img(k, st, dim=0.0, arrows=1.0):
    """returns RGB uint8 array at supersampled size"""
    T, u, v, sol, pct = field(k, st)
    w, h = s(PW), s(PH)
    Tu = cv2.resize(T[::-1], (w, h), interpolation=cv2.INTER_CUBIC)
    idx = np.clip((Tu + 18) / 38 * 255, 0, 255).astype(np.uint8)
    img = simdata()['lut'][idx]
    # walls
    m = cv2.resize(sol[::-1].astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    m = np.clip((m - 0.25) * 2.2, 0, 1)[..., None]
    img = (img * (1 - m) + np.array([214, 220, 232], np.float32) * m).astype(np.uint8)
    # flow arrows (screen blend, white)
    if arrows > 0.01:
        L = np.zeros((h, w), np.uint8); sc = w / NXc
        for j in range(8, NYc, 15):
            for i in range(8, NXc, 15):
                if sol[j, i]: continue
                uu, vv = float(u[j, i]), float(v[j, i]); sp = math.hypot(uu, vv)
                if sp < 0.02: continue
                ln = min(170, sp * 330) * S / 2
                x0, y0 = (i + 0.5) * sc, (NYc - j - 0.5) * sc
                x1, y1 = x0 + uu / sp * ln, y0 - vv / sp * ln
                al = clamp(sp / 0.12) * 0.75 * arrows
                cv2.arrowedLine(L, (int(x0 * 4), int(y0 * 4)), (int(x1 * 4), int(y1 * 4)), int(255 * al), si(2.2), cv2.LINE_AA, 2, 0.32)
        Lf = L[..., None].astype(np.uint16)
        img = (img + ((255 - img.astype(np.uint16)) * Lf >> 8)).astype(np.uint8)
    if dim > 0.01:
        img = (img.astype(np.float32) * (1 - 0.62 * dim) + np.array([10, 15, 28]) * 0.62 * dim).astype(np.uint8)
    return img, pct

# --- sim clock across scenes
def G(i, t): return sum(TIM[j][0] for j in range(i)) + t
def wt_in(i, k, word, end=False):
    old = CUR[0]; CUR[0] = i
    try: return wt(k, word, end)
    finally: CUR[0] = old
_CL = {}
def clock_params():
    if not _CL:
        gs = G(2, wt_in(2, 1, 'Watch')); g5 = G(5, 0.0); gff = G(5, wt_in(5, 0, 'seconds', True) + 0.15)
        _CL.update(gs=gs, g5=g5, gff=gff, st5=g5 - gs)
    return _CL
def sim_t(g):
    P = clock_params()
    if g < P['gs']: return 0.0, 1.0
    if g < P['g5']: return g - P['gs'], 1.0
    tgt = max(30.0, P['st5'])
    if g < P['gff']:
        u = (g - P['g5']) / (P['gff'] - P['g5'])
        return lerp(P['st5'], tgt, easeio(u)), (tgt - P['st5']) / (P['gff'] - P['g5'])
    return min(39.8, tgt + (g - P['gff'])), 1.0

def draw_panels(c, g, dimA=0.0, dimB=0.0, arrows=1.0):
    st, rate = sim_t(g)
    out = {}
    for k, y0, dm in (('up', PA_Y, dimA), ('chest', PB_Y, dimB)):
        img, pct = panel_img(k, st, dm, arrows)
        c.paste(Image.fromarray(img, 'RGB'), (0, s(y0)))
        out[k] = pct
    d = ImageDraw.Draw(c, 'RGBA')
    # labels + readouts
    for k, y0, lab, dm in (('up', PA_Y, 'DOOR OPEN', dimA), ('chest', PB_Y, 'NO LID', dimB)):
        a = 1 - 0.6 * dm
        d.rounded_rectangle(B(24, y0 + 22, 24 + font(FB, 40).getlength(lab) / S + 44, y0 + 86), s(32), fill=(12, 16, 28, int(215 * a)))
        d.text((s(46), s(y0 + 54)), lab, font=font(FB, 40), fill=lerpc((12, 16, 28), WHITE, a), anchor='lm')
        p = out[k]; col = lerpc(REDW, COLD, clamp((p - 20) / 70))
        d.rounded_rectangle(B(746, y0 + 20, 1058, y0 + 150), s(26), fill=(12, 16, 28, int(215 * a)))
        d.text((s(764), s(y0 + 46)), 'cold air left inside', font=font(FS, 26), fill=lerpc((12, 16, 28), (200, 210, 230), a), anchor='lm')
        d.text((s(764), s(y0 + 100)), f'{p:4.0f} %'.strip(), font=font(FB, 66), fill=lerpc((12, 16, 28), col, a), anchor='lm')
        d.rounded_rectangle(B(960, y0 + 72, 1040, y0 + 130), s(10), outline=lerpc((12, 16, 28), (90, 100, 130), a), width=si(3))
        hh = 52 * p / 100
        if hh > 1: d.rectangle(B(964, y0 + 127 - hh, 1036, y0 + 127), fill=lerpc((12, 16, 28), col, a))
    # clock between the panels
    d.rounded_rectangle(B(390, PA_Y + PH - 4, 690, PB_Y + 4), s(20), fill=(12, 16, 28))
    d.text((s(540), s((PA_Y + PH + PB_Y) / 2)), f't = {st:4.1f} s', font=font(FB, 34), fill=WHITE, anchor='mm')
    if rate > 1.5:
        for q in range(2):
            x = 708 + q * 26; yc = (PA_Y + PH + PB_Y) / 2
            d.polygon([(s(x), s(yc - 14)), (s(x + 22), s(yc)), (s(x), s(yc + 14))], fill=YELLOW)
        d.text((s(768), s((PA_Y + PH + PB_Y) / 2)), f'{rate:.0f}×', font=font(FB, 30), fill=YELLOW, anchor='lm')
    # temperature legend (bottom right of B)
    lut = simdata()['lut']; x0, x1, yy = 820, 1040, PB_Y + PH - 40
    for x in range(x0, x1, 2):
        cc = tuple(int(v) for v in lut[int((x - x0) / (x1 - x0) * 255)])
        d.rectangle(B(x, yy, x + 2, yy + 14), fill=cc)
    d.text((s(x0 - 10), s(yy + 7)), '−18 °C', font=font(FS, 24), fill=WHITE, anchor='rm')
    d.text((s(x1), s(yy - 18)), '+20 °C', font=font(FS, 24), fill=WHITE, anchor='rm')
    return st, out

def base(t):
    c = Image.new('RGBA', (s(W), s(H)), (10, 14, 26, 255))
    return c

def frost_mist(d, t, k, y0, a=1.0):
    """drifting ice sparkles inside the freezer body (before the sim starts)"""
    if a <= 0.01: return
    rng = random.Random(7 if k == 'up' else 9)
    xa, xb, ya, yb = (243, 427, y0 + 540 - 409, y0 + 540 - 23) if k == 'up' else (243, 522, y0 + 540 - 202, y0 + 540 - 23)
    for _ in range(26):
        x = rng.uniform(xa, xb); y = rng.uniform(ya, yb); ph = rng.uniform(0, 6.3)
        x += 8 * math.sin(t * 1.3 + ph); y += 6 * math.cos(t * 1.1 + ph)
        r = 2.5 + 2 * (0.5 + 0.5 * math.sin(t * 3 + ph))
        d.ellipse(B(x - r, y - r, x + r, y + r), fill=(235, 245, 255, int(200 * a)))

TITLE = '*Simulated:* door open vs. no lid'

def f_hook(t, dur):
    c = base(t); g = G(0, t)
    draw_panels(c, g)
    d = ImageDraw.Draw(c, 'RGBA')
    frost_mist(d, t, 'up', PA_Y); frost_mist(d, t, 'chest', PB_Y)
    title(d, TITLE, t, 0.0)
    td = wt(0, 'door')
    punch(t, td - 0.05, 0.05, 330, PA_Y + 300)
    # question marks pulse over both openings
    a = ease(prog(t, td - 0.1, td + 0.15))
    for x, y in ((470, PA_Y + 260), (390, PB_Y + 280)):
        sc = 1 + 0.08 * math.sin(t * 6)
        d.text((s(x), s(y)), '?', font=font(FB, int(110 * sc)), fill=(255, 255, 255, int(230 * a)), anchor='mm', stroke_width=si(4), stroke_fill=(10, 14, 26))
    return c

def f_setup(t, dur):
    c = base(t); g = G(1, t)
    draw_panels(c, g)
    d = ImageDraw.Draw(c, 'RGBA')
    frost_mist(d, t, 'up', PA_Y); frost_mist(d, t, 'chest', PB_Y)
    title(d, TITLE, t, -1)
    ts = wt(0, 'simulated'); t18 = wt(1, '18'); t20 = wt(1, '20')
    stamp(c, 'CFD', 900, PA_Y + 300, YELLOW, ease(prog(t, ts - 0.05, ts + 0.12)), ang=-8, size=70)
    a = ease(prog(t, t18 - 0.15, t18 + 0.1)); b = ease(prog(t, t20 - 0.15, t20 + 0.1))
    pill(d, 335, PA_Y + 300, '−18 °C', (30, 90, 170), a, 38); pill(d, 382, PB_Y + 430, '−18 °C', (30, 90, 170), a, 38)
    pill(d, 640, PA_Y + 230, '+20 °C', (160, 40, 40), b, 38); pill(d, 640, PB_Y + 230, '+20 °C', (160, 40, 40), b, 38)
    return c

def f_pour(t, dur):
    c = base(t); g = G(2, t)
    tw = wt(1, 'Watch'); tp = wt(2, 'pours'); tb = wt(3, 'water')
    dimB = ease(prog(t, 0.0, 0.5))
    zoom_to(t, tw - 0.3, tw + 0.6, 1.10, 480, PA_Y + 330)
    punch(t, tp - 0.05, 0.05, 520, PA_Y + 420)
    draw_panels(c, g, dimB=dimB)
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    frost_mist(d, t, 'up', PA_Y, 1 - ease(prog(t, tw - 0.2, tw + 0.4)))
    # bucket icon at "tipped bucket"
    a = ease(prog(t, tb - 0.1, tb + 0.2))
    if a > 0.01:
        x, y = 860, PA_Y + 260
        d.polygon([(s(x - 60), s(y - 40)), (s(x + 30), s(y - 70)), (s(x + 50), s(y + 10)), (s(x - 30), s(y + 40))], fill=(200, 205, 215, int(240 * a)), outline=(30, 30, 40, int(255 * a)))
        for q in range(5):
            u = (t * 1.6 + q / 5) % 1
            d.ellipse(B(x - 50 - 30 * u - 8, y + 10 + 90 * u * u - 8, x - 50 - 30 * u + 8, y + 10 + 90 * u * u + 8), fill=(90, 170, 240, int(220 * a * (1 - u))))
    return c

def f_dense(t, dur):
    c = base(t); g = G(3, t)
    th = wt(0, 'heavy'); t15 = wt(1, '15')
    zoom_to(t, -1, -0.5, 1.10, 480, PA_Y + 330)
    CAMS['z'] -= 0.10 * easeio(prog(t, dur - 0.6, dur))
    draw_panels(c, g, dimB=1.0)
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    a = ease(prog(t, th - 0.15, th + 0.1)); b = ease(prog(t, t15 - 0.15, t15 + 0.1))
    pill(d, 790, PA_Y + 215, '−18 °C air: 1.38 kg/m³', (30, 90, 170), a, 30)
    pill(d, 790, PA_Y + 285, '+20 °C air: 1.20 kg/m³', (160, 40, 40), b, 30)
    stamp(c, '+15 %', 800, PA_Y + 380, YELLOW, ease(prog(t, t15 - 0.05, t15 + 0.12)), ang=-6, size=64)
    return c

def f_chest(t, dur):
    c = base(t); g = G(4, t)
    tn = wt(2, 'nothing'); tbt = wt(4, 'bathtub')
    dimA = ease(prog(t, 0.0, 0.5)); dimB = 1 - ease(prog(t, 0.0, 0.5))
    zoom_to(t, 0.0, 0.7, 1.08, 520, PB_Y + 330)
    punch(t, tn - 0.05, 0.05, 400, PB_Y + 380)
    draw_panels(c, g, dimA=dimA, dimB=dimB)
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    stamp(c, 'NOTHING', 760, PB_Y + 280, COLD, ease(prog(t, tn - 0.05, tn + 0.12)), ang=-7, size=70)
    # bathtub hint: water line on the chest opening
    a = ease(prog(t, tbt - 0.2, tbt + 0.2))
    if a > 0.01:
        yl = PB_Y + 540 - 202 + 3 * math.sin(t * 4)
        d.line(B(243, yl, 522, yl), fill=(150, 220, 255, int(230 * a)), width=si(4))
        for q in range(4):
            x = 280 + q * 70 + 10 * math.sin(t * 3 + q)
            d.arc(B(x - 18, yl - 8, x + 18, yl + 8), 0, 180, fill=(150, 220, 255, int(200 * a)), width=si(3))
    return c

def f_result(t, dur):
    c = base(t); g = G(5, t)
    tm = wt(0, 'most'); ta = wt(1, 'almost')
    st, out = draw_panels(c, g)
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    pA = simdata()['pct_up'][int(30 * SIM_FPS)]; pB = simdata()['pct_chest'][int(30 * SIM_FPS)]
    stamp(c, f'{pA:.0f} % LEFT', 560, PA_Y + 300, REDW, ease(prog(t, tm - 0.05, tm + 0.12)), ang=-6, size=72)
    stamp(c, f'{pB:.0f} % LEFT', 690, PB_Y + 300, GOOD, ease(prog(t, ta - 0.05, ta + 0.12)), ang=-6, size=72)
    shake(t, tm, 10); shake(t, ta, 8)
    return c

def f_end(t, dur):
    c = base(t); g = G(6, t)
    tg = wt(0, 'gone'); tbf = wt(1, 'before')
    draw_panels(c, g, dimB=0.6 * ease(prog(t, 0, 0.5)))
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    a = ease(prog(t, 0.2, 0.6))
    pill(d, 335, PA_Y + 230, 'food: still frozen', (30, 90, 170), a, 30)
    pill(d, 700, PA_Y + 300, 'cold air: gone', (160, 40, 40), ease(prog(t, tg - 0.15, tg + 0.1)), 30)
    stamp(c, 'THINK FIRST', 540, PB_Y + 270, YELLOW, ease(prog(t, tbf - 0.05, tbf + 0.12)), ang=-6, size=86)
    return c

SCRIPT = [
    (f_hook, [("Why don't supermarket freezers need a door?", "Why don't supermarket freezers need a *door?*")]),
    (f_setup, [("I simulated it.", "I *simulated* it."), ("Both at minus eighteen. Room at twenty.", "Both at *−18~°C.* Room at *20~°C.*")]),
    (f_pour, [("Up top: a freezer with the door open.", "Up top: a freezer with the *door open.*"), ("Watch the cold air.", "Watch the *cold air.*"),
              ("It doesn't drift out. It pours out.", "It doesn't *drift* out. It *pours* out."), ("Like water from a tipped bucket.", "Like *water* from a tipped bucket.")]),
    (f_dense, [("Cold air is heavy.", "Cold air is *heavy.*"), ("About fifteen percent denser than room air.", "About *15~percent* denser than room air.")]),
    (f_chest, [("Bottom: a chest freezer.", "Bottom: a *chest freezer.*"), ("No lid at all.", "*No lid* at all."), ("And… nothing.", "And… *nothing.*"),
               ("The cold just sits there.", "The cold just *sits there.*"), ("Like water in a bathtub.", "Like water in a *bathtub.*")]),
    (f_result, [("After thirty seconds, the upright one has lost most of its cold.", "After *30 seconds,* the upright one has lost *most* of its cold."),
                ("The chest kept almost all of it.", "The chest kept *almost all* of it.")]),
    (f_end, [("Your food stays frozen. But the cold air is gone in seconds.", "Your food stays frozen. But the cold air is *gone* in seconds."),
             ("Know what you want before you open the door.", "Know what you want *before* you open the door.")]),
]
