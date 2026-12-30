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
def noise2(x, y, seed, octv=6):
    from math import floor
    out = np.zeros_like(x); a = 1.; f = 1.
    for o in range(octv):
        g = np.random.default_rng(seed + o).random((257, 257)); X = (x * f) % 256; Y = (y * f) % 256; i = np.floor(X).astype(int); j = np.floor(Y).astype(int); u = X - i; v = Y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
        out += a * ((1 - v) * ((1 - u) * g[j, i] + u * g[j, i + 1]) + v * ((1 - u) * g[j + 1, i] + u * g[j + 1, i + 1]) - .5); a *= .5; f *= 2.03
    return out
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
    l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = link(bpy.data.objects.new('p', l), parent); o.location = loc; o.visible_camera = False; return o