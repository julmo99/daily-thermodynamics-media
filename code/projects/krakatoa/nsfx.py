def _n(d): return RNG.standard_normal(int(d * ASR))
def _rev(x, d=1.6, k=.3):
    import scipy.signal as sg; n = int(d * ASR); ir = RNG.standard_normal(n) * np.exp(-np.arange(n) / ASR / (d / 5)); ir = _lp(ir, 3500); ir /= np.sqrt((ir ** 2).sum()); w = sg.fftconvolve(np.concatenate([x, np.zeros(n)]), ir)[:len(x) + n]; return np.concatenate([x, np.zeros(n)]) + k * w
def s_clang(d=1.8):                                   # one-ton steel slam
    t = _t(d); x = sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t / q) for f, a, q, p in ((92, .9, .32, 0), (143, .7, .45, 1), (237, .6, .5, 2), (411, .5, .42, .4), (673, .38, .30, 1.7), (1013, .3, .22, .2), (1587, .22, .15, 2.2), (2391, .15, .1, 1))); x += 1.5 * np.sin(2 * np.pi * np.cumsum(34 + 70 * np.exp(-t / .04)) / ASR) * np.exp(-t / .22) + .9 * _bp(_n(d), 200, 4000) * np.exp(-t / .02); return _norm(np.tanh(_rev(x, 1.4, .35) * .8), 1.0)
def s_arc(d=4.0):                                     # welding crackle
    t = _t(d); n = len(t); g = np.repeat((RNG.random(n // 260 + 1) > .42).astype(float) * RNG.uniform(.4, 1, n // 260 + 1), 260)[:n]; x = (_bp(_n(d)[:n], 1800, 9000) * g + .35 * np.sign(np.sin(2 * np.pi * 100 * t)) * _hp(_n(d)[:n], 900) * .5 + .25 * np.sin(2 * np.pi * 100 * t)); return _norm(x * np.clip(t / .05, 0, 1) * np.clip((d - t) / .15, 0, 1), .5)
def s_fall(d=2.2):                                    # rushing down the tube
    t = _t(d); u = t / d; x = _bp(_n(d)[:len(t)], 150, 1800) * (.25 + .9 * np.sin(np.pi * u) ** 1.2) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(4 + 22 * np.sin(np.pi * u)) / ASR)); x += .5 * np.sin(2 * np.pi * np.cumsum(190 - 130 * u) / ASR) * np.sin(np.pi * u); return _norm(x, .8)
def s_ticker(d=2.4):                                  # film camera motor
    t = _t(d); f = 18 + 22 * np.clip(t / .8, 0, 1); ph = np.cumsum(f) / ASR; x = _bp(_n(d)[:len(t)], 900, 6000) * np.exp(-((ph % 1) / .12)) + .2 * np.sin(2 * np.pi * f * 6 * t); return _norm(x * np.clip((d - t) / .1, 0, 1), .45)
def s_btn(d=.5):
    t = _t(d); x = np.sin(2 * np.pi * 120 * t) * np.exp(-t / .05) + .8 * _bp(_n(d)[:len(t)], 900, 5000) * np.exp(-t / .006); j = int(.07 * ASR); y = np.zeros_like(x); y[j:] = x[:-j] * .6; return _norm(_rev(x + y, .6, .25), 1.0)
def s_rush(d=3.4):                                    # fire front coming closer
    t = _t(d); u = t / d; x = (_lp(_n(d)[:len(t)], 420) * 2 + .6 * _bp(_n(d)[:len(t)], 300, 5000) * u ** 2) * (.05 + u ** 2.4) * (1 + .3 * np.sin(2 * np.pi * 13 * t)); x += .8 * np.sin(2 * np.pi * np.cumsum(38 + 60 * u ** 2) / ASR) * u ** 1.6; return _norm(np.tanh(x * 1.6), 1.0)
def s_nuke(d=3.6):
    t = _t(d); x = 1.6 * np.sin(2 * np.pi * np.cumsum(28 + 90 * np.exp(-t / .07)) / ASR) * np.exp(-t / .8) + 1.3 * _lp(_n(d)[:len(t)], 700) * np.exp(-t / .7) + .9 * _bp(_n(d)[:len(t)], 500, 7000) * np.exp(-t / .10) + .5 * _lp(_n(d)[:len(t)], 160) * np.exp(-t / 1.6) * 3; return _norm(np.tanh(_rev(x, 2.2, .4) * 1.5), 1.0)
def s_shoot(d=1.1):
    t = _t(d); f = 2600 * np.exp(-t / .22) + 90; x = .5 * np.sin(2 * np.pi * np.cumsum(f) / ASR) + _bp(_n(d)[:len(t)], 500, 8000); return _norm(x * np.exp(-t / .3), .8)
def s_film(d=.8):
    t = _t(d); u = t / d; f = 30 * (1 - u) ** 1.2 + 3; ph = np.cumsum(f) / ASR; return _norm(_bp(_n(d)[:len(t)], 700, 5000) * np.exp(-((ph % 1) / .15)), .6)
def s_plasma(d=5.4):
    t = _t(d); x = _lp(_n(d)[:len(t)], 900) * 1.3 + .5 * _bp(_n(d)[:len(t)], 1500, 7000) * (.6 + .4 * np.sin(2 * np.pi * 9 * t)) + .5 * np.sin(2 * np.pi * 52 * t + 2 * np.sin(2 * np.pi * 7 * t)); return _norm(x * np.clip(t / .15, 0, 1) * np.clip((d - t) / .3, 0, 1), .8)

def s_kaboom(d=5.0, dist=0.0):                       # the big one: crack, body, rolling tail
    t = _t(d); n = len(t); x = 1.9 * np.sin(2 * np.pi * np.cumsum(24 + 95 * np.exp(-t / .08)) / ASR) * np.exp(-t / 1.0) + 1.5 * _lp(_n(d)[:n], 500) * np.exp(-t / .9) + 1.3 * _bp(_n(d)[:n], 700, 9000) * np.exp(-t / .07)
    for k, (dl, a) in enumerate(((q, w) for q, w in ((.09, .8), (.21, .6), (.42, .5), (.8, .45), (1.35, .35), (2.1, .25)) if q < d - .02)): j = int(dl * ASR); y = np.zeros(n); q = t[:n - j]; y[j:] = (1.4 * _lp(_n(d)[:n - j], 260) + .5 * _bp(_n(d)[:n - j], 300, 2500) * np.exp(-q / .1)) * np.exp(-q / (.5 + .25 * k)); x += a * y
    x += .8 * _lp(_n(d)[:n], 70) * 3 * np.exp(-t / 2.2); x = _rev(x, 3.0, .5)[:int((d + 1.0) * ASR)]; x = x * np.clip(np.linspace(len(x) / ASR, 0, len(x)) / .45, 0, 1); return _norm(np.tanh(x * 1.7), 1.0)
def s_tinnitus(d=2.4):
    t = _t(d); return _norm((np.sin(2 * np.pi * 6100 * t) + .5 * np.sin(2 * np.pi * 7340 * t + 1) + .25 * np.sin(2 * np.pi * 3050 * t)) * np.exp(-t / (d * .45)) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .3, 0, 1), .5)
def s_rip(d=.7):                                     # membrane tears
    t = _t(d); n = len(t); g = np.repeat(RNG.random(n // 90 + 1) ** 2, 90)[:n]; x = _bp(_n(d)[:n], 500, 5200) * g * np.exp(-t / .12) + 1.2 * np.sin(2 * np.pi * np.cumsum(210 * np.exp(-t / .05) + 45) / ASR) * np.exp(-t / .09); return _norm(_rev(x, .4, .2), 1.0)
def s_drum(d=.6):                                    # eardrum flutter, getting violent
    t = _t(d); return _norm(np.sin(2 * np.pi * 62 * t) * (np.sin(2 * np.pi * 11 * t) ** 2) * (t / d) ** 1.4 + .4 * _lp(_n(d)[:len(t)], 300) * (t / d) ** 2, .9)
def s_sea(d=3.0):
    t = _t(d); n = len(t); return _norm(_bp(_n(d)[:n], 200, 3200) * (.5 + .5 * np.sin(2 * np.pi * .35 * t + 1) ** 2) * np.clip(t / .15, 0, 1) * np.clip((d - t) / .3, 0, 1) + .5 * _lp(_n(d)[:n], 180), .45)
def s_rumble(d=3.0):
    t = _t(d); n = len(t); return _norm((_lp(_n(d)[:n], 110) * 3 + .7 * np.sin(2 * np.pi * 37 * t + 3 * np.sin(2 * np.pi * 1.7 * t))) * (.35 + .65 * t / d) * np.clip(t / .2, 0, 1) * np.clip((d - t) / .06, 0, 1), .9)
def s_thunder(d=1.6):
    t = _t(d); n = len(t); g = np.repeat((RNG.random(n // 500 + 1) > .5) * RNG.uniform(.3, 1, n // 500 + 1), 500)[:n]; return _norm(_rev(_bp(_n(d)[:n], 1200, 9000) * g * np.exp(-t / .10) + _lp(_n(d)[:n], 320) * 1.6 * np.exp(-t / .45), 1.5, .4), .9)
def s_needle(d=.9):                                  # gauge needle slams to the end stop
    t = _t(d); x = np.zeros(len(t))
    for k in range(9): j = int((.04 + .028 * k * (1 + .22 * k)) * ASR); q = t[:len(t) - j]; x[j:] += (.8 ** k) * (np.sin(2 * np.pi * (2300 + 90 * k) * q) + .6 * np.sin(2 * np.pi * 3710 * q)) * np.exp(-q / .012)
    return _norm(x + .5 * _bp(_n(d)[:len(t)], 900, 5000) * np.exp(-t / .03), .8)
def s_crack(d=.8):
    t = _t(d); n = len(t); x = np.zeros(n)
    for k in range(26): j = int((RNG.random() ** 2 * .35) * ASR); q = t[:n - j]; f = RNG.uniform(2600, 9000); x[j:] += RNG.uniform(.3, 1) * np.sin(2 * np.pi * f * q) * np.exp(-q / RNG.uniform(.006, .05))
    return _norm(x + 1.5 * _hp(_n(d)[:n], 2500) * np.exp(-t / .015), .9)
def s_steam(d=2.0):
    t = _t(d); return _norm(_hp(_n(d)[:len(t)], 3000) * np.clip(t / .03, 0, 1) * np.exp(-t / (d * .5)) * np.clip((d - t) / .2, 0, 1), .5)
def s_cannon(d=2.6):                                 # far away gunfire over water
    t = _t(d); n = len(t); x = _lp(_n(d)[:n], 130) * 3 * np.exp(-t / .28) + 1.2 * np.sin(2 * np.pi * np.cumsum(38 + 26 * np.exp(-t / .1)) / ASR) * np.exp(-t / .33); j = int(.38 * ASR); y = np.zeros(n); y[j:] = x[:-j] * .4; return _norm(_rev(_lp(x + y, 240), 2.2, .6), 1.0)
def s_beach(d=5.0):
    t = _t(d); n = len(t); x = _bp(_n(d)[:n], 400, 4500) * (.25 + .75 * np.clip(np.sin(2 * np.pi * .22 * t - .6), 0, 1) ** 2) * .8; c = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 21 * t) > .2) * (np.sin(2 * np.pi * .9 * t) > .3) * .12; return _norm((x + c) * np.clip(t / .3, 0, 1) * np.clip((d - t) / .4, 0, 1), .4)
def s_tinkle(d=.7):
    t = _t(d); return _norm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t / q) * (1 + .7 * np.sin(2 * np.pi * 19 * t)) for f, q in ((2093, .22), (3344, .15), (5210, .09))), .5)
def s_pass(d=1.2):                                   # wavefront sweeps by
    t = _t(d); u = t / d; e = np.exp(-((u - .5) / .17) ** 2); return _norm((_bp(_n(d)[:len(t)], 120, 1500) * 1.2 + 1.2 * np.sin(2 * np.pi * np.cumsum(95 - 45 * u) / ASR)) * e, .9)
def s_tone(d=5.0, cut=4.0):                          # one tone, louder and louder, until it clips and stops dead
    t = _t(d); u = np.clip(t / cut, 0, 1); f = 82.4 * (1 + .5 * u ** 2); x = np.sin(2 * np.pi * np.cumsum(f) / ASR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / ASR); g = .06 + .94 * u ** 2.2; y = np.tanh(x * (1 + 14 * u ** 2.5)) * g; y[t > cut] = 0; return _norm(y, .8)
def s_shockcrack(d=2.4):
    t = _t(d); n = len(t); return _norm(np.tanh(_rev(2.2 * _bp(_n(d)[:n], 900, 11000) * np.exp(-t / .018) + 1.7 * np.sin(2 * np.pi * np.cumsum(30 + 170 * np.exp(-t / .035)) / ASR) * np.exp(-t / .4) + _lp(_n(d)[:n], 420) * np.exp(-t / .5), 1.8, .35) * 1.6), 1.0)
def s_fw(d=1.8):                                     # firework: thump + crackle
    t = _t(d); n = len(t); x = 1.1 * np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t / .03)) / ASR) * np.exp(-t / .13) + .9 * _bp(_n(d)[:n], 250, 5000) * np.exp(-t / .035); g = (RNG.random(n) > .9985) * RNG.uniform(.3, 1, n); c = np.convolve(g, np.exp(-np.arange(300) / 45) * RNG.standard_normal(300))[:n] * np.clip((t - .25) / .2, 0, 1) * np.exp(-np.clip(t - .4, 0, None) / .45); return _norm(_rev(x + .8 * c, 1.6, .5), .9)
def s_whistle(d=.8):
    t = _t(d); u = t / d; return _norm(np.sin(2 * np.pi * np.cumsum(900 + 2100 * u ** .7) / ASR) * np.sin(np.pi * u) * (.7 + .3 * np.sin(2 * np.pi * 33 * t)) + .15 * _hp(_n(d)[:len(t)], 3000), .3)
def s_creak(d=.9):
    t = _t(d); x = np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(2 * np.pi * 3 * t)) / ASR) * (np.sin(2 * np.pi * 27 * t) > .3) ; return _norm(_bp(x, 200, 2500) * np.sin(np.pi * t / d), .4)
SND.update(rush=s_rush, kaboom=s_kaboom, tinnitus=s_tinnitus, rip=s_rip, drum=s_drum, sea=s_sea, rumble=s_rumble, thunder=s_thunder, needle=s_needle, crack=s_crack, steam=s_steam, cannon=s_cannon, beach=s_beach, tinkle=s_tinkle, wpass=s_pass, tone=s_tone, shock=s_shockcrack, fw=s_fw, whistle=s_whistle, creak=s_creak, nuke=s_nuke, clang=s_clang)
def music2(total, drops):
    """tense film score: ostinato in D minor, taiko, growing pads; silent around the button"""
    t = np.arange(int(total * ASR)) / ASR; out = np.zeros_like(t); off = np.cumsum([0] + [d for d, _ in TIM]); st8 = 60 / 120 / 2
    lvl = np.interp(t, [0, off[1], off[1] + 1.2, off[2] - .2, off[2], off[3] - .3, off[3], off[4], off[4] + .2, off[5] - .2, off[5], off[6], off[7], off[7] + .1, off[8] - 1.8, off[8]], [.5, .5, .8, 1.0, .8, .9, .3, .5, 1.05, 1.15, .55, .6, 1.1, .8, .9, 0])
    seq = [146.83, 146.83, 174.61, 146.83, 220.0, 146.83, 174.61, 164.81]; root = [73.42, 73.42, 58.27, 65.41]
    for k in range(int(total / st8)):
        i0 = int(k * st8 * ASR); L = min(int(.24 * ASR), len(t) - i0)
        if L <= 0: break
        tt = np.arange(L) / ASR; f = seq[k % 8] * (1 if (k // 32) % 2 == 0 else (.7937 if (k // 16) % 2 else .8909)); x = sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2, 3, 4, 5)); out[i0:i0 + L] += .075 * x * np.exp(-tt / .09) * (1.25 if k % 4 == 0 else .85)
        if k % 8 in (0, 3, 6): M = min(int(.5 * ASR), len(t) - i0); q = np.arange(M) / ASR; out[i0:i0 + M] += (.42 if k % 8 == 0 else .24) * np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-q / .03)) / ASR) * np.exp(-q / .16)
    bar = 8 * st8
    for k in range(int(total / bar) + 1):
        i0 = int(k * bar * ASR); i1 = min(len(t), int((k + 1) * bar * ASR + .3 * ASR)); 
        if i0 >= len(t): break
        tt = t[i0:i1] - t[i0]; e = np.clip(tt / .3, 0, 1) * np.clip((tt[-1] - tt) / .3, 0, 1); r = root[k % 4]; out[i0:i1] += .07 * e * sum(np.sin(2 * np.pi * r * h * tt * (1 + dd)) / h for h in (1, 2, 3, 4) for dd in (-.003, .003)) + .03 * e * (np.sin(2 * np.pi * r * 3 * tt) + np.sin(2 * np.pi * r * 4.757 * tt))
    g = np.ones_like(t); f = int(.05 * ASR)
    for a, b in drops:
        i0, i1 = int(max(0, a) * ASR), int(b * ASR); g[i0:i1] = 0; g[max(0, i0 - f):i0] = np.minimum(g[max(0, i0 - f):i0], np.linspace(1, 0, len(g[max(0, i0 - f):i0]))); g[i1:i1 + f] = np.minimum(g[i1:i1 + f], np.linspace(0, 1, len(g[i1:i1 + f])))
    return np.tanh(out * lvl * 1.2) * g * .50

def sfx_events(i):
    CUR[0] = i; dur = TIM[i][0]; E = []; D = []; nm = SCRIPT[i][0].__name__; X = EVN
    if nm == 'f_hook': T1, T2 = X['cut1'], X['cut2']; TT = X['ear']['tear']; H = X['ship']['hit']; E += [(0, 'sea', .5, dict(d=T1)), (0, 'riser', .5, dict(d=H)), (H - .03, 'kaboom', 1.3, dict(d=.15)), (H + .1, 'creak', .6, dict(d=.8)), (T1, 'drum', 1.1, dict(d=TT)), (T1 + TT - .02, 'rip', 1.3, {}), (T1 + TT, 'tinnitus', .42, dict(d=dur - T1 - TT + .4))]; D.append((0, dur - .15))
    elif nm == 'f_kra': B_ = X['erupt']['blast']; E += [(0, 'rumble', .9, dict(d=B_ - .16)), (0, 'sea', .35, dict(d=B_ - .1)), (.55, 'thunder', .6, {}), (1.35, 'thunder', .55, {}), (B_ - .9, 'riser', .5, dict(d=.75)), (B_ - .01, 'kaboom', 1.45, dict(d=max(2.6, dur - B_ + .4))), (X['erupt']['pass'] - .02, 'shock', 1.0, {})]; D.append((B_ - .18, B_ + .5))
    elif nm == 'f_db': S_ = X['gauge']['spike']; C_ = X['gauge']['crack']; E += [(0, 'steam', .3, dict(d=1.6)), (S_ - .03, 'needle', 1.0, {}), (S_, 'boom', .9, {}), (S_ + .05, 'creak', .7, dict(d=1.0)), (C_, 'crack', 1.0, {}), (C_ + .05, 'steam', .5, dict(d=2.2)), (wt(0, '172 decibels') - .1, 'whoomp', .8, {}), (wt(1, 'jackhammer') - .05, 'pop', .4, {}), (wt(1, '100') + .35, 'stamp', .7, {})]
    elif nm == 'f_far': E += [(0, 'beach', .8, dict(d=dur + .2))]; [E.extend([(b, 'cannon', 1.3 if k == len(X['glass']['booms']) - 1 else 1.0, {}), (b + .06, 'tinkle', .28, {})]) for k, b in enumerate(X['glass']['booms'])]; D.append((0, dur - .1))
    elif nm == 'f_globe': laps = [next(q / 100 for q in range(2000) if lapcount(q / 100, X['globe']['dur']) >= k) for k in (.5, 1, 1.5, 2, 2.5, 3)]; E += [(max(0, b - .6), 'wpass', 1.0 - .10 * k, {}) for k, b in enumerate(laps)] + [(0, 'boom', .8, {})]
    elif nm == 'f_limit': tl = wt(1, 'vacuum') - .03; E += [(0, 'tone', .55, dict(d=tl + .05, cut=tl)), (wt(1, '194 decibels') + .5, 'stamp', .7, {})]; D.append((tl - .02, dur + .02))
    elif nm == 'f_shock': T = X['wall']['dur']; E += [(X['wall']['front'], 'rush', 1.0, dict(d=T - X['wall']['front'])), (T - .02, 'shock', 1.1, {}), (T, 'kaboom', .8, dict(d=1.4)), (T + X['dome']['pass'] - .02, 'shock', 1.2, {})]; D.append((T - .02, T + .4))
    elif nm == 'f_end':
        W = X['end']['worse']; n = X['end']['nfw']; E += [(max(0, -.75 + k * X['end']['fwdt']), 'fw', .55, {}) for k in range(n) if -.75 + k * X['end']['fwdt'] >= -.05 and -.75 + k * X['end']['fwdt'] < W] + [(.1, 'whistle', .5, {}), (1.0, 'whistle', .45, {}), (W - .01, 'kaboom', 1.8, dict(d=max(2.4, dur - W + .5)))]; D.append((W - .12, dur + .2))
    return E, D
