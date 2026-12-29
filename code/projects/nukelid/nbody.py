EVN = json.load(open('/home/claude/nuke/events.json'))
def grade(im, k=1.0):
    """push AgX salmon back to fire orange"""
    x = im.astype(np.int16); d = np.clip(x[..., 2] - x[..., 0] - 18, 0, 160); m = (np.clip(d, 0, 90) * np.clip(x[..., 2] - 110, 0, 90)) / 8100.0 * k
    x[..., 0] = x[..., 0] - (d * .78 + 18) * m; x[..., 1] = x[..., 1] - d * .10 * m; return np.clip(x, 0, 255).astype(np.uint8)
def zoomblur(im, k, cx=540, cy=960):
    if k < .004: return im
    sm = cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA); acc = sm.astype(np.float32)
    for q in range(1, 9): M = cv2.getRotationMatrix2D((cx / 2, cy / 2), 0, 1 + k * q / 8); acc += cv2.warpAffine(sm, M, (540, 960), borderMode=cv2.BORDER_REPLICATE)
    b = cv2.resize((acc / 9).astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_LINEAR); y, x = np.mgrid[0:480, 0:270].astype(np.float32); r = np.hypot((x - cx / 4) / 135, (y - cy / 4) / 135); w = cv2.resize(np.clip(r * 1.3 - .15, 0, 1), (1080, 1920))[..., None]; return (im * (1 - w) + b * w).astype(np.uint8)
_DM = {}
def tunnel(u, TB):
    """shaft dive without strobing: outer walls get temporal motion blur, overall brightness follows a smooth curve"""
    if not _DM:
        n = len([q for q in os.listdir(f'{R3}/dive') if q.endswith('.jpg')]); m = np.array([cv2.resize(cv2.imread(f'{R3}/dive/{k:04d}.jpg'), (36, 64), interpolation=cv2.INTER_AREA).mean() for k in range(n)]); p = np.pad(m, 9, mode='edge'); w = np.hanning(19); _DM.update(n=n, m=m, s=np.convolve(p, w / w.sum(), 'valid'))
    im = bg3d('dive', u); k = min(int(round(u * 30)), _DM['n'] - 1); a = clamp((TB + .05 - u) / .25)
    if a > 0:
        acc = np.zeros((960, 540, 3), np.float32); W_ = 0
        for j in range(-4, 5):
            q = min(max(k + j, 0), _DM['n'] - 1); w = 1 - abs(j) / 5.5; acc += w * cv2.resize(cv2.imread(f'{R3}/dive/{q:04d}.jpg'), (540, 960), interpolation=cv2.INTER_AREA) * (_DM['s'][q] / _DM['m'][q]); W_ += w
        b = cv2.resize(np.clip(acc / W_, 0, 255).astype(np.uint8), (1080, 1920)); y, x = np.mgrid[0:480, 0:270].astype(np.float32); r = np.hypot((x - 135) / 135, (y - 240) / 135); w = cv2.resize(np.clip((r - .42) / .38, 0, 1), (1080, 1920))[..., None] * a
        im = np.clip(im * (1 - w) + b * w, 0, 255).astype(np.uint8)
    return im
def tag(d, tx, y=272, a=1.0, col=(255, 80, 70)):
    w = font(FB, 30).getlength(tx) / S; d.rounded_rectangle(B(540 - w / 2 - 42, y - 28, 540 + w / 2 + 26, y + 28), s(28), fill=(8, 12, 26, int(200 * a))); d.ellipse(B(540 - w / 2 - 26, y - 7, 540 - w / 2 - 12, y + 7), fill=tuple(col) + (int(255 * a),)); txt(d, 548, y, tx, 30, WHITE, a)
def head(d, l1, l2, y=300, a=1.0, z=1.0):
    for k, (tx, c) in enumerate(((l1, WHITE), (l2, YELLOW))): d.text((s(540), s(y + 112 * k)), tx, font=font(FB, int((92 if k == 0 else 104) * z)), fill=c, anchor='mm', stroke_width=si(6), stroke_fill=(6, 9, 20))

def f_hook(t, dur):
    ts = EVN['hook']['slam']; tc = wt(0, 'nuclear bomb') - .04
    if t < tc:
        im = bg3d('hook', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); head(d, 'A lid on a', 'NUCLEAR BOMB?', 590); tag(d, 'TRUE STORY · 1957', 806, 1.0, (255, 200, 60))
        if t > ts: shake(t, ts, 34, .38); punch(t, ts, .05)
        zoom_to(t, tc - .55, tc, 1.12, 540, 1130); return c
    u = t - tc; G = EVN['launch']['gone']; im = bg3d('launch', G - .06 + u); glow(im, 540, 1150, 620, 700, (255, 140, 30), .22 * math.exp(-u * 1.4)); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')   # smash cut: what is coming
    flash(t, tc, .6, .10, (255, 244, 220)); shake(t, tc, 55, .6)
    for k in range(3): w = u - .05 * k; ring(d, 540, 1130, 80 + 1700 * ease(w / .5) if w > 0 else 0, .7 * (1 - prog(w, 0, .5)) if w > 0 else 0, (255, 240, 215), 10 - 2 * k)
    return c

def f_dive(t, dur):
    W = EVN['weld']['dur']
    if t < W:
        im = bg3d('weld', t); x, y = pj('weld', 'arc', t); f = .72 + .28 * math.sin(t * 171) * math.sin(t * 93); glow(im, x, y, 250 * f, 250 * f, (90, 130, 255), .30 * f); glow(im, x, y, 90 * f, 90 * f, (235, 242, 255), .9 * f)
        c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); tag(d, 'NEVADA · AUGUST 1957', 272, ease(prog(t, .25, .5)), (255, 200, 60))
        a = ease(prog(t, wt(0, 'one-ton') - .15, wt(0, 'one-ton') + .15)); 
        if a > 0: card(d, 190, 1232, 890, 1432, a); txt(d, 540, 1300, '≈ 900 kg', 88, YELLOW, a); txt(d, 540, 1388, '2,000 lb · 4 inches thick', 34, (205, 212, 232), a, med=True)
        return c
    u = t - W; TB = EVN['dive']['bomb']; im = tunnel(u, TB); q = prog(u, 0, TB); v = 6 * q * (1 - q) * .75 + .25; v *= (u < TB); im = zoomblur(im, .16 * v, 540, 1060)
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); sm = q * q * (3 - 2 * q); dep = 150 * lerp(q, sm, .75); a = ease(prog(u, .05, .25)); b = ease(prog(u, TB - .05, TB + .2))
    if u < .16: flash(t, W, .8, .16, (0, 0, 0))
    card(d, 290, 236, 790, 456, a); txt(d, 540, 318, f'−{dep:.0f} m', 118, WHITE if b < .5 else (255, 100, 80), a); txt(d, 540, 414, f'{dep * 3.281:.0f} ft down', 36, (205, 212, 232), a, med=True)
    if u > TB: vignette(.40 * (.6 + .4 * math.sin(t * 9)) * b, (170, 0, 0)); punch(t, W + TB, .05); shake(t, W + TB, 10, .3)
    return c

def f_cam(t, dur):
    T = EVN['camr']['dur']
    if t < T:
        im = bg3d('camr', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); a = ease(prog(t, .1, .35)); tag(d, 'HIGH-SPEED CAMERA', 272, a, (255, 60, 50) if math.sin(t * 8) > -.2 else (90, 30, 30))
        x, y = pj('camr', 'lid', t); k = ease(prog(t, wt(0, 'watches') - .05, wt(0, 'lid') + .1))
        if k > 0:
            w = lerp(260, 118, k); h = w * .8; L = 38
            for sx in (-1, 1):
                for sy in (-1, 1): d.line([(s(x + sx * w - sx * L), s(y + sy * h)), (s(x + sx * w), s(y + sy * h)), (s(x + sx * w), s(y + sy * h - sy * L))], fill=(255, 220, 90, int(255 * k)), width=si(7), joint='curve')
        return c
    u = t - T; P = EVN['button']['press']; im = bg3d('button', u); x, y = pj('button', 'btn', u); g = prog(u, P, P + .05) * (.75 + .25 * math.sin(u * 40))
    if g > 0: glow(im, x, y, 420, 300, (255, 30, 10), .42 * g)
    c = canvas(im)
    if u > P: shake(t, T + P, 22, .3); punch(t, T + P, .07); vignette(.5 * prog(u, P, dur - T), (0, 0, 0))
    return c

def f_blast(t, dur):
    im = grade(bg3d('blast', t), .8); q = prog(t, 0, dur - .12); x, y = pj('blast', 'front', t); im = zoomblur(im, .05 + .10 * q ** 2, x, y); R_ = lerp(60, 620, q ** 3); glow(im, x, y, R_ * 1.7, R_ * 1.7, (255, 130, 25), .30 + .25 * q); 
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); slow(d, 'EXTREME SLOW MOTION', ease(prog(t, .1, .3))); ms = 31 * q ** .85; a = ease(prog(t, .1, .35)) * (1 - prog(t, dur - .2, dur - .08))
    if a > 0: card(d, 270, 1212, 810, 1432, a); txt(d, 540, 1294, f'{ms:.1f} ms', 112, YELLOW, a); txt(d, 540, 1390, f'{150 * (1 - q ** .85):.0f} m to the lid', 38, WHITE, a, med=True)
    CAMS['sx'] += 14 * q ** 2 * math.sin(t * 71); CAMS['sy'] += 14 * q ** 2 * math.cos(t * 63)
    if t > dur - .16: d.rectangle([0, 0, c.width, c.height], fill=(255, 246, 225, int(255 * prog(t, dur - .16, dur - .02))))
    return c

_F = {}
def film(k):
    if k not in _F:
        im = cv2.imread(f'{R3}/{k}/0000.jpg'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); g = cv2.createCLAHE(2.0, (6, 6)).apply(g); _F[k] = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
        if k == 'fB': pass
    return _F[k]
def strip(u):
    """old film running through the gate, stopping on the one frame"""
    FW, FH, GAP = 860, 645, 46; seq = ['fA', 'fA', 'fA', 'fA', 'fB', 'fC', 'fC']; can = np.full((1920, 1080, 3), (10, 11, 13), np.uint8); r = np.random.default_rng(int(u * 30))
    pos = lerp(.2, 4.0, ease(prog(u, 0, .72))) if u < .72 else 4.0; jit = r.normal(0, 1.6) if u >= .72 else 0
    cv2.rectangle(can, (40, 0), (1040, 1920), (24, 26, 30), -1); cy0 = 850
    for k, f in enumerate(seq):
        y = int(cy0 + (k - pos) * (FH + GAP) - FH / 2 + jit)
        if y > 1920 or y + FH < 0: continue
        src = cv2.resize(film(f), (FW, FH), interpolation=cv2.INTER_AREA); a, b = max(0, y), min(1920, y + FH); can[a:b, 110:110 + FW] = src[a - y:b - y]
    for k in range(-4, 40):
        y = int(cy0 + (k / 4 - pos % 1 - 4) * (FH + GAP) + jit)
        for x in (54, 988): cv2.rectangle(can, (x, y), (x + 38, y + 62), (205, 210, 215), -1, cv2.LINE_AA)
    n = r.normal(0, 1, (480, 270)).astype(np.float32); n = cv2.resize(n, (1080, 1920)); can = np.clip(can.astype(np.float32) * (1 + .05 * r.normal()) + n[..., None] * 9, 0, 255).astype(np.uint8)
    can = np.clip(can.astype(np.float32) * np.array([.80, .95, 1.06], np.float32), 0, 255).astype(np.uint8)
    for _ in range(3): x = int(r.integers(120, 960)); cv2.line(can, (x, 0), (x + int(r.integers(-6, 6)), 1920), (190, 200, 205), 1, cv2.LINE_AA)
    return can
def f_gone(t, dur):
    T = EVN['launch']['dur']; G = EVN['launch']['gone']
    if t < T:
        im = bg3d('launch', t); x, y = pj('launch', 'lid', min(t, G)); q = prog(t, .05, G); u = t - G
        if u < 0: glow(im, x, y + 40, 330, 90, (255, 150, 40), .5 * q)
        else: glow(im, 540, 1150, 620, 700, (255, 140, 30), .22 * math.exp(-u * 1.6))
        c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
        if u < 0: slow(d, 'EXTREME SLOW MOTION', 1 - prog(t, G - .15, G)); CAMS['sx'] += 9 * q * math.sin(t * 90); CAMS['sy'] += 9 * q * math.cos(t * 77)
        else:
            flash(t, G, .6, .12, (255, 244, 220)); shake(t, G, 60, .55)
            for k in range(3): w = u - .05 * k; ring(d, 540, 1130, 80 + 1700 * ease(w / .55) if w > 0 else 0, .75 * (1 - prog(w, 0, .55)) if w > 0 else 0, (255, 240, 215), 10 - 2 * k)
            ln = 1 - prog(u, .03, .5)
            if ln > 0: d.line(B(540, 0, 540, 900), fill=(255, 235, 200, int(200 * ln)), width=si(26 * ln + 2))
        return c
    u = t - T; im = strip(u); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); k = ease(prog(t, wt(1, 'one single frame') - .05, wt(1, 'one single frame') + .25)); x, y = 540, 671
    if u < .10: flash(t, T, .9, .10, (0, 0, 0))
    if k > 0:
        zoom_to(t, wt(1, 'one single frame') - .05, wt(1, 'one single frame') + .5, 1.22, 540, 760)
        pts = [(s(x + 122 * math.cos(a) * (1 + .02 * math.sin(a * 3))), s(y + 82 * math.sin(a))) for a in np.linspace(-2.2, -2.2 + 6.9 * k, 60)]; d.line(pts, fill=(255, 60, 45), width=si(10), joint='curve')
        tag(d, '1 FRAME. THEN NOTHING.', 330, k, (255, 60, 45))
    return c

def f_speed(t, dur):
    im = grade(bg3d('speed', t)); x, y = pj('speed', 'lid', t); glow(im, x, y + 60, 330, 420, (255, 120, 25), .20 + .04 * math.sin(t * 50)); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
    t6 = wt(0, '6×'); ts = wt(1, 'space'); a = ease(prog(t, .15, .45)) * (1 - prog(t, ts - .35, ts - .15)); b = ease(prog(t, ts - .2, ts + .05))
    if a > .01:
        card(d, 90, 230, 990, 495, a); e1 = ease(prog(t, .3, .7)); e2 = ease(prog(t, t6 - .1, t6 + .6)); txt(d, 130, 288, 'escape Earth', 34, (205, 212, 232), a, 'lm', True); txt(d, 955, 288, '11 km/s', 38, WHITE, a, 'rm'); bar(d, 130, 330, 955, e1 * 11 / 66, (150, 200, 255), a, 24)
        txt(d, 130, 392, 'the lid (estimate)', 34, (205, 212, 232), a, 'lm', True); txt(d, 955, 392, f'≈ {66 * e2:.0f} km/s', 44, YELLOW, a, 'rm'); bar(d, 130, 442, 955, max(.004, e2), (255, 140, 40), a, 32)
    if b > .01:
        q = prog(t, ts - .2, wt(1, '2 seconds') + .3); card(d, 190, 250, 890, 495, b); txt(d, 540, 340, f'{1.5 * q:.1f} s', 124, YELLOW, b); txt(d, 540, 448, f'{100 * q:.0f} km up' + (' = SPACE' if q >= 1 else ''), 44, WHITE, b)
        if q >= 1: k = t - wt(1, '2 seconds') - .3; ring(d, 540, 900, 60 + 1300 * ease(k / .6), .5 * (1 - prog(k, 0, .6)), (150, 200, 255), 8)
    CAMS['sx'] += 5 * math.sin(t * 83); CAMS['sy'] += 5 * math.cos(t * 71)
    if t < .14: flash(t, 0, .8, .14, (255, 246, 225))
    return c

def f_heat(t, dur):
    im = grade(bg3d('heat', t)); tc = wt(1, 'crushed'); q = easeio(prog(t, tc - .5, wt(1, 'surface of the Sun') + .5)); x, y = pj('heat', 'front', t); glow(im, x, y + 40, 360, 260, (255, 150, 40), .16 + .30 * q); glow(im, x, y, 200, 90, (255, 240, 200), .35 * q)
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); ta = wt(0, 'air'); a = ease(prog(t, ta - .15, ta + .15)) * (1 - prog(t, tc + .25, tc + .6)); sq = ease(prog(t, tc - .3, tc + .1))
    if a > 0:                                                  # air piling up in front of the lid
        for k in range(-2, 3):
            for j in range(3):
                g = (t * 1.9 + j / 3) % 1; X = x + k * 100 * (1 - .15 * sq) - 10; Y = y - 330 + 215 * g - abs(k) * -26 + 40 * sq; aa = a * math.sin(math.pi * g); d.line([(s(X - 26), s(Y - 20)), (s(X), s(Y + 4)), (s(X + 26), s(Y - 20))], fill=(170, 215, 255, int(255 * aa)), width=si(10), joint='curve')
        txt(d, x - 10, y - 375, 'AIR', 54, (190, 225, 255), a)
    b = ease(prog(t, tc - .3, tc)); T = 15000 * q
    if b > 0:
        card(d, 90, 1135, 990, 1405, b); txt(d, 130, 1214, f'{int(T // 100 * 100):,} °C' if q < 1 else '> 15,000 °C', 92, lerpc((255, 190, 90), (255, 250, 225), q), b, 'lm'); x0, x1 = 130, 950; bar(d, x0, 1315, x1, T / 16000, (255, 150, 40), b, 32); xs = lerp(x0, x1, 5500 / 16000); d.line(B(xs, 1288, xs, 1342), fill=(255, 255, 255, int(255 * b)), width=si(5)); txt(d, xs, 1372, "Sun's surface: 5,500 °C", 30, WHITE, b, med=True); txt(d, 950, 1182, 'squeezed air', 30, (205, 212, 232), b, 'rm', True)
    CAMS['sx'] += (5 + 6 * q) * math.sin(t * 83); CAMS['sy'] += (5 + 6 * q) * math.cos(t * 71); 
    if q > 0: vignette(.25 * q, (190, 60, 0))
    return c

def f_star(t, dur):
    im = bg3d('star', t); n = len(PJ['star']['head']); u = clamp((t + .15) / (EVN['star']['dur'] * .92 + .15)); x, y = pj('star', 'head', t); TB = .74; q = clamp((u - TB + .12) / .28); f = (1 - q) * (.9 + .1 * math.sin(t * 60))
    glow(im, x, y, 150 * f + 1, 150 * f + 1, (255, 130, 30), .55 * f); glow(im, x, y, 44 * f + 1, 44 * f + 1, (255, 250, 230), 1.0 * f)
    if 0 < q < 1: k = math.sin(math.pi * clamp(q * 1.3)); glow(im, x, y, 330 * k + 1, 330 * k + 1, (255, 160, 50), .6 * k); glow(im, x, y, 90 * k + 1, 90 * k + 1, (255, 255, 240), 1.0 * k)
    x0, y0 = pj('star', 'head', 0); g = .32 * (1 - q)
    for k in range(6): w = k / 5; glow(im, lerp(x0, x, w), lerp(y0, y, w), 40 + 40 * w, 60 + 40 * w, (255, 110, 20), g * w)
    c = canvas(im); zoom_to(t, 0, dur, 1.10, x, 900); return c

def f_end(t, dur):
    im = bg3d('end', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); tn = wt(0, 'found'); ti = wt(1, 'survived'); tm = wt(1, 'manhole cover'); tp = wt(1, 'Sputnik'); t3 = wt(1, '38 days')
    if t > tp - .1:
        a = ease(prog(t, tp - .1, tp + .15)) * (1 - prog(t, t3 + .1, t3 + .35)); x, y = pj('end', 'sput', t); txt(d, clamp(x, 200, 880), y + 118, 'SPUTNIK 1', 38, (190, 220, 255), a)
    a = ease(prog(t, .9, 1.2)) * (1 - prog(t, ti - .1, ti + .1)); tag(d, 'NEVER FOUND', 272, a, (255, 60, 45)); a2 = ease(prog(t, ti, ti + .2)); tag(d, 'IF IT SURVIVED…', 272, a2, (255, 200, 60))
    b = ease(prog(t, tm - .1, tm + .15))
    if b > 0:
        card(d, 90, 1172, 990, 1435, b); txt(d, 130, 1232, 'the lid', 36, (205, 212, 232), b, 'lm', True); txt(d, 950, 1232, 'Aug 27, 1957', 40, YELLOW, b, 'rm'); b2 = ease(prog(t, tp - .1, tp + .15)); txt(d, 130, 1298, 'Sputnik', 36, (205, 212, 232), b2, 'lm', True); txt(d, 950, 1298, 'Oct 4, 1957', 40, WHITE, b2, 'rm')
        b3 = prog(t, t3 - .05, t3 + .12)
        if b3 > 0: txt(d, 540, 1382, '38 DAYS EARLIER', int(74 + 30 * (1 - ease(b3))), YELLOW, ease(b3)); shake(t, t3, 14, .3)
    return c
