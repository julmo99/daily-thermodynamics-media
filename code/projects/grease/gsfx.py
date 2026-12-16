def sfx_events(i):
    CUR[0] = i; dur = TIM[i][0]; E = []; DROPS = []
    nm = SCRIPT[i][0].__name__
    if nm == 'f_hook':
        E += [(0.0, 'roar', 0.45, dict(d=dur + 0.1)), (0.0, 'crackle', 0.4, dict(d=dur)), (wt(1, 'water') - 0.05, 'pop', 0.4, {})]
    elif nm == 'f_slow':
        ts = wt(0, 'slow')
        E += [(0.0, 'roar', 0.35, dict(d=max(0.3, ts))), (ts - 0.15, 'slowmo', 0.9, dict(d=1.2)), (ts + 0.4, 'heart', 0.5, {})]
        DROPS.append((ts - 0.1, dur + 0.1))
    elif nm == 'f_sink':
        E += [(0.0, 'air', 0.3, dict(d=dur)), (wt(1, 'heavier') - 0.08, 'drip', 0.6, {}), (wt(1, 'heavier'), 'splash', 0.35, {}), (0.6, 'heart', 0.4, {}), (2.6, 'heart', 0.4, {})]
        DROPS.append((0.0, dur + 0.1))
    elif nm == 'f_flash':
        tf = wt(0, 'flashes')
        E += [(0.0, 'air', 0.3, dict(d=dur)), (tf - 0.05, 'hiss', 0.8, dict(d=1.6)), (tf - 0.02, 'boom', 0.45, {}), (wt(0, 'steam') - 0.05, 'stamp', 0.5, {})]
        DROPS.append((0.0, tf - 0.1))
    elif nm == 'f_expand':
        tb = wt(0, 'becomes')
        E += [(0.0, 'hiss', 0.4, dict(d=dur)), (0.0, 'riser', 0.45, dict(d=max(0.5, tb))), (tb - 0.04, 'whoomp', 0.9, {}), (tb - 0.02, 'boom', 0.7, {}), (tb, 'hiss', 0.7, dict(d=1.5)), (wt(1, 'bathtubs') - 0.05, 'pop', 0.4, {})]
        DROPS.append((max(0, tb - 0.5), tb - 0.03))
    elif nm == 'f_blast':
        tb = wt(0, 'blasts')
        E += [(tb - 0.05, 'whoomp', 0.9, {}), (tb, 'boom', 0.7, {}), (tb + 0.1, 'sizzle', 0.5, dict(d=dur - tb)), (wt(0, 'millions') - 0.05, 'stamp', 0.5, {})]
    elif nm == 'f_fireball':
        E += [(0.0, 'whoomp', 1.0, {}), (0.0, 'roar', 0.9, dict(d=dur + 0.2)), (0.05, 'boom', 0.8, {}), (wt(1, 'fireball') - 0.05, 'stamp', 0.7, {})]
    elif nm == 'f_lid':
        tl = wt(0, 'lid')
        E += [(0.0, 'whoosh', 0.5, {}), (0.1, 'roar', 0.4, dict(d=tl + 0.3)), (wt(0, 'heat') - 0.05, 'click', 0.8, {}), (tl + 0.2, 'stamp', 0.6, {}),
              (tl + 0.25, 'hiss', 0.3, dict(d=0.8)), (wt(1, 'fire') - 0.05, 'stamp', 0.7, {}), (wt(1, 'fire') + 0.1, 'ding2', 0.5, {})]
    return E, DROPS
