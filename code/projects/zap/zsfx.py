def s_rustle(d=1.2):
    t = _t(d); env = np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.2, 0, 1) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3 * t)))
    return _norm(env * _bp(RNG.standard_normal(len(t)), 1500, 7000), 0.5)
def s_crack(d=0.5):
    t = _t(d); x = _hp(RNG.standard_normal(len(t)), 1800) * np.exp(-t / 0.012)
    x += 0.6 * np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.05) + 0.4 * _bp(RNG.standard_normal(len(t)), 3000, 9000) * np.exp(-t / 0.004)
    return _norm(x, 0.95)
def s_buzz(d=2.0):
    t = _t(d); env = np.clip(t / 0.3, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    return _norm(env * (np.sign(np.sin(2 * np.pi * 100 * t)) * 0.3 + _bp(RNG.standard_normal(len(t)), 2000, 6000) * 0.4), 0.35)
SND.update(rustle=s_rustle, crack=s_crack, buzz=s_buzz)

def sfx_events(i):
    CUR[0] = i; dur = TIM[i][0]; E = []; DROPS = []
    nm = SCRIPT[i][0].__name__
    E.append((0.0, 'air', 0.25, dict(d=dur + 0.1)))
    if nm == 'f_hook':
        ts = wt(0, 'shock')
        E += [(ts - 0.04, 'crack', 1.0, {}), (ts, 'boom', 0.4, {}), (ts + 0.02, 'stamp', 0.4, {})]
    elif nm == 'f_you':
        E += [(0.0, 'whoosh', 0.5, {}), (wt(0, 'car') - 0.05, 'stamp', 0.5, {}), (wt(1, 'you') - 0.05, 'boom', 0.5, {})]
    elif nm == 'f_rub':
        t0 = wt(0, 'Sliding')
        E += [(t0 - 0.05, 'rustle', 0.8, dict(d=1.4)), (t0 - 0.05, 'stamp', 0.4, {}), (wt(0, 'electrons') - 0.05, 'pop', 0.5, {}), (wt(0, 'electrons') + 0.3, 'pop', 0.4, {})]
    elif nm == 'f_sit':
        E += [(wt(1, 'Nothing') - 0.05, 'ding', 0.4, {})]
        DROPS.append((wt(1, 'Nothing') - 0.2, dur))
    elif nm == 'f_stand':
        ts = wt(0, 'stand'); t10 = wt(1, '10,000')
        E += [(ts - 0.1, 'rustle', 0.6, dict(d=1.0)), (ts, 'riser', 0.6, dict(d=max(0.6, t10 - ts))), (t10 - 0.05, 'boom', 0.6, {}), (t10, 'buzz', 0.3, dict(d=dur - t10 + 0.2))]
    elif nm == 'f_spark':
        tsp = keys()['gsp'] - G(5, 0)
        E += [(0.0, 'buzz', 0.25, dict(d=max(0.5, tsp - 0.3))), (tsp - 0.35, 'slowmo', 0.8, dict(d=0.6)), (tsp + 0.35, 'crack', 1.0, {}), (tsp + 0.4, 'boom', 0.6, {}),
              (tsp + 0.9, 'heart', 0.5, {}), (tsp + 1.7, 'heart', 0.4, {})]
        DROPS.append((tsp - 0.3, dur))
    elif nm == 'f_dry':
        E += [(wt(0, 'dry') - 0.05, 'pop', 0.4, {}), (wt(0, 'nowhere') - 0.05, 'stamp', 0.4, {})]
    elif nm == 'f_fix':
        E += [(0.0, 'whoosh', 0.5, {}), (wt(0, 'grab') - 0.05, 'click', 0.6, {}), (wt(0, 'hold') + 0.2, 'rustle', 0.5, dict(d=1.0)),
              (wt(1, 'No') - 0.05, 'stamp', 0.7, {}), (wt(1, 'No') + 0.1, 'ding2', 0.5, {})]
    return E, DROPS
