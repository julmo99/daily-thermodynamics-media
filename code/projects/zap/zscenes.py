import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.55, 0.5, 1.24
import cv2
from PIL import ImageChops
# ====================================================================== Why does your car shock you in winter? (front cross-section, charges, slow-mo spark)
SCENE_EXTRA = {'f_hook': 0.3, 'f_you': 0.2, 'f_sit': 0.3, 'f_stand': 0.5, 'f_spark': 1.6, 'f_fix': 1.2}
VX0, VY0, VX1, VY1 = 0, 190, 1080, 1330
VCY = (VY0 + VY1) / 2
DOOR_X, SPARK_Y, GAP = 150.0, 108.0, 0.32

CAM = {'wx': 30.0, 'wy': 85.0, 'ppc': 3.6}
def W2S(x, y): return (540 + (x - CAM['wx']) * CAM['ppc'], VCY - (y - CAM['wy']) * CAM['ppc'])
def P2(x, y):
    X, Y = W2S(x, y); return (s(X), s(Y))
def poly(d, pts, fill, outline=None, width=0):
    d.polygon([P2(x, y) for x, y in pts], fill=fill, outline=outline, width=si(width) if width else 0)
def circ(d, x, y, r, fill, outline=None, width=0):
    X, Y = W2S(x, y); R = r * CAM['ppc']
    d.ellipse(B(X - R, Y - R, X + R, Y + R), fill=fill, outline=outline, width=si(width) if width else 0)
def seg(d, a, b, w, fill):
    """thick capsule between world points a, b with world width w"""
    X0, Y0 = W2S(*a); X1, Y1 = W2S(*b); ww = max(1.0, w * CAM['ppc'])
    d.line(B(X0, Y0, X1, Y1), fill=fill, width=si(ww))
    r = ww / 2
    for X, Y in ((X0, Y0), (X1, Y1)): d.ellipse(B(X - r, Y - r, X + r, Y + r), fill=fill)
def rrect(d, x0, y0, x1, y1, fill, r=0, outline=None, width=0):
    X0, Y0 = W2S(x0, y1); X1, Y1 = W2S(x1, y0)
    d.rounded_rectangle(B(X0, Y0, X1, Y1), s(max(0, r * CAM['ppc'])), fill=fill, outline=outline, width=si(width) if width else 0)

def G(i, t): return sum(TIM[j][0] for j in range(i)) + t
def wt_in(i, k, word, end=False):
    old = CUR[0]; CUR[0] = i
    try: return wt(k, word, end)
    finally: CUR[0] = old

# ---------------------------------------------------------------- poses (front view, world cm)
def _P(hip, kneeL, kneeR, ankL, ankR, sh, elL, elR, hdL, hdR, head_dy=0.0):
    hx, hy = hip; sx, sy = sh
    return dict(hipL=(hx - 9, hy), hipR=(hx + 9, hy), kneeL=kneeL, kneeR=kneeR, ankL=ankL, ankR=ankR,
                shL=(sx - 17, sy), shR=(sx + 17, sy), elL=elL, elR=elR, hdL=hdL, hdR=hdR,
                neck=(sx, sy + 6), head=(sx, sy + 22 + head_dy))
POSES = {
    'seated':      _P((42, 62), (33, 56), (52, 56), (31, 31), (54, 31), (42, 104), (24, 82), (61, 82), (34, 68), (51, 68)),
    'rub':         _P((50, 62), (41, 56), (60, 56), (39, 31), (62, 31), (49, 104), (31, 82), (68, 82), (42, 68), (59, 68)),
    'slide_out':   _P((84, 66), (96, 58), (110, 56), (106, 6), (124, 6), (82, 110), (66, 90), (100, 88), (70, 72), (104, 74)),
    'stand':       _P((122, 96), (117, 50), (131, 50), (115, 4), (133, 4), (122, 150), (101, 124), (143, 124), (100, 98), (145, 98)),
    'reach':       _P((121, 96), (117, 50), (130, 50), (115, 4), (133, 4), (122, 150), (101, 124), (127, SPARK_Y), (100, 98), (DOOR_X - GAP - 4.75, SPARK_Y)),
    'recoil':      _P((118, 95), (114, 50), (128, 50), (113, 4), (131, 4), (118, 149), (98, 123), (131, 130), (98, 98), (127, 142)),
    'seated_grab': _P((42, 62), (33, 56), (52, 56), (31, 31), (54, 31), (42, 104), (24, 82), (70, 108), (34, 68), (88, 110)),
    'slide_grab':  _P((80, 66), (93, 58), (107, 56), (104, 6), (122, 6), (78, 110), (62, 90), (90, 116), (66, 72), (92, 112)),
    'stand_grab':  _P((118, 96), (113, 50), (127, 50), (111, 4), (129, 4), (118, 150), (97, 124), (104, 128), (96, 98), (92, 114)),
    'door_touch':  _P((121, 96), (117, 50), (130, 50), (115, 4), (133, 4), (122, 150), (101, 124), (127, SPARK_Y), (100, 98), (DOOR_X - 4.75, SPARK_Y)),
}
VOLT = {'seated': 300, 'rub': 300, 'slide_out': 3000, 'stand': 10000, 'reach': 10000, 'recoil': 10000,
        'seated_grab': 10, 'slide_grab': 10, 'stand_grab': 10, 'door_touch': 10}

_K = {}
def keys():
    if not _K:
        g1, g2, g3, g4, g5, g6, g7 = (G(i, 0) for i in range(1, 8))
        gsh = G(0, wt_in(0, 0, 'shock'))
        grub0 = G(2, wt_in(2, 0, 'Sliding')); grub1 = G(2, wt_in(2, 0, 'clothes', True))
        gst = G(4, wt_in(4, 0, 'stand')); g10k = G(4, wt_in(4, 1, '10,000'))
        gsp = G(5, wt_in(5, 0, 'spark'))
        ggrab = G(7, wt_in(7, 0, 'grab')); ghold = G(7, wt_in(7, 0, 'hold')); gdr = G(7, wt_in(7, 1, 'drains'))
        _K['pose'] = [(0.0, 'stand'), (gsh - 0.45, 'stand'), (gsh - 0.05, 'reach'), (gsh + 0.25, 'recoil'), (g1, 'recoil'),
                      (g1 + 0.6, 'seated'), (grub0, 'seated'), (grub0 + 0.35, 'rub'), (grub0 + 0.7, 'seated'), (grub0 + 1.05, 'rub'),
                      (grub1, 'seated'), (gst - 0.15, 'seated'), (gst + 0.45, 'slide_out'), (gst + 1.2, 'stand'), (g5 + 0.3, 'stand'),
                      (gsp - 0.02, 'reach'), (gsp + 0.9, 'reach'), (gsp + 1.25, 'recoil'), (g7, 'recoil'), (g7 + 0.55, 'seated'),
                      (ggrab - 0.1, 'seated'), (ggrab + 0.35, 'seated_grab'), (ghold - 0.3, 'slide_grab'), (ghold + 0.6, 'stand_grab'),
                      (gdr + 0.3, 'stand_grab'), (gdr + 1.0, 'door_touch'), (1e6, 'door_touch')]
        _K['cam'] = [(0.0, 105, 105, 5.2), (gsh, 118, 108, 6.0), (g1 - 0.05, 110, 104, 5.4), (g1 + 0.6, 30, 82, 3.7),
                     (g2 + 0.3, 40, 72, 5.0), (g3, 38, 74, 5.4), (g4, 45, 82, 4.4), (gst + 1.2, 75, 92, 3.5),
                     (g10k + 0.6, 85, 96, 3.6), (g5 + 0.2, 116, 116, 4.6), (gsp - 0.8, 140, 107, 14), (gsp - 0.25, DOOR_X - GAP / 2 - 0.5, SPARK_Y + 0.1, 250),
                     (gsp + 1.5, DOOR_X - GAP / 2 - 0.5, SPARK_Y + 0.1, 280), (g6 - 0.2, 110, 104, 5.0), (g6 + 0.4, 60, 90, 3.6), (g7 - 0.05, 60, 90, 3.6),
                     (g7 + 0.6, 45, 80, 4.2), (ghold + 0.6, 80, 92, 3.8), (gdr + 1.2, 110, 100, 4.4)]
        # spark clock in nanoseconds (slow motion inside f_spark)
        _K['ns'] = [(gsp - 0.25, -40.0), (gsp, -8.0), (gsp + 0.4, 25.0), (gsp + 1.4, 60.0), (gsp + 2.2, 240.0)]
        _K['gsp'], _K['gsh'] = gsp, gsh
    return _K
_SP = {}
def _spl():
    if not _SP:
        from scipy.interpolate import PchipInterpolator
        K = keys(); ck = K['cam']; gs = [k[0] for k in ck]
        _SP['cx'] = PchipInterpolator(gs, [k[1] for k in ck]); _SP['cy'] = PchipInterpolator(gs, [k[2] for k in ck])
        _SP['cz'] = PchipInterpolator(gs, [math.log(k[3]) for k in ck]); _SP['g'] = (gs[0], gs[-1])
        nk = K['ns']; _SP['ns'] = PchipInterpolator([k[0] for k in nk], [k[1] for k in nk])
    return _SP
def set_cam(g):
    S_ = _spl(); gg = clamp(g, *S_['g'])
    ppc = math.exp(float(S_['cz'](gg)))
    hx = (5 * math.sin(g * 0.9) + 2.5 * math.sin(g * 2.3 + 1)) / ppc; hy = (4 * math.sin(g * 0.7 + 2) + 2 * math.sin(g * 1.9)) / ppc
    CAM['wx'] = float(S_['cx'](gg)) + hx; CAM['wy'] = float(S_['cy'](gg)) + hy; CAM['ppc'] = ppc * (1 + 0.01 * math.sin(g * 0.5))
def spark_ns(g):
    K = keys(); nk = K['ns']
    if g <= nk[0][0]: return -1e9, 1.0
    if g >= nk[-1][0]: return 1e9, 1.0
    S_ = _spl(); return float(S_['ns'](g)), float(S_['ns'].derivative()(g)) * 1e-9
def pose_at(g):
    K = keys()['pose']
    for (ga, pa), (gb, pb) in zip(K, K[1:]):
        if ga <= g < gb:
            u = easeio((g - ga) / (gb - ga)); A, Bq = POSES[pa], POSES[pb]
            P = {k: (lerp(A[k][0], Bq[k][0], u), lerp(A[k][1], Bq[k][1], u)) for k in A}
            va, vb = VOLT[pa], VOLT[pb]
            V = math.exp(lerp(math.log(va), math.log(vb), u))
            return P, V, pb if u > 0.5 else pa
    return POSES[K[-1][1]], VOLT[K[-1][1]], K[-1][1]

# ---------------------------------------------------------------- scenery
def sky_and_ground(d, t):
    d.rectangle(B(VX0, VY0, VX1, VY1), fill=(14, 20, 38))
    X0, Yg = W2S(-400, 0)
    d.rectangle(B(VX0, max(VY0, Yg), VX1, VY1), fill=(36, 40, 54))
    d.rectangle(B(VX0, max(VY0, Yg - 6), VX1, max(VY0, Yg + 3)), fill=(210, 220, 235))
    # street lamp glow
    Xl, Yl = W2S(-150, 260)
    for r_, a_ in ((260, 18), (150, 26), (70, 40)):
        R = r_ * CAM['ppc'] / 3.6
        d.ellipse(B(Xl - R, Yl - R, Xl + R, Yl + R), fill=(255, 210, 140, a_))

def snow(d, t, n=90):
    for j in range(n):
        rr = random.Random(j * 7 + 3)
        a1, a2, sz = rr.random(), rr.random(), rr.uniform(0.6, 1.5)
        X = VX0 + ((a1 * 1080 + 20 * math.sin(t * 0.8 * sz + j)) % 1080)
        Y = VY0 + ((a2 + t * 0.05 * sz) % 1) * (VY1 - VY0)
        r = 2.0 * sz
        d.ellipse(B(X - r, Y - r, X + r, Y + r), fill=(235, 240, 255, 190))

BODY = (46, 70, 120); BODY_D = (30, 46, 84); GLASS = (90, 120, 160, 90)
def car(d, door_glow=0.0):
    # tyres (insulators)
    for x in (-78, 78):
        rrect(d, x - 11, 0, x + 11, 58, (20, 20, 24), r=5)
        rrect(d, x - 7, 8, x + 7, 50, (36, 36, 42), r=3)
    # body shell cross-section
    poly(d, [(-95, 26), (95, 26), (97, 92), (86, 96), (-86, 96), (-97, 92)], BODY)
    poly(d, [(-84, 96), (84, 96), (70, 144), (-70, 144)], GLASS)
    poly(d, [(-72, 144), (72, 144), (66, 152), (-66, 152)], BODY)
    for side in (-1, 1):   # pillars
        poly(d, [(side * 86, 96), (side * 95, 96), (side * 80, 146), (side * 70, 146)], BODY)
    # interior: floor, seats (backrests behind the occupant)
    poly(d, [(-88, 26), (88, 26), (88, 32), (-88, 32)], (24, 26, 32))
    for x0 in (-70, 10):
        rrect(d, x0 + 4, 58, x0 + 60, 132, (58, 52, 60), r=6)
        rrect(d, x0 + 18, 132, x0 + 46, 142, (58, 52, 60), r=3)
        rrect(d, x0, 44, x0 + 64, 60, (74, 66, 76), r=4)
    # open door, swung toward the viewer (hinge at the right side)
    door = [(92, 28), (DOOR_X, 40), (DOOR_X, 130), (92, 136)]
    poly(d, door, BODY_D)
    poly(d, [(95, 96), (DOOR_X - 3, 100), (DOOR_X - 3, 128), (95, 133)], (70, 95, 140, 120))
    X0, Y0 = W2S(DOOR_X + 0.6, 40); X1, Y1 = W2S(DOOR_X + 0.6, 130)
    d.line(B(X0, Y0, X1, Y1), fill=(180, 190, 210), width=si(max(2, 1.2 * CAM['ppc'])))
    if CAM['ppc'] > 40:   # macro: brushed metal edge with paint layer
        X2, _ = W2S(DOOR_X + 1.2, 0); d.rectangle(B(X2, VY0, X2 + 0.25 * CAM['ppc'], VY1), fill=(60, 80, 130))
        for k in range(14):
            yy = SPARK_Y - 3 + k * 0.45; Xa, Ya = W2S(DOOR_X, yy); Xb, _ = W2S(DOOR_X + 1.2, yy)
            d.line(B(Xa, Ya, Xb, Ya), fill=(205, 212, 228), width=si(1))
    if door_glow > 0.01:
        Xs, Ys = W2S(DOOR_X, SPARK_Y)
        for r_, a_ in ((60, 40), (30, 80)):
            d.ellipse(B(Xs - r_, Ys - r_, Xs + r_, Ys + r_), fill=(170, 190, 255, int(a_ * door_glow)))

# ---------------------------------------------------------------- person
SKIN = (226, 178, 146); JACKET = (196, 70, 52); JEANS = (54, 78, 128); SHOE = (34, 30, 36); HAT = (240, 200, 70)
def person(d, P, expr='neutral', t=0.0, glow=0.0):
    W_ = 1.0
    # legs
    for side in ('L', 'R'):
        seg(d, P['hip' + side], P['knee' + side], 13, JEANS); seg(d, P['knee' + side], P['ank' + side], 11, JEANS)
        ax, ay = P['ank' + side]; rrect(d, ax - 7 + (3 if side == 'R' else -3), ay - 4, ax + 7 + (3 if side == 'R' else -3), ay + 4, SHOE, r=3)
    # torso (jacket)
    shL, shR, hL, hR = P['shL'], P['shR'], P['hipL'], P['hipR']
    poly(d, [(shL[0] - 2, shL[1] + 2), (shR[0] + 2, shR[1] + 2), (hR[0] + 3, hR[1] - 2), (hL[0] - 3, hL[1] - 2)], JACKET)
    seg(d, (hL[0], hL[1] + 1), (hR[0], hR[1] + 1), 9, JACKET)
    zx0 = (shL[0] + shR[0]) / 2; zx1 = (hL[0] + hR[0]) / 2
    X0, Y0 = W2S(zx0, shL[1]); X1, Y1 = W2S(zx1, hL[1]); d.line(B(X0, Y0, X1, Y1), fill=(150, 50, 40), width=si(max(1, 0.5 * CAM['ppc'])))
    # arms
    for side in ('L', 'R'):
        seg(d, P['sh' + side], P['el' + side], 10, JACKET); seg(d, P['el' + side], P['hd' + side], 8.5, JACKET)
        hx, hy = P['hd' + side]; ex, ey = P['el' + side]
        circ(d, hx, hy, 4.4, SKIN)
        if side == 'R':   # index finger pointing along the forearm
            vx, vy = hx - ex, hy - ey; n = math.hypot(vx, vy) + 1e-6; ux, uy = vx / n, vy / n
            tipx, tipy = hx + ux * 3.9, hy + uy * 3.9
            seg(d, (hx, hy), (tipx, tipy), 1.7, SKIN)
            if CAM['ppc'] > 40:   # macro detail: shading, nail on top, fingerprint ridges near the pad
                seg(d, (tipx - ux * 3.2, tipy - 0.42), (tipx - ux * 0.3, tipy - 0.42), 0.75, (206, 154, 124))
                seg(d, (tipx - ux * 1.35, tipy + 0.5), (tipx - ux * 0.25, tipy + 0.5), 0.5, (246, 214, 204))
                X0, Y0 = W2S(tipx - 0.55, tipy); R = 0.55 * CAM['ppc']
                for q in range(5):
                    rr = R * (0.35 + 0.16 * q)
                    d.arc(B(X0 - rr, Y0 - rr, X0 + rr, Y0 + rr), 290, 420, fill=(196, 140, 112), width=si(1.6))
    # scarf + head
    nx, ny = P['neck']; hx, hy = P['head']
    seg(d, (nx - 8, ny), (nx + 8, ny), 7, (60, 150, 140))
    circ(d, hx, hy, 11, SKIN)
    # beanie with pom-pom
    poly(d, [(hx - 11.5, hy + 2), (hx + 11.5, hy + 2), (hx + 9, hy + 12), (hx - 9, hy + 12)], HAT)
    rrect(d, hx - 12, hy + 1, hx + 12, hy + 5, (220, 170, 50), r=2); circ(d, hx, hy + 14, 3.5, (250, 245, 235))
    # face
    if expr == 'ouch':
        for sx in (-4, 4):
            X, Y = W2S(hx + sx, hy - 1); r = 1.6 * CAM['ppc']
            d.line(B(X - r, Y - r * 0.6, X + r, Y), fill=(40, 30, 30), width=si(max(1, 0.5 * CAM['ppc'])))
            d.line(B(X - r, Y + r * 0.6, X + r, Y), fill=(40, 30, 30), width=si(max(1, 0.5 * CAM['ppc'])))
        circ(d, hx, hy - 6.5, 2.4, (90, 30, 30))
    else:
        for sx in (-4, 4): circ(d, hx + sx, hy - 1, 1.1, (40, 30, 30))
        X0, Y0 = W2S(hx - 3.5, hy - 6); X1, Y1 = W2S(hx + 3.5, hy - 4)
        if expr == 'smile': d.arc(B(X0, Y0 - (Y1 - Y0) * 2, X1, Y1 + 2), 20, 160, fill=(90, 40, 40), width=si(max(1, 0.5 * CAM['ppc'])))
        else: d.line(B(X0, (Y0 + Y1) / 2, X1, (Y0 + Y1) / 2), fill=(90, 40, 40), width=si(max(1, 0.5 * CAM['ppc'])))
    if glow > 0.01:   # charged body halo
        X, Y = W2S((shL[0] + shR[0]) / 2, (shL[1] + hL[1]) / 2)
        for r_, a_ in ((90, 10), (60, 14)):
            R = r_ * CAM['ppc'] / 3.6
            d.ellipse(B(X - R * 0.7, Y - R, X + R * 0.7, Y + R), fill=(255, 90, 80, int(a_ * glow)))

def breath(d, P, t, a=1.0):
    if a <= 0.01: return
    hx, hy = P['head']
    for k in range(3):
        u = ((t * 0.45 + k / 3) % 1)
        if u > 0.7: continue
        circ(d, hx + 10 + 14 * u, hy - 7 + 5 * u, 1.5 + 5 * u, (230, 235, 245, int(90 * a * (1 - u / 0.7))))

# ---------------------------------------------------------------- charges + field lines
def body_points(P, n):
    """n points spread over the person's clothes (deterministic)"""
    parts = [('shL', 'hipL'), ('shR', 'hipR'), ('hipL', 'kneeL'), ('hipR', 'kneeR'), ('shL', 'elL'), ('shR', 'elR'), ('kneeL', 'ankL'), ('kneeR', 'ankR'), ('shL', 'hipR')]
    pts = []
    for j in range(n):
        a, b = parts[j % len(parts)]; u = ((j * 0.618) % 1) * 0.8 + 0.1
        pts.append((lerp(P[a][0], P[b][0], u), lerp(P[a][1], P[b][1], u)))
    return pts
SEAT_PTS = [(14 + k * 4.6, 60.5) for k in range(12)]
def plus(d, x, y, a=1.0, sc=1.0):
    X, Y = W2S(x, y); r = max(6, 2.2 * CAM['ppc']) * sc
    d.ellipse(B(X - r, Y - r, X + r, Y + r), fill=(235, 70, 60, int(230 * a)))
    d.line(B(X - r * 0.55, Y, X + r * 0.55, Y), fill=(255, 255, 255, int(255 * a)), width=si(max(1.2, r * 0.22)))
    d.line(B(X, Y - r * 0.55, X, Y + r * 0.55), fill=(255, 255, 255, int(255 * a)), width=si(max(1.2, r * 0.22)))
def minus(d, x, y, a=1.0, sc=1.0):
    X, Y = W2S(x, y); r = max(6, 2.2 * CAM['ppc']) * sc
    d.ellipse(B(X - r, Y - r, X + r, Y + r), fill=(60, 130, 245, int(230 * a)))
    d.line(B(X - r * 0.55, Y, X + r * 0.55, Y), fill=(255, 255, 255, int(255 * a)), width=si(max(1.2, r * 0.22)))
def field_lines(d, P, V, t, a=1.0):
    if a <= 0.01: return
    bp = body_points(P, 8)
    al = 0.7 * clamp(math.log10(max(V, 1)) / 4.2) * a
    for k, (x0, y0) in enumerate(bp):
        x1, y1 = SEAT_PTS[k % len(SEAT_PTS)]
        mx, my = (x0 + x1) / 2 + 12 * math.sin(k * 1.7), (y0 + y1) / 2 + 10 + 4 * math.sin(k)
        pts = []
        for q in range(16):
            u = q / 15; x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * mx + u * u * x1; y = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * my + u * u * y1
            pts.append(P2(x, y))
        d.line(pts, fill=(255, 220, 120, int(110 * al)), width=si(2))
        # travelling dash shows the field direction
        u = (t * 0.7 + k * 0.13) % 1
        x = (1 - u) ** 2 * x0 + 2 * u * (1 - u) * mx + u * u * x1; y = (1 - u) ** 2 * y0 + 2 * u * (1 - u) * my + u * u * y1
        X, Y = W2S(x, y); d.ellipse(B(X - 4, Y - 4, X + 4, Y + 4), fill=(255, 240, 170, int(220 * al)))

# ---------------------------------------------------------------- spark
def spark_path(seed, x0, y0, x1, y1, n=7, amp=0.35):
    rng = random.Random(seed); pts = [(x0, y0), (x1, y1)]
    for lvl in range(n):
        new = [pts[0]]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            mx, my = (ax + bx) / 2, (ay + by) / 2; L = math.hypot(bx - ax, by - ay)
            nx, ny = -(by - ay) / (L + 1e-9), (bx - ax) / (L + 1e-9); o = rng.uniform(-1, 1) * L * amp
            new += [(mx + nx * o, my + ny * o), (bx, by)]
        pts = new; amp *= 0.62
    return pts
def draw_spark(c, d, ns, scale_ok=True):
    """ns: time since breakdown in nanoseconds; leader -8..0, return stroke 0..25, decay to 200"""
    if ns < -8 or ns > 230: return 0.0
    fx, fy = DOOR_X - GAP, SPARK_Y
    lead = clamp((ns + 8) / 8)
    I = (1.0 if 0 <= ns < 25 else (math.exp(-(ns - 25) / 45) if ns >= 25 else 0.35))
    main = spark_path(11, fx, fy, DOOR_X, SPARK_Y, 6, 0.32)
    k = max(2, int(len(main) * lead)); pts = main[:k]
    lay = Image.new('RGB', c.size, (0, 0, 0)); ld = ImageDraw.Draw(lay)
    sp = [P2(x, y) for x, y in pts]
    def sc(col, k): return tuple(int(v * k * I) for v in col)
    for w_, col, a_ in ((70, (110, 100, 255), 0.6), (28, (170, 190, 255), 0.95), (10, (250, 252, 255), 1.0)):
        ld.line(sp, fill=sc(col, a_), width=si(w_), joint='curve')
    for bseed in range(6):   # branches
        j = int(len(main) * (0.12 + 0.13 * bseed)) % len(main)
        if j >= k: continue
        bx, by = main[j]; ang = (bseed - 2.5) * 0.55
        br = spark_path(40 + bseed, bx, by, bx + 0.13 * math.cos(ang + 1.6), by + 0.13 * math.sin(ang + 1.6), 4, 0.4)
        bl = [P2(x, y) for x, y in br]
        ld.line(bl, fill=sc((150, 160, 255), 0.7), width=si(9)); ld.line(bl, fill=sc((240, 245, 255), 1.0), width=si(3))
    glow = lay.filter(ImageFilter.GaussianBlur(s(16)))
    c.paste(ImageChops.screen(ImageChops.screen(ImageChops.screen(c, glow), glow), lay))
    Xs, Ys = W2S(DOOR_X - GAP / 2, SPARK_Y)
    d2 = ImageDraw.Draw(c, 'RGBA')
    for r_, a_ in ((360, 26), (200, 50)):
        d2.ellipse(B(Xs - r_, Ys - r_, Xs + r_, Ys + r_), fill=(170, 180, 255, int(a_ * I)))
    return I

def zap_small(c, d, a):
    """quick real-time zap at normal zoom"""
    if a <= 0.01: return
    lay = Image.new('RGB', c.size, (0, 0, 0)); ld = ImageDraw.Draw(lay)
    hx, hy = POSES['reach']['hdR']
    pts = [P2(x, y) for x, y in spark_path(int(a * 3), hx + 4.6, hy, DOOR_X, SPARK_Y, 4, 0.5)]
    ld.line(pts, fill=tuple(int(v * a) for v in (190, 200, 255)), width=si(7)); ld.line(pts, fill=tuple(int(255 * a) for _ in range(3)), width=si(2.5))
    c.paste(ImageChops.screen(ImageChops.screen(c, lay.filter(ImageFilter.GaussianBlur(s(10)))), lay))
    X, Y = W2S(DOOR_X - 2, SPARK_Y)
    for r_, a_ in ((140, 50), (60, 90)):
        d.ellipse(B(X - r_, Y - r_, X + r_, Y + r_), fill=(190, 200, 255, int(a_ * a)))

# ---------------------------------------------------------------- HUD widgets
def meter(c, V, a=1.0, label='your body'):
    if a <= 0.01: return
    d = ImageDraw.Draw(c, 'RGBA')
    x0, y0, x1, y1 = 700, 206, 1062, 392
    d.rounded_rectangle(B(x0, y0, x1, y1), s(28), fill=(12, 16, 30, int(232 * a)))
    d.text((s(x0 + 26), s(y0 + 30)), label, font=font(FS, 26), fill=(170, 180, 205, int(255 * a)), anchor='lm')
    u = clamp(math.log10(max(V, 1)) / math.log10(25000))
    col = lerpc((110, 225, 120), (255, 80, 60), clamp((V - 1500) / 6000))
    d.text((s(x0 + 24), s(y0 + 92)), f'{V:,.0f} V', font=font(FB, 64), fill=col + (int(255 * a),), anchor='lm')
    bx0, bx1, by = x0 + 26, x1 - 26, y0 + 150
    d.rounded_rectangle(B(bx0, by - 9, bx1, by + 9), s(9), fill=(40, 46, 66, int(255 * a)))
    d.rounded_rectangle(B(bx0, by - 9, bx0 + (bx1 - bx0) * max(0.03, u), by + 9), s(9), fill=col + (int(255 * a),))
    xs = bx0 + (bx1 - bx0) * clamp(math.log10(3000) / math.log10(25000))
    d.line(B(xs, by - 16, xs, by + 16), fill=(255, 255, 255, int(160 * a)), width=si(2))
    d.text((s(xs), s(by + 28)), 'you feel it', font=font(FS, 20), fill=(170, 180, 205, int(220 * a)), anchor='mm')

def hud(c, ns, rate, show):
    if not show: return
    d = ImageDraw.Draw(c, 'RGBA')
    slow = rate < 0.5
    fac = 1 / max(rate, 1e-12); mag = 10 ** max(0, int(math.log10(fac)) - 1); fac = round(fac / mag) * mag
    label = 'REAL TIME' if not slow else f'SLOW MOTION  1/{fac:,.0f}×'
    f = font(FB, 30); tw = f.getlength(label) / S
    d.rounded_rectangle(B(540 - tw / 2 - 30, 118, 540 + tw / 2 + 30, 172), s(27), fill=(12, 16, 30, 235))
    if slow: d.ellipse(B(540 - tw / 2 - 14, 139, 540 - tw / 2 - 2, 151), fill=(255, 80, 70))
    d.text((s(540 + (8 if slow else 0)), s(145)), label, font=f, fill=(120, 200, 255) if slow else WHITE, anchor='mm')
    if -100 < ns < 400:
        d.rounded_rectangle(B(760, 1240, 1055, 1300), s(30), fill=(12, 16, 30, 220))
        d.text((s(908), s(1270)), f't = {ns:+.0f} ns', font=font(FB, 30), fill=WHITE, anchor='mm')

TITLE = 'Why does your car *shock* you?'
def world(i, t, dur, show_charges=1.0, fl=1.0, expr=None, spark_vis=True, hud_on=False, meter_a=1.0, meter_label='your body'):
    g = G(i, t); set_cam(g)
    P, V, pname = pose_at(g)
    ns, rate = spark_ns(g)
    K = keys()
    if g > K['gsp'] + 0.9 and g < G(7, 0): V = 40.0          # discharged by the spark
    if abs(g - K['gsh']) < 1.2 and g > K['gsh']: V = 40.0       # (hook preview zap)
    c = Image.new('RGB', (s(W), s(H)), (10, 14, 26)); d = ImageDraw.Draw(c, 'RGBA')
    sky_and_ground(d, t)
    car(d)
    if show_charges > 0.01:
        for k, (x, y) in enumerate(SEAT_PTS): minus(d, x, y, show_charges)
    if expr is None: expr = 'ouch' if pname == 'recoil' else ('smile' if pname in ('door_touch', 'stand_grab') else 'neutral')
    outside = P['ankL'][1] < 20
    person(d, P, expr, t, glow=clamp((V - 2000) / 8000) * show_charges)
    breath(d, P, t, 1.0 if outside else 0.0)
    if show_charges > 0.01:
        field_lines(d, P, V, t, show_charges * fl)
        n_plus = 12 if V > 100 else max(0, int(12 * V / 100))
        for k, (x, y) in enumerate(body_points(P, 12)[:n_plus]): plus(d, x, y, show_charges)
    if spark_vis:
        draw_spark(c, d, ns)
    snow(d, t, 70 if CAM['ppc'] < 10 else 0)
    d = ImageDraw.Draw(c, 'RGBA')
    title(d, TITLE, t, -1)
    hud(c, ns, rate, hud_on)
    if meter_a > 0.01 and CAM['ppc'] < 30: meter(c, V, meter_a, meter_label)
    return c, d, P, V, ns

# ---------------------------------------------------------------- scenes
def f_hook(t, dur):
    c, d, P, V, ns = world(0, t, dur, show_charges=0.0, meter_a=0.0)
    tsh = wt(0, 'shock'); tw = wt(0, 'winter')
    a = 1 - prog(t, tsh - 0.03, tsh + 0.25)
    if t > tsh - 0.03: zap_small(c, d, a)
    flash(t, tsh - 0.03, 0.25, 0.35, (200, 210, 255)); shake(t, tsh, 14, 0.4); punch(t, tsh - 0.03, 0.05)
    stamp(c, 'ZAP!', 860, 520, (150, 180, 255), ease(prog(t, tsh, tsh + 0.12)) * (1 - ease(prog(t, tsh + 1.0, tsh + 1.3))), ang=-8, size=90)
    pill(d, 230, 300, 'outside: −3 °C, air 20 % humid', (40, 80, 150), ease(prog(t, tw - 0.15, tw + 0.1)), 26)
    return c

def f_you(t, dur):
    rw = 0.6
    c, d, P, V, ns = world(1, t, dur, show_charges=0.0, meter_a=0.0)
    if t < rw:
        dd = ImageDraw.Draw(c, 'RGBA'); dd.rounded_rectangle(B(420, 118, 660, 172), s(27), fill=(12, 16, 30, 235))
        dd.text((s(540), s(145)), '◀◀ REWIND', font=font(FB, 30), fill=YELLOW, anchor='mm')
    ty = wt(1, 'you')
    stamp(c, 'NOT THE CAR', 790, 520, WHITE, ease(prog(t, wt(0, 'car') - 0.08, wt(0, 'car') + 0.1)) * (1 - ease(prog(t, ty - 0.2, ty))), ang=-6, size=62)
    # spotlight on the person
    a = ease(prog(t, ty - 0.1, ty + 0.25))
    if a > 0.01:
        X, Y = W2S(*P['neck']); lay = Image.new('RGBA', c.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rectangle([0, s(VY0), s(W), s(VY1)], fill=(0, 0, 0, int(150 * a)))
        R = 260; ld.ellipse(B(X - R * 0.8, Y - R * 0.9, X + R * 0.8, Y + R * 1.3), fill=(0, 0, 0, 0))
        over(c, lay.filter(ImageFilter.GaussianBlur(s(30))))
        stamp(c, 'YOU', 540, 300, YELLOW, ease(prog(t, ty - 0.05, ty + 0.12)), ang=-6, size=96)
    return c

def f_rub(t, dur):
    te = wt(0, 'electrons'); tc = wt(0, 'clothes')
    show = ease(prog(t, te - 0.4, te + 0.3))
    c, d, P, V, ns = world(2, t, dur, show_charges=show, fl=0.0, meter_a=0.0)
    # electrons hopping from the trousers onto the seat
    if te - 0.5 < t:
        for k in range(14):
            u = ((t - te + 0.5) * 1.3 + k / 14) % 1
            x0, y0 = 34 + (k % 6) * 4, 63; x1, y1 = SEAT_PTS[k % 12]
            x = lerp(x0, x1, u) + 3 * math.sin(u * 9 + k); y = lerp(y0, y1, u) + 5 * math.sin(math.pi * u)
            minus(d, x, y, 0.9 * (1 - u * 0.3), 0.7)
    stamp(c, 'FRICTION', 820, 480, ORANGE, ease(prog(t, wt(0, 'Sliding') - 0.05, wt(0, 'Sliding') + 0.12)) * (1 - ease(prog(t, te - 0.3, te))), ang=-6, size=64)
    pill(d, 540, 1235, 'clothes lose electrons → you: +   seat: −', (60, 70, 110), ease(prog(t, tc - 0.2, tc + 0.1)), 26)
    return c

def f_sit(t, dur):
    c, d, P, V, ns = world(3, t, dur, meter_a=ease(prog(t, 0.1, 0.5)))
    tn = wt(1, 'Nothing')
    stamp(c, 'CLOSE = LOW VOLTAGE', 540, 1180, (110, 225, 120), ease(prog(t, tn - 0.05, tn + 0.12)), ang=-4, size=52)
    return c

def f_stand(t, dur):
    c, d, P, V, ns = world(4, t, dur)
    tp = wt(1, 'pull'); t10 = wt(1, '10,000')
    a = ease(prog(t, tp - 0.15, tp + 0.15))
    pill(d, 300, 300, 'same charge, less capacitance', (60, 70, 110), a, 26)
    pill(d, 300, 360, 'V = Q / C  →  V soars', (150, 60, 40), a, 28)
    shake(t, t10, 8); punch(t, t10 - 0.03, 0.03)
    return c

def f_spark(t, dur):
    c, d, P, V, ns = world(5, t, dur, hud_on=True)
    g = G(5, t); gsp = keys()['gsp']; tsp = gsp - G(5, 0)
    tr = wt(0, 'reaches')
    if t > tsp - 0.1:
        pill(d, 300, 1180, 'gap ≈ 3 mm  ·  10,000 V', (60, 70, 110), ease(prog(t, tsp - 0.1, tsp + 0.2)), 28)
    shake(t, tsp + 0.1, 12, 0.6); flash(t, tsp + 0.08, 0.4, 0.45, (200, 210, 255))
    stamp(c, 'WHOLE SPARK < 1 µs', 540, 430, (190, 200, 255), ease(prog(t, tsp + 0.9, tsp + 1.05)) * (1 - ease(prog(t, dur - 0.5, dur - 0.2))), ang=-4, size=54)
    return c

def f_dry(t, dur):
    c, d, P, V, ns = world(6, t, dur, meter_a=0.0)
    td = wt(0, 'dry'); tn = wt(0, 'nowhere')
    a = ease(prog(t, td - 0.15, td + 0.2))
    # two insets: humid summer air vs dry winter air
    for k, (y0, lab, hum, col) in enumerate(((215, 'summer · 60 %', 26, (110, 225, 120)), (500, 'winter · 20 %', 5, (255, 120, 90)))):
        if a <= 0.01: continue
        x0 = 30
        d.rounded_rectangle(B(x0, y0, x0 + 450, y0 + 260), s(26), fill=(12, 16, 30, int(232 * a)), outline=col + (int(255 * a),), width=si(3))
        d.text((s(x0 + 225), s(y0 + 32)), lab, font=font(FB, 30), fill=col + (int(255 * a),), anchor='mm')
        rng = random.Random(5 + k)
        for j in range(hum):   # water molecules carrying charge away
            px = x0 + 30 + rng.random() * 390 + 14 * math.sin(t * 1.5 + j); py = y0 + 70 + ((rng.random() + t * 0.12 * (1 + j % 3)) % 1) * 170
            dd_ = ImageDraw.Draw(c, 'RGBA')
            dd_.ellipse(B(px - 8, py - 8, px + 8, py + 8), fill=(120, 180, 255, int(220 * a)))
            dd_.ellipse(B(px - 15, py + 3, px - 7, py + 11), fill=(240, 240, 250, int(220 * a))); dd_.ellipse(B(px + 7, py + 3, px + 15, py + 11), fill=(240, 240, 250, int(220 * a)))
            if j % 3 == 0:
                dd_.ellipse(B(px + 5, py - 15, px + 15, py - 5), fill=(235, 70, 60, int(230 * a)))
        if k == 1:
            for j in range(6):
                px = x0 + 80 + j * 55; py = y0 + 200 + 6 * math.sin(t * 3 + j)
                dd_ = ImageDraw.Draw(c, 'RGBA'); dd_.ellipse(B(px - 12, py - 12, px + 12, py + 12), fill=(235, 70, 60, int(230 * a)))
            d.text((s(x0 + 225), s(y0 + 236)), 'charge stays on you', font=font(FS, 24), fill=(255, 200, 190, int(255 * a)), anchor='mm')
        else:
            d.text((s(x0 + 225), s(y0 + 236)), 'charge leaks away', font=font(FS, 24), fill=(200, 255, 200, int(255 * a)), anchor='mm')
    return c

def f_fix(t, dur):
    rw = 0.55
    tg = wt(0, 'grab'); th = wt(0, 'hold'); tdr = wt(1, 'drains'); tns = wt(1, 'No')
    c, d, P, V, ns = world(7, t, dur, show_charges=1.0, meter_label='your body')
    if t < rw:
        dd = ImageDraw.Draw(c, 'RGBA'); dd.rounded_rectangle(B(420, 118, 660, 172), s(27), fill=(12, 16, 30, 235))
        dd.text((s(540), s(145)), '◀◀ REWIND', font=font(FB, 30), fill=YELLOW, anchor='mm')
    # charge flowing calmly through the hand into the car body
    if t > tg + 0.3:
        hx, hy = P['hdR']; ex, ey = P['elR']; sx, sy = P['shR']
        path = [(sx, sy), (ex, ey), (hx, hy), (DOOR_X - 2, 70), (DOOR_X - 2, 30), (95, 12)]
        for k in range(16):
            u = ((t - tg) * 0.6 + k / 16) % 1
            seg_i = min(len(path) - 2, int(u * (len(path) - 1))); v = u * (len(path) - 1) - seg_i
            x = lerp(path[seg_i][0], path[seg_i + 1][0], v); y = lerp(path[seg_i][1], path[seg_i + 1][1], v)
            plus(d, x, y, 0.85, 0.6)
    pill(d, 300, 300, 'hand on metal → no gap → no spark', (40, 120, 80), ease(prog(t, th - 0.15, th + 0.15)), 26)
    stamp(c, 'NO SPARK ✓', 540, 1150, (110, 225, 120), ease(prog(t, tns - 0.05, tns + 0.12)), ang=-5, size=86)
    return c

SCRIPT = [
    (f_hook, [("Why does your car shock you every time you get out in winter?", "Why does your car *shock* you every time you get out in *winter?*")]),
    (f_you, [("It's not the car.", "It's not the *car.*"), ("It's you.", "It's *you.*")]),
    (f_rub, [("Sliding over the seat rips electrons off your clothes.", "Sliding over the seat rips *electrons* off your clothes.")]),
    (f_sit, [("While you sit, the charges stay close together.", "While you sit, the charges stay *close* together."), ("Nothing happens.", "*Nothing* happens.")]),
    (f_stand, [("Now you stand up.", "Now you *stand up.*"), ("You pull the charges apart, and your body jumps to ten thousand volts.", "You *pull* the charges *apart,* and your body jumps to *10,000~volts.*")]),
    (f_spark, [("Your hand reaches for the door… and the spark jumps.", "Your hand reaches for the door… and the *spark* jumps.")]),
    (f_dry, [("Winter air is dry, so the charge has nowhere to leak away.", "Winter air is *dry,* so the charge has *nowhere* to leak away.")]),
    (f_fix, [("Here's the fix: grab the metal door frame before you stand up, and hold on.", "Here's the fix: *grab* the metal door frame before you stand up, and *hold* on."),
             ("Your charge drains away slowly. No spark.", "Your charge *drains* away slowly. *No spark.*")]),
]
