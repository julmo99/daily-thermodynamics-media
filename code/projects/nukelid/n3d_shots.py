# ================================================================= shots
cam.clip_end = 1e5; cam.clip_start = .01
def hold(fr): return 0
if SHOT == 'hook':                                   # the lid slams onto the shaft (already falling in frame 0)
    desert(); z = rig(); L = lid(); ds = Seq('dust', 12, .55, (0, .95, .20), 1.7, 0, .95); ds2 = Seq('dust', 9.5, .5, (0, -.95, .20), 1.7, 0, .8); sm, _, _ = emis('spk', (1, .55, .15), 60); SP = Sparks(90, sm, (.004, .010)); TI = E['slam']
    def upd(t):
        u = t - TI; zz = z + (max(0, -u) * 1.5 + max(0, -u) ** 2 * 11 if u < 0 else .05 * abs(math.sin(u * 17)) * math.exp(-u * 7)); L.location = (0, 0, zz); w = max(0, -u); L.rotation_euler = (.42 * w + (.05 * math.sin(u * 17) * math.exp(-u * 7) if u > 0 else 0), -.55 * w, .5 - .9 * w)
        ds.set(u * 30 * 1.05 if u >= 0 else -1, .95 * clamp(1.6 - u * .45)); ds2.set(u * 30 * 1.0 if u >= 0 else -1, .75 * clamp(1.5 - u * .5)); SP.set(u, lambda tb: Vector((LR * math.cos(tb * 991), LR * math.sin(tb * 991), z)), 4.2, .7, on=0 <= u < .75) if u >= 0 else SP.set(0, None, on=False)
        k = eio(prog(t, 0, DUR)); a = lerp(-.42, -.10, k); r = lerp(3.3, 4.3, eout(prog(t, 0, DUR))); sh = .05 * math.exp(-max(u, 0) * 6) * (u > 0)
        look(Vector((r * math.sin(a), -r * math.cos(a), lerp(.98, 1.32, k))) + drift(t, .012) + Vector((sh * math.sin(t * 83), 0, sh * math.cos(t * 97))), (0, 0, lerp(1.62, 1.40, eio(prog(t, 0, TI + .3)))), 25, r - .5, .10); cam.dof.aperture_fstop = 4.0
        proj('lid', (0, 0, zz + .1))
if SHOT == 'weld':                                   # welding the rim shut
    desert(sun=(7, 235)); z = rig(); L = lid(); L.location = (0, 0, z); L.rotation_euler = (0, 0, .5); wr, ph, base = weldring(z + .02); sm, _, _ = emis('spk', (1, .62, .25), 90); SP = Sparks(330, sm, (.0022, .006)); lamp = point((0, 0, 0), 60, (.75, .86, 1), .03); core, cb_, _ = emis('core', (.85, .93, 1), 500); cr = ball(core); cr.scale = (.022,) * 3
    fume = Seq('col', 1.1, 640 / 384, (0, 0, z), .9, 0, .16)
    def A(t): return -2.35 + 1.45 * t / DUR
    def src(t): a = A(t); return Vector(((LR + .02) * math.cos(a), (LR + .02) * math.sin(a), z + .03))
    def upd(t):
        a = A(t); p = src(t); ph.default_value = (a / (2 * math.pi)) % 1.0; fl = .75 + .25 * math.sin(t * 170) * math.sin(t * 97); lamp.location = p + Vector((.05 * math.cos(a), .05 * math.sin(a), .04)); lamp.data.energy = 75 * fl; cr.location = p; cr.scale = (.024 * fl,) * 3; SP.set(t + 3, lambda tb: src(tb - 3), 2.9, .62, floor=.23); fume.o.location = p; fume.set(60 + t * 22)
        k = eio(t / DUR); b = a - .30 + .25 * k; r = lerp(2.3, 1.85, k); look(Vector((r * math.cos(b), r * math.sin(b), lerp(1.52, 1.75, k))) + drift(t, .008), p.lerp(Vector((0, 0, z + .1)), .35), 34, None, .1); cam.dof.focus_distance = (p - co.location).length; cam.dof.aperture_fstop = 2.0; proj('arc', p)
if SHOT == 'dive':                                   # plunge down the shaft to the bomb
    shaft(60); Bz = -57.5; g, led, pl = bomb(Bz); world_dark(); mv = point((0, 0, 0), 26, (1, .82, .62), .25); fl_, _, _ = steel('floor', (.12, .12, .12), .6); cyl(.62, .2, (0, 0, -60.1), fl_); ky = point((.34, -.28, Bz + 1.5), 34, (1, .86, .70), .12); rm = point((-.40, .30, Bz + .7), 20, (.45, .65, 1), .1); TB = E['bomb']
    def upd(t):
        u = prog(t, 0, TB); s_ = u * u * (3 - 2 * u); s_ = lerp(u, s_, .75); zc = lerp(-.5, Bz + 1.62, s_) - .22 * eio(prog(t, TB, DUR)); sp = max(0, zc - (Bz + 1.8))
        co.location = Vector((.10 * math.sin(t * 2.1) * (1 if sp > 1 else .5), -.16 + .05 * math.cos(t * 1.7), zc)); roll = 2.2 * eio(prog(t, 0, TB + .3)) + .12 * prog(t, TB, DUR); look(co.location, (0, 0, zc - 4 if sp > 2 else Bz), 21, None, .1, roll); cam.dof.focus_distance = max(.8, min(6., zc - Bz - .4)); cam.dof.aperture_fstop = 5.6 if sp > 2 else 2.8
        mv.location = (0, 0, zc - .8); mv.data.energy = 26 * clamp(sp / 4) + 3; b_ = max(0, math.sin(t * 9.0)) ** .5; led.default_value = 40 * b_; pl.energy = 4.5 * b_; proj('bomb', (0, 0, Bz + .4))
if SHOT == 'camr':                                   # high-speed film camera watching the lid
    desert(sun=(9, 235)); z = rig(); L = lid(); L.location = (0, 0, z); L.rotation_euler = (0, 0, .5); g = link(bpy.data.objects.new('camg', None)); C0 = Vector((1.5, -9.5, 1.62)); g.location = C0; g.rotation_euler = (0, 0, math.atan2(-(0 - C0.x), 0 - C0.y))
    bd = steel('cb', (.10, .105, .11), .0, .38, 6, .05)[0]; sv = plain('sv', (.62, .62, .64), .22, 1.); rb = plain('rb', (.02, .02, .02), .6); gl = mat('gl', Base_Color=(.02, .03, .06, 1), Roughness=.03, Coat_Weight=1.0)[0]; wd = plain('wd', (.35, .19, .08), .45)
    box(.17, .36, .25, (0, 0, 0), bd, g, .015); box(.178, .20, .10, (0, .02, -.03), sv, g, .006); cyl(.062, .17, (0, .18, .02), bd, g, (-math.pi / 2, 0, 0)); cyl(.070, .03, (0, .33, .02), sv, g, (-math.pi / 2, 0, 0)); cyl(.052, .006, (0, .358, .02), gl, g, (-math.pi / 2, 0, 0)); cyl(.03, .16, (.115, -.06, .07), bd, g, (-math.pi / 2, 0, 0)); cyl(.022, .03, (.115, -.085, .07), rb, g, (-math.pi / 2, 0, 0))
    reels = []
    for yy in (-.135, .135):
        cyl(.128, .085, (-.0425, yy, .255), bd, g, (0, math.pi / 2, 0)); q = link(bpy.data.objects.new('r', None), g); q.location = (.046, yy, .255); q.rotation_euler = (0, math.pi / 2, 0); reels.append(q); lathe('rim', [(.100, 0), (.120, 0), (.120, .010), (.100, .010), (.100, 0)], sv, 64, parent=q); lathe('hub', [(0, .016), (.03, .014), (.032, 0)], sv, 32, parent=q)
        for k in range(3): o = box(.10, .022, .008, (.066 * math.cos(k * 2.094), .066 * math.sin(k * 2.094), .005), sv, q, .002, (0, 0, k * 2.094))
    lm, lb, _ = emis('rec', (1, .04, .02), 0); o = ball(lm); o.parent = g; o.scale = (.011,) * 3; o.location = (.087, -.13, .085); lbs = lb.inputs['Emission Strength']
    for k in range(3): a = math.pi / 2 + k * 2.094; curve('leg', [(0, 0, -.13), (.62 * math.cos(a), .62 * math.sin(a), -1.62)], .021, wd, g); curve('leg', [(.02 * math.cos(a), .02 * math.sin(a), -.13), (.40 * math.cos(a), .40 * math.sin(a), -1.09)], .028, sv, g)
    cyl(.06, .05, (0, 0, -.17), sv, g); curve('cbl', [(-.05, -.18, -.05), (-.12, -.35, -.35), (-.1, -.4, -.9), (.1, -.6, -1.55)], .008, rb, g)
    def upd(t):
        k = eio(t / DUR); [setattr(q, 'rotation_euler', (0, math.pi / 2, -(t ** 2 * 3.2 + t * 2))) for q in reels]; lbs.default_value = 60 if math.sin(t * 8) > -.2 else 1
        g.location = C0 + Vector((0, 0, .0012 * math.sin(t * 120))); p = C0 + Vector((lerp(1.10, .72, k), lerp(-1.25, -1.45, k), lerp(.10, .42, k))) + drift(t, .008); look(p, C0.lerp(Vector((0, 0, 1.0)), .10) + Vector((lerp(.02, -.06, k), 0, .02)), 30, None, .1); rk = eio(prog(t, DUR * .55, DUR * .85)); cam.dof.focus_distance = lerp((C0 - p).length, (Vector((0, 0, 1)) - p).length, rk); cam.dof.aperture_fstop = 1.6; proj('lid', (0, 0, z + .1)); proj('rec', g.matrix_world @ Vector((.087, -.13, .085)))
if SHOT == 'button':                                 # the button
    world_dark((.010, .012, .018)); pn, _, _ = steel('panel', (.20, .23, .22), .06, .45, 9, .05); box(1.2, .9, .06, (0, 0, -.03), pn, bev=.01); rd, rb_, _ = mat('red', Base_Color=(.55, .004, .003, 1), Roughness=.22, Coat_Weight=.8); rb_.inputs['Emission Color'].default_value = (1, .02, .01, 1); ch = plain('chr', (.75, .75, .77), .14, 1.); blk = plain('bl', (.015, .015, .015), .5)
    lathe('col', [(.052, 0), (.078, 0), (.080, .004), (.080, .022), (.072, .030), (.058, .030), (.054, .024), (.054, 0)], ch, 96); B_ = lathe('btn', smooth_prof([(.0, .062), (.02, .0615), (.038, .057), (.048, .047), (.050, .036), (.050, -.02)], 6), rd, 96)
    def dr(im, d): d.rounded_rectangle([6, 6, 1018, 250], 26, outline=(236, 226, 200, 255), width=8); d.text((512, 128), 'FIRE', font=fnt(190), fill=(236, 226, 200, 255), anchor='mm'); spatter(im, .3, 3)
    quad(.20, .05, img_mat('fire', pic('fire', 1024, 256, dr), .6), (0, .135, .0008))
    lamps = []
    for k in range(5): m_, b_, _ = emis(f'l{k}', ((.1, 1, .25) if k < 4 else (1, .6, .05)), 14); o = ball(m_); o.scale = (.012, .012, .010); o.location = (-.13 + .065 * k, .225, .004); lathe('lr', [(.013, 0), (.018, 0), (.018, .006), (.013, .006)], ch, 32).location = (-.13 + .065 * k, .225, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(.012, .006, (sx * .20, sy * .27, 0), ch)
        lathe('tg', [(.0, .05), (.007, .05), (.005, .0), (.016, 0), (.016, .008)], ch, 24).location = (sx * .15, -.02, 0)
    # gloved finger: leather-covered capsule chain (metaballs)
    lea, lb_, ln = mat('leather', Base_Color=(.030, .020, .015, 1), Roughness=.42); n = nd(ln, 'ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value = 260; tc = nd(ln, 'ShaderNodeTexCoord'); ln.links.new(tc.outputs['Object'], n.inputs['Vector']); n2 = nd(ln, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 34; n2.inputs['Detail'].default_value = 5; ln.links.new(tc.outputs['Object'], n2.inputs['Vector']); bp = nd(ln, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .20; bp.inputs['Distance'].default_value = .003; ln.links.new(math_(ln, 'ADD', math_(ln, 'MULTIPLY', n.outputs[0], .5), n2.outputs[0]), bp.inputs['Height']); ln.links.new(bp.outputs[0], lb_.inputs['Normal'])
    mb = bpy.data.metaballs.new('hand'); mb.resolution = mb.render_resolution = .0045; mb.threshold = .12; mb.materials.append(lea); H = link(bpy.data.objects.new('hand', mb))
    def seg_(p, q, r0, r1, n=9):
        for i in range(n): u = i / (n - 1); e = mb.elements.new(); e.co = Vector(p).lerp(Vector(q), u); e.radius = lerp(r0, r1, u) * 1.55
    seg_((0, 0, .013), (.004, -.020, .042), .0125, .0140, 5); seg_((.004, -.020, .042), (.008, -.050, .066), .0145, .0155, 6); seg_((.008, -.050, .066), (.014, -.105, .082), .0155, .0185, 8)      # index
    for k, (dx, l) in enumerate(((.030, 0), (.056, -.006), (.079, -.016))): seg_((.014 + dx, -.100, .078), (.012 + dx, -.055 + l, .066), .0175, .016, 6); seg_((.012 + dx, -.055 + l, .066), (.010 + dx, -.062 + l, .034), .0155, .0145, 5); seg_((.010 + dx, -.062 + l, .034), (.012 + dx, -.092 + l, .032), .0145, .013, 4)
    seg_((-.012, -.135, .066), (-.004, -.080, .040), .019, .0155, 6); seg_((-.004, -.080, .040), (.022, -.066, .030), .0155, .013, 4)                                                    # thumb
    for dx in (0, .026, .052, .075): seg_((.014 + dx, -.105, .080), (.024 + dx * .75, -.19, .086), .021, .027, 7)
    seg_((.05, -.18, .086), (.066, -.42, .13), .040, .046, 12); area((-.6, .3, .8), (0, 0, 0), .4, 9, (1, .82, .6)); area((.7, .5, .5), (0, 0, .02), .3, 6, (.45, .65, 1)); area((0, -.9, .5), (0, 0, .05), .3, 2.0, (1, .9, .8)); TP = E['press']
    def upd(t):
        dn = eio(prog(t, TP - .10, TP + .02)); ap = eio(prog(t, 0, TP - .18)); B_.location = (0, 0, -.020 * dn); H.location = Vector((lerp(.012, 0, ap), lerp(-.035, 0, ap), lerp(.075, .066, ap) - .020 * dn + (.002 * math.sin(t * 16) if t < TP - .15 else 0)))
        if t < TP - .18: H.location.z = lerp(.115, .068, ap)
        rb_.inputs['Emission Strength'].default_value = .12 + 1.5 * prog(t, TP, TP + .04); k = eio(t / DUR); look(Vector((lerp(-.30, -.23, k), lerp(-.27, -.20, k), lerp(.27, .20, k))) + drift(t, .002), (.008, .012, .034), 50, None, .1); cam.dof.aperture_fstop = 5.0; proj('btn', (0, 0, .05))
if SHOT == 'blast':                                  # fire front racing up the tube toward the camera
    world_dark(); shaft(60); fm = bpy.data.materials.new('front'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); tc = nd(nt, 'ShaderNodeTexCoord'); mp = nd(nt, 'ShaderNodeMapping'); nt.links.new(tc.outputs['Object'], mp.inputs[0]); n = nd(nt, 'ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 4.2; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .62; n.inputs['Distortion'].default_value = 1.1; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0]); r2 = math_(nt, 'POWER', math_(nt, 'ADD', math_(nt, 'POWER', sx.outputs[0], 2.), math_(nt, 'POWER', sx.outputs[1], 2.)), .5); v = nd(nt, 'ShaderNodeMath'); v.operation = 'ADD'; nt.links.new(math_(nt, 'SUBTRACT', math_(nt, 'MULTIPLY', n.outputs[0], 1.9), math_(nt, 'MULTIPLY', r2, .75)), v.inputs[0]); v.inputs[1].default_value = -.25
    cr = ramp(nt, v.outputs[0], [(.0, (.02, .003, .001)), (.2, (.35, .03, .004)), (.42, (1, .20, .02)), (.62, (1, .55, .12)), (.85, (1, .9, .6))]); em = nd(nt, 'ShaderNodeEmission'); nt.links.new(cr.outputs[0], em.inputs[0]); nt.links.new(math_(nt, 'ADD', .7, math_(nt, 'MULTIPLY', math_(nt, 'POWER', math_(nt, 'MAXIMUM', v.outputs[0], 0.), 2.5), 2.6)), em.inputs[1]); nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0])
    vs = []; fs = []; nr, na = 26, 96
    for i in range(nr):
        for j in range(na): r = .595 * i / (nr - 1); vs.append((r * math.cos(2 * math.pi * j / na), r * math.sin(2 * math.pi * j / na), 0))
    for i in range(nr - 1):
        for j in range(na): fs.append((i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na))
    me = bpy.data.meshes.new('fr'); me.from_pydata(vs, [], fs); me.materials.append(fm); [setattr(p, 'use_smooth', True) for p in me.polygons]; fr = link(bpy.data.objects.new('fr', me)); V0 = np.array(vs); pl = point((0, 0, 0), 900, (1, .5, .16), .3); sm, _, _ = emis('spk', (1, .5, .12), 45); em_ = [(ball(sm), R.uniform(0, 6.283), R.uniform(.1, .54), R.random(), R.uniform(.004, .013)) for _ in range(160)]
    def upd(t):
        u = prog(t, 0, DUR - .12); zc = lerp(-6.5, -1.6, eio(prog(t, 0, DUR))); zf = zc - lerp(34, .50, u ** .60 if u > 0 else 0) ; fr.location = (0, 0, zf); A = np.arctan2(V0[:, 1], V0[:, 0]); r = np.hypot(V0[:, 0], V0[:, 1]); h = .55 * (1 - (r / .6) ** 2) + .16 * np.sin(A * 3 + t * 13 + r * 9) * r / .6 + .10 * np.sin(A * 7 - t * 19) * r / .6 + .10 * np.sin(r * 22 - t * 26); P = V0.copy(); P[:, 2] = h; me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update()
        n.inputs['W'].default_value = t * 2.6; mp.inputs[1].default_value = (0, 0, -t * 3.0); v.inputs[1].default_value = lerp(-.38, .05, u); pl.location = (0, 0, zf + .9); pl.data.energy = lerp(60, 62, u) * (.85 + .15 * math.sin(t * 61))
        for o, a, q, ph, k in em_: d = (ph + t * 1.1) % 1; o.location = (q * math.cos(a + 2 * d), q * math.sin(a + 2 * d), zf + .4 + d * 5.5); o.scale = (k, k, k * 5); o.hide_render = zf + .4 + d * 5.5 > zc - .3
        sh = .006 + .035 * u ** 3; look(Vector((.05 + sh * math.sin(t * 91), -.05 + sh * math.cos(t * 77), zc)), (0, 0, zc - 5), 20, 3.0, .1, .5 * t / DUR); cam.dof.aperture_fstop = 11; proj('front', (0, 0, zf))
if SHOT in ('launch', 'fA', 'fB', 'fC', 'cover'):             # the lid leaves
    still = SHOT[0] == 'f' or SHOT == 'cover'; desert(sun=(9, 235)); z = rig(); L = lid(heat=not still); L.rotation_euler = (0, 0, .5); L.location = (0, 0, z)
    col = Seq('col', 8.6, 640 / 384, (0, .02, z - .25), 1.0, 13.0); col2 = Seq('col', 5.4, 640 / 384, (.05, -.10, z - .2), 1.0, 13.0, .85); bur = Seq('bur', 7.2, 320 / 768, (0, .05, z - .12), 1.0, 14.0); bur2 = Seq('bur', 5.0, 320 / 768, (0, -.72, z - .10), 1.0, 14.0, .8); ds = Seq('dust', 19, .55, (0, 2.2, .20), 1.8, 0, .95); ds2 = Seq('dust', 15, .5, (0, -1.7, .20), 1.8, 0, .85); PL = point((0, -.5, z + .6), 0, (1, .52, .18), .5); sm, _, _ = emis('spk', (1, .55, .15), 70); SP = Sparks(260, sm, (.006, .018)); TG = E.get('gone', .9)
    sh_, sb_, sn_ = emis('sheet', (1, .58, .2), 0.0); rg = lathe('leak', [(LR - .05, 0), (LR - .05, 1)], sh_, 96)
    def upd(t):
        if still: tau = {'fA': -1, 'fB': .15, 'fC': .75, 'cover': .24}[SHOT]; u = tau; lift = 0
        else: u = t - TG
        s0 = prog(t, .05, TG) if not still else (1 if u > 0 else 0)                                 # ultra slow motion: gas squeezes out below the lid
        if u < 0: lift = .42 * s0 ** 2.2; wob = .05 * s0
        else: lift = .42 + 95 * u ** 1.15 if not still else 4.0; wob = .05 + .12 * u if not still else .62
        L.location = (0, 0, z + lift); L.rotation_euler = (wob, wob * .6, .5)
        for o in [L] + list(L.children): o.hide_render = (lift > 60) or SHOT == 'fC'
        if root_heat[0]: root_heat[0].default_value = lerp(-2.0, -1.25, s0)
        q = s0 * 7 if u < 0 else 7 + u * 62; on = (not still) or u > 0
        rg.location = (0, 0, z); rg.scale = (1, 1, max(.001, min(lift, .5))); sb_.inputs['Emission Strength'].default_value = 40 * s0 if u < 0.05 and on and not still else 0; rg.hide_render = u > .05 or still
        col.set(-1 if u < 0 or not on else 3 + u * 66); col2.set(-1 if u < 0 or not on else 2 + u * 58); bur.set(q if on else -1); bur2.set(q * .9 if on else -1); d_ = -1 if (u < -.25 and not still) or not on else (u + .25) * 46; ds.set(d_); ds2.set(d_ * .92)
        PL.data.energy = (900 * s0 if u < 0 else 3200 * math.exp(-u * .35)) if on else 0; PL.location = (0, -.9, z + .3 + (1.6 if u > 0 else 0)); SP.set(max(0, u + .5) if on else 0, lambda tb: Vector((0, 0, z + .2)), 9 if u > 0 else 5, .8, on=on and u > -.4)
        if SHOT == 'cover': L.location = (.1, 0, z + 4.75); L.rotation_euler = (.75, -.22, 0); look(Vector((.6, -9.6, 1.5)), (0, 0, 2.75), 34, 9, .1); cam.dof.aperture_fstop = 16; return
        if still: look(Vector((1.35, -8.8, 1.9)), (0, 0, 2.75), 30, 9, .1); cam.dof.aperture_fstop = 16; proj('lid', (0, 0, z + lift)); return
        k = eout(prog(u, 0, 1.4)); r = lerp(lerp(3.7, 3.3, s0), 10.5, k); a = lerp(-.12, .10, eio(t / DUR)); sh = (.10 * math.exp(-max(u, 0) * 2.6) if u > 0 else .008 * s0)
        look(Vector((r * math.sin(a), -r * math.cos(a), lerp(1.35, 1.0, k))) + Vector((sh * math.sin(t * 83), 0, sh * math.cos(t * 97))), (0, 0, lerp(1.25, 5.2, k)), lerp(28, 21, k), r, .1); cam.dof.aperture_fstop = 5.6; proj('lid', (0, 0, z + lift))
if SHOT in ('speed', 'heat'):                        # riding along with the lid
    hot = SHOT == 'heat'; root, seth, CL = earth(0, .55); g = link(bpy.data.objects.new('G', None)); L = lid(heat=True); L.parent = g; [setattr(o, 'visible_shadow', False) for o in L.children]; TE = E.get('space', DUR * .8)
    # plasma cap: bow shock ahead of the lid (rises along +z) with streaming wake
    def plasma(prof, st, sc_, thr, col=((.0, (0, 0, 0)), (.25, (.55, .09, .004)), (.5, (1, .36, .03)), (.78, (1, .66, .16)), (1., (1, .93, .7))), rim=1.0):
        m = bpy.data.materials.new('pl'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); tc = nd(nt, 'ShaderNodeTexCoord'); mp = nd(nt, 'ShaderNodeMapping'); mp.inputs[3].default_value = sc_; nt.links.new(tc.outputs['Object'], mp.inputs[0]); n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 4; n.inputs['Scale'].default_value = 3.4; n.inputs['Distortion'].default_value = .5; nt.links.new(mp.outputs[0], n.inputs['Vector']); lw = nd(nt, 'ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35
        uv = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], uv.inputs[0]); fade = math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1.0, uv.outputs[1], clampit=True), 1.25); k = nd(nt, 'ShaderNodeMath'); k.operation = 'MULTIPLY'; nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', fade, math_(nt, 'ADD', .35, math_(nt, 'MULTIPLY', lw.outputs[1], rim))), math_(nt, 'MAXIMUM', math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n.outputs[0], thr), 3.0), 0.0)), k.inputs[0]); k.inputs[1].default_value = 1.0
        cr = ramp(nt, k.outputs[0], col); em = nd(nt, 'ShaderNodeEmission'); nt.links.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = st; tr = nd(nt, 'ShaderNodeBsdfTransparent'); ad = nd(nt, 'ShaderNodeAddShader'); nt.links.new(tr.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs[0]); o = lathe('pl', prof, m, 128, uv=True, parent=g); o.visible_shadow = False; nv = len(prof); LL = o.data.uv_layers[0]
        for p in o.data.polygons:
            for li in p.loop_indices: LL.data[li].uv = (LL.data[li].uv[0], (o.data.loops[li].vertex_index % nv) / (nv - 1))
        return mp, k.inputs[1], o
    bow = [(.01, .52)] + [(1.02 * math.sin(a), -.30 + .82 * math.cos(a)) for a in np.linspace(.12, 1.35, 16)] + [(1.02 + .10 * q ** .6, -.12 - 2.9 * q) for q in np.linspace(.04, 1, 26)]; wake = [(.80 + .05 * math.sin(q * 9), .08 - 4.6 * q) for q in np.linspace(0, 1, 40)]; core = [(.66 * (1 - .75 * q), -.02 - 6.5 * q) for q in np.linspace(0, 1, 40)]
    P1 = plasma(bow, 1.7 if hot else 1.2, (2.2, 2.2, .42), .30); P2 = plasma(wake, 1.9, (2.6, 2.6, .22), .38, rim=.6); P3 = plasma(core, 1.9, (3, 3, .18), .40, rim=.4)
    glow_l = point((0, 0, .75), 0, (1, .62, .28), .4, g); under = point((0, 0, -1.2), 0, (1, .45, .14), .5, g); sm, _, _ = emis('drop', (1, .55, .12), 7); DR = [(ball(sm), R.random(), R.uniform(0, 6.283), R.uniform(.55, .82), R.uniform(.006, .028), R.uniform(.7, 1.5)) for _ in range(150)]
    for d in DR: d[0].parent = g
    fill = area((2.5, -3.5, 1.5), (0, 0, 0), 2, 60, (.55, .7, 1), g)
    def upd(t):
        k = t / DUR
        if hot: h = lerp(26, 62, k); ht = lerp(-2.05, -1.05, eio(prog(t, 0, DUR * .85))); pw = lerp(.8, 1.7, eio(prog(t, .2, E['crushed'] + .4))); tilt = .9; seth(h)
        else: h = 2.6 * (118 / 2.6) ** eio(prog(t, -.4, TE + .15)); ht = -2.15; pw = lerp(.6, .95, prog(t, 0, 1.0)); seth(h)
        if root_heat[0]: root_heat[0].default_value = ht
        for q, (mp, kk, o) in enumerate((P1, P2, P3)): mp.inputs[1].default_value = (0.3 * q, .1 * t, t * (4.5 + q)); kk.default_value = pw * (.93 + .07 * math.sin(t * 47 + q * 2))
        glow_l.data.energy = 130 * pw ** 2 * (1 if hot else .35); under.data.energy = 120 * pw
        for o, ph, a, r, s_, vk in DR: u = (ph + t * 1.5 * vk) % 1; o.location = (r * math.cos(a) * (1 - .1 * u), r * math.sin(a) * (1 - .1 * u), .04 - 6.5 * u * u - .3 * u); q = s_ * (1 - u) * (pw if hot else .45); o.scale = (q, q, q * (1 + 9 * u)); 
        L.rotation_euler = (.03 * math.sin(t * 23), .03 * math.cos(t * 19), .5 + t * .9)
        if hot: a = lerp(-.5, .35, k); r = lerp(4.6, 3.3, eio(k)); g.rotation_euler = (0, .30, 0); sh = .012 * pw; look(Vector((r * math.sin(a) + sh * math.sin(t * 83), -r * math.cos(a), lerp(1.35, 1.75, k) + sh * math.cos(t * 71))), (.02, 0, lerp(-.35, -.10, k)), 30, r, .1); cam.dof.aperture_fstop = 11
        else: a = lerp(.55, -.25, eio(k)); r = lerp(4.2, 5.0, eio(k)); g.rotation_euler = (0, .10, 0); sh = .010; look(Vector((r * math.sin(a) + sh * math.sin(t * 83), -r * math.cos(a), lerp(4.6, 3.2, eio(k)) + sh * math.cos(t * 71))), (0, .4, lerp(-.75, -.15, eio(k))), 25, r, .1); cam.dof.aperture_fstop = 11
        bpy.context.view_layer.update(); proj('lid', g.matrix_world @ Vector((0, 0, .1))); proj('front', g.matrix_world @ Vector((0, 0, .5)))
if SHOT == 'star':                                   # a shooting star going up, seen from orbit
    root, seth, CL = earth(.52, .45, (-.75, .25, .28)); d_ = 620.; hm, hb, _ = emis('trail', (1, .5, .10), 3); hc, _, _ = emis('head', (1, .8, .45), 25); hd = ball(hc); pts = 60; cu = curve('tr', [(0, 0, i * .001) for i in range(pts)], 1.0, hm); PL = point((0, 0, 0), 0, (1, .7, .4), 5); FR = [(ball(hm), R.random(), Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .6))), R.uniform(.3, 1.0)) for _ in range(46)]
    def P(u): x = lerp(-22, 34, u); y = d_; hh = lerp(0, 165, u); return Vector((x, y, -290 - y * y / (2 * RE) + hh))
    def upd(t):
        seth(290, 1.6); u = clamp(prog(t, -.15, DUR * .92)) ; TB = .74; hu = min(u, TB + .08); q = prog(u, TB - .12, TB + .16); hp = P(hu); hd.location = hp; k = lerp(1.6, 3.0, prog(u, .1, TB - .1)) * (1 - q) + 1e-3; hd.scale = (k, k, k * 1.6)
        for i, p in enumerate(cu.data.splines[0].points): f = i / (pts - 1); v = hu * f; p.co = (*P(v), 1); p.radius = max(.02, (f ** 1.3) * 2.3 * (1 - q * .85) * (1 + .25 * math.sin(f * 60 + t * 9)))
        hb.inputs['Emission Strength'].default_value = 3.2 * (1 - .6 * q); PL.location = hp + Vector((0, -20, 0)); PL.data.energy = 2.2e6 * (1 - q)
        for o, ph, dr_, s_ in FR: v = prog(u, TB - .10 + .04 * ph, 1.0); o.hide_render = v <= 0; o.location = P(TB - .06) + dr_ * 16 * eout(v) + Vector((3, 0, 26 * v * s_)); kk = 1.3 * s_ * (1 - v) + 1e-3; o.scale = (kk, kk, kk * 2.2)
        look(Vector((0, 0, 0)), (lerp(8, 2, t / DUR), 620, lerp(-232, -196, eio(t / DUR))), 52, 600, .1); cam.dof.use_dof = False; proj('head', hp)
if SHOT == 'end':                                    # did it make it? lid drifting in space, Sputnik arrives
    root, seth, CL = earth(.50, .5, (-.62, -.42, .40)); L = lid(heat=True); root_heat[0].default_value = -9; root_lab[0].hide_render = False; m = bpy.data.materials['lidsteel']; g = link(bpy.data.objects.new('G', None)); L.parent = g
    ch = mat('spt', Base_Color=(.86, .87, .90, 1), Metallic=1.0, Roughness=.22)[0]; S = link(bpy.data.objects.new('S', None)); o = ball(ch, 64); o.parent = S; o.scale = (.29,) * 3; lathe('band', [(.2925, -.012), (.2925, .012)], plain('bnd', (.2, .2, .21), .4, 1.), 96, parent=S)
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; d = Vector((math.cos(a) * .574, math.sin(a) * .574, .82 * -1)).normalized(); b0 = Vector((math.cos(a) * .19, math.sin(a) * .19, -.21)); curve('ant', [b0[:], (b0 + d * 2.4)[:]], .010, ch, S); curve('ab', [b0[:], (b0 + d * .22)[:]], .024, ch, S)
    TS = E['sput']; rim = area((3, 4, 3), (0, 0, 0), 2, 160, (.55, .72, 1)); key = area((-5, -1, 4), (0, 6, .3), 3.5, 1500, (1, .95, .86)); fil = area((2.5, -1.5, -2.5), (0, 6, .3), 4, 380, (.5, .7, 1)); 
    def upd(t):
        seth(420, 2.2); k = t / DUR; p = Vector((lerp(-1.3, .55, eio(prog(t, -.6, TS + 1.0))), lerp(6.2, 5.0, eio(prog(t, 0, TS))), lerp(-.45, .55, eio(prog(t, -.4, TS + .8))))); f = prog(t, DUR - .95, DUR + .04); p = p.lerp(Vector((.0, 1.15, .22)), f ** 2.2); g.location = p; g.rotation_euler = (1.55 + 6.45 * t / DUR, .22 + .22 * math.sin(t * .8), .25 + .3 * math.sin(t * .6))
        v = eout(prog(t, TS - .7, TS + 1.6)); S.location = (lerp(8.5, -.85, v) - .12 * max(0, t - TS), lerp(9.5, 7.4, v), lerp(2.4, -.55, v)); S.rotation_euler = (.9 + .25 * t, .5 + .15 * t, .2 * t)
        look(drift(t, .02), (0, 10, lerp(-1.25, -1.0, k)), 27, p.length, .1); cam.dof.aperture_fstop = 11; root.rotation_euler = (0, 0, .02 * t); proj('lid', p); proj('sput', S.location)
# ================================================================= render
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = float(os.environ.get('AT', .05)); cy.adaptive_min_samples = int(os.environ.get('MS', 0)); cy.use_denoising = os.environ.get('DN', 'BALANCED') != 'OFF'; cy.denoising_prefilter = os.environ.get('PF', 'FAST')
if cy.use_denoising: cy.denoising_quality = os.environ.get('DN', 'BALANCED')
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = 2; cy.transparent_max_bounces = 14; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
if SHOT in ('speed', 'heat', 'star', 'end'): cy.max_bounces = 2; cy.diffuse_bounces = 0; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10
elif SHOT not in ('dive', 'blast', 'button'): cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 2
else: cy.max_bounces = 4; cy.glossy_bounces = 3; cy.diffuse_bounces = 1
sc.render.use_persistent_data = True; sc.render.resolution_x = RX; sc.render.resolution_y = RX * 16 // 9 if SHOT[0] != 'f' else RX * 3 // 4; VT = os.environ.get('VT', 'Filmic' if SHOT in ('launch', 'fA', 'fB', 'fC', 'cover') else 'AgX'); sc.view_settings.view_transform = VT; sc.view_settings.exposure = float(os.environ.get('EX', {'blast': -.35}.get(SHOT, 0)))
if SHOT[0] == 'f': cam.sensor_fit = 'HORIZONTAL'
try: sc.view_settings.look = {'AgX': 'AgX - Medium High Contrast', 'Filmic': 'Medium High Contrast'}.get(VT, 'None')
except Exception as ex: print(ex)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95; N = int(round(DUR * FPS))
if '--proj' in sys.argv:
    for f in range(N): upd(f / FPS); bpy.context.view_layer.update()
    json.dump(PROJ, open(f'{HERE}/proj_{SHOT}.json', 'w')); sys.exit()
for f in range(F0, min(F1, N), STEP):
    fp = f'{OD}/{f:04d}.jpg'
    if os.path.exists(fp) and '--force' not in sys.argv: continue
    upd(f / FPS); bpy.context.view_layer.update(); t0 = time.time(); sc.render.filepath = fp; bpy.ops.render.render(write_still=True); print('F', f, N, round(time.time() - t0, 1), flush=True)
