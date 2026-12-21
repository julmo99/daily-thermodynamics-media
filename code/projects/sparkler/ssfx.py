def s_fizz(d=3.0):
    t = _t(d); env = np.clip(t / 0.2, 0, 1) * np.clip((d - t) / 0.3, 0, 1)
    cr = _hp(RNG.standard_normal(len(t)), 2500) * (0.4 + 0.6 * (RNG.random(len(t)) > 0.985))
    return _norm(env * (cr + 0.3 * _bp(RNG.standard_normal(len(t)), 300, 1200)), 0.5)
def s_tick2(d=0.12):
    t = _t(d); return _norm(np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.02), 0.4)
SND.update(fizz=s_fizz, tick2=s_tick2)

def sfx_events(i):
    CUR[0] = i; dur = TIM[i][0]; E = []; DROPS = []
    nm = SCRIPT[i][0].__name__
    if nm == 'f_hook':
        E += [(0.0, 'fizz', 0.8, dict(d=dur + 0.1)), (wt(0, 'thousand') - 0.05, 'pop', 0.4, {}), (wt(1, 'hand') - 0.05, 'stamp', 0.5, {})]
    elif nm == 'f_drop':
        E += [(0.0, 'slowmo', 0.7, dict(d=0.8)), (0.3, 'fizz', 0.35, dict(d=dur)), (wt(0, 'iron') + 0.2, 'crackle', 0.5, dict(d=1.0)), (wt(1, 'glass') - 0.05, 'pop', 0.4, {})]
        DROPS.append((0.0, 0.7))
    elif nm == 'f_salt':
        E += [(0.0, 'fizz', 0.3, dict(d=dur)), (wt(0, 'salt') - 0.1, 'ice', 0.5, {})]
    elif nm == 'f_heat':
        E += [(0.0, 'fizz', 0.25, dict(d=dur)), (wt(0, 'temperature') - 0.1, 'riser', 0.4, dict(d=0.7)), (wt(1, 'Heat') - 0.05, 'pop', 0.4, {}), (wt(2, 'none') - 0.05, 'stamp', 0.6, {})]
        DROPS.append((wt(2, 'none') - 0.3, wt(2, 'none')))
    elif nm == 'f_tea':
        tt = wt(0, 'tea')
        E += [(0.0, 'fizz', 0.25, dict(d=dur)), (tt - 0.05, 'pour', 0.4, dict(d=0.9)) if 'pour' in SND else (tt, 'pop', 0.4, {}), (tt, 'riser', 0.5, dict(d=0.9)), (wt(0, '50,000') - 0.05, 'boom', 0.6, {}), (wt(0, '50,000'), 'stamp', 0.6, {})]
    elif nm == 'f_cool':
        E += [(0.0, 'fizz', 0.3, dict(d=dur)), (0.3, 'slowmo', 0.5, dict(d=0.6)), (dur - 1.4, 'tick2', 0.6, {}), (dur - 1.35, 'sizzle', 0.25, dict(d=0.3))]
    elif nm == 'f_wire':
        E += [(0.0, 'fizz', 0.4, dict(d=0.6)), (wt(1, 'red') - 0.05, 'heart', 0.5, {}), (wt(1, 'burns') - 0.05, 'stamp', 0.7, {}), (wt(1, 'burns'), 'boom', 0.5, {})]
    elif nm == 'f_bucket':
        tb = wt(0, 'bucket')
        E += [(0.0, 'whoosh', 0.4, {}), (tb + 0.25, 'splash', 0.6, {}), (tb + 0.3, 'hiss', 0.9, dict(d=1.8)), (wt(0, 'water') + 0.1, 'ding2', 0.5, {})]
    return E, DROPS
