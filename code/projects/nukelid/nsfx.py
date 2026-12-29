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
def s_beep(d=2.8):                                    # Sputnik
    t = _t(d); return _norm(np.sin(2 * np.pi * 1120 * t) * ((t % .6) < .3) * np.clip(((t % .6)) / .01, 0, 1) * np.clip((.3 - (t % .6)) / .01, 0, 1), .35)
def s_void(d=4.5):
    t = _t(d); return _norm((np.sin(2 * np.pi * 55 * t) + .6 * np.sin(2 * np.pi * 82.4 * t + 1) + .35 * np.sin(2 * np.pi * 329.6 * t + 2 * np.sin(2 * np.pi * .3 * t)) * .5) * np.clip(t / 1.0, 0, 1) * np.clip((d - t) / .8, 0, 1), .5)
def s_creak(d=.9):
    t = _t(d); x = np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(2 * np.pi * 3 * t)) / ASR) * (np.sin(2 * np.pi * 27 * t) > .3) ; return _norm(_bp(x, 200, 2500) * np.sin(np.pi * t / d), .4)
SND.update(creak=s_creak, clang=s_clang, arc=s_arc, fall=s_fall, ticker=s_ticker, btn=s_btn, rush=s_rush, nuke=s_nuke, shoot=s_shoot, film=s_film, plasma=s_plasma, beep=s_beep, void=s_void)
def music2(total, drops):
    """tense film score: ostinato in D minor, taiko, growing pads; silent around the button"""
    t = np.arange(int(total * ASR)) / ASR; out = np.zeros_like(t); off = np.cumsum([0] + [d for d, _ in TIM]); st8 = 60 / 120 / 2
    lvl = np.interp(t, [0, off[1], off[2] - .3, off[2], off[3] - .9, off[3], off[4] + 1, off[4] + 1.3, off[5], off[7], off[8], off[8] + 2.2, off[9] - 1.6, off[9]], [.75, .6, .85, .55, .3, .9, .9, 1.0, .8, 1.1, .35, .45, .9, 0])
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
    if nm == 'f_hook': E += [(0, 'whoosh', .8, {}), (X['hook']['slam'] - .02, 'clang', 1.5, {}), (X['hook']['slam'], 'boom', .8, {}), (wt(0, 'nuclear bomb') - 1.0, 'riser', .5, dict(d=.95)), (wt(0, 'nuclear bomb') - .05, 'nuke', .95, dict(d=1.6)), (wt(0, 'nuclear bomb') - .03, 'shoot', .6, {})]
    elif nm == 'f_dive': W = X['weld']['dur']; TB = X['dive']['bomb']; E += [(0, 'arc', .55, dict(d=W + .05)), (wt(0, 'one-ton') - .1, 'stamp', .5, {}), (W - .05, 'whoosh', .8, {}), (W, 'fall', 1.0, dict(d=TB)), (W + TB - .02, 'boom', 1.0, {}), (W + TB + .1, 'heart', 1.1, {}), (W + TB + .65, 'heart', 1.1, {})]
    elif nm == 'f_cam': T = X['camr']['dur']; P = X['button']['press']; E += [(0, 'ticker', .7, dict(d=T)), (wt(0, 'watches'), 'click', .5, {}), (T - .02, 'whoosh', .4, {}), (T + .2, 'heart', 1.0, {}), (T + .65, 'heart', 1.1, {}), (T + P - .06, 'btn', 1.4, {}), (T + P + .3, 'slowmo', .6, dict(d=.6))]; D.append((T, dur + .1))
    elif nm == 'f_blast': E += [(0, 'rush', .85, dict(d=dur)), (0, 'boom', 1.0, {}), (dur - 1.2, 'riser', .6, dict(d=1.2))]
    elif nm == 'f_gone': T = X['launch']['dur']; G = X['launch']['gone']; E += [(0, 'hiss', .7, dict(d=G)), (.0, 'creak', .8, dict(d=G)), (max(0, G - .7), 'riser', .6, dict(d=.7)), (G - .02, 'nuke', 1.25, {}), (G, 'shoot', .9, {}), (T, 'film', .9, dict(d=.75)), (wt(1, 'one single frame') - .05, 'stamp', .8, {})]; D.append((0, G + .15))
    elif nm == 'f_speed': E += [(0, 'whoosh', .6, {}), (0, 'plasma', .45, dict(d=dur)), (wt(0, '6×') - .1, 'whoomp', .8, {}), (wt(1, '2 seconds') + .28, 'ding', .5, {}), (wt(1, 'space') - .9, 'riser', .35, dict(d=1.0))]
    elif nm == 'f_heat': E += [(0, 'plasma', .75, dict(d=dur)), (wt(0, 'air') - .1, 'whoosh', .5, {}), (wt(1, 'crushed') - .7, 'riser', .6, dict(d=.8)), (wt(1, 'crushed'), 'whoomp', 1.0, {}), (wt(1, 'surface of the Sun') + .4, 'stamp', .4, {})]
    elif nm == 'f_star': E += [(0, 'shoot', .35, dict(d=2.0)), (.1, 'void', .7, dict(d=dur + .6)), (2.35, 'whoomp', .5, {}), (2.5, 'ice', .5, {}), (2.8, 'ice', .35, {})]
    elif nm == 'f_end': E += [(.3, 'void', .6, dict(d=4.0)), (wt(1, 'survived') - .1, 'heart', .7, {}), (wt(1, 'manhole cover') - .1, 'pop', .4, {}), (wt(1, 'Sputnik') - .1, 'beep', .55, {}), (wt(1, '38 days') - .05, 'stamp', 1.0, {}), (wt(1, '38 days'), 'boom', .7, {}), (dur - .9, 'whoosh', .8, {})]
    return E, D
