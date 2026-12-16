import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.55, 0.5, 1.24
import cv2
# ====================================================================== Water on a pan fire (slow motion, steam expansion, fireball)
SCENE_EXTRA = {'f_hook': 0.2, 'f_slow': 1.3, 'f_flash': 0.8, 'f_expand': 0.8, 'f_blast': 0.3, 'f_fireball': 1.2, 'f_lid': 1.0}
VX0, VY0, VX1, VY1 = 0, 190, 1080, 1330          # view rectangle (content coords)
VCY = (VY0 + VY1) / 2
OIL_Y, BOT_Y, PAN_R, RIM_Y = 5.5, 2.5, 14.0, 8.5
CEIL = 160.0
FIRE_LUT = lerp_lut([(0, (0, 0, 0)), (0.18, (90, 12, 4)), (0.38, (200, 50, 10)), (0.58, (255, 120, 20)), (0.78, (255, 195, 70)), (1, (255, 250, 220))]).astype(np.float32)

_FS = {}
def firedata():
    if not _FS:
        z = np.load('/home/claude/grease/fire.npz'); _FS.update(P=z['P'], SM=z['SM'], REC=float(z['REC']))
        rng = np.random.default_rng(3)
        n = rng.random((64, 64)).astype(np.float32)
        acc = np.zeros((512, 512), np.float32)
        for k, w in ((8, 0.35), (16, 0.3), (32, 0.2), (64, 0.15)):
            m = cv2.resize(rng.random((k, k)).astype(np.float32), (512, 512), interpolation=cv2.INTER_CUBIC)
            acc += w * m
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        _FS['noise'] = np.tile(acc, (2, 2))
    return _FS

# ---------------------------------------------------------------- camera + time
CAM = {'wx': 0.0, 'wy': 60.0, 'ppc': 5.4}
def W2S(x, y): return (540 + (x - CAM['wx']) * CAM['ppc'], VCY - (y - CAM['wy']) * CAM['ppc'])
def P2(x, y):
    X, Y = W2S(x, y); return (s(X), s(Y))
def poly(d, pts, fill, outline=None, width=0):
    d.polygon([P2(x, y) for x, y in pts], fill=fill, outline=outline, width=si(width) if width else 0)
def rect(d, x0, y0, x1, y1, fill, r=0):
    X0, Y0 = W2S(x0, y1); X1, Y1 = W2S(x1, y0)
    if r: d.rounded_rectangle(B(X0, Y0, X1, Y1), s(r * CAM['ppc']), fill=fill)
    else: d.rectangle(B(X0, Y0, X1, Y1), fill=fill)
def circ(d, x, y, r, fill, outline=None, width=0):
    X, Y = W2S(x, y); R = r * CAM['ppc']
    d.ellipse(B(X - R, Y - R, X + R, Y + R), fill=fill, outline=outline, width=si(width) if width else 0)

def G(i, t): return sum(TIM[j][0] for j in range(i)) + t
def wt_in(i, k, word, end=False):
    old = CUR[0]; CUR[0] = i
    try: return wt(k, word, end)
    finally: CUR[0] = old
_K = {}
def keys():
    if not _K:
        g1, g2, g3, g4, g5, g6, g7 = (G(i, 0) for i in range(1, 8))
        gslow = G(1, wt_in(1, 0, 'slow')); gheavy = G(2, wt_in(2, 1, 'heavier')); gbot = G(2, wt_in(2, 1, 'bottom', True))
        gflash = G(3, wt_in(3, 0, 'flashes')); g1700 = G(4, wt_in(4, 0, '1,700')); gbath = G(4, wt_in(4, 1, 'bathtubs'))
        gbec = G(4, wt_in(4, 0, 'becomes')); gblast = G(5, wt_in(5, 0, 'blasts')); gmil = G(5, wt_in(5, 0, 'millions')); ginst = G(6, wt_in(6, 0, 'instant'))
        _K['tau'] = [(0.0, -4.4), (g1, -0.70), (gslow, -0.30), (gslow + 0.5, -0.215), (g2, -0.13), (gheavy, 0.0), (gbot, 0.0155),
                     (gflash, 0.019), (g4, 0.0232), (gbec, 0.0241), (gbec + 0.6, 0.05), (g1700 + 0.4, 0.052), (g5, 0.056), (gblast, 0.07), (gmil + 0.3, 0.16), (g6, 0.26),
                     (ginst, 0.45), (G(6, wt_in(6, 1, 'fireball')), 0.95), (g7, 2.3)]
        _K['cam'] = [(0.0, 0, 30, 9.0), (g1 - 0.6, -2, 26, 11.0), (gslow, -3, 18, 18), (g2 + 0.2, -2.6, 8.0, 52), (gheavy, -2.2, 6.6, 66),
                     (gbot, -2.0, 6.0, 88), (gflash, -2.0, 5.6, 105), (g4 + 0.2, -1.8, 6.4, 90), (gbec, -1.8, 6.6, 84), (gbec + 0.6, -0.8, 11, 34), (g1700 + 0.4, -0.6, 12, 30),
                     (g5, 0, 11, 24), (gmil + 0.3, 0, 34, 9.5), (g6, 0, 62, 5.4), (g7 - 0.01, 0, 66, 5.2), (g7, 0, 62, 5.4)]
    return _K
_SP = {}
def _splines():
    if not _SP:
        from scipy.interpolate import PchipInterpolator
        K = keys()
        tk = K['tau']; _SP['tau'] = PchipInterpolator([k[0] for k in tk], [k[1] for k in tk], extrapolate=False)
        ck = [k for k in K['cam'] if k[0] < G(7, 0) - 0.02]
        gs = [k[0] for k in ck]
        _SP['cx'] = PchipInterpolator(gs, [k[1] for k in ck]); _SP['cy'] = PchipInterpolator(gs, [k[2] for k in ck])
        _SP['cz'] = PchipInterpolator(gs, [math.log(k[3]) for k in ck]); _SP['g0'], _SP['g1'] = gs[0], gs[-1]
        _SP['t0'], _SP['t1'] = tk[0][0], tk[-1][0]; _SP['tend'] = tk[-1][1]
    return _SP
def tau_of(g):
    S_ = _splines()
    if g >= S_['t1']: return S_['tend'] + (g - S_['t1']), 1.0
    g = max(g, S_['t0'])
    return float(S_['tau'](g)), float(S_['tau'].derivative()(g))
def set_cam(g):
    S_ = _splines(); gg = clamp(g, S_['g0'], S_['g1'])
    ppc = math.exp(float(S_['cz'](gg)))
    # handheld drift: tiny, always moving (in screen px -> world units)
    hx = (5 * math.sin(g * 0.9) + 2.5 * math.sin(g * 2.3 + 1)) / ppc
    hy = (4 * math.sin(g * 0.7 + 2) + 2 * math.sin(g * 1.9)) / ppc
    CAM['wx'] = float(S_['cx'](gg)) + hx; CAM['wy'] = float(S_['cy'](gg)) + hy; CAM['ppc'] = ppc * (1 + 0.012 * math.sin(g * 0.5))

# ---------------------------------------------------------------- physics shapes
def water_front(tau):
    """y of the falling water front (cm); pour leaves the glass lip at tau=-0.228"""
    if tau < -0.228: return None
    if tau < 0: return 31.0 - 490.5 * (tau + 0.228) ** 2
    return OIL_Y - min(OIL_Y - BOT_Y - 1.0, 3.0 * tau / 0.0155)
TB = 0.024            # start of the violent burst
def bubble_R(tau):
    if tau < 0.0155: return 0.0
    if tau < TB: return 0.15 + 0.5 * (tau - 0.0155) / (TB - 0.0155)
    u = clamp((tau - TB) / 0.026)
    return 0.65 + 8.6 * u ** 2.2
def vol_ratio(tau):
    if tau < 0.0155: return 1.0
    if tau < TB: return 1 + 25 * (tau - 0.0155) / (TB - 0.0155)
    return 26 + 1674 * clamp((tau - TB) / 0.026) ** 2.2

# ---------------------------------------------------------------- kitchen + stove + pan
def kitchen(c, d, fire_light, lid_mode=False, knob_off=0.0):
    # wall
    X0, Y0 = W2S(-400, CEIL); X1, Y1 = W2S(400, -95)
    d.rectangle(B(VX0, VY0, VX1, VY1), fill=(26, 24, 30))
    wl = clamp(fire_light)
    wallc = lerpc((40, 36, 44), (120, 72, 40), wl)
    rect(d, -400, -4, 400, CEIL, wallc)
    # backsplash tiles
    tc = lerpc((52, 50, 60), (150, 92, 52), wl); lc = lerpc((34, 32, 40), (96, 58, 32), wl)
    rect(d, -150, 0, 150, 62, tc)
    if CAM['ppc'] < 30:
        for yy in range(0, 63, 10):
            X0, Y = W2S(-150, yy); X1, _ = W2S(150, yy); d.line(B(X0, Y, X1, Y), fill=lc, width=si(1.5))
        for xx in range(-150, 151, 15):
            X, Y0 = W2S(xx, 0); _, Y1 = W2S(xx, 62); d.line(B(X, Y0, X, Y1), fill=lc, width=si(1.5))
    # upper cabinets + hood
    cab = lerpc((60, 46, 40), (130, 84, 52), wl)
    for xa, xb in ((-130, -42), (42, 130)):
        rect(d, xa, 78, xb, 148, cab, r=2)
        X, Y = W2S((xa + xb) / 2 + (8 if xa < 0 else -8), 84); d.rounded_rectangle(B(X - 2, Y - 16, X + 2, Y), s(2), fill=(200, 200, 210))
    poly(d, [(-38, 74), (38, 74), (24, 96), (-24, 96)], lerpc((70, 72, 82), (150, 120, 100), wl))
    rect(d, -14, 96, 14, CEIL, lerpc((64, 66, 76), (140, 110, 92), wl))
    rect(d, -40, 72, 40, 75, (40, 40, 48))
    # ceiling
    rect(d, -400, CEIL, 400, CEIL + 400, lerpc((32, 30, 36), (140, 90, 60), wl * 0.9))
    # counter + lower cabinets
    rect(d, -400, -6, 400, 0, (70, 66, 74))
    rect(d, -400, -95, 400, -6, (44, 40, 48))
    for xx in (-120, -40, 40, 120):
        X, Y = W2S(xx, -22); d.rounded_rectangle(B(X - 14, Y - 2, X + 14, Y + 2), s(2), fill=(180, 180, 190))
    # stove glass + knob
    rect(d, -36, -1.2, 36, 0, (18, 18, 22))
    kx, ky = 30, -3.2
    circ(d, kx, ky, 2.2, (200, 200, 210)); X, Y = W2S(kx, ky); a = math.radians(-90 + 90 * knob_off)
    d.line(B(X, Y, X + 2.0 * CAM['ppc'] * math.cos(a), Y + 2.0 * CAM['ppc'] * math.sin(a)), fill=(30, 30, 40), width=si(max(1, 0.4 * CAM['ppc'])))

def burner(d, tau, on=1.0):
    rect(d, -9, 0, 9, 1.3, (60, 60, 66))
    if on > 0.01:
        for k in range(14):
            x = -8 + k * 16 / 13; h = 1.0 + 0.35 * math.sin(tau * 40 + k * 1.7)
            poly(d, [(x - 0.4, 1.3), (x, 1.3 + h * on * 0.8), (x + 0.4, 1.3)], (70, 120, 230, int(150 * on)))

def pan_body(d, lid=None):
    steel = (120, 124, 136); dark = (70, 72, 82); hi = (190, 194, 206)
    # bottom + walls (cut-away section)
    poly(d, [(-PAN_R - 0.5, 2.0), (PAN_R + 0.5, 2.0), (PAN_R + 0.9, RIM_Y), (PAN_R + 0.45, RIM_Y), (PAN_R, BOT_Y), (-PAN_R, BOT_Y), (-PAN_R - 0.45, RIM_Y), (-PAN_R - 0.9, RIM_Y)], steel)
    poly(d, [(-PAN_R - 0.5, 2.0), (PAN_R + 0.5, 2.0), (PAN_R + 0.5, 2.15), (-PAN_R - 0.5, 2.15)], hi)
    # handle
    poly(d, [(PAN_R + 0.7, 7.0), (PAN_R + 26, 9.6), (PAN_R + 26.5, 11.0), (PAN_R + 0.8, 8.4)], (30, 30, 36))
    if CAM['ppc'] > 30:   # section hatching on the cut steel
        for k in range(-14, 15):
            X0, Y0 = W2S(k, 2.05); X1, Y1 = W2S(k + 0.35, 2.45)
            d.line(B(X0, Y0, X1, Y1), fill=dark, width=si(1.5))

def oil_surface(x, tau):
    """oil surface height incl. dome over the steam bubble and the entry crater"""
    y = OIL_Y + 0.05 * math.sin(x * 2.1 + tau * 9)
    R = bubble_R(tau)
    if R > 0 and tau < 0.058:
        bx = -2.0; dx = (x - bx) / (R * 1.3 + 1.5)
        if abs(dx) < 1:
            top = BOT_Y + R * 0.95 + 0.5
            y = max(y, top * (1 - dx * dx) ** 0.6 + OIL_Y * 0)
    fw = water_front(tau)
    if fw is not None and 0 <= tau < 0.03:     # entry crater / crown
        u = clamp(tau / 0.012); dx = (x + 2.0) / 2.2
        if abs(dx) < 1.6: y -= 0.7 * math.exp(-dx * dx * 2) * (1 - u) * (1 if tau < 0.012 else 0)
        if 1.0 < abs(dx) < 1.6: y += 0.6 * math.sin(math.pi * clamp(tau / 0.016)) * (1 - abs(abs(dx) - 1.3) / 0.3)
    return y

def heat_haze(d, tau, amp=1.0):
    if amp < 0.05 or CAM['ppc'] > 16: return
    for k in range(7):
        u = ((tau * 0.8 + k / 7) % 1)
        y = OIL_Y + 2 + 30 * u; x0 = -11 + k * 3.4
        pts = [P2(x0 + 0.9 * math.sin(q * 0.9 + tau * 6 + k), y + q * 0.9) for q in range(8)]
        d.line(pts, fill=(255, 230, 200, int(12 * amp * math.sin(math.pi * u))), width=si(max(1, 0.15 * CAM['ppc'])))

def shock_ring(d, t, t0, x, y, col=(255, 255, 255)):
    u = prog(t, t0, t0 + 0.55)
    if u <= 0 or u >= 1: return
    X, Y = W2S(x, y); R = 40 + 700 * ease(u)
    d.ellipse(B(X - R, Y - R * 0.6, X + R, Y + R * 0.6), outline=col + (int(230 * (1 - u)),), width=si(10 * (1 - u) + 2))

def draw_oil(d, tau, erupted):
    xs = np.linspace(-PAN_R, PAN_R, 120)
    top = [oil_surface(x, tau) for x in xs]
    if erupted:      # oil level drops as it is thrown out
        lvl = OIL_Y - 1.6 * clamp((tau - 0.05) / 0.25)
        top = [min(t_, lvl + 0.15 * math.sin(x * 1.3 + tau * 30)) if tau > 0.06 else t_ for x, t_ in zip(xs, top)]
    pts = [(x, y) for x, y in zip(xs, top)] + [(PAN_R, BOT_Y), (-PAN_R, BOT_Y)]
    poly(d, pts, (178, 104, 22))
    # inner gradient bands
    for k, col in enumerate([(196, 120, 30), (214, 140, 40)]):
        pts2 = [(x, BOT_Y + (y - BOT_Y) * (0.55 + 0.2 * k)) for x, y in zip(xs, top)] + [(PAN_R, BOT_Y), (-PAN_R, BOT_Y)]
        poly(d, pts2[::1], col + (60,))
    # moving specular glints on the oil surface
    for k in range(9):
        xg = -PAN_R + (k * 3.3 + tau * 4) % (2 * PAN_R)
        yg = oil_surface(xg, tau) - 0.35
        if not erupted or tau < 0.06:
            X, Y = W2S(xg, yg); w_ = 0.9 * CAM['ppc']
            d.line(B(X - w_, Y, X + w_, Y), fill=(255, 235, 170, 55), width=si(max(1, 0.06 * CAM['ppc'])))
    # surface highlight
    line = [P2(x, y) for x, y in zip(xs, top)]
    d.line(line, fill=(255, 210, 120), width=si(max(1.5, 0.08 * CAM['ppc'])))

def glass_state(tau):
    """position (cm) of the glass centre and tilt (deg)"""
    if tau < -0.55:
        u = clamp((tau + 4.4) / 3.85); x = lerp(-70, -9, ease(u)); y = lerp(70, 34, ease(u)); ang = 0
    else:
        x, y = -9, 34; ang = 115 * easeio(clamp((tau + 0.55) / 0.3))
    if tau > 0.052:
        u = tau - 0.052
        x -= 420 * u + 2600 * u * u; y += 300 * u + 2000 * u * u; ang += 400 * u
    return x, y, ang

def draw_glass(d, tau):
    gx, gy, ang = glass_state(tau)
    a = math.radians(-ang)
    def R(px, py): return (gx + px * math.cos(a) - py * math.sin(a), gy + px * math.sin(a) + py * math.cos(a))
    body = [R(-2.4, -3.5), R(2.4, -3.5), R(3.1, 3.5), R(-3.1, 3.5)]
    fill_lvl = 1.8 - 5.3 * clamp((tau + 0.23) / 0.3)
    if fill_lvl > -3.4:
        wpts = [R(-2.4 - 0.1, -3.4), R(2.4 + 0.1, -3.4), R(2.4 + 0.7 * (fill_lvl + 3.4) / 6.9, fill_lvl), R(-2.4 - 0.7 * (fill_lvl + 3.4) / 6.9, fill_lvl)]
        poly(d, wpts, (90, 170, 255, 200))
    poly(d, body, (200, 230, 255, 70), outline=(230, 245, 255, 230), width=0.12 * CAM['ppc'] / 2)
    # hand + arm (silhouette)
    skin = (214, 160, 128)
    hx, hy = R(-3.3, 0.5)
    arm_end = (hx - 160, hy + 120)
    X0, Y0 = W2S(hx, hy); X1, Y1 = W2S(*arm_end)
    d.line(B(X0, Y0, X1, Y1), fill=(60, 70, 110), width=si(5.5 * CAM['ppc']))
    cx_, cy_ = hx - 6.5, hy + 4.9      # sleeve cuff
    X2, Y2 = W2S(cx_, cy_); d.line(B(X0 + (X2 - X0) * 0.55, Y0 + (Y2 - Y0) * 0.55, X2, Y2), fill=(235, 238, 245), width=si(6.2 * CAM['ppc']))
    for k in range(4):
        fx, fy = R(-3.0 + 0.2 * k, 2.4 - k * 1.45)
        fx2, fy2 = R(1.2, 2.2 - k * 1.45)
        X0, Y0 = W2S(fx, fy); X1, Y1 = W2S(fx2, fy2)
        d.line(B(X0, Y0, X1, Y1), fill=skin, width=si(1.25 * CAM['ppc']))
    circ(d, hx, hy, 3.0, skin)

def stream(d, x0, y0, x1, y1, tau, tip=True):
    n = 48; L, R_ = [], []
    for k in range(n):
        u = k / (n - 1); y = lerp(y0, y1, u); x = lerp(x0, x1, u ** 0.5)
        w = 0.8 * (1 - 0.45 * u) * (1 + 0.22 * u * math.sin(u * 34 - tau * 90))
        L.append((x - w, y)); R_.append((x + w, y))
    poly(d, L + R_[::-1], (110, 185, 255, 215))
    hl = [P2(x + 0.35 * (R_[k][0] - x), y) for k, (x, y) in enumerate(L)]
    d.line(hl, fill=(225, 245, 255, 200), width=si(max(1.2, 0.09 * CAM['ppc'])))
    if tip:
        circ(d, x1, y1 - 0.3, 1.05, (110, 185, 255, 230))
        circ(d, x1 - 0.35, y1 - 0.05, 0.3, (230, 248, 255, 220))
        for k in range(5):   # satellite droplets trailing the tip
            ph = (k * 0.37 + tau * 6) % 1
            circ(d, x1 + 1.3 * math.sin(k * 2.1), y1 + 1.5 + 4 * ph, 0.18 + 0.12 * (k % 2), (140, 200, 255, int(200 * (1 - ph))))

def draw_water(d, tau):
    fw = water_front(tau)
    if fw is None or tau > 0.06: return
    gx, gy, ang = glass_state(tau)
    lipx, lipy = gx + 3.3, gy - 1.5
    wc = (110, 185, 255, 225)
    if tau < 0.0:
        stream(d, lipx, lipy, -2.0, fw, tau, tip=True)
    else:
        # stream still pouring above the oil + blob sinking through the oil
        if tau < 0.05:
            stream(d, lipx, lipy, -2.0, OIL_Y + 0.2, tau, tip=False)
        if bubble_R(tau) < 0.9:
            yb = fw; flat = clamp((tau - 0.0125) / 0.004)
            rx = 1.3 * (1 + 0.9 * flat); ry = 1.2 * (1 - 0.55 * flat)
            X, Y = W2S(-2.0, max(yb, BOT_Y + ry)); RX, RY = rx * CAM['ppc'], ry * CAM['ppc']
            d.ellipse(B(X - RX, Y - RY, X + RX, Y + RY), fill=(90, 165, 245, 235), outline=(200, 230, 255, 220), width=si(max(1, 0.06 * CAM['ppc'])))
            # wake in the oil
            if tau < 0.0125:
                for k in range(5):
                    circ(d, -2.0 + 0.5 * math.sin(k * 2.3), yb + 1.0 + k * 0.45, 0.18, (255, 220, 150, 140))

def oil_crown(d, tau):
    if tau < 0.042 or tau > 0.09: return
    u = clamp((tau - 0.042) / 0.03); a = 1 - clamp((tau - 0.07) / 0.02)
    for k in range(13):
        xk = -2.0 + (k - 6) * 1.9 + 0.6 * math.sin(k * 2.7)
        h = (4 + 22 * ((k * 0.61) % 1)) * ease(u) * (1 - 0.35 * abs(k - 6) / 6)
        lean = (k - 6) * 0.35 * h / 10
        w = 0.9 * (1 - 0.5 * u)
        pts_l, pts_r = [], []
        for q in range(9):
            v = q / 8; ww = w * (1 - v) ** 0.8 + 0.08
            xc = xk + lean * v + 0.5 * math.sin(v * 3 + k) * v
            pts_l.append((xc - ww, OIL_Y + h * v)); pts_r.append((xc + ww, OIL_Y + h * v))
        poly(d, pts_l + pts_r[::-1], (226, 142, 38, int(235 * a)))
        hl = [P2(x + 0.25, y) for x, y in pts_l[:-1]]
        d.line(hl, fill=(255, 210, 120, int(180 * a)), width=si(max(1, 0.05 * CAM['ppc'])))
        for q in range(3):   # droplets pinching off the tip
            circ(d, xk + lean * (1 + 0.15 * q) + 0.3 * q, OIL_Y + h + 0.8 + q * 1.4 * ease(u), w * (0.45 - 0.1 * q), (240, 165, 60, int(230 * a)))

def draw_bubble(d, tau, t):
    R = bubble_R(tau)
    if R <= 0 or tau > 0.075: return
    bx = -2.0
    a = 1.0 if tau < 0.058 else 1 - clamp((tau - 0.058) / 0.017)
    pts = []
    for k in range(64):
        th = math.pi * k / 63
        burst = clamp((tau - TB) / 0.01)
        rr = R * (1 + (0.05 + 0.13 * burst) * math.sin(th * 7 + tau * 900) + (0.04 + 0.09 * burst) * math.sin(th * 13 - tau * 1500) + 0.06 * burst * math.sin(th * 23 + tau * 2600))
        pts.append((bx + 1.3 * rr * math.cos(th), BOT_Y + rr * math.sin(th)))
    poly(d, pts, (235, 242, 255, int(215 * a)))
    inner = [(bx + (x - bx) * 0.8, BOT_Y + (y - BOT_Y) * 0.78) for x, y in pts]
    poly(d, inner, (205, 222, 245, int(160 * a)))
    line = [P2(x, y) for x, y in pts]
    d.line(line, fill=(255, 255, 255, int(255 * a)), width=si(max(1.5, 0.05 * CAM['ppc'])))
    # swirl streaks inside the steam
    for k in range(14):
        ph = k * 0.75 + tau * 300 + 0.6 * math.sin(t * 2 + k)
        cx = bx + 0.6 * R * math.cos(ph); cy = BOT_Y + 0.45 * R * (0.4 + 0.5 * abs(math.sin(ph * 0.7)))
        X, Y = W2S(cx, cy); rr = 0.18 * R * CAM['ppc']
        d.arc(B(X - rr, Y - rr * 0.6, X + rr, Y + rr * 0.6), 200, 340, fill=(255, 255, 255, int(180 * a)), width=si(2))
    # violent burst: radial speed lines + satellite bubbles flung out
    if tau > TB:
        bu = clamp((tau - TB) / 0.026)
        for k in range(22):
            th = math.pi * (0.04 + 0.92 * k / 21) + 0.05 * math.sin(k * 3.1)
            r0 = R * 1.08; r1 = R * (1.25 + 0.35 * ((k * 37) % 10) / 10)
            X0, Y0 = W2S(bx + 1.3 * r0 * math.cos(th), BOT_Y + r0 * math.sin(th)); X1, Y1 = W2S(bx + 1.3 * r1 * math.cos(th), BOT_Y + r1 * math.sin(th))
            d.line(B(X0, Y0, X1, Y1), fill=(255, 255, 255, int(200 * a * (1 - 0.6 * bu))), width=si(max(1.5, 0.05 * CAM['ppc'])))
        for k in range(10):
            th = math.pi * (0.1 + 0.8 * ((k * 0.618) % 1)); rr = R * (1.15 + 0.25 * ((k * 0.37) % 1))
            circ(d, bx + 1.3 * rr * math.cos(th), BOT_Y + rr * math.sin(th), R * (0.06 + 0.05 * (k % 3)), (235, 242, 255, int(200 * a)))
    # nucleate micro-bubbles around the contact
    rnd = random.Random(5)
    for k in range(26):
        x = bx + rnd.uniform(-1, 1) * (R * 1.6 + 1.5); ph = rnd.random()
        life = 0.01; u = ((tau / life) + ph) % 1
        y = BOT_Y + 0.15 + u * 1.2; r = 0.06 + 0.12 * u
        circ(d, x, y, r, (255, 255, 255, int(170 * (1 - u) * a)))

def steam_plume(d, tau):
    if tau < 0.05: return
    u = clamp((tau - 0.05) / 0.5); a = (1 - clamp((tau - 0.4) / 0.8)) * 0.55
    if a <= 0.01: return
    h = 8 + 600 * (tau - 0.05) ** 0.8
    for k in range(9):
        y = OIL_Y + h * k / 8; w = 2 + h * 0.25 * (k / 8) ** 0.7
        circ(d, -1.5 + 1.5 * math.sin(k + tau * 8), y, w, (230, 236, 250, int(16 * a)))

def steady_flames(tau, amp=1.0):
    """analytic flame puffs from the burning oil surface: arrays x, y, r, I"""
    if amp <= 0.01: return None
    M = 230; L = 0.55
    j = np.arange(M); ph = (j * 0.61803) % 1
    cyc = np.floor((tau / L) + ph); age = (tau / L + ph - cyc) * L
    rr = (np.sin(j * 12.9898 + cyc * 78.233) * 43758.5453) % 1
    x = (rr - 0.5) * 24
    sway = 3 * np.sin(tau * 3 + j)
    y = OIL_Y + 0.6 + 70 * age + 40 * age * age
    x = x * (1 - 0.6 * age / L) + sway * age
    r = 0.9 + 6 * age
    I = np.sin(np.pi * age / L) ** 0.8 * (1 - 0.3 * age / L) * 0.95 * amp / (1 + CAM['ppc'] / 40)
    return x, y, r, I

def fire_layer(c, tau, flame_amp=1.0, use_sim=True, sim_tau=None):
    """splat puffs into a half-res field, carve flame tongues with world-anchored domain-warped noise, screen-blend"""
    Q = 2
    w4, h4 = (VX1 - VX0) // Q, (VY1 - VY0) // Q
    FS_ = {'s': np.zeros((h4, w4), np.float32), 'e': np.zeros((h4, w4), np.float32)}; SMK = np.zeros((h4, w4), np.float32)
    groups = []
    sf = steady_flames(tau, flame_amp)
    if sf is not None: groups.append(sf + ('s',))
    st = tau if sim_tau is None else sim_tau
    if use_sim and st > 0.05:
        D = firedata(); k = int(clamp(st / D['REC'], 0, len(D['P']) - 1))
        P = D['P'][k]; burning = P[:, 2] > 0.5
        groups.append((P[burning, 0], P[burning, 1], P[burning, 2], P[burning, 3], 'e'))
        sm = D['SM'][k]
        if sm.max() > 0:
            xs = (540 + (P[:, 0] - CAM['wx']) * CAM['ppc'] - VX0) / Q; ys = (VCY - (P[:, 1] - CAM['wy']) * CAM['ppc'] - VY0) / Q
            ok = (xs >= 0) & (xs < w4) & (ys >= 0) & (ys < h4) & (sm > 0)
            np.add.at(SMK, (ys[ok].astype(int), xs[ok].astype(int)), sm[ok])
            SMK = cv2.GaussianBlur(SMK, (0, 0), max(2, 18 * CAM['ppc'] / Q))
    PAD = 160
    for (x, y, r, I, kk) in groups:
        xs = (540 + (x - CAM['wx']) * CAM['ppc'] - VX0) / Q + PAD; ys = (VCY - (y - CAM['wy']) * CAM['ppc'] - VY0) / Q + PAD
        rp = r * CAM['ppc'] / Q
        for lo, hi in ((0, 3), (3, 8), (8, 18), (18, 40), (40, 120), (120, 1e9)):
            m = (rp >= lo) & (rp < hi) & (xs >= 0) & (xs < w4 + 2 * PAD) & (ys >= 0) & (ys < h4 + 2 * PAD) & (I > 0.002)
            if not m.any(): continue
            Hh = np.zeros((h4 + 2 * PAD, w4 + 2 * PAD), np.float32)
            np.add.at(Hh, (ys[m].astype(int), xs[m].astype(int)), I[m])
            sig = max(1.0, min(80.0, 0.6 * min(hi, max(lo, np.median(rp[m])))))
            Hh = cv2.GaussianBlur(Hh, (0, 0), sig) * (sig * sig * 2.2)
            FS_[kk] += Hh[PAD:PAD + h4, PAD:PAD + w4]
    F = FS_['s'] * 0.95 + 2.3 * np.log1p(FS_['e'] * 0.06)
    if F.max() <= 1e-4 and SMK.max() <= 1e-4: return 0.0
    # world-anchored, upward-scrolling, domain-warped flame noise
    nz = firedata()['noise']
    jj, ii = np.meshgrid(np.arange(w4, dtype=np.float32), np.arange(h4, dtype=np.float32))
    xw = CAM['wx'] + (jj * Q + VX0 - 540) / CAM['ppc']; yw = CAM['wy'] - (ii * Q + VY0 - VCY) / CAM['ppc']
    u = xw * 9.0; v = -(yw - tau * 85.0) * 4.5
    wx_ = cv2.remap(nz, (u * 0.5 + 300) % 1024, (v * 0.5 + 100) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    wy_ = cv2.remap(nz, (u * 0.5 + 700) % 1024, (v * 0.5 + 500) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    N = cv2.remap(nz, (u + 60 * (wx_ - 0.5)) % 1024, (v + 60 * (wy_ - 0.5)) % 1024, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    F = F * np.clip(N * 2.2 - 0.5, 0.0, 2.6)
    V = 1 - np.exp(-F)
    col = FIRE_LUT[(V * 255).astype(np.int32)]
    glow = cv2.GaussianBlur(col, (0, 0), 12) * 0.5
    col = np.clip(col + glow, 0, 255)
    big = cv2.resize(col, (s(VX1 - VX0), s(VY1 - VY0)), interpolation=cv2.INTER_LINEAR)
    base = np.asarray(c.crop((s(VX0), s(VY0), s(VX1), s(VY1))).convert('RGB')).astype(np.float32)
    if SMK.max() > 1e-4:
        smk = cv2.resize(np.clip(SMK * 0.25, 0, 0.75), (s(VX1 - VX0), s(VY1 - VY0)))[..., None]
        base = base * (1 - smk) + np.array([30, 28, 30], np.float32) * smk
    out = 255 - (255 - base) * (255 - big) / 255       # screen blend
    c.paste(Image.fromarray(out.astype(np.uint8), 'RGB'), (s(VX0), s(VY0)))
    return float(F.sum())

def droplets(d, tau, rate=1.0):
    """liquid oil droplets (before ignition) as glowing motion streaks; embers later"""
    if tau <= 0.05: return
    D = firedata(); k = int(clamp(tau / D['REC'], 1, len(D['P']) - 1)); P = D['P'][k]; Pp = D['P'][k - 1]
    liq = np.where((P[:, 2] < 0.5) & (P[:, 3] > 0))[0][:1100]
    ppc = CAM['ppc']
    for j in liq:
        x, y = float(P[j, 0]), float(P[j, 1]); vx, vy = float(P[j, 0] - Pp[j, 0]), float(P[j, 1] - Pp[j, 1])
        sz = 0.22 + 0.25 * ((j * 7919) % 100) / 100
        st = clamp(rate / 30 / D['REC'] * 1.2, 0.15, 3.0)
        X0, Y0 = W2S(x - vx * st, y - vy * st); X1, Y1 = W2S(x, y)
        wpx = max(1.6, sz * ppc)
        d.line(B(X0, Y0, X1, Y1), fill=(255, 150, 40, 150), width=si(wpx * 1.8))
        d.line(B(X0, Y0, X1, Y1), fill=(255, 205, 110, 235), width=si(wpx))
        d.ellipse(B(X1 - wpx / 2, Y1 - wpx / 2, X1 + wpx / 2, Y1 + wpx / 2), fill=(255, 240, 190, 255))

def embers(d, tau):
    if tau < 0.5: return
    a = clamp((tau - 0.5) / 0.3)
    for j in range(70):
        rr = random.Random(j * 31)
        x0, sp, ph, h0 = rr.uniform(-40, 40), rr.uniform(15, 45), rr.uniform(0, 6.3), rr.uniform(10, 60)
        age = (tau - 0.5) * rr.uniform(0.6, 1.2)
        x = x0 + 6 * math.sin(age * 2 + ph); y = h0 + sp * age * 2
        if y > CEIL - 3: continue
        fl = 0.5 + 0.5 * math.sin(tau * 25 + ph)
        circ(d, x, y, 0.35, (255, 190, 90, int(230 * a * fl * clamp(1.6 - age / 2))))

# ---------------------------------------------------------------- HUD
def hud(c, g, tau, rate, show=True):
    if not show: return
    d = ImageDraw.Draw(c, 'RGBA')
    slow = rate < 0.5
    label = 'REAL TIME' if not slow else f'SLOW MOTION  1/{min(999, 1 / max(rate, 1e-4)):.0f}×'
    col = (255, 255, 255) if not slow else (120, 200, 255)
    f = font(FB, 30); tw = f.getlength(label) / S
    d.rounded_rectangle(B(540 - tw / 2 - 30, 118, 540 + tw / 2 + 30, 172), s(27), fill=(12, 16, 30, 235))
    if slow:
        d.ellipse(B(540 - tw / 2 - 14, 139, 540 - tw / 2 - 2, 151), fill=(255, 80, 70))
    d.text((s(540 + (8 if slow else 0)), s(145)), label, font=f, fill=col, anchor='mm')
    if -1.0 < tau < 3.5 and slow:
        txt = f't = {tau * 1000:+.1f} ms'
        d.rounded_rectangle(B(760, 1240, 1055, 1300), s(30), fill=(12, 16, 30, 220))
        d.text((s(908), s(1270)), txt, font=font(FB, 30), fill=WHITE, anchor='mm')

TITLE = '*Water* on a pan fire?'
def world(i, t, dur, lid=None, flame_amp=1.0, knob=0.0, burner_on=1.0, water=True, tau_override=None, cam_override=None, hud_on=True):
    g = G(i, t)
    tau, rate = tau_of(g) if tau_override is None else (tau_override, 1.0)
    set_cam(g)
    if cam_override: CAM.update(cam_override)
    c = Image.new('RGBA', (s(W), s(H)), (8, 10, 20, 255)); d = ImageDraw.Draw(c, 'RGBA')
    # fire light estimate (cheap)
    erupt = clamp((tau - 0.1) / 0.15) * (1 - clamp((tau - 1.2) / 1.5)) if water else 0
    fl = (0.25 * flame_amp) * (0.85 + 0.15 * math.sin(tau * 23) * math.sin(tau * 7.3 + 1)) + 0.75 * erupt
    kitchen(c, d, fl, knob_off=knob)
    burner(d, tau, burner_on)
    pan_body(d)
    erupted = water and tau > 0.05
    draw_oil(d, tau if water else (tau % 7), erupted)
    if water:
        draw_bubble(d, tau, t)
        oil_crown(d, tau)
        draw_water(d, tau)
    heat_haze(d, tau, flame_amp * (1 if (not water or tau < 0.05) else 0))
    if lid is not None: draw_lid(d, *lid)
    if water:
        droplets(d, tau, rate)
        embers(d, tau)
        if tau < 0.25: draw_glass(d, tau)
    fire_layer(c, tau, flame_amp, use_sim=water)
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    hud(c, g, tau, rate, show=(water and i > 0 and hud_on))
    return c, d, tau, rate

def draw_lid(d, x, y, ang):
    a = math.radians(-ang)
    def R(px, py): return (x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
    pts = [R(-15.2 + 30.4 * k / 30, 2.6 * math.sin(math.pi * k / 30)) for k in range(31)]
    poly(d, pts + [R(15.2, -0.2), R(-15.2, -0.2)], (165, 170, 182))
    poly(d, [R(-2.5, 2.6), R(2.5, 2.6), R(2, 4.0), R(-2, 4.0)], (40, 40, 46))
    line = [P2(*p) for p in pts]; d.line(line, fill=(225, 230, 240), width=si(max(1.5, 0.12 * CAM['ppc'])))

# ---------------------------------------------------------------- scenes
def f_hook(t, dur):
    c, d, tau, rate = world(0, t, dur)
    tf = wt(0, 'fire'); tw = wt(1, 'water')
    punch(t, tf - 0.05, 0.03); punch(t, tw - 0.05, 0.04)
    pill(d, 540, 1210, 'oil fire  > 300 °C', (190, 70, 20), ease(prog(t, tf - 0.1, tf + 0.15)), 30)
    return c

def f_slow(t, dur):
    c, d, tau, rate = world(1, t, dur)
    ts = wt(0, 'slow')
    k = ease(prog(t, ts - 0.1, ts + 0.3)) * (1 - ease(prog(t, dur - 0.4, dur)))
    vignette(0.5 * k, (20, 40, 90))
    return c

def f_sink(t, dur):
    c, d, tau, rate = world(2, t, dur)
    t3 = wt(0, '300'); th = wt(1, 'heavier'); tsk = wt(1, 'sinks')
    pill(d, 820, 1120, 'oil  > 300 °C', (190, 80, 20), ease(prog(t, t3 - 0.1, t3 + 0.15)), 32)
    a = ease(prog(t, th - 0.1, th + 0.15))
    pill(d, 270, 300, 'water 1.00 g/cm³', (40, 100, 190), a, 28)
    pill(d, 270, 365, 'oil 0.92 g/cm³', (170, 100, 20), a, 28)
    if tsk - 0.1 < t:
        X, Y = W2S(-2.0, max(water_front(tau) or 0, BOT_Y + 1)); u = ease(prog(t, tsk - 0.1, tsk + 0.2))
        d.line(B(X + 170, Y - 60, X + 170, Y + 60 * u), fill=(120, 200, 255, int(255 * u)), width=si(6))
        d.polygon([(s(X + 156), s(Y + 60 * u)), (s(X + 184), s(Y + 60 * u)), (s(X + 170), s(Y + 60 * u + 22))], fill=(120, 200, 255, int(255 * u)))
    return c

def f_flash(t, dur):
    c, d, tau, rate = world(3, t, dur)
    ts = wt(0, 'steel'); tf = wt(0, 'flashes')
    pill(d, 540, 1235, 'pan bottom  ≈ 350 °C', (150, 150, 165), ease(prog(t, ts - 0.1, ts + 0.15)), 30)
    flash(t, tf - 0.02, 0.35, 0.25, (255, 255, 255)); shake(t, tf, 8)
    shock_ring(d, t, tf - 0.02, -2.0, BOT_Y + 0.5)
    stamp(c, 'STEAM', 820, 500, WHITE, ease(prog(t, wt(0, 'steam') - 0.05, wt(0, 'steam') + 0.12)), ang=-6, size=80)
    return c

def bathtub(d, x, y, a, fill_u):
    if a <= 0.01: return
    d.rounded_rectangle(B(x - 70, y - 20, x + 70, y + 30), s(18), fill=(235, 240, 250, int(240 * a)))
    d.rounded_rectangle(B(x - 60, y - 14 + 34 * (1 - fill_u), x + 60, y + 22), s(12), fill=(140, 200, 255, int(230 * a)))
    d.line(B(x - 55, y + 30, x - 50, y + 42), fill=(235, 240, 250, int(240 * a)), width=si(5))
    d.line(B(x + 55, y + 30, x + 50, y + 42), fill=(235, 240, 250, int(240 * a)), width=si(5))

def f_expand(t, dur):
    c, d, tau, rate = world(4, t, dur)
    t17 = wt(0, '1,700'); tb = wt(1, 'bathtubs')
    r = vol_ratio(tau)
    a = ease(prog(t, 0.1, 0.4))
    d.rounded_rectangle(B(700, 260, 1050, 420), s(30), fill=(12, 16, 30, int(225 * a)))
    d.text((s(875), s(300)), 'steam volume', font=font(FS, 28), fill=(170, 180, 205, int(255 * a)), anchor='mm')
    d.text((s(875), s(365)), f'× {r:,.0f}', font=font(FB, int(64 + 10 * ease(prog(t, t17 - 0.1, t17 + 0.2)))), fill=(255, 255, 255, int(255 * a)), anchor='mm')
    ab = ease(prog(t, tb - 0.15, tb + 0.15))
    bathtub(d, 230, 330, ab, ease(prog(t, tb, tb + 0.6))); bathtub(d, 410, 330, ab, ease(prog(t, tb + 0.2, tb + 0.8)))
    pill(d, 320, 420, '1 cup → ~400 L', (40, 100, 190), ab, 28)
    tbec = wt(0, 'becomes')
    shock_ring(d, t, tbec - 0.02, -2.0, BOT_Y + 0.5); shock_ring(d, t, tbec + 0.18, -2.0, BOT_Y + 0.5, (200, 225, 255))
    flash(t, tbec - 0.02, 0.3, 0.22, (255, 255, 255)); shake(t, tbec, 16, 0.9); punch(t, tbec - 0.02, 0.05)
    shake(t, t17, 6)
    return c

def f_blast(t, dur):
    c, d, tau, rate = world(5, t, dur)
    tb = wt(0, 'blasts'); tm = wt(0, 'millions')
    shake(t, tb, 12); flash(t, tb - 0.02, 0.25, 0.2, (255, 200, 120))
    shock_ring(d, t, tb - 0.03, 0, OIL_Y, (255, 200, 120))
    stamp(c, 'OIL SPRAY', 800, 1150, ORANGE, ease(prog(t, tm - 0.05, tm + 0.12)), ang=-6, size=70)
    return c

def f_fireball(t, dur):
    c, d, tau, rate = world(6, t, dur)
    ti = wt(0, 'instant'); tf = wt(1, 'fireball')
    shake(t, 0.0, 16, 0.8); shake(t, tf, 12)
    flash(t, 0.02, 0.4, 0.35, (255, 170, 80))
    stamp(c, 'FIREBALL', 540, 1150, YELLOW, ease(prog(t, tf - 0.05, tf + 0.12)), ang=-6, size=96)
    pill(d, 540, 300, 'flames hit the ceiling', (190, 70, 20), ease(prog(t, ti - 0.1, ti + 0.15)), 30)
    return c

def f_lid(t, dur):
    th = wt(0, 'heat'); tl = wt(0, 'lid'); to = wt(1, 'oxygen'); tf = wt(1, 'fire', nth=0)
    # rewind of the fireball, then the alternative timeline
    rw = 0.75
    if t < rw:
        u = ease(t / rw); tau = lerp(2.3, -0.6, u)
        c, d, _, _ = world(7, t, dur, tau_override=tau, hud_on=False, cam_override={'wx': 0, 'wy': lerp(62, 18, u), 'ppc': math.exp(lerp(math.log(5.4), math.log(14), u))})
        dd = ImageDraw.Draw(c, 'RGBA')
        dd.rounded_rectangle(B(420, 118, 660, 172), s(27), fill=(12, 16, 30, 235))
        dd.text((s(540), s(145)), '◀◀ REWIND', font=font(FB, 30), fill=YELLOW, anchor='mm')
        return c
    tt = t - rw
    knob = ease(prog(t, th - 0.1, th + 0.3))
    land = tl + 0.25
    if t < tl - 0.2: lid = (40, 45, -25)
    else:
        u = easeio(prog(t, tl - 0.2, land)); lid = (lerp(40, 0, u), lerp(45, RIM_Y + 0.2, u), lerp(-25, 0, u))
    amp = 1.0 if t < land else math.exp(-(t - land) / 0.35)
    c, d, tau, rate = world(7, t, dur, lid=lid, flame_amp=amp, knob=knob, burner_on=1 - knob, water=False,
                            tau_override=3.0 + tt, cam_override={'wx': 0, 'wy': 18, 'ppc': 14})
    pill(d, 540, 300, 'O₂ cut off', (40, 100, 190), ease(prog(t, to - 0.1, to + 0.15)), 32)
    stamp(c, 'NEVER WATER', 540, 1150, RED, ease(prog(t, tf - 0.05, tf + 0.12)), ang=-6, size=86)
    if t > land: shake(t, land, 6, 0.2)
    return c

SCRIPT = [
    (f_hook, [("Your pan is on fire.", "Your pan is on *fire.*"), ("Would you throw water on it?", "Would you throw *water* on it?")]),
    (f_slow, [("Let's slow it down.", "Let's *slow* it down.")]),
    (f_sink, [("Burning oil is over three hundred degrees.", "Burning oil is over *300~°C.*"), ("Water is heavier, so it sinks straight to the bottom.", "Water is *heavier,* so it *sinks* straight to the bottom.")]),
    (f_flash, [("Down there, it hits hot steel and flashes into steam.", "Down there, it hits hot *steel* and *flashes* into *steam.*")]),
    (f_expand, [("One cup of water becomes over seventeen hundred times as much steam.", "One cup of water becomes over *1,700×* as much steam."), ("About two bathtubs full.", "About two *bathtubs* full.")]),
    (f_blast, [("It blasts the oil out of the pan, as millions of tiny droplets.", "It *blasts* the oil out of the pan, as *millions* of tiny droplets.")]),
    (f_fireball, [("And tiny droplets burn in an instant.", "And tiny droplets burn in an *instant.*"), ("That's the fireball.", "That's the *fireball.*")]),
    (f_lid, [("Instead: heat off, lid on.", "Instead: *heat* off, *lid* on."), ("No oxygen, no fire.", "No *oxygen,* no *fire.*")]),
]
