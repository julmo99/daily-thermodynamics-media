import cv2
DY = 0
R3 = '/home/claude/champ/r3d'; HP = '/home/claude/champ/'
PJ = {k: json.load(open(f'{HP}proj_{k}.json')) for k in ('hook','press','pop','jet','ice','eye','chill','safe') if os.path.exists(f'{HP}proj_{k}.json')}
def pj(shot, name, t):
    a = PJ[shot][name]; f = clamp(t * 30, 0, len(a) - 1.001); i = int(f); u = f - i; j = min(i + 1, len(a) - 1)
    return (lerp(a[i][0], a[j][0], u) * 1080, lerp(a[i][1], a[j][1], u) * 1920)
def bg3d(shot, t):
    n = len([q for q in os.listdir(f'{R3}/{shot}') if q.endswith('.jpg')]); k = min(int(round(t * 30)), n - 1); im = cv2.imread(f'{R3}/{shot}/{k:04d}.jpg')
    im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.45, bl, -0.45, 0)                    # crisp up after upscaling
    sm = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA); hi = cv2.subtract(sm, (150, 150, 150, 0)); gl = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 9), (1080, 1920)); im = cv2.addWeighted(im, 1, gl, 0.55, 0); CAMS['z'] += 0.04   # bloom
    return im
def glow(im, x, y, rx, ry, col, a, ang=0.0):
    """soft additive light blob on a BGR uint8 frame"""
    if a <= 0.01: return
    h, w = 480, 270; L = np.zeros((h, w, 3), np.float32)
    cv2.ellipse(L, (int(x / 4 * 16), int(y / 4 * 16)), (max(1, int(rx / 4 * 16)), max(1, int(ry / 4 * 16))), ang, 0, 360, tuple(float(c) * a for c in col[::-1]), -1, cv2.LINE_AA, 4)
    L = cv2.GaussianBlur(L, (0, 0), max(1.0, min(rx, ry) / 7)); im[:] = cv2.add(im, cv2.resize(L, (1080, 1920)).clip(0, 255).astype(np.uint8))
def canvas(im):
    im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB); return Image.fromarray(cv2.resize(im, (2160, 3840), interpolation=cv2.INTER_LINEAR))
def card(d, x0, y0, x1, y1, a=1.0):
    d.rounded_rectangle(B(x0, y0, x1, y1), s(30), fill=(8, 12, 26, int(190 * a)), outline=(150, 170, 215, int(90 * a)), width=si(2))
def txt(d, x, y, tx, size, col=WHITE, a=1.0, anchor='mm', med=False):
    a = clamp(a); f = font(FS if med else FB, size)
    if a <= .01: return
    if a > .99: d.text((s(x), s(y)), tx, font=f, fill=tuple(col)[:3], anchor=anchor); return
    bb = f.getbbox(tx, anchor=anchor); w, h = int(bb[2] - bb[0]) + 8, int(bb[3] - bb[1]) + 8; m = Image.new('L', (w, h), 0)      # PIL ignores alpha for text: blend by mask
    ImageDraw.Draw(m).text((4 - bb[0], 4 - bb[1]), tx, font=f, fill=int(255 * a), anchor=anchor); d._image.paste(tuple(col)[:3], (int(s(x) + bb[0] - 4), int(s(y) + bb[1] - 4)), m)
def bar(d, x0, y, x1, u, col, a=1.0, h=26):
    d.rounded_rectangle(B(x0, y - h / 2, x1, y + h / 2), s(h / 2), fill=(255, 255, 255, int(38 * a)))
    if u > 0.004: d.rounded_rectangle(B(x0, y - h / 2, x0 + max(h, (x1 - x0) * clamp(u)), y + h / 2), s(h / 2), fill=tuple(col) + (int(255 * a),))
def slow(d, tag, a=1.0):
    w = font(FB, 28).getlength(tag) / S; d.rounded_rectangle(B(540 - w / 2 - 40, 246, 540 + w / 2 + 24, 298), s(26), fill=(8, 12, 26, int(190 * a))); d.ellipse(B(540 - w / 2 - 24, 266, 540 - w / 2 - 12, 278), fill=(255, 80, 70, int(255 * a))); txt(d, 548, 272, tag, 28, (150, 210, 255), a)
def ring(d, x, y, r, a, col=(255, 255, 255), w=6):
    if a > .01: d.ellipse(B(x - r, y - r, x + r, y + r), outline=tuple(col) + (int(255 * a),), width=si(w))

def f_hook(t, dur):
    im = bg3d('hook', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
    f = font(FB, 92)
    for k, tx in enumerate(('Can you', 'dodge this?')): d.text((s(540), s(330 + 104 * k)), tx, font=f, fill=WHITE if k == 0 else YELLOW, anchor='mm', stroke_width=si(5), stroke_fill=(6, 9, 20))
    shake(t, 0.0, 10, 0.3); return c

def f_press(t, dur):
    im = bg3d('press', t); tp = wt(0, 'pressure'); tc = wt(0, 'car'); t3 = wt(0, '3×')
    x, y = pj('press', 'neck', t); gl = ease(prog(t, tp - .2, tp + .3)); glow(im, x, y, 95, 330, (255, 120, 40), 0.55 * gl * (0.85 + .15 * math.sin(t * 14)))
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
    for k in range(3):                                         # pressure pushing up on the cork
        u = (t * 1.5 + k / 3) % 1; yy = y + 240 - 420 * u; aa = gl * math.sin(math.pi * u); w = 46
        d.line([(s(x - w), s(yy + w * .8)), (s(x), s(yy)), (s(x + w), s(yy + w * .8))], fill=(255, 255, 255, int(255 * aa)), width=si(15), joint='curve')
    a = ease(prog(t, .15, .5)); card(d, 90, 1165, 990, 1420, a)
    b1 = ease(prog(t, .3, .8)); b2 = ease(prog(t, t3 - .15, t3 + .6))
    txt(d, 130, 1222, 'car tire', 34, (205, 212, 232), a, 'lm', True); bar(d, 330, 1222, 800, b1 * 0.33, (150, 200, 255), a); txt(d, 955, 1222, f'{2.2 * b1:.1f} bar', 34, WHITE, a, 'rm')
    txt(d, 130, 1300, 'champagne', 34, (205, 212, 232), a, 'lm', True); bar(d, 330, 1300, 800, b2 * 0.92, (255, 120, 50), a); txt(d, 955, 1300, f'≈ {6 * b2:.0f} bar', 34, (255, 190, 110), a, 'rm')
    txt(d, 540, 1370, '≈ 6 kg pushing on every cm²', 30, (255, 214, 120), ease(prog(t, tc - .1, tc + .2)), med=True)
    return c

def f_pop(t, dur):
    im = bg3d('pop', t); tk = wt(0, 'cork') - .12; tw = wt(0, 'warm'); t5 = wt(0, '55~km/h'.replace('~', ' ')) if False else TIM[CUR[0]][1][0][1] - 1.15
    x, y = pj('pop', 'cork', t)
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
    pill(d, 300, 420, 'warm bottle · 18 °C', (190, 80, 30), ease(prog(t, tw - .15, tw + .1)), 32)
    u = t - tk
    if u > 0:
        flash(t, tk, .38, .14, (255, 250, 240)); shake(t, tk, 26, .4)
        for k in range(2): ring(d, *pj('pop', 'cork', tk), 60 + 900 * ease((u - .06 * k) / .5) if u > .06 * k else 0, .8 * (1 - prog(u, .06 * k, .5 + .06 * k)))
        slow(d, 'SLOW MOTION', ease(prog(u, .1, .35)))
    a = ease(prog(u, .15, .5)); 
    if a > .01:
        v = 55 * ease(prog(t, tk + .1, t5 + .1)); card(d, 270, 1150, 810, 1420, a); txt(d, 540, 1252, f'{v:.0f} km/h', 118, YELLOW, a); txt(d, 540, 1360, f'{v * .6214:.0f} mph', 44, (205, 212, 232), a, med=True)
    return c

def f_jet(t, dur):
    im = bg3d('jet', t); tb = wt(1, 'breaks'); on = ease(prog(t, tb - .3, tb + .15))
    P = [pj('jet', f'd{k}', t) for k in range(6)]; L = math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]); ang = math.degrees(math.atan2(P[5][1] - P[0][1], P[5][0] - P[0][0]))
    for k in range(6):
        pul = .85 + .15 * math.sin(t * 40 + k * 1.4); q = on * pul * (1 - .13 * k)
        glow(im, *P[k], L * .58, L * .34 * (1 - .06 * k), (90, 150, 255), .55 * q, ang); glow(im, *P[k], L * .10, L * .27 * (1 - .06 * k), (255, 250, 235), 1.0 * q, ang)
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); slow(d, 'SLOW MOTION')
    if t > tb: flash(t, tb, .35, .15, (210, 228, 255)); shake(t, tb, 24, .5)
    for k in range(3):
        u = prog(t, tb + .12 * k, tb + .12 * k + .8); 
        if 0 < u < 1: ring(d, *P[1], 80 + 1000 * ease(u), .7 * (1 - u), (190, 215, 255), 7)
    a = ease(prog(t, .3, .7)); card(d, 90, 1190, 990, 1420, a); m = 1.9 * ease(prog(t, .5, tb + .5)); x0, x1 = 135, 945; xs = lerp(x0, x1, .5)
    txt(d, x0, 1240, 'CO₂ jet', 34, (205, 212, 232), a, 'lm', True); txt(d, x1, 1240, 'almost Mach 2' if m > 1.85 else f'Mach {m:.1f}', 40, (150, 205, 255) if m > 1 else WHITE, a, 'rm')
    bar(d, x0, 1305, x1, m / 2, (90, 170, 255), a, 32); d.line(B(xs, 1276, xs, 1334), fill=(255, 255, 255, int(255 * a)), width=si(4)); txt(d, xs, 1372, 'speed of sound', 30, WHITE, a, med=True)
    return c

def f_ice(t, dur):
    im = bg3d('ice', t); tc = wt(0, 'cold'); tf = wt(0, 'freezes')
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
    T = lerp(20, -90, easeio(prog(t, tc - .5, tf + .25))); a = ease(prog(t, .1, .5)); col = lerpc((255, 170, 90), (140, 215, 255), clamp((20 - T) / 100))
    card(d, 90, 1150, 990, 1420, a); txt(d, 135, 1246, f'{T:+.0f} °C'.replace('-', '−'), 108, col, a, 'lm'); txt(d, 945, 1222, 'gas at the bottle mouth', 28, (205, 212, 232), a, 'rm', True)
    x0, x1 = 135, 945; u = (20 - T) / 110; bar(d, x0, 1340, x1, u, col, a); xs = lerp(x0, x1, 98.5 / 110); d.line(B(xs, 1318, xs, 1362), fill=(255, 255, 255, int(255 * a)), width=si(4)); txt(d, xs + 40, 1392, 'CO₂ freezes: −78 °C', 26, WHITE, a, 'rm', True)
    if t > tf + .4: d.rounded_rectangle(B(548, 400, 972, 540), s(26), fill=(6, 14, 34, 175))
    stamp(c, 'DRY ICE', 760, 470, (170, 225, 255), ease(prog(t, tf + .35, tf + .52)), ang=0, size=84); shake(t, tf + .35, 10, .3)
    return c

def f_eye(t, dur):
    im = bg3d('eye', t); tr = wt(0, 'reaches'); tm = wt(0, '50 milliseconds') if False else TIM[CUR[0]][1][0][1] - .95; te = TIM[CUR[0]][1][0][1]; tb = wt(1, 'blink')
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); u = easeio(prog(t, .3, te)); ms = 50 * u
    slow(d, 'SLOW MOTION'); a = ease(prog(t, .3, .7)); card(d, 90, 1204, 990, 1446, a)
    txt(d, 540, 1244, f'{ms:.0f} ms', 58, WHITE, a)
    txt(d, 135, 1302, 'cork', 34, (205, 212, 232), a, 'lm', True); bar(d, 290, 1302, 945, u, (255, 90, 70), a, 34)
    txt(d, 135, 1356, 'eyelid', 34, (205, 212, 232), a, 'lm', True); bar(d, 290, 1356, 945, u * .25, (150, 205, 255), a, 34)
    ps = prog(t, tb - .05, tb + .15)
    if ps > 0: txt(d, 700, 1356, 'TOO SLOW', int(34 + 22 * (1 - ease(ps))), (255, 110, 90), ease(ps))
    txt(d, 540, 1412, 'one blink takes 100–400 ms', 30, (205, 212, 232), ease(prog(t, tb - .5, tb - .2)), med=True)
    if t > te: vignette(.45 * ease(prog(t, te, te + .4)), (150, 10, 10))
    shake(t, tb, 18, .35)
    return c

def f_chill(t, dur):
    im = bg3d('chill', t); tc = wt(0, 'chill'); t4 = wt(0, '40')
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); a = ease(prog(t, tc - .1, tc + .3)); card(d, 90, 1165, 990, 1435, a); b1 = ease(prog(t, tc, tc + .5)); b2 = ease(prog(t, t4 - .9, t4))
    txt(d, 540, 1207, 'cork speed', 30, (205, 212, 232), a, med=True)
    txt(d, 135, 1280, '18 °C', 38, (255, 170, 90), a, 'lm'); bar(d, 290, 1280, 745, b1, (255, 120, 50), a, 34); txt(d, 945, 1280, f'{55 * b1:.0f} km/h', 38, WHITE, a, 'rm')
    txt(d, 135, 1364, '4 °C', 38, (140, 215, 255), a, 'lm'); bar(d, 290, 1364, 745, b2 * 40 / 55, (90, 185, 255), a, 34); txt(d, 945, 1364, f'{40 * b2:.0f} km/h', 38, (140, 215, 255), a, 'rm')
    return c

def f_safe(t, dur):
    im = bg3d('safe', t); T_ = [wt(0, 'away'), wt(0, 'Towel'), wt(1, 'twist')]
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA')
    for k, (tt, tx) in enumerate(zip(T_, ('45°, away from people', 'towel over the cork', 'twist the bottle, not the cork'))):
        a = ease(prog(t, tt - .1, tt + .2)); 
        if a <= .01: continue
        y = 285 + 112 * k; x0 = 110 - 70 * (1 - a); card(d, x0, y - 48, x0 + 790, y + 48, a); d.ellipse(B(x0 + 18, y - 28, x0 + 74, y + 28), fill=(70, 200, 110, int(255 * a))); d.line([(s(x0 + 33), s(y + 1)), (s(x0 + 43), s(y + 12)), (s(x0 + 60), s(y - 11))], fill=(255, 255, 255, int(255 * a)), width=si(6), joint='curve'); txt(d, x0 + 98, y, tx, 44, WHITE, a, 'lm')
    a = ease(prog(t, T_[2] - .2, T_[2] + .2))                    # curved arrow around the bottle body
    if a > .01:
        x, y = pj('safe', 'mid', t); xb, yb = pj('safe', 'body', t); xt, yt = pj('safe', 'tip', t); an = math.atan2(yt - yb, xt - xb); r1, r2 = 190, 60; pts = []
        for k in range(41):
            q = lerp(-.62 * math.pi, .62 * math.pi, k / 40 * a); lx, ly = -r2 * math.cos(q), r1 * math.sin(q); pts.append((s(x + lx * math.cos(an) - ly * math.sin(an)), s(y + lx * math.sin(an) + ly * math.cos(an))))
        d.line(pts, fill=(255, 214, 60, 255), width=si(13), joint='curve'); (ax, ay), (bx, by) = pts[-3], pts[-1]; q = math.atan2(by - ay, bx - ax); h = s(34)
        d.polygon([(bx + h * math.cos(q), by + h * math.sin(q)), (bx + h * math.cos(q + 2.3), by + h * math.sin(q + 2.3)), (bx + h * math.cos(q - 2.3), by + h * math.sin(q - 2.3))], fill=(255, 214, 60))
    return c
