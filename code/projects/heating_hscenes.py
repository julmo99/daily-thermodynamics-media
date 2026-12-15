import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.55, 0.5, 1.24
import cv2
# ====================================================================== Heating: on all day or off when you leave? (lumped room + 1D wall model)
SIM = {}
def simd():
    if not SIM:
        SIM['on'] = np.load('/home/claude/heat/on_day.npy'); SIM['off'] = np.load('/home/claude/heat/off_day.npy')
        SIM['E0'] = {k: SIM[k][0, 4] for k in ('on', 'off')}
        # thermal-camera palette (ironbow) for -4..24 C
        stops = [(0.0, (8, 6, 30)), (0.15, (40, 10, 90)), (0.33, (110, 20, 140)), (0.52, (200, 40, 110)), (0.68, (240, 100, 40)),
                 (0.8, (255, 170, 30)), (0.9, (255, 225, 90)), (1.0, (255, 255, 225))]
        SIM['lut'] = lerp_lut(stops).astype(np.uint8)
    return SIM
TLO, THI = -4.0, 24.0
def tcol(T):
    v = clamp((T - TLO) / (THI - TLO)); return tuple(int(x) for x in simd()['lut'][int(v * 255)])
def row(k, clk):
    """state at clock time (hours, 8..32 = one periodic day starting 8:00)"""
    d = simd()[k]; h = clk
    while h < 8: h += 24
    while h >= 32: h -= 24
    f = clamp((h - 8) * 360, 0, len(d) - 1.001); i = int(f); a = f - i
    r = d[i] * (1 - a) + d[i + 1] * a
    return dict(Ta=r[1], P=r[2], loss=r[3], E=r[4] - simd()['E0'][k] if clk >= 8 else 0.0, Tw=r[5:])

PX = {'on': 0, 'off': 550}; PW = 530; PY0, PY1 = 200, 1300
GY = 1040                       # ground line
SNOW_RNG = [(random.Random(i).uniform(0, 1), random.Random(i + 99).uniform(0, 1), random.Random(i + 7).uniform(0.6, 1.4)) for i in range(70)]
LEAK = [(random.Random(i * 3).random(), random.Random(i * 5 + 1).random(), random.Random(i * 7 + 2).random()) for i in range(90)]

def wall_colors(Tw, n):
    """n colours from inner (0) to outer (n-1) surface"""
    depth = np.linspace(0, 0.275, n); edges = np.r_[np.linspace(0, 0.175, 13)[:-1] + 0.175 / 24, np.linspace(0.175, 0.275, 9)[:-1] + 0.1 / 16]
    T = np.interp(depth, edges, Tw)
    return [tcol(x) for x in T]

def room_field(Ta, P, wx, rx, w, h, t, seed):
    """small temperature field for one room: stratification, radiator plume, window draft, shimmer"""
    nx, ny = 48, 24
    xx = np.linspace(0, 1, nx)[None, :]; yy = np.linspace(0, 1, ny)[:, None]   # yy 0 = ceiling
    T = Ta + 0.9 * (0.5 - yy) * (1 + P / 4000)
    pf = P / 10000
    T = T + (1.2 + 5 * pf) * pf * np.exp(-((xx - rx) / 0.09) ** 2) * (0.35 + 0.65 * yy) ** 1.5
    T = T - 1.3 * np.exp(-((xx - wx) / 0.12) ** 2) * np.clip((yy - 0.3), 0, 1)
    T = T + 0.25 * np.sin(xx * 13 + t * 1.7 + seed) * np.sin(yy * 9 - t * 1.3)
    v = np.clip((T - TLO) / (THI - TLO) * 255, 0, 255).astype(np.uint8)
    img = simd()['lut'][v]
    return cv2.resize(img, (s(w), s(h)), interpolation=cv2.INTER_CUBIC)

def sky_col(clk):
    h = clk % 24
    day = clamp((h - 7.6) / 1.0) * clamp((16.8 - h) / 1.0)
    return lerpc((10, 12, 30), (34, 46, 82), day), day

def person(d, x, y, a=1.0, walk=0.0, sc=1.0):
    if a <= 0.01: return
    col = (230, 235, 245, int(230 * a))
    d.ellipse(B(x - 7 * sc, y - 62 * sc, x + 7 * sc, y - 48 * sc), fill=col)
    d.rounded_rectangle(B(x - 9 * sc, y - 46 * sc, x + 9 * sc, y - 18 * sc), s(6 * sc), fill=col)
    sw = 7 * math.sin(walk * 9) * sc
    d.line([(s(x - 4 * sc), s(y - 20 * sc)), (s(x - 4 * sc - sw), s(y))], fill=col, width=si(5 * sc))
    d.line([(s(x + 4 * sc), s(y - 20 * sc)), (s(x + 4 * sc + sw), s(y))], fill=col, width=si(5 * sc))
    d.rectangle(B(x + 9 * sc, y - 28 * sc, x + 21 * sc, y - 18 * sc), fill=(90, 70, 50, int(230 * a)))   # briefcase

def cat(d, x, y, curl, t):
    col = (25, 22, 30, 235)
    if curl < 0.5:
        d.ellipse(B(x - 16, y - 20, x + 10, y), fill=col)
        d.ellipse(B(x + 2, y - 30, x + 18, y - 14), fill=col)
        d.polygon([(s(x + 4), s(y - 27)), (s(x + 7), s(y - 36)), (s(x + 10), s(y - 28))], fill=col)
        d.polygon([(s(x + 11), s(y - 28)), (s(x + 15), s(y - 36)), (s(x + 17), s(y - 26))], fill=col)
        tw = 6 * math.sin(t * 2.5)
        d.line([(s(x - 15), s(y - 4)), (s(x - 26), s(y - 14 + tw))], fill=col, width=si(4))
    else:
        d.ellipse(B(x - 15, y - 14, x + 15, y), fill=col)
        d.ellipse(B(x + 4, y - 15, x + 16, y - 5), fill=col)

def presence(clk):
    """0 home, 1 away; walk progress during transitions"""
    h = clk % 24
    if 7.97 <= h < 8.2: return 'leave', (h - 7.97) / 0.23
    if 8.2 <= h < 16.75: return 'away', 0
    if 16.75 <= h < 17.0: return 'arrive', (h - 16.75) / 0.25
    if h >= 23.0 or h < 6.8: return 'bed', 0
    return 'home', 0

def house(c, k, clk, t, hi=0.0, dim=0.0):
    x0 = PX[k]; r = row(k, clk); Ta, P, loss = r['Ta'], r['P'], r['loss']
    d = ImageDraw.Draw(c, 'RGBA')
    sk, day = sky_col(clk)
    d.rectangle(B(x0, PY0, x0 + PW, GY), fill=sk)
    # sun / moon
    h = clk % 24
    if 7.5 < h < 17.2:
        u = (h - 7.5) / 9.7; sx = x0 + 40 + u * 450; sy = 470 - 200 * math.sin(math.pi * u)
        for rr, al in ((46, 30), (32, 60)): d.ellipse(B(sx - rr, sy - rr, sx + rr, sy + rr), fill=(255, 220, 140, int(al * day)))
        d.ellipse(B(sx - 20, sy - 20, sx + 20, sy + 20), fill=(255, 236, 170, int(255 * day)))
    else:
        hh = (h - 17.2) % 24; u = hh / 14.3; mx = x0 + 60 + u * 410; my = 440 - 170 * math.sin(math.pi * clamp(u))
        d.ellipse(B(mx - 16, my - 16, mx + 16, my + 16), fill=(225, 230, 245, 220))
        d.ellipse(B(mx - 9, my - 19, mx + 21, my + 11), fill=sk)
        for q in range(9):
            rr = random.Random(q * 11 + (0 if k == 'on' else 5))
            stx, sty = x0 + rr.uniform(10, 520), rr.uniform(PY0 + 190, 520)
            tw = 0.5 + 0.5 * math.sin(t * 3 + q)
            d.ellipse(B(stx - 1.6, sty - 1.6, stx + 1.6, sty + 1.6), fill=(255, 255, 255, int(160 * tw)))
    # ground + snow
    d.rectangle(B(x0, GY, x0 + PW, PY1), fill=tcol(0.5))
    d.rectangle(B(x0, GY - 6, x0 + PW, GY + 10), fill=tcol(-1.0))
    # ---------- house
    WL, WR, EAVE, TH = x0 + 45, x0 + 485, 560, 30
    cols = wall_colors(r['Tw'], TH)                   # inner -> outer
    for i in range(TH):
        cc = cols[TH - 1 - i]                          # i=0 outer
        d.line(B(WL + i, EAVE, WL + i, GY), fill=cc, width=si(1.2))
        d.line(B(WR - i, EAVE, WR - i, GY), fill=cc, width=si(1.2))
    # roof (insulated, same profile)
    PK = (x0 + 265, 392)
    for i in range(TH):
        cc = cols[TH - 1 - i]; o = i
        d.line([(s(x0 + 18 + o * 0.9), s(EAVE + 2 - o * 0.2)), (s(PK[0]), s(PK[1] + o * 1.15)), (s(x0 + 512 - o * 0.9), s(EAVE + 2 - o * 0.2))], fill=cc, width=si(1.4))
    # attic interior (unheated, roof-insulated -> near room temp)
    ai = [(s(WL + TH + 4), s(EAVE)), (s(PK[0]), s(PK[1] + TH * 1.15 + 6)), (s(WR - TH - 4), s(EAVE))]
    d.polygon(ai, fill=tcol(Ta - 2.5))
    IL, IR = WL + TH, WR - TH
    # slab between floors + ceiling slab
    d.rectangle(B(IL, EAVE, IR, EAVE + 14), fill=tcol(Ta - 1.0))
    d.rectangle(B(IL, 800, IR, 814), fill=tcol(Ta - 0.5))
    # rooms
    for (y_a, y_b, wx, rx, sd) in ((EAVE + 14, 800, 0.25, 0.25, 1.0), (814, GY, 0.72, 0.72, 2.0)):
        img = room_field(Ta, P, wx, rx, IR - IL, y_b - y_a, t, sd + (0 if k == 'on' else 0.7))
        c.paste(Image.fromarray(img, 'RGB'), (s(IL), s(y_a)))
    d = ImageDraw.Draw(c, 'RGBA')
    # windows (colder glass) with frame
    Tg = Ta * 0.45
    for (xa, ya, xb, yb) in ((x0 + 110, 630, x0 + 190, 712), (x0 + 335, 864, x0 + 425, 946)):
        d.rectangle(B(xa, ya, xb, yb), fill=tcol(Tg))
        d.rectangle(B(xa, ya, xb, yb), outline=(235, 240, 250, 200), width=si(3))
        d.line(B((xa + xb) / 2, ya, (xa + xb) / 2, yb), fill=(235, 240, 250, 170), width=si(2))
        d.line(B(xa, (ya + yb) / 2, xb, (ya + yb) / 2), fill=(235, 240, 250, 170), width=si(2))
    # door (back wall, ground floor left)
    d.rectangle(B(x0 + 105, 920, x0 + 160, GY), fill=(30, 20, 40, 150), outline=(235, 240, 250, 150), width=si(2))
    d.ellipse(B(x0 + 150, 980, x0 + 156, 986), fill=(235, 240, 250, 200))
    # radiators: temperature follows heater power
    TR = Ta + 45 * clamp(P / 6000) ** 0.7 + 6 * clamp((P - 6000) / 4000)
    for (xa, ya, xb, yb) in ((x0 + 110, 735, x0 + 190, 772), (x0 + 335, 978, x0 + 425, 1014)):
        if P > 100:
            glow = clamp(P / 10000)
            for gg in range(3):
                e = 6 + gg * 8
                d.rounded_rectangle(B(xa - e, ya - e, xb + e, yb + e), s(8 + e), fill=(255, 170, 60, int(40 * glow)))
        d.rounded_rectangle(B(xa, ya, xb, yb), s(4), fill=tcol(min(TR, 30)))
        for q in range(7):
            xq = xa + 6 + q * (xb - xa - 12) / 6
            d.line(B(xq, ya + 4, xq, yb - 4), fill=(0, 0, 0, 60), width=si(2))
        if P > 100:     # rising shimmer
            for q in range(4):
                u = (t * 0.9 + q / 4) % 1
                yy = ya - 10 - 70 * u; xx = xa + (xb - xa) * (0.2 + 0.2 * q) + 6 * math.sin(t * 5 + q)
                d.arc(B(xx - 10, yy - 6, xx + 10, yy + 6), 200, 340, fill=(255, 230, 160, int(170 * (1 - u) * clamp(P / 5000))), width=si(2))
    # furniture silhouettes
    fz = (20, 14, 32, 200)
    d.rounded_rectangle(B(x0 + 215, 1000, x0 + 320, 1040), s(10), fill=fz)          # sofa
    d.rounded_rectangle(B(x0 + 205, 985, x0 + 228, 1040), s(8), fill=fz); d.rounded_rectangle(B(x0 + 307, 985, x0 + 330, 1040), s(8), fill=fz)
    d.rounded_rectangle(B(x0 + 215, 975, x0 + 320, 1005), s(10), fill=fz)
    d.line(B(x0 + 445, 1040, x0 + 445, 920), fill=fz, width=si(3)); d.polygon([(s(x0 + 430), s(920)), (s(x0 + 460), s(920)), (s(x0 + 452), s(895)), (s(x0 + 438), s(895))], fill=fz)  # lamp
    d.rounded_rectangle(B(x0 + 270, 760, x0 + 440, 800), s(8), fill=fz); d.rounded_rectangle(B(x0 + 270, 735, x0 + 290, 800), s(6), fill=fz)   # bed
    d.rectangle(B(x0 + 300, 625, x0 + 380, 680), outline=(20, 14, 32, 170), width=si(3))   # picture
    # lights at evening when someone is home
    pres, pu = presence(clk)
    hh = clk % 24
    if pres in ('home', 'arrive') and (hh > 16.4 or hh < 7.8):
        la = 1.0 if pres == 'home' else pu
        d.ellipse(B(x0 + 400, 880, x0 + 490, 960), fill=(255, 230, 160, int(60 * la)))
        d.polygon([(s(x0 + 430), s(920)), (s(x0 + 460), s(920)), (s(x0 + 452), s(895)), (s(x0 + 438), s(895))], fill=(255, 235, 170, int(230 * la)))
    # cat on sofa (curls up when it gets cold)
    cat(d, x0 + 258, 975, 1.0 if (Ta < 17.6 or pres == 'bed') else 0.0, t)
    # person
    if pres == 'home': person(d, x0 + 380, 1040, 1.0, 0.0)
    elif pres == 'leave': person(d, x0 + 132 - 40 * pu, 1040, 1 - pu, t)
    elif pres == 'arrive': person(d, x0 + 92 + 40 * pu, 1040, pu, t)
    elif pres == 'bed':
        d.ellipse(B(x0 + 282, 742, x0 + 300, 760), fill=(230, 235, 245, 230)); d.rounded_rectangle(B(x0 + 295, 752, x0 + 425, 772), s(8), fill=(200, 205, 225, 200))
    # heat leaking out through the envelope: particle density ~ heat loss
    frac = loss / 3700.0
    for j, (a1, a2, a3) in enumerate(LEAK):
        if a3 > frac: continue
        life = 1.6; ph = (t / life + a1) % 1
        side = j % 4
        if side == 0: px, py, vx, vy = WL - 2, 600 + a2 * 420, -1, -0.25
        elif side == 1: px, py, vx, vy = WR + 2, 600 + a2 * 420, 1, -0.25
        else:
            u = a2; lx = x0 + 18 + u * 247 if side == 2 else x0 + 512 - u * 247
            px, py = lx, EAVE - u * (EAVE - 392) - 6; vx, vy = (-0.5 if side == 2 else 0.5), -1
        dist = 70 * ph
        xx = px + vx * dist + 5 * math.sin(t * 4 + j); yy = py + vy * dist - 20 * ph
        al = (1 - ph) * min(1, ph * 6)
        rr = 3.2 + 2.5 * ph
        d.ellipse(B(xx - rr, yy - rr, xx + rr, yy + rr), fill=(255, 150, 60, int(170 * al)))
    # snow
    for j, (a1, a2, a3) in enumerate(SNOW_RNG):
        if (j % 2) != (0 if k == 'on' else 1) and j % 3: pass
        yy = PY0 + ((a2 + t * 0.06 * a3) % 1) * (GY - PY0); xx = x0 + (a1 * PW + 14 * math.sin(t * 0.8 * a3 + j)) % PW
        if WL - 4 < xx < WR + 4 and yy > EAVE - 10: continue
        d.ellipse(B(xx - 2.2 * a3, yy - 2.2 * a3, xx + 2.2 * a3, yy + 2.2 * a3), fill=(240, 245, 255, 200))
    # outside thermometer
    d.rounded_rectangle(B(x0 + 12, 560, x0 + 30, 650), s(9), fill=(230, 235, 245, 220))
    d.ellipse(B(x0 + 8, 640, x0 + 34, 666), fill=(90, 150, 255))
    d.rectangle(B(x0 + 18, 610, x0 + 24, 645), fill=(90, 150, 255))
    d.text((s(x0 + 40), s(653)), '0 °C', font=font(FB, 24), fill=(200, 215, 240), anchor='lm')
    if dim > 0.01:
        d.rectangle(B(x0, PY0, x0 + PW, PY1), fill=(8, 10, 22, int(170 * dim)))
    if hi > 0.01:
        d.rounded_rectangle(B(x0 - 2, PY0 - 2, x0 + PW + 2, PY1 + 2), s(14), outline=YELLOW + (int(255 * hi),), width=si(6))
    return r

def readout(c, k, r, label, lcol, a=1.0, warn=0.0):
    x0 = PX[k]; d = ImageDraw.Draw(c, 'RGBA')
    d.rounded_rectangle(B(x0 + 12, PY0 + 12, x0 + PW - 12, PY0 + 170), s(22), fill=(10, 12, 24, 225))
    d.ellipse(B(x0 + 32, PY0 + 34, x0 + 46, PY0 + 48), fill=lcol)
    d.text((s(x0 + 56), s(PY0 + 41)), label, font=font(FB, 28), fill=WHITE, anchor='lm')
    Tcol = lerpc(WHITE, (120, 190, 255), clamp((19.8 - r['Ta']) / 3))
    d.text((s(x0 + 30), s(PY0 + 104)), f"{r['Ta']:.1f} °C", font=font(FB, 72), fill=Tcol, anchor='lm')
    d.text((s(x0 + 32), s(PY0 + 150)), 'inside', font=font(FS, 24), fill=(150, 160, 190), anchor='lm')
    # heater + loss
    P = r['P'] / 1000; L = r['loss'] / 1000
    fx, fy = x0 + 330, PY0 + 86
    fl = clamp(P / 10)
    if P > 0.05:
        d.polygon([(s(fx), s(fy + 12)), (s(fx - 11), s(fy - 2)), (s(fx - 2), s(fy - 6 - 10 * fl)), (s(fx + 2), s(fy - 2)), (s(fx + 6), s(fy - 14 - 6 * fl)), (s(fx + 11), s(fy - 2))], fill=(255, 150, 50))
    else:
        d.ellipse(B(fx - 9, fy - 9, fx + 9, fy + 9), outline=(110, 120, 150), width=si(3)); d.line(B(fx - 6, fy + 6, fx + 6, fy - 6), fill=(110, 120, 150), width=si(3))
    d.text((s(fx + 22), s(fy)), f'{P:.1f} kW' if P > 0.05 else 'OFF', font=font(FB, 32), fill=(255, 190, 110) if P > 0.05 else (130, 140, 170), anchor='lm')
    d.text((s(fx - 12), s(fy + 50)), f'leaking {L:.1f} kW', font=font(FS, 26), fill=(255, 160, 90), anchor='lm')
    d.text((s(fx - 12), s(fy - 44)), 'heater', font=font(FS, 22), fill=(150, 160, 190), anchor='lm')

def energy_card(c, k, r, emax=90.0, big=0.0):
    x0 = PX[k]; d = ImageDraw.Draw(c, 'RGBA')
    y0 = 1100
    d.rounded_rectangle(B(x0 + 12, y0, x0 + PW - 12, y0 + 170), s(22), fill=(10, 12, 24, 230))
    d.text((s(x0 + 32), s(y0 + 30)), 'energy used since 8:00', font=font(FS, 24), fill=(160, 170, 200), anchor='lm')
    d.text((s(x0 + 30), s(y0 + 84)), f"{r['E']:.1f} kWh", font=font(FB, int(60 + 14 * big)), fill=YELLOW, anchor='lm')
    bw = PW - 64
    d.rounded_rectangle(B(x0 + 32, y0 + 128, x0 + 32 + bw, y0 + 150), s(11), fill=(40, 44, 66))
    f = clamp(r['E'] / emax)
    if f > 0.005: d.rounded_rectangle(B(x0 + 32, y0 + 128, x0 + 32 + bw * f, y0 + 150), s(11), fill=YELLOW)

def clock_pill(c, clk, rate, away):
    d = ImageDraw.Draw(c, 'RGBA')
    h = clk % 24; hh = int(h); mm = int((h - hh) * 60)
    nd = clk >= 24
    d.rounded_rectangle(B(370, 112, 710, 186), s(37), fill=(12, 16, 30))
    d.ellipse(B(392, 128, 434, 170), outline=WHITE, width=si(3))
    a1 = (h % 12) / 12 * 2 * math.pi; a2 = (h % 1) * 2 * math.pi
    d.line(B(413, 149, 413 + 11 * math.sin(a1), 149 - 11 * math.cos(a1)), fill=WHITE, width=si(3))
    d.line(B(413, 149, 413 + 16 * math.sin(a2), 149 - 16 * math.cos(a2)), fill=YELLOW, width=si(2))
    d.text((s(450), s(149)), f'{hh:02d}:{mm:02d}', font=font(FB, 46), fill=WHITE, anchor='lm')
    d.text((s(610), s(149)), 'next day' if nd else 'Monday', font=font(FS, 22), fill=(150, 160, 190), anchor='lm')
    if rate > 1.5:
        for q in range(2):
            x = 724 + q * 22
            d.polygon([(s(x), s(137)), (s(x + 19), s(149)), (s(x), s(161))], fill=YELLOW)
        d.text((s(774), s(149)), f'{rate:,.0f}×'.replace(',', ' '), font=font(FB, 28), fill=YELLOW, anchor='lm')
    if away > 0.01:
        f = font(FB, 24); tw = f.getlength('AT WORK') / S
        d.rounded_rectangle(B(270 - tw - 24, 130, 350, 168), s(19), fill=(60, 70, 110, int(255 * away)))
        d.text((s(350 - 12), s(149)), 'AT WORK', font=f, fill=(255, 255, 255, int(255 * away)), anchor='rm')

# ---------------------------------------------------------------- global clock
def G(i, t): return sum(TIM[j][0] for j in range(i)) + t
def wt_in(i, k, word, end=False):
    old = CUR[0]; CUR[0] = i
    try: return wt(k, word, end)
    finally: CUR[0] = old
_K = []
def keys():
    if not _K:
        g_off = G(3, wt_in(3, 0, 'off'))
        g4 = G(4, 0); g5 = G(5, 0); g5f = G(5, wt_in(5, 0, 'five')); g6 = G(6, 0)
        g6e = G(6, wt_in(6, 0, '88') - 0.15);
        # (g, clock) keyframes; easeio between
        _K.extend([(0.0, 7 + 47 / 60), (g_off, 8.0), (g4 + 0.3, 8.25), (g5 - 0.1, 16.6), (g5f, 17.0), (g6, 22.0), (g6e, 32.0), (1e9, 32.0)])
    return _K
def clock(g):
    K = keys()
    for (ga, ca), (gb, cb) in zip(K, K[1:]):
        if ga <= g < gb:
            u = (g - ga) / (gb - ga)
            if ca >= 32: return 32.0, 1.0
            lin = ca + (cb - ca) * u
            ease_c = ca + (cb - ca) * easeio(u)
            cc = lerp(lin, ease_c, 0.5)
            rate = (cb - ca) * 3600 / (gb - ga)
            return cc, rate
    return 32.0, 1.0

TITLE = 'Heating: *on all day* or off?'
def scene(c, gi, t, dur, hiA=0.0, hiB=0.0, dimA=0.0, dimB=0.0, bigE=0.0):
    g = G(gi, t); clk, rate = clock(g)
    rA = house(c, 'on', clk, t + 3.1, hiA, dimA); rB = house(c, 'off', clk, t, hiB, dimB)
    readout(c, 'on', rA, 'ALWAYS ON', GREEN); readout(c, 'off', rB, 'OFF WHILE AWAY', (110, 190, 255))
    emax = 90.0
    energy_card(c, 'on', rA, emax, bigE); energy_card(c, 'off', rB, emax, bigE)
    h = clk % 24
    away = clamp((h - 8.0) / 0.15) * clamp((17.0 - h) / 0.15) if clk < 24 else 0.0
    clock_pill(c, clk, rate if rate > 2 * 3600 / 60 else 1.0, away)
    d = ImageDraw.Draw(c, 'RGBA'); title(d, TITLE, t, 0.0 if gi == 0 else -1)
    return d, clk, rA, rB

def base():
    return Image.new('RGBA', (s(W), s(H)), (8, 10, 22, 255))

def f_hook(t, dur):
    c = base(); d, clk, rA, rB = scene(c, 0, t, dur)
    tl = wt(0, 'leave'); to = wt(0, 'off')
    punch(t, tl - 0.05, 0.03); punch(t, to - 0.05, 0.03)
    for x, tt in ((265, tl), (815, to)):
        a = ease(prog(t, tt - 0.1, tt + 0.15)); sc = 1 + 0.07 * math.sin(t * 6)
        d.text((s(x), s(480)), '?', font=font(FB, int(120 * sc)), fill=(255, 255, 255, int(235 * a)), anchor='mm', stroke_width=si(5), stroke_fill=(8, 10, 22))
    return c

def f_dad(t, dur):
    c = base(); d, clk, rA, rB = scene(c, 1, t, dur)
    td = wt(0, 'dads'); tc = wt(1, 'costs')
    a = ease(prog(t, td - 0.15, td + 0.2)) * (1 - ease(prog(t, dur - 0.35, dur - 0.05)))
    if a > 0.01:
        note = Image.new('RGBA', (s(560), s(330)), (0, 0, 0, 0)); nd = ImageDraw.Draw(note)
        nd.rectangle([s(10), s(16), s(550), s(320)], fill=(0, 0, 0, 90))
        nd.rectangle([0, 0, s(540), s(304)], fill=(255, 226, 90))
        nd.rectangle([s(200), s(-6), s(340), s(24)], fill=(235, 235, 225, 200))
        nd.text((s(270), s(62)), "DAD'S RULE", font=font(FB, 40), fill=(80, 50, 10), anchor='mm')
        nd.text((s(270), s(140)), 'Never turn it off!', font=font(FB, 46), fill=(30, 20, 10), anchor='mm')
        hl = ease(prog(t, tc - 0.15, tc + 0.15))
        if hl > 0.01: nd.rectangle([s(40), s(200), s(40 + 460 * hl), s(256)], fill=(255, 140, 60, 200))
        nd.text((s(270), s(228)), 'Reheating costs more.', font=font(FB, 38), fill=(30, 20, 10), anchor='mm')
        sc = 0.6 + 0.4 * ease(a); note = note.resize((int(note.size[0] * sc), int(note.size[1] * sc)), Image.BICUBIC).rotate(-5 + 3 * (1 - a), expand=True, resample=Image.BICUBIC)
        if a < 1:
            al = note.getchannel('A').point(lambda v: int(v * a)); note.putalpha(al)
        c.alpha_composite(note, (int(s(540) - note.size[0] / 2), int(s(700) - note.size[1] / 2)))
    return c

def f_setup(t, dur):
    c = base(); d, clk, rA, rB = scene(c, 2, t, dur)
    ts = wt(0, 'simulated'); tf = wt(2, 'Freezing'); te = wt(3, 'Eight')
    stamp(c, 'SAME HOUSE', 540, 470, YELLOW, ease(prog(t, wt(1, 'house') - 0.08, wt(1, 'house') + 0.1)), ang=-6, size=60)
    a = ease(prog(t, tf - 0.15, tf + 0.1))
    pill(d, 265, 760, 'outside: 0 °C', (40, 90, 170), a, 30); pill(d, 815, 760, 'outside: 0 °C', (40, 90, 170), a, 30)
    pill(d, 540, 240, '8 h at work', (60, 70, 110), ease(prog(t, te - 0.15, te + 0.1)), 30)
    punch(t, ts - 0.05, 0.03)
    return c

def f_split(t, dur):
    tl = wt(0, 'Left'); tr = wt(1, 'Right'); to = wt(1, 'off')
    hiA = ease(prog(t, tl - 0.1, tl + 0.15)) * (1 - ease(prog(t, tr - 0.2, tr)))
    hiB = ease(prog(t, tr - 0.1, tr + 0.15))
    c = base(); d, clk, rA, rB = scene(c, 3, t, dur, hiA=hiA, hiB=hiB)
    stamp(c, 'OFF', 815, 700, (120, 190, 255), ease(prog(t, to - 0.05, to + 0.12)), ang=-8, size=96)
    stamp(c, 'ON', 265, 700, GREEN, ease(prog(t, wt(0, 'always') - 0.05, wt(0, 'always') + 0.12)), ang=-8, size=96)
    shake(t, to, 8)
    return c

def f_leak(t, dur):
    c = base(); d, clk, rA, rB = scene(c, 4, t, dur)
    tl = wt(0, 'leaks'); tc = wt(1, 'colder'); ts = wt(1, 'slower')
    # arrows: heat flowing out, sized by the loss
    a = ease(prog(t, tl - 0.2, tl + 0.2))
    for k, r in (('on', rA), ('off', rB)):
        x0 = PX[k]; L = r['loss'] / 1000; w = 10 + 18 * (L - 2.8)
        for (xa, ya, dx) in ((x0 + 50, 640, -1), (x0 + 480, 900, 1)):
            if a < 0.01: continue
            xe = xa + dx * 44 * a
            d.line(B(xa, ya, xe, ya), fill=(255, 140, 50, int(230 * a)), width=si(w))
            d.polygon([(s(xe + dx * 18), s(ya)), (s(xe), s(ya - w)), (s(xe), s(ya + w))], fill=(255, 140, 50, int(230 * a)))
    b = ease(prog(t, ts - 0.15, ts + 0.15))
    pill(d, 815, 560, f"leaks slower: {rB['loss']/1000:.1f} kW", (190, 80, 30), b, 28)
    pill(d, 265, 560, f"still {rA['loss']/1000:.1f} kW", (190, 80, 30), b, 28)
    hb = ease(prog(t, tc - 0.15, tc + 0.15)) * (1 - ease(prog(t, ts + 0.6, ts + 1.0)))
    if hb > 0.01: d.rounded_rectangle(B(PX['off'] + 12, PY0 + 12, PX['off'] + PW - 12, PY0 + 170), s(22), outline=(120, 190, 255, int(255 * hb)), width=si(5))
    # cat shivers
    if rB['Ta'] < 17.6:
        ca = ease(prog(t, tc, tc + 0.3))
        d.text((s(PX['off'] + 262), s(938 + 2 * math.sin(t * 30))), 'brrr', font=font(FB, 24), fill=(200, 225, 255, int(230 * ca)), anchor='mm')
    return c

def f_comeback(t, dur):
    tf = wt(0, 'five'); tp = wt(0, 'power'); tc = wt(1, 'comeback')
    c = base(); d, clk, rA, rB = scene(c, 5, t, dur, hiB=ease(prog(t, tf - 0.1, tf + 0.15)) * (1 - ease(prog(t, dur - 0.5, dur))))
    flash(t, tf, 0.35, 0.3, (255, 160, 60)); shake(t, tf, 10)
    pill(d, 815, 720, 'FULL POWER: 10 kW', (200, 80, 20), ease(prog(t, tp - 0.15, tp + 0.1)) * (1 - ease(prog(t, tc + 0.8, tc + 1.1))), 30)
    if tc - 0.1 < t:
        pill(d, 815, 1080, 'catching up…', (150, 120, 20), ease(prog(t, tc - 0.1, tc + 0.15)), 26)
    return c

def f_result(t, dur):
    t1 = wt(0, '88'); t2 = wt(1, '83'); tw = wt(2, 'wins')
    big = ease(prog(t, t1 - 0.3, t1))
    c = base(); d, clk, rA, rB = scene(c, 6, t, dur, bigE=big, hiB=ease(prog(t, tw - 0.1, tw + 0.15)))
    eA = rA['E']; eB = rB['E']
    stamp(c, f'{eA:.0f} kWh', 265, 720, WHITE, ease(prog(t, t1 - 0.05, t1 + 0.12)), ang=-6, size=80)
    stamp(c, f'{eB:.0f} kWh', 815, 720, GREEN, ease(prog(t, t2 - 0.05, t2 + 0.12)), ang=-6, size=80)
    sv = 100 * (1 - eB / eA)
    stamp(c, f'OFF WINS  −{sv:.0f} %', 540, 520, YELLOW, ease(prog(t, tw - 0.05, tw + 0.12)), ang=-5, size=78)
    shake(t, tw, 10)
    return c

def f_end(t, dur):
    c = base(); d, clk, rA, rB = scene(c, 7, t, dur, bigE=1.0)
    eA = rA['E']; eB = rB['E']; sv = 100 * (1 - eB / eA)
    stamp(c, f'OFF WINS  −{sv:.0f} %', 540, 520, YELLOW, 1.0, ang=-5, size=78)
    tw = wt(0, 'warmth')
    pill(d, 540, 640, "warmth isn't stored for free", (60, 70, 110), ease(prog(t, tw - 0.15, tw + 0.1)), 32)
    return c

SCRIPT = [
    (f_hook, [("Heating: leave it on all day, or turn it off when you leave?", "Heating: leave it *on* all day, or turn it *off* when you leave?")]),
    (f_dad, [("Most dads will tell you: keep it on.", "Most *dads* will tell you: *keep it on.*"), ("Reheating a cold house costs more.", "Reheating a cold house *costs more.*")]),
    (f_setup, [("I simulated both.", "I *simulated* both."), ("Same house.", "Same *house.*"), ("Freezing outside.", "*Freezing* outside."), ("Eight hours at work.", "*Eight* hours at work.")]),
    (f_split, [("Left: always on.", "Left: *always* on."), ("Right: off at eight.", "Right: *off* at eight.")]),
    (f_leak, [("A warm house leaks heat every minute.", "A warm house *leaks* heat every minute."),
              ("The colder it gets inside, the slower it leaks.", "The *colder* it gets inside, the *slower* it leaks.")]),
    (f_comeback, [("At five, the cold house fires up at full power.", "At *five,* the cold house fires up at full *power.*"), ("Here's the comeback.", "Here's the *comeback.*")]),
    (f_result, [("Left used eighty-eight kilowatt hours.", "Left used *88~kWh.*"), ("Right: eighty-three.", "Right: *83.*"), ("Turning it off wins.", "Turning it off *wins.*")]),
    (f_end, [("Your house can't store warmth for free.", "Your house can't store *warmth* for free.")]),
]
