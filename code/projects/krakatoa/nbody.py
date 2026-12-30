EVN = json.load(open('/home/claude/krak/events.json'))
def grade(im, k=1.0):
    """push AgX salmon back to fire orange"""
    x = im.astype(np.int16); d = np.clip(x[..., 2] - x[..., 0] - 18, 0, 160); m = (np.clip(d, 0, 90) * np.clip(x[..., 2] - 110, 0, 90)) / 8100.0 * k
    x[..., 0] = x[..., 0] - (d * .78 + 18) * m; x[..., 1] = x[..., 1] - d * .10 * m; return np.clip(x, 0, 255).astype(np.uint8)
def zoomblur(im, k, cx=540, cy=960):
    if k < .004: return im
    sm = cv2.resize(im, (540, 960), interpolation=cv2.INTER_AREA); acc = sm.astype(np.float32)
    for q in range(1, 9): M = cv2.getRotationMatrix2D((cx / 2, cy / 2), 0, 1 + k * q / 8); acc += cv2.warpAffine(sm, M, (540, 960), borderMode=cv2.BORDER_REPLICATE)
    b = cv2.resize((acc / 9).astype(np.uint8), (1080, 1920), interpolation=cv2.INTER_LINEAR); y, x = np.mgrid[0:480, 0:270].astype(np.float32); r = np.hypot((x - cx / 4) / 135, (y - cy / 4) / 135); w = cv2.resize(np.clip(r * 1.3 - .15, 0, 1), (1080, 1920))[..., None]; return (im * (1 - w) + b * w).astype(np.uint8)
def tag(d, tx, y=272, a=1.0, col=(255, 80, 70)):
    w = font(FB, 30).getlength(tx) / S; d.rounded_rectangle(B(540 - w / 2 - 42, y - 28, 540 + w / 2 + 26, y + 28), s(28), fill=(8, 12, 26, int(200 * a))); d.ellipse(B(540 - w / 2 - 26, y - 7, 540 - w / 2 - 12, y + 7), fill=tuple(col) + (int(255 * a),)); txt(d, 548, y, tx, 30, WHITE, a)
def head(d, l1, l2, y=300, a=1.0, z=1.0):
    for k, (tx, c) in enumerate(((l1, WHITE), (l2, YELLOW))): d.text((s(540), s(y + 112 * k)), tx, font=font(FB, int(min(92 if k == 0 else 104, 1420 / len(tx)) * z)), fill=c, anchor='mm', stroke_width=si(6), stroke_fill=(6, 9, 20))


def arrowline(d, x0, y0, x1, y1, a, col=(255, 214, 60), w=7):
    """dashed distance line with end ticks"""
    n = 26; q = int(n * clamp(a))
    for k in range(0, q, 2): d.line(B(lerp(x0, x1, k / n), lerp(y0, y1, k / n), lerp(x0, x1, (k + 1) / n), lerp(y0, y1, (k + 1) / n)), fill=col + (255,), width=si(w))
def label(d, x, y, tx, size=40, a=1.0, col=WHITE):
    if a <= .01: return
    w = font(FB, size).getlength(tx) / S; d.rounded_rectangle(B(x - w / 2 - 24, y - size * .78, x + w / 2 + 24, y + size * .78), s(size * .5), fill=(8, 12, 26, int(205 * a))); txt(d, x, y, tx, size, col, a)

def f_hook(t, dur):
    T1, T2 = EVN['cut1'], EVN['cut2']; H = EVN['ship']['hit']
    if t < T1:
        im = bg3d('ship', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); head(d, 'The loudest sound', 'IN RECORDED HISTORY', 330); tag(d, 'TRUE STORY · 1883', 545, 1.0, (255, 200, 60))
        if t > H: shake(t, H, 60, .6); punch(t, H, .06); flash(t, H, .35, .10, (255, 250, 240))
        return c
    if t < T2:
        u = t - T1; im = bg3d('ear', u); TT = EVN['ear']['tear']; im = zoomblur(im, .015 + .04 * prog(u, 0, TT)); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); tag(d, 'EARDRUM', 272, 1.0, (255, 80, 70)); q = prog(u, 0, TT)
        CAMS['sx'] += 16 * q * math.sin(t * 97); CAMS['sy'] += 16 * q * math.cos(t * 83)
        if u > TT: shake(t, T1 + TT, 40, .3); punch(t, T1 + TT, .10); vignette(.35, (120, 0, 0))
        return c
    im = bg3d('ship', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); a = ease(prog(t, T2 + .02, T2 + .30)); x0, y0 = pj('ship', 'ship', t); x1, y1 = pj('ship', 'volc', t)
    if t - T2 < .10: flash(t, T2, .8, .10, (0, 0, 0))
    if a > 0: arrowline(d, x0, y0 - 60, x1, y1 - 10, a); label(d, 540, 300, '64 km away', 92, a, YELLOW); label(d, 540, 412, '40 miles', 42, a)
    return c

def f_kra(t, dur):
    TB = EVN['erupt']['blast']; u = t - TB; im = bg3d('erupt', t)
    q_ = ease(prog(u, .35, 1.0))
    if q_ > 0: im = cv2.convertScaleAbs(cv2.max(im, (int(34 * q_),) * 3 + (0,)), alpha=1 + .34 * q_, beta=-34 * q_ * (1 + .34 * q_))      # cut through the haze of the pressure dome
    if u > 0: glow(im, 540, 1010, 560, 460, (255, 140, 40), .30 * math.exp(-u * 2.2))
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); a = ease(prog(t, .15, .4)) * (1 - prog(t, TB - .1, TB)); tag(d, 'KRAKATOA · AUGUST 27, 1883', 272, a, (255, 90, 60))
    if u < 0: q = prog(t, TB - 1.2, TB); CAMS['sx'] += 5 * q * math.sin(t * 90); CAMS['sy'] += 5 * q * math.cos(t * 77)
    else: flash(t, TB, .75, .14, (255, 236, 200)); shake(t, TB, 46, .5); punch(t, TB, .05)
    k = EVN['erupt']['pass']
    if t > k: shake(t, k, 55, .6); flash(t, k, .28, .16, (255, 255, 255))
    return c

def f_db(t, dur):
    im = bg3d('gauge', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); TS = EVN['gauge']['spike']; TC = EVN['gauge']['crack']; tag(d, '160 KM AWAY · 100 MILES', 272, ease(prog(t, .15, .4)), (255, 200, 60)); tj = wt(1, 'jackhammer'); th = wt(1, '100'); tk = wt(0, '172 decibels')
    a = ease(prog(t, tk - .1, tk + .15))
    if a > 0:
        q = eout(prog(t, tk - .1, tk + .45)); card(d, 90, 1160, 990, 1438, a); txt(d, 130, 1222, 'Krakatoa, 160 km away', 34, (205, 212, 232), a, 'lm', True); txt(d, 955, 1222, f'{172 * q:.0f} dB', 56, YELLOW, a, 'rm'); bar(d, 130, 1272, 955, 172 / 194 * q, (255, 120, 50), a, 30)
        b = ease(prog(t, tj - .1, tj + .15)); q2 = eout(prog(t, tj, th + .2)); txt(d, 130, 1334, 'jackhammer', 34, (205, 212, 232), b, 'lm', True); txt(d, 955, 1334, f'{100 * q2:.0f} dB', 44, WHITE, b, 'rm')
        if b > 0: bar(d, 130, 1380, 955, 100 / 194 * q2, (150, 200, 255), b, 24)
    e = ease(prog(t, th + .35, th + .6)); 
    if e > 0: label(d, 540, 420, '≈ 16 MILLION × the energy', 50, e, YELLOW)
    if t > TS: shake(t, TS, 26, .4)
    if t > TC: shake(t, TC, 30, .3); punch(t, TC, .05)
    return c

def f_far(t, dur):
    im = bg3d('glass', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); tag(d, 'RODRIGUES ISLAND · INDIAN OCEAN', 272, ease(prog(t, .15, .4)), (120, 220, 255)); tf = wt(0, 'four hours'); t4 = wt(0, '4,800 kilometers'); a = ease(prog(t, tf, tf + .25)); b = ease(prog(t, t4 - .1, t4 + .2))
    label(d, 540, 400, '4 HOURS LATER', 62, a * (1 - b), WHITE); label(d, 540, 396, '4,800 km away', 84, b, YELLOW); label(d, 540, 500, '3,000 miles', 40, b)
    for tb in EVN['glass']['booms']:
        if t > tb: shake(t, tb, 13, .35)
        w = t - tb
        if 0 < w < .8: x, y = pj('glass', 'glass', t); ring(d, x, y, 40 + 620 * ease(w / .8), .35 * (1 - w / .8), (255, 255, 255), 5)
    return c

def lapcount(t, dur): u = clamp((t - .05) / (dur - .20)); return 3.5 * (.55 * u + .45 * u * u)
def f_globe(t, dur):
    im = bg3d('globe', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); T_ = lapcount(t, EVN['globe']['dur']); n = min(3, int(T_)); a = ease(prog(t, .1, .35)); label(d, 540, 330, f'LAP {n + 1}' if T_ < 3 else '3+ LAPS', 92, a, YELLOW); label(d, 540, 436, '1 lap ≈ 34 hours', 40, a)
    for k in (1, 2, 3):
        tk = next((q / 100 for q in range(0, 1000) if lapcount(q / 100, EVN['globe']['dur']) >= k), 99)
        if t > tk: punch(t, tk, .035); shake(t, tk, 10, .25)
    b = ease(prog(t, .3, .6)); card(d, 90, 1206, 990, 1410, b); txt(d, 130, 1242, 'barometers around the world', 30, (205, 212, 232), b, 'lm', True); X0, X1, Y = 130, 950, 1355; P = []; m = int(240 * clamp(T_ / 3.5))
    for i in range(m + 1):
        v = i / 240 * 3.5; y = 3 * math.sin(i * .9) + 2 * math.sin(i * 2.3)
        for k, h in ((.22, 78), (.78, 62), (1.22, 52), (1.78, 42), (2.22, 34), (2.78, 27), (3.22, 21)): y -= h * math.exp(-((v - k) / .022) ** 2) - h * .45 * math.exp(-((v - k - .055) / .03) ** 2)
        P.append((s(lerp(X0, X1, i / 240)), s(Y + y)))
    if len(P) > 1 and b > .5: d.line(P, fill=(255, 150, 60, 255), width=si(6), joint='curve'); d.ellipse(B(P[-1][0] / S - 8, P[-1][1] / S - 8, P[-1][0] / S + 8, P[-1][1] / S + 8), fill=(255, 240, 200, 255))
    return c

def dbval(t): TL, TV = EVN['part']['limit'], EVN['part']['vac']; return lerp(100, 150, ease(prog(t, 0, TL))) + 44 * ease(prog(t, TL + .5, wt(1, '194 decibels') + .55))
def f_limit(t, dur):
    im = bg3d('part', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); v = dbval(t); a = ease(prog(t, .1, .35)); hot = clamp((v - 170) / 24); card(d, 250, 232, 830, 470, a); txt(d, 540, 322, f'{v:.0f} dB', 122, lerpc((255, 255, 255), (255, 214, 60), hot), a); bar(d, 300, 422, 780, (v - 60) / 134, lerpc((120, 190, 255), (255, 110, 50), hot), a, 26)
    tl = wt(1, '194 decibels') + .55
    if t > tl: b = ease(prog(t, tl, tl + .15)); txt(d, 808, 422, '', 20, WHITE, b); label(d, 540, 524, 'MAXIMUM', 44, b, (255, 110, 80)); punch(t, tl, .03)
    q = ease(prog(t, wt(1, 'quiet half') - .1, wt(1, 'quiet half') + .2))
    if q > 0:
        x1, y1 = pj('part', 'vac', t); x0, _ = pj('part', 'vac0', t); y1 = float(np.interp(t, [3.2, 3.6, 4.0, 4.3, 4.65, 5.0, 5.66], [1250, 1190, 1110, 1030, 965, 938, 925])); w = ease(prog(t, wt(1, 'vacuum') - .05, wt(1, 'vacuum') + .15)); label(d, 540, y1, 'VACUUM' if w > 0 else 'almost no air', int(56 + 40 * w), q, (150, 215, 255))
        if w > 0: ring(d, 540, y1, 80 + 700 * ease(prog(t, wt(1, 'vacuum'), wt(1, 'vacuum') + .5)), .5 * (1 - prog(t, wt(1, 'vacuum'), wt(1, 'vacuum') + .5)), (150, 215, 255), 6)
    amp = 7 * prog(v, 150, 194); CAMS['sx'] += amp * math.sin(t * 60); CAMS['sy'] += amp * math.cos(t * 53); return c

def f_shock(t, dur):
    T = EVN['wall']['dur']
    if t < T:
        im = bg3d('wall', t); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); a = ease(prog(t, .0, .2)); label(d, 540, 322, '> 194 dB', 110, a, (255, 110, 70)); q = prog(t, EVN['wall']['front'], T); CAMS['sx'] += 16 * q * math.sin(t * 91); CAMS['sy'] += 16 * q * math.cos(t * 83)
        if t > T - .10: flash(t, t, .15 + .60 * prog(t, T - .12, T), .14, (255, 240, 215))
        return c
    u = t - T; im = bg3d('dome', u); glow(im, 540, 900, 420, 320, (255, 130, 40), .30 * math.exp(-u * 2)); c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); flash(t, T, .85, .14, (255, 240, 215)); shake(t, T, 40, .5); k = EVN['dome']['pass']; b = ease(prog(t, wt(0, 'shock wave') - .05, wt(0, 'shock wave') + .15)); label(d, 540, 330, 'SHOCK WAVE', 96, b, YELLOW)
    if u > k: shake(t, T + k, 70, .6); flash(t, T + k, .8, .3, (255, 255, 255))
    return c

def f_end(t, dur):
    TW = EVN['end']['worse']; im = bg3d('end', t); u = t - TW
    if u > 0: x, y = pj('end', 'volc', t); glow(im, x, y, 420, 340, (255, 130, 40), .40 * math.exp(-u * 1.6))
    c = canvas(im); d = ImageDraw.Draw(c, 'RGBA'); a = ease(prog(t, .2, .5)) * (1 - prog(t, TW - .25, TW - .05)); label(d, 540, 330, 'fireworks, 1 m away: 150 dB', 50, a)
    if u > 0: flash(t, TW, .5, .14, (255, 220, 170)); shake(t, TW, 42, .7); punch(t, TW, .05)
    return c
