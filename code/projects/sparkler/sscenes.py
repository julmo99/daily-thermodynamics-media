import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.55, 0.5, 1.24
import cv2
# ====================================================================== Why don't sparkler sparks burn you? (temperature vs heat)
SCENE_EXTRA = {'f_hook': 0.2, 'f_drop': 0.5, 'f_salt': 0.6, 'f_heat': 0.3, 'f_tea': 0.6, 'f_cool': 0.8, 'f_wire': 0.6, 'f_bucket': 1.2}
VX0, VY0, VX1, VY1 = 0, 190, 1080, 1330
VCY = (VY0 + VY1) / 2
CAM = {'wx': 4.0, 'wy': 16.0, 'ppc': 20.0}
def W2S(x, y): return (540 + (x - CAM['wx']) * CAM['ppc'], VCY - (y - CAM['wy']) * CAM['ppc'])
def P2(x, y):
    X, Y = W2S(x, y); return (s(X), s(Y))
def poly(d, pts, fill, outline=None, width=0):
    d.polygon([P2(x, y) for x, y in pts], fill=fill, outline=outline, width=si(width) if width else 0)
def circ(d, x, y, r, fill, outline=None, width=0):
    X, Y = W2S(x, y); R = r * CAM['ppc']
    d.ellipse(B(X - R, Y - R, X + R, Y + R), fill=fill, outline=outline, width=si(width) if width else 0)
def limb(d, a, b, wa, wb, col):
    ax, ay = a; bx, by = b; vx, vy = bx - ax, by - ay; n = math.hypot(vx, vy) + 1e-9; nx, ny = -vy / n, vx / n
    poly(d, [(ax + nx * wa / 2, ay + ny * wa / 2), (bx + nx * wb / 2, by + ny * wb / 2), (bx - nx * wb / 2, by - ny * wb / 2), (ax - nx * wa / 2, ay - ny * wa / 2)], col)
    circ(d, ax, ay, wa / 2, col); circ(d, bx, by, wb / 2, col)

def G(i, t): return sum(TIM[j][0] for j in range(i)) + t
def wt_in(i, k, word, end=False):
    old = CUR[0]; CUR[0] = i
    try: return wt(k, word, end)
    finally: CUR[0] = old

# ---------------------------------------------------------------- sparkler geometry (world cm)
BASE = (-6.0, 4.0); TIP = (5.0, 31.0)
GEO = {'rot': 0.0, 'dx': 0.0, 'dy': 0.0}
def wire_pt(u):
    vx, vy = (TIP[0] - BASE[0]) * u, (TIP[1] - BASE[1]) * u
    a = math.radians(GEO['rot']); ca, sa = math.cos(a), math.sin(a)
    return (BASE[0] + vx * ca - vy * sa + GEO['dx'], BASE[1] + vx * sa + vy * ca + GEO['dy'])
COAT0 = 0.32
SPARK_T = [(0.0, (60, 20, 10)), (0.25, (190, 50, 10)), (0.5, (255, 120, 30)), (0.75, (255, 200, 90)), (1.0, (255, 250, 230))]
SLUT = lerp_lut(SPARK_T).astype(np.float32)

# ---------------------------------------------------------------- story time + camera
_K = {}
def keys():
    if not _K:
        g = [G(i, 0) for i in range(9)]
        gh = G(0, wt_in(0, 1, 'hand')); giron = G(1, wt_in(1, 0, 'iron')); ggl = G(1, wt_in(1, 1, 'glass'))
        gfl = G(5, wt_in(5, 0, 'flight')); gsec = G(5, wt_in(5, 0, 'second', True))
        _K['tau'] = [(0.0, 0.0), (g[1], g[1]), (g[1] + 0.6, g[1] + 0.12), (g[2], g[1] + 0.2), (g[5], g[1] + 0.2 + (g[5] - g[2]) * 0.25),
                     (g[5] + 0.4, g[1] + 0.2 + (g[5] - g[2]) * 0.25 + 0.05), (g[6] - 0.1, g[1] + 0.2 + (g[5] - g[2]) * 0.25 + 0.42), (g[6], g[1] + 0.2 + (g[5] - g[2]) * 0.25 + 0.5),
                     (g[8] + 20, g[1] + 0.2 + (g[5] - g[2]) * 0.25 + 0.5 + (g[8] + 20 - g[6]))]
        _K['cam'] = [(0.0, 9, 22, 26), (gh - 0.3, 9, 20, 24), (gh + 0.6, 8, 14, 17), (g[1] - 0.05, 8, 16, 19), (g[1] + 0.6, 4.5, 27, 34),
                     (g[2] + 0.3, 5, 25, 24), (g[3], 5, 20, 19), (g[5] - 0.2, 6, 18, 18), (g[5] + 0.5, 8, 16, 22), (g[6] - 0.1, 10, 10, 20),
                     (g[6] + 0.6, 0, 16, 32), (g[7] - 0.1, 0, 15, 30), (g[7] + 0.7, -2, 2, 13), (g[8] + 3, -2, 0, 12)]
        _K['g'] = g; _K['gfl'] = gfl; _K['gsec'] = gsec
    return _K
_SP = {}
def _spl():
    if not _SP:
        from scipy.interpolate import PchipInterpolator
        K = keys(); tk = K['tau']; ck = K['cam']
        _SP['tau'] = PchipInterpolator([k[0] for k in tk], [k[1] for k in tk])
        gs = [k[0] for k in ck]
        _SP['cx'] = PchipInterpolator(gs, [k[1] for k in ck]); _SP['cy'] = PchipInterpolator(gs, [k[2] for k in ck])
        _SP['cz'] = PchipInterpolator(gs, [math.log(k[3]) for k in ck]); _SP['gr'] = (gs[0], gs[-1])
    return _SP
def tau_of(g):
    S_ = _spl(); return float(S_['tau'](g)), float(S_['tau'].derivative()(g))
def set_cam(g):
    S_ = _spl(); gg = clamp(g, *S_['gr']); ppc = math.exp(float(S_['cz'](gg)))
    CAM['wx'] = float(S_['cx'](gg)) + (5 * math.sin(g * 0.9) + 2.5 * math.sin(g * 2.3 + 1)) / ppc
    CAM['wy'] = float(S_['cy'](gg)) + (4 * math.sin(g * 0.7 + 2) + 2 * math.sin(g * 1.9)) / ppc
    CAM['ppc'] = ppc * (1 + 0.012 * math.sin(g * 0.5))

# ---------------------------------------------------------------- spark particle field (analytic, deterministic)
RATE = 650.0; KD = 3.5; GR = -981.0
def _h(j, k): return np.mod(np.sin(j * (12.9898 + 7.13 * k) + k * 78.233) * 43758.5453, 1.0)
def _traj(x0, y0, vx, vy, t):
    e = np.exp(-KD * t)
    x = x0 + vx / KD * (1 - e)
    vt = GR / KD
    y = y0 + (vy - vt) / KD * (1 - e) + vt * t
    vxt = vx * e; vyt = (vy - GR / KD) * e + GR / KD
    return x, y, vxt, vyt
def sparks(tau, front, rate_scale=1.0):
    """returns arrays x, y, vx, vy, temp(0..1), size for all live sparks incl. burst children"""
    j1 = int(math.floor(tau * RATE)); j0 = int(math.floor((tau - 1.0) * RATE))
    j = np.arange(j0, j1 + 1, dtype=np.float64)
    tb = j / RATE; age = tau - tb
    life = 0.35 + 0.6 * _h(j, 1)
    ang = _h(j, 2) * 2 * math.pi; sp = 120 + 380 * _h(j, 3) ** 0.7
    vx = sp * np.cos(ang); vy = sp * np.sin(ang) + 60
    fx, fy = front
    ok = (age >= 0) & (age < life)
    x, y, vxt, vyt = _traj(fx, fy, vx, vy, age)
    temp = np.clip(1 - age / life, 0, 1) ** 0.8
    size = 0.06 + 0.08 * _h(j, 4)
    X = [x[ok]]; Y = [y[ok]]; VX = [vxt[ok]]; VY = [vyt[ok]]; TT = [temp[ok]]; SZ = [size[ok]]
    # star bursts: ~45 % of sparks explode into 4-7 fragments (iron micro-explosions)
    burst = _h(j, 5) < 0.45; t_b = life * (0.35 + 0.4 * _h(j, 6))
    bm = burst & (age >= t_b) & (age < t_b + 0.22)
    if bm.any():
        jb = j[bm]; xb, yb, vxb, vyb = _traj(fx, fy, vx[bm], vy[bm], t_b[bm])
        ab = age[bm] - t_b[bm]
        for k in range(6):
            a2 = _h(jb, 10 + k) * 2 * math.pi; s2 = 90 + 160 * _h(jb, 20 + k)
            cx_, cy_, cvx, cvy = _traj(xb, yb, vxb * 0.3 + s2 * np.cos(a2), vyb * 0.3 + s2 * np.sin(a2), ab)
            X.append(cx_); Y.append(cy_); VX.append(cvx); VY.append(cvy); TT.append(np.clip(1 - ab / 0.22, 0, 1)); SZ.append(np.full(len(jb), 0.04))
    return (np.concatenate(X), np.concatenate(Y), np.concatenate(VX), np.concatenate(VY), np.concatenate(TT), np.concatenate(SZ))

def draw_sparks(L, tau, rate, front, a=1.0):
    """L: float32 light layer at content resolution (1080 x 1920)"""
    x, y, vx, vy, T, sz = sparks(tau, front)
    if len(x) == 0: return
    exp_t = clamp(rate / 30.0, 0.0004, 1 / 30)                       # exposure in story time
    ppc = CAM['ppc']
    X = 540 + (x - CAM['wx']) * ppc; Y = VCY - (y - CAM['wy']) * ppc
    X0 = X - vx * exp_t * ppc; Y0 = Y + vy * exp_t * ppc
    cols = SLUT[(np.clip(T, 0, 1) * 255).astype(int)] * a
    th = np.clip(sz * ppc * 0.9, 1, 14)
    for k in np.argsort(T):
        if not (-60 < X[k] < 1140 and VY0 - 60 < Y[k] < VY1 + 60): continue
        c_ = tuple(float(v) for v in cols[k] * (0.55 + 0.45 * T[k]))
        cv2.line(L, (int(X0[k] * 4), int(Y0[k] * 4)), (int(X[k] * 4), int(Y[k] * 4)), c_, int(max(1, th[k])), cv2.LINE_AA, 2)

def add_light(c, L, g1=4, g2=16, k1=2.4, k2=1.6):
    sm = cv2.resize(L, (L.shape[1] // 4, L.shape[0] // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.resize(cv2.GaussianBlur(sm, (0, 0), g1), (L.shape[1], L.shape[0]), interpolation=cv2.INTER_CUBIC)
    b2 = cv2.resize(cv2.GaussianBlur(sm, (0, 0), g2), (L.shape[1], L.shape[0]), interpolation=cv2.INTER_CUBIC)
    light = np.clip(L + b1 * k1 + b2 * k2, 0, 255)
    big = cv2.resize(light, (c.size[0], c.size[1]), interpolation=cv2.INTER_LINEAR)
    base = np.asarray(c).astype(np.float32)
    out = 255 - (255 - base) * (255 - big) / 255
    c.paste(Image.fromarray(out.astype(np.uint8), 'RGB'))

# ---------------------------------------------------------------- scenery: hands, sparkler, background
SKIN = (226, 178, 146); SKIN_D = (196, 146, 116); SLEEVE = (40, 60, 110)
def bg(d, glow):
    d.rectangle(B(VX0, VY0, VX1, VY1), fill=lerpc((8, 10, 22), (40, 24, 18), glow))
    for j in range(40):   # distant bokeh lights (christmas market)
        rr = random.Random(j * 13)
        X = rr.uniform(0, 1080); Y = rr.uniform(VY0 + 40, VY0 + 600); r_ = rr.uniform(10, 34)
        col = rr.choice([(255, 190, 90), (255, 120, 80), (120, 180, 255), (255, 230, 160)])
        d.ellipse(B(X - r_, Y - r_, X + r_, Y + r_), fill=col + (int(rr.uniform(14, 34)),))

def fist(d):
    bx, by = BASE[0] + GEO['dx'], BASE[1] + GEO['dy']
    limb(d, (bx - 9, by - 26), (bx - 1, by - 6), 9, 8, SLEEVE)
    circ(d, bx, by - 2, 4.2, SKIN)
    for k in range(4):
        circ(d, bx + 2.6, by - 4.6 + k * 1.9, 1.2, SKIN_D)
        circ(d, bx + 2.2, by - 4.6 + k * 1.9, 1.15, SKIN)
    limb(d, (bx - 2.6, by + 0.2), (bx + 0.6, by + 2.0), 1.6, 1.4, SKIN)    # thumb over the wire

def open_hand(d, x, y, a=1.0):
    if a <= 0.01: return
    limb(d, (x - 4, y - 30), (x, y - 6), 9, 8, (110, 60, 50))
    pts = [(x + 5.0 * math.cos(2 * math.pi * k / 24), y + 3.4 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
    poly(d, pts, SKIN)
    for k in range(4):
        o = -3.6 + k * 2.4
        limb(d, (x + o, y + 2.2), (x + o * 1.15, y + 7.0 - abs(k - 1.5) * 0.8), 1.6, 1.35, SKIN)
    limb(d, (x - 4.4, y + 0.5), (x - 7.2, y + 3.2), 1.8, 1.5, SKIN)
    X0, Y0 = W2S(x - 3, y - 0.5); X1, Y1 = W2S(x + 3, y + 0.8)
    d.line(B(X0, Y0, X1, Y1), fill=SKIN_D, width=si(max(1, 0.25 * CAM['ppc'])))

def wire_temp(u, front_u, burnt_t):
    """temperature (C) along the wire: hot behind the burning front, cooling with time"""
    if u < front_u: return 25.0
    dist = (u - front_u) * 27
    return 25 + (950 * math.exp(-dist / 12.0)) * math.exp(-burnt_t / 25.0)

def draw_sparkler(d, L, front_u, glow_front=1.0, burnt_t=0.0):
    # coating (unburnt part below the front... burning front travels from tip toward the handle)
    n = 60
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        a_ = wire_pt(u0); b_ = wire_pt(u1)
        if u1 <= COAT0: col, w = (120, 124, 132), 0.22
        elif u0 < front_u: col, w = (88, 82, 76), 0.8
        else:
            T = wire_temp((u0 + u1) / 2, front_u, burnt_t)
            hot = clamp((T - 450) / 700)
            col = lerpc((70, 66, 64), (255, 90, 30), hot); w = 0.3 + 0.05 * math.sin(k * 3.1)
            if hot > 0.02:   # red glow into the light layer
                X0, Y0 = W2S(*a_); X1, Y1 = W2S(*b_)
                cv2.line(L, (int(X0 * 4), int(Y0 * 4)), (int(X1 * 4), int(Y1 * 4)), (255 * hot, 70 * hot, 20 * hot), max(1, int(0.5 * CAM['ppc'])), cv2.LINE_AA, 2)
        limb(d, a_, b_, w, w, col)
        if u0 >= front_u and burnt_t < 0.5 and k % 2 == 0:   # crusty ash
            circ(d, a_[0] + 0.15 * math.sin(k), a_[1], 0.28, (60, 56, 54))
    if glow_front > 0.01:
        fx, fy = wire_pt(front_u); X, Y = W2S(fx, fy)
        r = max(4, 1.1 * CAM['ppc'])
        cv2.circle(L, (int(X * 4), int(Y * 4)), int(r * 4), (255 * glow_front, 245 * glow_front, 220 * glow_front), -1, cv2.LINE_AA, 2)
        cv2.circle(L, (int(X * 4), int(Y * 4)), int(r * 2.2 * 4), (255 * glow_front, 170 * glow_front, 60 * glow_front), -1, cv2.LINE_AA, 2)

def front_u(tau, final=False): return 0.74 - 0.004 * tau

# ---------------------------------------------------------------- overlays
def card(d, x0, y0, x1, y1, a=1.0, outline=None):
    d.rounded_rectangle(B(x0, y0, x1, y1), s(26), fill=(12, 16, 30, int(235 * a)), outline=(outline + (int(255 * a),)) if outline else None, width=si(3))

def hud(c, rate, show=True):
    if not show: return
    d = ImageDraw.Draw(c, 'RGBA'); slow = rate < 0.5
    fac = 1 / max(rate, 1e-9); fac = round(fac)
    label = 'REAL TIME' if not slow else f'SLOW MOTION  1/{fac}×'
    f = font(FB, 30); tw = f.getlength(label) / S
    d.rounded_rectangle(B(540 - tw / 2 - 30, 118, 540 + tw / 2 + 30, 172), s(27), fill=(12, 16, 30, 235))
    if slow: d.ellipse(B(540 - tw / 2 - 14, 139, 540 - tw / 2 - 2, 151), fill=(255, 80, 70))
    d.text((s(540 + (8 if slow else 0)), s(145)), label, font=f, fill=(120, 200, 255) if slow else WHITE, anchor='mm')

def lens(c, cx, cy, R, a, draw_fn, t):
    """magnifier: circular macro view with rim + zoom label"""
    if a <= 0.01: return
    lay = Image.new('RGB', (s(2 * R), s(2 * R)), (6, 8, 18)); ld = ImageDraw.Draw(lay, 'RGBA')
    draw_fn(lay, ld, R, t)
    mask = Image.new('L', lay.size, 0); ImageDraw.Draw(mask).ellipse([0, 0, lay.size[0] - 1, lay.size[1] - 1], fill=int(255 * a))
    sc = 0.6 + 0.4 * ease(a)
    if sc < 0.999:
        lay = lay.resize((int(lay.size[0] * sc), int(lay.size[1] * sc)), Image.BICUBIC); mask = mask.resize(lay.size, Image.BICUBIC)
    c.paste(lay, (int(s(cx) - lay.size[0] / 2), int(s(cy) - lay.size[1] / 2)), mask)
    d = ImageDraw.Draw(c, 'RGBA'); RR = R * sc
    d.ellipse(B(cx - RR, cy - RR, cx + RR, cy + RR), outline=(220, 225, 240, int(255 * a)), width=si(8))
    d.ellipse(B(cx - RR - 6, cy - RR - 6, cx + RR + 6, cy + RR + 6), outline=(60, 66, 84, int(255 * a)), width=si(4))

def spark_ball(lay, ld, R, t, rad=80, cx=None, cy=None, burst=0.0):
    """macro spark: molten iron droplet with oxide skin, flickering surface, corona"""
    W_ = lay.size[0] / S; cx = W_ / 2 if cx is None else cx; cy = W_ / 2 if cy is None else cy
    L = np.zeros((lay.size[1] // 2, lay.size[0] // 2, 3), np.float32)
    for k in range(3):
        rr = rad * (1.9 - 0.4 * k)
        cv2.circle(L, (int(cx), int(cy)), int(rr), (255 * 0.25 * (k + 1), 140 * 0.25 * (k + 1), 40 * 0.25 * (k + 1)), -1, cv2.LINE_AA)
    cv2.circle(L, (int(cx), int(cy)), int(rad), (255, 235, 190), -1, cv2.LINE_AA)
    for k in range(14):   # convection cells on the surface
        a_ = k * 2.4 + t * (1.5 + 0.2 * k); r_ = rad * (0.25 + 0.6 * ((k * 0.37) % 1))
        px, py = cx + r_ * math.cos(a_), cy + r_ * math.sin(a_) * 0.9
        cv2.circle(L, (int(px), int(py)), int(rad * 0.16), (255, 255, 245), -1, cv2.LINE_AA)
    if burst > 0:
        for k in range(9):
            a_ = k * 0.7 + 0.3; dist = rad * (1 + 3.2 * burst)
            px, py = cx + dist * math.cos(a_), cy + dist * math.sin(a_)
            cv2.line(L, (int(cx + rad * 0.8 * math.cos(a_)), int(cy + rad * 0.8 * math.sin(a_))), (int(px), int(py)), (255, 210, 120), max(2, int(rad * 0.12 * (1 - burst))), cv2.LINE_AA)
            cv2.circle(L, (int(px), int(py)), max(2, int(rad * 0.14 * (1 - 0.5 * burst))), (255, 240, 200), -1, cv2.LINE_AA)
    sm = cv2.GaussianBlur(L, (0, 0), 10)
    light = np.clip(L + sm * 1.6, 0, 255)
    big = cv2.resize(light, lay.size, interpolation=cv2.INTER_LINEAR)
    base = np.asarray(lay).astype(np.float32)
    out = 255 - (255 - base) * (255 - big) / 255
    lay.paste(Image.fromarray(out.astype(np.uint8), 'RGB'))

def gauge_temp(d, x, y, a, fill, label, val, col=(255, 90, 60)):
    if a <= 0.01: return
    card(d, x - 150, y - 250, x + 150, y + 262, a)
    d.text((s(x), s(y - 215)), label, font=font(FB, 28), fill=(200, 205, 225, int(255 * a)), anchor='mm')
    d.rounded_rectangle(B(x - 26, y - 170, x + 26, y + 150), s(26), fill=(36, 40, 58, int(255 * a)))
    d.ellipse(B(x - 46, y + 120, x + 46, y + 212), fill=col + (int(255 * a),))
    h = 300 * fill
    d.rounded_rectangle(B(x - 16, y + 150 - h, x + 16, y + 160), s(16), fill=col + (int(255 * a),))
    d.text((s(x), s(y + 232)), val, font=font(FB, 34), fill=(255, 255, 255, int(255 * a)), anchor='mm')

def gauge_energy(d, x, y, a, fill, label, val, col=(255, 200, 80), w=300):
    if a <= 0.01: return
    card(d, x - w / 2, y - 250, x + w / 2, y + 250, a)
    d.text((s(x), s(y - 215)), label, font=font(FB, 28), fill=(200, 205, 225, int(255 * a)), anchor='mm')
    d.rounded_rectangle(B(x - 60, y - 170, x + 60, y + 150), s(16), fill=(36, 40, 58, int(255 * a)))
    h = max(2, 316 * fill)
    d.rounded_rectangle(B(x - 56, y + 148 - h, x + 56, y + 148), s(12), fill=col + (int(255 * a),))
    d.text((s(x), s(y + 200)), val, font=font(FB, 40), fill=col + (int(255 * a),), anchor='mm')

TITLE = "Why don't sparks *burn* you?"
def world(i, t, dur, burnt_t=None, open_a=1.0, hud_on=False, spark_a=1.0, dim=0.0, extra=None):
    g = G(i, t); set_cam(g); tau, rate = tau_of(g)
    c = Image.new('RGB', (s(W), s(H)), (8, 10, 22)); d = ImageDraw.Draw(c, 'RGBA')
    bg(d, 0.35 * spark_a)
    L = np.zeros((H, W, 3), np.float32)
    fu = front_u(tau) if burnt_t is None else COAT0
    fist(d)
    open_hand(d, 15.0, 2.0, open_a)
    draw_sparkler(d, L, fu, glow_front=spark_a, burnt_t=(burnt_t or 0.0))
    if spark_a > 0.01: draw_sparks(L, tau, rate, wire_pt(fu), spark_a)
    if extra: extra(d, L, tau, rate)
    add_light(c, L)
    d = ImageDraw.Draw(c, 'RGBA')
    if dim > 0.01: d.rectangle(B(VX0, VY0, VX1, VY1), fill=(6, 8, 18, int(200 * dim)))
    title(d, TITLE, t, -1)
    hud(c, rate, hud_on)
    return c, d, tau, rate

# ---------------------------------------------------------------- scenes
def f_hook(t, dur):
    c, d, tau, rate = world(0, t, dur)
    tk = wt(0, 'thousand'); th = wt(1, 'hand')
    pill(d, 820, 330, 'over 1,000 °C', (190, 70, 20), ease(prog(t, tk - 0.15, tk + 0.1)), 32)
    a = ease(prog(t, th - 0.15, th + 0.15))
    if a > 0.01:
        X, Y = W2S(15, 4); d.ellipse(B(X - 150, Y - 90, X + 150, Y + 90), outline=(255, 214, 60, int(255 * a)), width=si(5))
        stamp(c, '?', X + 170, Y - 120, YELLOW, a, ang=8, size=110)
    return c

def f_drop(t, dur):
    c, d, tau, rate = world(1, t, dur, hud_on=True, dim=0.35 * ease(prog(t, 0.2, 0.6)))
    ti = wt(0, 'iron'); tg = wt(1, 'glass'); a = ease(prog(t, 0.15, 0.6))
    lens(c, 540, 620, 300, a, lambda lay, ld, R, tt: spark_ball(lay, ld, R, tt, rad=90, burst=clamp((t - ti - 0.2) / 1.2) if t > ti + 0.2 else 0.0), t)
    d = ImageDraw.Draw(c, 'RGBA')
    if a > 0.01: d.text((s(540), s(965)), '× 300', font=font(FB, 30), fill=(220, 225, 240, int(255 * a)), anchor='mm')
    pill(d, 540, 1060, 'burning iron · 1,000–1,600 °C', (190, 70, 20), ease(prog(t, ti - 0.15, ti + 0.1)), 30)
    pill(d, 540, 1130, 'glass melts at ≈ 900 °C', (60, 70, 110), ease(prog(t, tg - 0.15, tg + 0.1)), 28)
    return c

def salt_view(lay, ld, R, t, a_salt):
    spark_ball(lay, ld, R, t, rad=46, cx=R * 0.62, cy=R * 1.0)
    if a_salt > 0.01:
        cx, cy, h = R * 1.38, R * 1.0, 62
        pts_top = [(cx - h, cy - h * 0.35), (cx, cy - h * 0.8), (cx + h, cy - h * 0.35), (cx, cy + h * 0.1)]
        ld.polygon([(s(x), s(y)) for x, y in pts_top], fill=(240, 244, 250, int(235 * a_salt)))
        ld.polygon([(s(x), s(y)) for x, y in [(cx - h, cy - h * 0.35), (cx, cy + h * 0.1), (cx, cy + h * 1.0), (cx - h, cy + h * 0.55)]], fill=(200, 208, 222, int(235 * a_salt)))
        ld.polygon([(s(x), s(y)) for x, y in [(cx + h, cy - h * 0.35), (cx, cy + h * 0.1), (cx, cy + h * 1.0), (cx + h, cy + h * 0.55)]], fill=(170, 178, 196, int(235 * a_salt)))
    ld.line([(s(R * 0.4), s(R * 1.6)), (s(R * 0.4 + 120), s(R * 1.6))], fill=(230, 235, 245), width=si(4))
    ld.text((s(R * 0.4 + 60), s(R * 1.6 + 26)), '0.1 mm', font=font(FS, 26), fill=(230, 235, 245), anchor='mm')

def f_salt(t, dur):
    c, d, tau, rate = world(2, t, dur, hud_on=True, dim=0.35)
    ts = wt(0, 'salt'); a_s = ease(prog(t, ts - 0.3, ts + 0.1))
    lens(c, 540, 620, 300, 1.0, lambda lay, ld, R, tt: salt_view(lay, ld, R, tt, a_s), t)
    d = ImageDraw.Draw(c, 'RGBA')
    d.text((s(540), s(965)), '× 300', font=font(FB, 30), fill=(220, 225, 240), anchor='mm')
    pill(d, 400, 1060, 'spark ≈ 0.03 mg', (190, 70, 20), 1.0, 30)
    pill(d, 700, 1060, 'salt grain ≈ 0.06 mg', (60, 70, 110), a_s, 30)
    return c

def f_heat(t, dur):
    c, d, tau, rate = world(3, t, dur, dim=0.65)
    tt = wt(0, 'temperature'); th = wt(1, 'Heat'); tn = wt(2, 'none')
    gauge_temp(d, 300, 720, ease(prog(t, tt - 0.2, tt + 0.1)), ease(prog(t, tt, tt + 0.6)) * 0.96, 'TEMPERATURE', '1,300 °C')
    gauge_energy(d, 760, 720, ease(prog(t, th - 0.2, th + 0.1)), 0.004, 'HEAT ENERGY', '0.02 J')
    stamp(c, 'ALMOST NONE', 760, 1040, YELLOW, ease(prog(t, tn - 0.05, tn + 0.12)), ang=-6, size=56)
    return c

def f_tea(t, dur):
    c, d, tau, rate = world(4, t, dur, dim=0.65)
    tt = wt(0, 'tea'); t5 = wt(0, '50,000')
    gauge_energy(d, 270, 720, 1.0, 0.004, '1 SPARK', '0.02 J')
    a = ease(prog(t, tt - 0.2, tt + 0.1))
    gauge_energy(d, 720, 720, a, ease(prog(t, tt, tt + 0.9)), '1 SIP OF TEA', '≈ 1,000 J', col=(255, 140, 70), w=420)
    if a > 0.01:   # little cup with steam
        X, Y = 720, 600
        d.rounded_rectangle(B(X - 46, Y - 20, X + 46, Y + 40), s(14), fill=(240, 236, 228, int(255 * a)))
        d.rectangle(B(X - 40, Y - 20, X + 40, Y - 10), fill=(150, 80, 40, int(255 * a)))
        d.arc(B(X + 34, Y - 8, X + 70, Y + 26), 270, 90, fill=(240, 236, 228, int(255 * a)), width=si(7))
        for k in range(3):
            u = (t * 0.7 + k / 3) % 1; xx = X - 20 + k * 20 + 6 * math.sin(t * 3 + k)
            d.arc(B(xx - 10, Y - 40 - 60 * u, xx + 10, Y - 20 - 60 * u), 200, 340, fill=(255, 255, 255, int(160 * a * (1 - u))), width=si(4))
    stamp(c, '× 50,000', 500, 1060, YELLOW, ease(prog(t, t5 - 0.05, t5 + 0.12)), ang=-6, size=80)
    return c

def hero(tau0, tau):
    """scripted spark: leaves the front at tau0 and lands on the palm 0.36 s later"""
    tl = 0.36; F = wire_pt(front_u(tau0)); P = (14.0, 3.6)
    vx = (P[0] - F[0]) / tl; vy = (P[1] - F[1] - 0.5 * GR * tl * tl) / tl
    u = tau - tau0
    if u < 0: return None
    uu = min(u, tl)
    return F[0] + vx * uu, F[1] + vy * uu + 0.5 * GR * uu * uu, vx, vy + GR * uu, clamp(uu / tl), u >= tl

def f_cool(t, dur):
    K = keys(); g = G(5, t); tau0 = tau_of(K['g'][5] + 0.4)[0]
    holder = {}
    def extra(d, L, tau, rate):
        h = hero(tau0, tau)
        holder['h'] = h
        if not h: return
        x, y, vx, vy, u, landed = h
        T = 1 - 0.85 * u
        col = SLUT[int(T * 255)] * (1.0 if not landed else 0.0)
        X, Y = W2S(x, y)
        if not landed:
            cv2.circle(L, (int(X * 4), int(Y * 4)), int(max(6, 0.25 * CAM['ppc']) * 4), tuple(float(v) for v in col), -1, cv2.LINE_AA, 2)
    c, d, tau, rate = world(5, t, dur, hud_on=True, spark_a=0.55, extra=extra)
    h = holder.get('h')
    if h:
        x, y, vx, vy, u, landed = h; X, Y = W2S(x, y)
        d.ellipse(B(X - 36, Y - 36, X + 36, Y + 36), outline=(255, 214, 60), width=si(4))
        Tc = 1300 - 1000 * u
        lab = f'{Tc:,.0f} °C' if not landed else 'tiny dot · no burn'
        d.rounded_rectangle(B(X + 46, Y - 30, X + 46 + font(FB, 30).getlength(lab) / S + 30, Y + 30), s(30), fill=(12, 16, 30, 230))
        d.text((s(X + 61), s(Y)), lab, font=font(FB, 30), fill=lerpc((255, 120, 60), (120, 200, 255), u), anchor='lm')
    pill(d, 540, 1220, 'tiny + huge surface → cools in milliseconds', (60, 70, 110), ease(prog(t, wt(0, 'second') - 0.2, wt(0, 'second') + 0.1)), 26)
    return c

def f_wire(t, dur):
    tw = wt(0, 'wire'); tr = wt(1, 'red'); tb = wt(1, 'burns')
    c, d, tau, rate = world(6, t, dur, burnt_t=0.0 + t * 0.3, open_a=1.0 - ease(prog(t, 0.0, 0.5)), spark_a=1 - ease(prog(t, 0.0, 0.4)))
    pill(d, 300, 330, 'red glow = over 500 °C', (190, 60, 30), ease(prog(t, tr - 0.15, tr + 0.1)), 30)
    stamp(c, "DON'T TOUCH", 700, 760, (255, 90, 60), ease(prog(t, tb - 0.05, tb + 0.12)), ang=-6, size=84)
    return c

def f_bucket(t, dur):
    tb = wt(0, 'bucket'); tw = wt(0, 'water')
    dip = easeio(prog(t, tb - 0.4, tb + 0.4))
    holder = {}
    def extra(d, L, tau, rate):
        # bucket in front, wire lowered into it
        bx, by = 2.0, -22.0
        poly(d, [(bx - 13, by + 14), (bx + 13, by + 14), (bx + 10, by - 6), (bx - 10, by - 6)], (150, 158, 172))
        poly(d, [(bx - 12.4, by + 11), (bx + 12.4, by + 11), (bx + 12, by + 9), (bx - 12, by + 9)], (70, 120, 190))
        X0, Y0 = W2S(bx - 13, by + 14); X1, Y1 = W2S(bx + 13, by + 14)
        d.arc(B(X0, Y0 - 0.5 * (X1 - X0), X1, Y0 + 0.1 * (X1 - X0)), 180, 360, fill=(120, 126, 140), width=si(max(2, 0.4 * CAM['ppc'])))
        if t > tb + 0.3:   # steam burst + bubbles
            u = t - tb - 0.3
            for k in range(10):
                ph = (u * 0.8 + k / 10) % 1
                circ(d, bx - 6 + k * 1.3 + 2 * math.sin(k + u * 3), by + 12 + 14 * ph, 1.2 + 3.5 * ph, (235, 240, 250, int(120 * (1 - ph) * math.exp(-u / 2.5))))
    u = easeio(prog(t, 0.0, 1.1)); GEO['rot'] = 160 * u; GEO['dx'] = 27.5 * u; GEO['dy'] = 3.6 * u - 5.0 * dip
    try:
        c, d, tau, rate = world(7, t, dur, burnt_t=3.0 + t * 0.3 + 60 * clamp(t - tb - 0.3, 0, 1), open_a=0.0, spark_a=0.0, extra=extra)
    finally:
        GEO.update(rot=0.0, dx=0.0, dy=0.0)
    stamp(c, 'BUCKET OF WATER ✓', 540, 520, (110, 225, 120), ease(prog(t, tw - 0.05, tw + 0.12)), ang=-5, size=66)
    return c

SCRIPT = [
    (f_hook, [("A sparkler burns at over a thousand degrees.", "A sparkler burns at over a *thousand degrees.*"), ("So why don't the sparks burn your hand?", "So why don't the sparks *burn* your hand?")]),
    (f_drop, [("Each spark is a tiny drop of burning iron.", "Each spark is a tiny drop of *burning iron.*"), ("Hotter than molten glass.", "Hotter than *molten glass.*")]),
    (f_salt, [("But it's lighter than a grain of salt.", "But it's lighter than a *grain of salt.*")]),
    (f_heat, [("Here's the thing: temperature is how hot it is.", "Here's the thing: *temperature* is how hot it is."), ("Heat is how much energy it carries.", "*Heat* is how much energy it carries."), ("A spark carries almost none.", "A spark carries almost *none.*")]),
    (f_tea, [("One sip of hot tea holds fifty thousand times more heat.", "One sip of hot *tea* holds *50,000×* more heat.")]),
    (f_cool, [("And in flight, the spark cools down in a split second.", "And in *flight,* the spark cools down in a split *second.*")]),
    (f_wire, [("But the wire is a different story.", "But the *wire* is a different story."), ("It stays red hot, and that's what burns.", "It stays *red hot,* and that's what *burns.*")]),
    (f_bucket, [("So when it's done: straight into a bucket of water.", "So when it's done: straight into a *bucket of water.*")]),
]
