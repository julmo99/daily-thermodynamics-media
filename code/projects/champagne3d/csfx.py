def s_cork(d=1.3):
    t = _t(d); x = np.sin(2 * np.pi * np.cumsum(240 * np.exp(-t / .03) + 70) / ASR) * np.exp(-t / .07) + .9 * _bp(RNG.standard_normal(len(t)), 500, 5200) * np.exp(-t / .012) + .30 * _hp(RNG.standard_normal(len(t)), 2600) * np.exp(-t / .30)
    return _norm(x, 1.0)
def s_jet(d=3.0):
    t = _t(d); e = np.clip(t / .05, 0, 1) * np.clip((d - t) / .5, 0, 1); return _norm(e * (_bp(RNG.standard_normal(len(t)), 700, 7000) + .5 * _lp(RNG.standard_normal(len(t)), 260)) * (.85 + .15 * np.sin(2 * np.pi * 21 * t)), .5)
def s_fizz(d=3.0):
    t = _t(d); e = np.clip(t / .2, 0, 1) * np.clip((d - t) / .3, 0, 1); return _norm(e * _hp(RNG.standard_normal(len(t)), 3500) * (.25 + (RNG.random(len(t)) > .985)), .4)
def s_whiz(d=.8):
    t = _t(d); u = t / d; f = 900 - 520 * u; return _norm((_bp(RNG.standard_normal(len(t)), 400, 3000) + .35 * np.sin(2 * np.pi * np.cumsum(f) / ASR)) * np.exp(-((u - .55) / .2) ** 2), .8)
def s_creak(d=.9):
    t = _t(d); x = np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(2 * np.pi * 3 * t)) / ASR) * (np.sin(2 * np.pi * 27 * t) > .3) ; return _norm(_bp(x, 200, 2500) * np.sin(np.pi * t / d), .4)
SND.update(cork=s_cork, jet=s_jet, fizz=s_fizz, whiz=s_whiz, creak=s_creak)
def sfx_events(i):
    CUR[0] = i; dur = TIM[i][0]; E = []; D = []; nm = SCRIPT[i][0].__name__
    if nm == 'f_hook': E += [(0, 'cork', 1.0, {}), (.04, 'jet', .45, dict(d=1.8)), (dur - .75, 'whiz', .9, {}), (dur - .3, 'whoosh', .6, {})]; D.append((0, .5))
    elif nm == 'f_press': E += [(.1, 'creak', .5, dict(d=1.2)), (wt(0, 'pressure') - .3, 'riser', .5, dict(d=1.4)), (wt(0, '3×') - .05, 'pop', .4, {}), (dur - .8, 'creak', .5, {}), (wt(0, 'pressure'), 'heart', .5, {})]
    elif nm == 'f_pop': tk = wt(0, 'cork') - .12; E += [(0, 'creak', .5, {}), (max(0, tk - .9), 'riser', .5, dict(d=.9)), (tk - .01, 'cork', 1.2, {}), (tk, 'boom', .7, {}), (tk + .05, 'jet', .5, dict(d=dur - tk))]; D.append((tk - .25, tk + .25))
    elif nm == 'f_jet': tb = wt(1, 'breaks'); E += [(0, 'jet', .5, dict(d=dur)), (max(0, tb - .8), 'riser', .6, dict(d=.8)), (tb - .02, 'boom', 1.0, {}), (tb, 'whoomp', .8, {}), (tb + .16, 'boom', .5, {})]; D.append((tb - .2, tb + .1))
    elif nm == 'f_ice': E += [(0, 'jet', .22, dict(d=dur)), (wt(0, 'cold'), 'ice', .7, {}), (wt(0, 'freezes'), 'ice', .8, {}), (wt(0, 'freezes') + .33, 'stamp', .6, {}), (.6, 'ice', .4, {})]
    elif nm == 'f_eye': te = TIM[i][1][0][1]; E += [(0, 'slowmo', .7, dict(d=.9)), (.7, 'heart', .7, {}), (1.5, 'heart', .75, {}), (2.2, 'heart', .8, {}), (te - .5, 'whiz', .5, {}), (te, 'heart', .9, {}), (wt(1, 'blink') - .05, 'stamp', .8, {}), (wt(1, 'blink'), 'boom', .6, {})]; D.append((0, wt(1, 'blink')))
    elif nm == 'f_chill': E += [(0, 'whoosh', .4, {}), (wt(0, 'chill') - .05, 'ice', .8, {}), (.9, 'ice', .5, {}), (0, 'fizz', .3, dict(d=dur)), (wt(0, '40') - .05, 'ding', .5, {})]
    elif nm == 'f_safe':
        E += [(0, 'whoosh', .3, {})] + [(wt(k, w) - .05, 'pop', .45, {}) for k, w in ((0, 'away'), (0, 'Towel'), (1, 'twist'))] + [(wt(0, 'Towel') - .6, 'whoosh', .35, {}), (wt(1, 'twist') + .1, 'creak', .4, dict(d=1.3)), (dur - 1.35, 'hiss', .5, dict(d=.7)), (dur - 1.2, 'ding2', .45, {})]
    return E, D
