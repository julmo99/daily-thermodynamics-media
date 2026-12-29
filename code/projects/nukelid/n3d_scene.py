R = random.Random(7); NR = np.random.default_rng(5)
# ================================================================= node helpers
def nd(nt, t, **k):
    n = nt.nodes.new(t)
    for a, v in k.items():
        if hasattr(n, a) and a not in ('Scale',): setattr(n, a, v)
        else: n.inputs[a.replace('_', ' ')].default_value = v
    return n
def ramp(nt, src, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1) if len(c) == 3 else c
    if src is not None: nt.links.new(src, r.inputs[0])
    return r
def math_(nt, op, a, b=None, c=None, clampit=False):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op; m.use_clamp = clampit
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if hasattr(v, 'links') or hasattr(v, 'is_output'): nt.links.new(v, m.inputs[i])
        else: m.inputs[i].default_value = v
    return m.outputs[0]
def mixc(nt, f, a, b, mode='MIX'):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode
    for i, v in ((0, f), (6, a), (7, b)):
        if hasattr(v, 'is_output'): nt.links.new(v, m.inputs[i])
        else: m.inputs[i].default_value = v if i == 0 else (*v, 1) if len(v) == 3 else v
    return m.outputs[2]
# ================================================================= materials
def steel(name='steel', base=(.30, .31, .33), rust=.45, rough=.42, scale=3.0, bump=.35):
    m, b, nt = mat(name, Metallic=1.0, Roughness=rough); tc = nd(nt, 'ShaderNodeTexCoord')
    n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .65; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    f = ramp(nt, n.outputs[0], [(.62 - rust * .3, (0, 0, 0)), (.72 - rust * .3, (1, 1, 1))]).outputs[0]
    nt.links.new(mixc(nt, f, base, (.105, .042, .020)), b.inputs['Base Color'])
    nt.links.new(math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', f, .85)), b.inputs['Metallic']); nt.links.new(math_(nt, 'ADD', rough, math_(nt, 'MULTIPLY', f, .4)), b.inputs['Roughness'])
    n2 = nd(nt, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 9; n2.inputs['Detail'].default_value = 3; nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    bp = nd(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01; nt.links.new(n2.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m, b, nt
def emis(name, col, st):
    m, b, nt = mat(name, Base_Color=(0, 0, 0, 1)); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = st; return m, b, nt
def plain(name, col, rough=.6, metal=0.): return mat(name, Base_Color=(*col, 1), Roughness=rough, Metallic=metal)[0]
def box(sx, sy, sz, loc, m, parent=None, bev=.02, rot=(0, 0, 0)):
    x, y, z = sx / 2, sy / 2, sz / 2; me = bpy.data.meshes.new('box')
    me.from_pydata([(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    o = link(bpy.data.objects.new('box', me), parent); o.location = loc; o.rotation_euler = rot
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    return o
def cyl(r, h, loc, m, parent=None, rot=(0, 0, 0), seg=48, ch=.0):
    c = ch or min(r, h) * .06; o = lathe('cyl', [(0, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (0, h)], m, seg, parent=parent); o.location = loc; o.rotation_euler = rot; return o
def img_mat(name, path, rough=.6, st=0.0):
    m, b, nt = mat(name, Roughness=rough); tx = nd(nt, 'ShaderNodeTexImage'); tx.image = bpy.data.images.load(path); nt.links.new(tx.outputs[0], b.inputs['Base Color']); nt.links.new(tx.outputs[1], b.inputs['Alpha'])
    if st: nt.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st
    return m
def quad(w, h, m, loc, rot=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new('q'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); L = me.uv_layers.new(name='uv')
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): L.data[i].uv = uv
    me.materials.append(m); o = link(bpy.data.objects.new('q', me), parent); o.location = loc; o.rotation_euler = rot; return o
class Seq:
    """camera-facing plane playing a fluid-sim sequence (fire is emissive)"""
    def __init__(s, seq, w, asp, loc, st=1.0, fire=8.0, op=1.0, rotz=0.0):
        h = w * asp; me = bpy.data.meshes.new('sq'); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); L = me.uv_layers.new(name='uv')
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): L.data[i].uv = uv
        m = bpy.data.materials.new('sq'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); out = nt.nodes['Material Output']; s.seq = seq
        tx = nd(nt, 'ShaderNodeTexImage'); tx.extension = 'CLIP'; s.img = bpy.data.images.load(f'{HERE}/smk/{seq}/0000.png', check_existing=False); tx.image = s.img
        sp = nd(nt, 'ShaderNodeSeparateColor'); nt.links.new(tx.outputs[0], sp.inputs[0]); hot = math_(nt, 'MAXIMUM', math_(nt, 'SUBTRACT', sp.outputs[0], math_(nt, 'MULTIPLY', sp.outputs[2], .55)), 0.0)
        em = nd(nt, 'ShaderNodeEmission'); nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(math_(nt, 'ADD', st, math_(nt, 'MULTIPLY', math_(nt, 'POWER', hot, 1.5), fire)), em.inputs[1])
        tr = nd(nt, 'ShaderNodeBsdfTransparent'); ms = nd(nt, 'ShaderNodeMixShader'); s.op = nd(nt, 'ShaderNodeMath'); s.op.operation = 'MULTIPLY'; s.op.inputs[1].default_value = op; nt.links.new(tx.outputs[1], s.op.inputs[0])
        nt.links.new(s.op.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0])
        me.materials.append(m); s.o = link(bpy.data.objects.new('sq', me)); s.o.location = loc; s.o.rotation_euler = (0, 0, rotz); s.o.visible_shadow = False; s.n = len(os.listdir(f'{HERE}/smk/{seq}'))
    def set(s, f, op=None):
        s.o.hide_render = f < 0; f = int(clamp(f, 0, s.n - 1)); s.img.filepath = f'{HERE}/smk/{s.seq}/{f:04d}.png'; s.img.reload()
        if op is not None: s.op.inputs[1].default_value = op
def pic(name, w, h, draw):
    from PIL import Image, ImageDraw
    p = f'{HERE}/tex_{name}.png'; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); draw(im, ImageDraw.Draw(im)); im.save(p); return p
def fnt(z, f='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'):
    from PIL import ImageFont; return ImageFont.truetype(f, z)
def trefoil(d, cx, cy, r, col):
    for k in range(3): d.pieslice([cx - r, cy - r, cx + r, cy + r], -120 + 120 * k, -60 + 120 * k, fill=col)
    d.ellipse([cx - r * .3, cy - r * .3, cx + r * .3, cy + r * .3], fill=(0, 0, 0, 0)); d.ellipse([cx - r * .2, cy - r * .2, cx + r * .2, cy + r * .2], fill=col)
def spatter(im, k=.5, seed=1):
    g = np.random.default_rng(seed); import cv2; a = np.array(im); n = cv2.resize(g.random((a.shape[0] // 6, a.shape[1] // 6)).astype(np.float32), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_CUBIC) * .6 + g.random(a.shape[:2]) * .4
    a[..., 3] = (a[..., 3] * (n > k * .6)).astype(np.uint8); from PIL import Image; im.paste(Image.fromarray(a))
# ================================================================= the lid
LR, LH = .78, .13
def lid(heat=False, label=True):
    root = link(bpy.data.objects.new('lid', None)); m, b, nt = steel('lidsteel', (.42, .43, .45), .38, .36, 2.6)
    c = .018; o = lathe('lidm', [(0, 0), (LR - c, 0), (LR, c), (LR, LH - c), (LR - c, LH), (LR * .5, LH), (0, LH)], m, 160, parent=root)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4 and abs(p.normal.z) < .9
    eye = plain('eye', (.12, .12, .13), .4, 1.)
    for sx in (-1, 1): curve('eye', [(sx * .47, .075 * math.cos(a), LH + .1 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], .02, eye, root)
    if label:
        def dr(im, d): d.text((512, 430), '1 TON', font=fnt(270), fill=(235, 232, 220, 255), anchor='mm'); d.text((512, 640), 'PASCAL-B · 1957', font=fnt(92), fill=(235, 232, 220, 255), anchor='mm'); spatter(im, .42)
        q = quad(1.36, 1.36, img_mat('stencil', pic('lid', 1024, 1024, dr), .7), (0, 0, LH + .0015), parent=root); root['lab'] = 1; root_lab[0] = q
    if heat:
        tc = nd(nt, 'ShaderNodeTexCoord'); sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0]); n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 7; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        r2 = math_(nt, 'POWER', math_(nt, 'ADD', math_(nt, 'POWER', sx.outputs[0], 2.0), math_(nt, 'POWER', sx.outputs[1], 2.0)), .5)
        v = math_(nt, 'ADD', math_(nt, 'MULTIPLY', sx.outputs[2], 3.2), math_(nt, 'ADD', math_(nt, 'MULTIPLY', r2, .35), math_(nt, 'MULTIPLY', n.outputs[0], .9)))
        hd = nd(nt, 'ShaderNodeMath'); hd.operation = 'ADD'; nt.links.new(v, hd.inputs[0]); hd.inputs[1].default_value = -2.0; root_heat[0] = hd.inputs[1]
        cr = ramp(nt, hd.outputs[0], [(0, (0, 0, 0)), (.18, (.25, .01, 0)), (.4, (1, .16, .008)), (.62, (1, .45, .05)), (.82, (1, .78, .28)), (1, (1, 1, .95))]); nt.links.new(cr.outputs[0], b.inputs['Emission Color']); nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'POWER', hd.outputs[0], 2.0, clampit=False), 4.0), b.inputs['Emission Strength'])
    return root
root_lab = [None]; root_heat = [None]
# ================================================================= desert
def noise2(x, y, seed, octv=6):
    from math import floor
    out = np.zeros_like(x); a = 1.; f = 1.
    for o in range(octv):
        g = np.random.default_rng(seed + o).random((257, 257)); X = (x * f) % 256; Y = (y * f) % 256; i = np.floor(X).astype(int); j = np.floor(Y).astype(int); u = X - i; v = Y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
        out += a * ((1 - v) * ((1 - u) * g[j, i] + u * g[j, i + 1]) + v * ((1 - u) * g[j + 1, i] + u * g[j + 1, i + 1]) - .5); a *= .5; f *= 2.03
    return out
def gh(x, y):
    r = np.hypot(x, y); return noise2(x * .11 + 40, y * .11 + 40, 11, 7) * .7 * np.clip((r - 3) / 14, 0, 1) + noise2(x * .012 + 9, y * .012 + 70, 23, 4) * 7 * np.clip((r - 25) / 160, 0, 1)
def desert(props=True, sun=(8, 235)):
    m, b, nt = mat('sand', Roughness=.95); tc = nd(nt, 'ShaderNodeTexCoord')
    n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .5; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .68; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    vo = nd(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 9; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    c = ramp(nt, n.outputs[0], [(.3, (.17, .095, .05)), (.5, (.36, .225, .125)), (.7, (.52, .37, .23))]).outputs[0]; peb = ramp(nt, vo.outputs['Distance'], [(.08, (.45, .4, .36)), (.17, (1, 1, 1))]).outputs[0]; col = mixc(nt, 1.0, c, peb, 'MULTIPLY')
    cd = nd(nt, 'ShaderNodeCameraData'); hz = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'POWER', 2.718, math_(nt, 'DIVIDE', cd.outputs['View Distance'], -900.0)))
    nt.links.new(col, b.inputs['Base Color']); bp = nd(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .06; nt.links.new(math_(nt, 'ADD', n.outputs[0], math_(nt, 'MULTIPLY', peb, .25)), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    s_ = np.linspace(-1, 1, 420); ax = np.sign(s_) * (np.abs(s_) * 14 + np.abs(s_) ** 5 * 900); X, Y = np.meshgrid(ax, ax); Z = gh(X, Y); n_ = len(ax)
    idx = np.arange(n_ * n_).reshape(n_, n_); fs = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('g'); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], fs.tolist()); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); link(bpy.data.objects.new('g', me))
    # mountains with aerial haze
    mm, mb, mt = mat('mtn', Roughness=1.0); mn = nd(mt, 'ShaderNodeTexNoise'); mn.inputs['Scale'].default_value = .02; mn.inputs['Detail'].default_value = 5; tcm = nd(mt, 'ShaderNodeTexCoord'); mt.links.new(tcm.outputs['Object'], mn.inputs['Vector']); mt.links.new(ramp(mt, mn.outputs[0], [(.35, (.10, .065, .055)), (.65, (.30, .20, .15))]).outputs[0], mb.inputs['Base Color'])
    mb.inputs['Emission Color'].default_value = (.42, .50, .66, 1); mb.inputs['Emission Strength'].default_value = .16
    for ring, (rad, hh, sd) in enumerate(((620, 85, 3), (840, 150, 8))):
        A = np.linspace(0, 2 * math.pi, 500); Q = np.linspace(0, 1, 26); a, q = np.meshgrid(A, Q); prof = np.sin(q * math.pi) ** .9; nn = noise2(a * 5.2 + sd, q * 2.5 + sd, sd, 7) + .5; hgt = hh * prof * np.clip(nn * 1.5, .05, 2); rr_ = rad + q * 230; V = np.stack([rr_ * np.cos(a), rr_ * np.sin(a), hgt - 6], -1).reshape(-1, 3); k = np.arange(500 * 26).reshape(26, 500)
        fs = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('m'); me.from_pydata(V.tolist(), [], fs.tolist()); me.materials.append(mm); [setattr(p, 'use_smooth', True) for p in me.polygons]; link(bpy.data.objects.new('m', me))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sun_elevation = math.radians(sun[0]); sky.sun_rotation = math.radians(sun[1]); sky.sun_disc = False; sky.altitude = 1200 if hasattr(sky, 'altitude') else 0
    nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .19
    L = bpy.data.lights.new('sun', 'SUN'); L.energy = 7.5; L.color = (1, .70, .42); L.angle = .012; o = link(bpy.data.objects.new('sun', L)); az = math.radians(sun[1]); el = math.radians(sun[0] + 6); dv = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); o.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler()
    if props: dressing()
def rock_mesh(sd):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; me = o.data; g = np.random.default_rng(sd); P = np.array([v.co[:] for v in me.vertices]); f = g.normal(size=(14, 3)); f /= np.linalg.norm(f, axis=1)[:, None]
    for n in f: dd = P @ n; k = g.uniform(.55, .9); P -= np.clip(dd - k, 0, None)[:, None] * n
    P *= np.array([1, g.uniform(.6, 1), g.uniform(.45, .8)]); 
    for v, p in zip(me.vertices, P): v.co = p
    bpy.data.objects.remove(o); return me
def bush_mesh(sd, m):
    g = random.Random(sd); vs = []; fs = []
    for i in range(170):
        a = g.uniform(0, 6.283); el = g.uniform(.2, 1.45); L = g.uniform(.5, 1.); p = Vector((0, 0, 0)); d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); sd_ = d.cross(Vector((0, 0, 1))).normalized() * .012
        for k in range(4):
            q = p + d * L * .25; d = (d + Vector((g.uniform(-.35, .35), g.uniform(-.35, .35), g.uniform(-.1, .25)))).normalized(); w = 1 - k * .22; b0 = len(vs); vs += [p - sd_ * w, p + sd_ * w, q + sd_ * (w - .2), q - sd_ * (w - .2)]; fs.append((b0, b0 + 1, b0 + 2, b0 + 3)); p = q
    me = bpy.data.meshes.new('bush'); me.from_pydata([v[:] for v in vs], [], fs); me.materials.append(m); return me
def dressing():
    rk = plain('rock', (.27, .19, .13), .95); RM = [rock_mesh(i) for i in range(6)]; [me.materials.append(rk) for me in RM]; bm = [bush_mesh(i, plain('bush', c, .9)) for i, c in enumerate(((.22, .19, .08), (.30, .24, .11), (.16, .17, .08)))]
    def put(me, s0, s1, n, r0, r1, pw=1.6, sink=.2):
        for i in range(n):
            a = R.uniform(0, 6.283); r = r0 + (r1 - r0) * R.random() ** pw; x, y = r * math.cos(a), r * math.sin(a); k = lerp(s0, s1, R.random() ** 3); o = link(bpy.data.objects.new('i', R.choice(me))); o.location = (x, y, float(gh(np.array([x]), np.array([y]))[0]) - k * sink); o.scale = (k,) * 3; o.rotation_euler = (0, 0, R.uniform(0, 6))
    put(RM, .02, .14, 420, 2.9, 30); put(RM, .1, .9, 70, 9, 90, 1.2); put(bm, .3, .75, 170, 5.5, 110, 1.3, .02)
    conc, cb, cn = mat('conc', Roughness=.9); n = nd(cn, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 10; tc = nd(cn, 'ShaderNodeTexCoord'); cn.links.new(tc.outputs['Object'], n.inputs['Vector']); cn.links.new(ramp(cn, n.outputs[0], [(.35, (.22, .17, .125)), (.65, (.46, .37, .28))]).outputs[0], cb.inputs['Base Color']); bp = nd(cn, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .4; bp.inputs['Distance'].default_value = .02; cn.links.new(n.outputs[0], bp.inputs['Height']); cn.links.new(bp.outputs[0], cb.inputs['Normal'])
    box(4.4, 4.4, .36, (0, 0, .04), conc, bev=.05)
    # utility poles, bunker, mast, cables
    wood = plain('wood', (.13, .08, .05), .9); blk = plain('blk', (.02, .02, .02), .5)
    P = [(-13 + 9.5 * k, 17 + 6 * k, 0) for k in range(9)]
    for x, y, _ in P: cyl(.13, 8, (x, y, -.3), wood); box(2.2, .12, .14, (x, y, 7.0), wood, rot=(0, 0, .56))
    for (x0, y0, _), (x1, y1, _) in zip(P, P[1:]):
        for s_ in (-.9, .9): curve('wire', [(lerp(x0, x1, u) + s_ * .85, lerp(y0, y1, u) - s_ * -.5, 7.1 - 1.1 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 14)], .014, blk)
    bun = plain('bunk', (.36, .40, .36), .6); box(7, 3, 2.6, (-15, 30, 1.2), bun, rot=(0, 0, .3)); box(1.2, .1, .6, (-13.7, 28.6, 1.6), blk, rot=(0, 0, .3)); box(1.2, .1, .6, (-16.2, 27.9, 1.6), blk, rot=(0, 0, .3))
    for k in range(3): curve('cab', [(lerp(.7, 3.8 + k * .3, u) + .12 * math.sin(u * 9 + k), -lerp(.2, 9, u) * (1 if k else .8) + .3 * math.sin(u * 5 + 2 * k), .24 if u < .2 else .04 + .02 * k) for u in np.linspace(0, 1, 30)], .022, blk)
def rig(hot=False):
    m, b, nt = steel('pipe', (.24, .25, .27), .6, .5, 2.2); z = .98
    lathe('pipe', [(.60, -1), (.60, z), (LR - .01, z), (LR - .01, z - .09), (.665, z - .1), (.665, z - .14), (.655, .2), (.72, .2)], m, 128)
    bolt = plain('bolt', (.2, .2, .21), .4, 1.)
    for k in range(20): a = k * math.pi / 10 + .1; cyl(.026, .05, (.71 * math.cos(a), .71 * math.sin(a), z - .14), bolt, seg=6)
    for k in range(8):
        a = k * math.pi / 4; o = box(.10, .02, .5, (.70 * math.cos(a), .70 * math.sin(a), .55), m, bev=.004, rot=(0, 0, a))
    return z
def weldring(z, r=LR + .012):
    m, b, nt = mat('weld', Base_Color=(.12, .11, .10, 1), Metallic=.8, Roughness=.5); tc = nd(nt, 'ShaderNodeTexCoord'); g = nd(nt, 'ShaderNodeTexGradient'); g.gradient_type = 'RADIAL'; nt.links.new(tc.outputs['Object'], g.inputs[0])
    ph = nd(nt, 'ShaderNodeMath'); ph.operation = 'SUBTRACT'; nt.links.new(g.outputs[1], ph.inputs[1]); ph.inputs[0].default_value = 0; q = math_(nt, 'FRACT', ph.outputs[0]); glow = math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1.0, q), 14.0); ad = nd(nt, 'ShaderNodeMath'); ad.operation = 'ADD'; nt.links.new(glow, ad.inputs[0]); ad.inputs[1].default_value = 0
    b.inputs['Emission Color'].default_value = (1, .32, .06, 1); nt.links.new(math_(nt, 'MULTIPLY', ad.outputs[0], 18.0), b.inputs['Emission Strength'])
    pts = [((r + .006 * math.sin(a * 160)) * math.cos(a), (r + .006 * math.sin(a * 160)) * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 721)[:-1]]; o = curve('weldr', pts, .021, m, cyclic=True); o.location = (0, 0, z); return o, ph.inputs[0], ad.inputs[1]
class Sparks:
    def __init__(s, n, m, size=(.004, .012)):
        me = bpy.data.meshes.new('sp'); me.from_pydata([(0, 0, -1), (.5, 0, 0), (-.25, .43, 0), (-.25, -.43, 0), (0, 0, 1)], [], [(0, 2, 1), (0, 3, 2), (0, 1, 3), (4, 1, 2), (4, 2, 3), (4, 3, 1)]); me.materials.append(m); s.p = []
        for i in range(n): o = link(bpy.data.objects.new('sp', me)); o.visible_shadow = False; s.p.append((o, R.random(), R.uniform(0, 6.283), R.uniform(.1, 1.35), R.uniform(.5, 1.6), lerp(*size, R.random() ** 2)))
    def set(s, t, src, v0=3.0, life=.55, g=9.8, on=True, floor=None):
        for o, ph, a, el, vk, k in s.p:
            age = ((t / life + ph) % 1) * life; tb = t - age; o.hide_render = not on or tb < 0
            if o.hide_render: continue
            S0 = src(tb); v = Vector((math.cos(a + tb * 77) * math.cos(el), math.sin(a + tb * 77) * math.cos(el), math.sin(el))) * v0 * vk; p = S0 + v * age; p.z -= .5 * g * age * age; w = v - Vector((0, 0, g * age))
            if floor is not None and p.z < floor: p.z = floor + abs(floor - p.z) * .3
            o.location = p; o.rotation_euler = w.to_track_quat('Z', 'Y').to_euler(); f = 1 - age / life; o.scale = (k * f + 1e-4, k * f + 1e-4, k * 1.2 + w.length * .011 * f)
def point(loc, e, col, r=.1, parent=None):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = link(bpy.data.objects.new('p', l), parent); o.location = loc; return o
# ================================================================= shaft
def shaft(L=60):
    m, b, nt = steel('tube', (.20, .21, .23), .55, .38, 1.3); prof = []
    n = int(L / 1.5)
    for k in range(n): z = -k * 1.5; prof += [(.60, z), (.60, z - 1.32), (.572, z - 1.34), (.572, z - 1.48)]
    lathe('tube', prof, m, 72); blk = plain('cbl', (.02, .02, .022), .45); red = plain('cbr', (.25, .02, .015), .45)
    for k, a in enumerate((.3, .42, .54, 2.6, 2.72, 4.5)): curve('c', [((.55 + .006 * math.sin(z * 1.3 + k)) * math.cos(a), (.55 + .006 * math.sin(z * 1.3 + k)) * math.sin(a), -z) for z in np.linspace(0, L - .5, 60)], .013, red if k % 3 == 1 else blk)
    lm, _, _ = emis('lamp', (1, .62, .26), 28.0); G = plain('grd', (.05, .05, .05), .5, 1.)
    for k in range(int(L / 4)):
        a = 1.55 + (k % 2) * math.pi; z = -2 - 4 * k; o = ball(lm); o.scale = (.03, .03, .055); o.location = (.53 * math.cos(a), .53 * math.sin(a), z)
        for q in (-.04, 0, .04): curve('cg', [(.53 * math.cos(a) + .05 * math.cos(b_), .53 * math.sin(a) + .05 * math.sin(b_), z + q) for b_ in np.linspace(0, 6.283, 13)[:-1]], .004, G, cyclic=True)
        point((.40 * math.cos(a), .40 * math.sin(a), z), 5.5, (1, .60, .26), .04)
    return m
def bomb(z):
    g = link(bpy.data.objects.new('bomb', None)); g.location = (0, 0, z); st, _, _ = steel('bs', (.55, .56, .58), .12, .28, 4); dk = plain('bd', (.04, .04, .045), .35, .6); br = plain('brass', (.75, .48, .16), .25, 1.)
    lathe('body', smooth_prof([(0.01, .42), (.13, .415), (.25, .36), (.32, .24), (.345, .08), (.345, -.3), (.32, -.5), (.24, -.62), (.01, -.68)], 6), st, 96, parent=g)
    for q in (.10, -.12, -.34): lathe('band', [(.345, q), (.362, q + .006), (.362, q + .034), (.345, q + .04)], dk, 96, parent=g)
    lathe('top', [(.0, .47), (.085, .47), (.09, .46), (.09, .41), (.15, .40)], br, 48, parent=g)
    for k in range(12): a = k * math.pi / 6; o = cyl(.017, .03, (.20 * math.cos(a), .20 * math.sin(a), .385), br, g, seg=6)
    def dr(im, d): d.ellipse([12, 12, 500, 500], fill=(240, 190, 20, 255)); trefoil(d, 256, 256, 205, (20, 18, 16, 255)); im.paste((240, 190, 20, 255), (0, 0), None) if False else None
    from PIL import Image
    p = pic('tref', 512, 512, dr); im = Image.open(p); a = np.array(im); hole = (a[..., 3] == 0) & (np.hypot(*np.mgrid[-256:256, -256:256]) < 240); a[hole] = (240, 190, 20, 255); Image.fromarray(a).save(p); tm = img_mat('tref', p, .5)
    # decals on the domed top, one on each side of the neck
    for k in range(3): a_ = -math.pi / 2 + k * 2.094; q = quad(.15, .15, tm, (.235 * math.cos(a_), .235 * math.sin(a_), .392), (0, 0, 0), g); q.rotation_euler = Vector((.62 * math.cos(a_), .62 * math.sin(a_), .9)).to_track_quat('Z', 'Y').to_euler(); q.location = Vector((.245 * math.cos(a_), .245 * math.sin(a_), .375))
    cbl = plain('cb2', (.03, .03, .03), .4)
    for k in range(5):
        a = .5 + k * 1.2566; curve('h', [(lerp(.05, .54, min(1, u * 2.2) ** 1.5) * math.cos(a + .8 * min(1, u * 2)), lerp(.05, .54, min(1, u * 2.2) ** 1.5) * math.sin(a + .8 * min(1, u * 2)), .46 + 4.5 * u * u + .55 * u) for u in np.linspace(0, 1, 40)], .009, cbl if k % 3 else plain('cb3', (.4, .03, .02), .4), g)
    lm, lb, _ = emis('led', (1, .03, .02), 0.0); 
    for k in range(3): a = .52 + k * 2.094; o = ball(lm); o.parent = g; o.scale = (.018,) * 3; o.location = (.27 * math.cos(a), .27 * math.sin(a), .36)
    pl = point((0, 0, .62), 0, (1, .04, .02), .05, g); return g, lb.inputs['Emission Strength'], pl.data
# ================================================================= earth (1 unit = 1 km, camera near origin)
RE = 6371.
def earth(ocean=0.0, clouds=.5, sunv=(-.55, .35, .62)):
    root = link(bpy.data.objects.new('earth', None)); th = np.concatenate([[0], np.geomspace(2e-5, .75, 230)]); az = np.linspace(0, 2 * math.pi, 361)
    def cap(rad, m):
        T, A = np.meshgrid(th, az, indexing='ij'); V = np.stack([rad * np.sin(T) * np.cos(A), rad * np.sin(T) * np.sin(A), rad * (np.cos(T) - 1)], -1).reshape(-1, 3); k = np.arange(len(th) * 361).reshape(len(th), 361); fs = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('cap'); me.from_pydata(V.tolist(), [], fs.tolist()); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); return link(bpy.data.objects.new('cap', me), root)
    m, b, nt = mat('earth', Roughness=.95); tc = nd(nt, 'ShaderNodeTexCoord')
    def nz(sc_, det, ty='FBM', rough=.6, dist=0.):
        n = nd(nt, 'ShaderNodeTexNoise'); n.noise_type = ty; n.inputs['Scale'].default_value = sc_; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    A_ = nz(.018, 7, rough=.62, dist=.4); B_ = nz(.055, 6, 'RIDGED_MULTIFRACTAL', .55); C_ = nz(.9, 6, rough=.68, dist=.3); col = ramp(nt, A_, [(.28, (.10, .055, .03)), (.45, (.27, .16, .09)), (.58, (.42, .28, .17)), (.72, (.60, .47, .33))]).outputs[0]
    rd = ramp(nt, B_, [(.25, (.45, .38, .34)), (.7, (1.1, 1.05, 1.0))]).outputs[0]; col = mixc(nt, .85, col, rd, 'MULTIPLY'); col = mixc(nt, .75, col, ramp(nt, C_, [(.32, (.42, .36, .33)), (.62, (1.25, 1.2, 1.12))]).outputs[0], 'MULTIPLY'); salt = ramp(nt, nz(.03, 3), [(.70, (0, 0, 0)), (.73, (1, 1, 1))]).outputs[0]; col = mixc(nt, salt, col, (.72, .68, .60))
    ob = tc.outputs['Object']
    if ocean:
        sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(ob, sx.inputs[0]); q = math_(nt, 'ADD', math_(nt, 'MULTIPLY', sx.outputs[0], .0011), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', nz(.0022, 7), .5), 1.6)); f = ramp(nt, math_(nt, 'ADD', q, ocean), [(.49, (0, 0, 0)), (.505, (1, 1, 1))]).outputs[0]; veg = mixc(nt, ramp(nt, nz(.004, 5), [(.42, (0, 0, 0)), (.6, (1, 1, 1))]).outputs[0], col, (.05, .085, .035)); col = mixc(nt, f, (.008, .028, .075), veg); nt.links.new(math_(nt, 'ADD', .32, math_(nt, 'MULTIPLY', f, .6)), b.inputs['Roughness'])
    nt.links.new(col, b.inputs['Base Color']); bp = nd(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = 3.0; nt.links.new(B_, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    cd = nd(nt, 'ShaderNodeCameraData'); hz = nd(nt, 'ShaderNodeMath'); hz.operation = 'DIVIDE'; nt.links.new(cd.outputs['View Distance'], hz.inputs[0]); hz.inputs[1].default_value = -80; hf = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'POWER', 2.718, hz.outputs[0]))
    em = nd(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (.28, .50, .95, 1); em.inputs[1].default_value = .62; ms = nd(nt, 'ShaderNodeMixShader'); nt.links.new(math_(nt, 'MULTIPLY', hf, .88), ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs[0]); cap(RE, m)
    CL = None
    if clouds:
        c, cb, ct = mat('cloud', Base_Color=(.95, .96, 1, 1), Roughness=1.0); tc = nd(ct, 'ShaderNodeTexCoord'); n = nd(ct, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .012 if ocean else .05; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .6; n.inputs['Distortion'].default_value = .8; ct.links.new(tc.outputs['Object'], n.inputs['Vector']); ct.links.new(math_(ct, 'MULTIPLY', ramp(ct, n.outputs[0], [(.60 - .1 * clouds, (0, 0, 0)), (.78 - .1 * clouds, (1, 1, 1))]).outputs[0], .92), cb.inputs['Alpha']); cb.inputs['Emission Color'].default_value = (.5, .62, .85, 1); cb.inputs['Emission Strength'].default_value = .10; CL = cap(RE + 7, c); CL.location = (0, 0, 7)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; tc = nd(nt, 'ShaderNodeTexCoord'); sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); zh = nd(nt, 'ShaderNodeMath'); zh.operation = 'SUBTRACT'; nt.links.new(sx.outputs[2], zh.inputs[0])
    e1 = nd(nt, 'ShaderNodeMath'); e1.operation = 'DIVIDE'; nt.links.new(math_(nt, 'MAXIMUM', zh.outputs[0], 0.0), e1.inputs[0]); g1 = math_(nt, 'POWER', 2.718, math_(nt, 'MULTIPLY', e1.outputs[0], -1.0)); g2 = math_(nt, 'POWER', 2.718, math_(nt, 'MULTIPLY', e1.outputs[0], -4.5))
    col = mixc(nt, g1, (0, 0, 0), (.10, .30, .95)); col = mixc(nt, math_(nt, 'MULTIPLY', g2, .8), col, (.75, .88, 1.0)); vo = nd(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 190; nt.links.new(tc.outputs['Generated'], vo.inputs['Vector']); st = ramp(nt, vo.outputs['Distance'], [(.035, (1, 1, 1)), (.075, (0, 0, 0))]).outputs[0]; wn = nd(nt, 'ShaderNodeSeparateColor'); nt.links.new(vo.outputs['Color'], wn.inputs[0]); st = math_(nt, 'MULTIPLY', st, math_(nt, 'POWER', wn.outputs[0], 5.0)); star = nd(nt, 'ShaderNodeMath'); star.operation = 'MULTIPLY'; nt.links.new(st, star.inputs[0]); star.inputs[1].default_value = 0
    col = mixc(nt, 1.0, col, star.outputs[0], 'ADD'); nt.links.new(col, nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = 1.0
    L = bpy.data.lights.new('sun', 'SUN'); L.energy = 5.0; L.color = (1, .94, .85); L.angle = .009; o = link(bpy.data.objects.new('sun', L)); o.rotation_euler = Vector(sunv).to_track_quat('Z', 'Y').to_euler()
    def seth(h, stars=None):
        root.location = (0, 0, -h); zh.inputs[1].default_value = -math.sin(math.acos(RE / (RE + h))); s_ = clamp(h / 70); e1.inputs[1].default_value = lerp(.55, .030, eout(clamp(h / 45))) * (1 if h < 100 else (100 / h) ** .45); hz.inputs[1].default_value = -lerp(75, 800, clamp(h / 200)); star.inputs[1].default_value = 5 * clamp((h - 45) / 60) if stars is None else stars; em.inputs[1].default_value = lerp(.85, .5, s_)
    return root, seth, CL
