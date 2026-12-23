# big 3D eye, cork approaching. World: eye centre at origin, looks toward -y. 1 unit = eyeball radius/2.4
world((0.004, 0.006, 0.016)); RE = 4.0
def iris_image():
    n = 1536; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); x = (xx / n - .5) * 2; y = (yy / n - .5) * 2; r = np.sqrt(x * x + y * y); th = np.arctan2(y, x)
    rg = np.random.default_rng(5); img = np.zeros((n, n, 3), np.float32)
    ri, rp = 0.40, 0.135                                    # iris / pupil radius in front projection (fraction of eyeball)
    u = np.clip((r - rp) / (ri - rp), 0, 1)
    fib = np.zeros_like(r)
    for k in range(9):
        f = int(rg.integers(30, 190)); fib += np.sin(th * f + rg.uniform(0, 6.28) + 3.2 * np.sin(u * (3 + k) + k) + 1.3 * np.sin(th * 5 + k)) / (1 + k * .25)
    fib = np.clip(0.5 + fib * 0.16, 0, 1) ** 1.3
    c1 = np.array([.50, .28, .08]); c2 = np.array([.10, .30, .42]); c3 = np.array([.02, .07, .13])
    base = (1 - u[..., None]) ** 1.6 * c1 + (1 - (1 - u[..., None]) ** 1.6) * c2
    col = base * (0.35 + 1.25 * fib[..., None]); col = col * (1 - np.clip((u - .78) / .22, 0, 1)[..., None]) + c3 * np.clip((u - .78) / .22, 0, 1)[..., None]
    col *= np.clip((r - rp) / 0.02, 0, 1)[..., None]
    scl = np.array([.80, .77, .74]) * (1 - 0.18 * np.clip((r - .5) / .5, 0, 1)[..., None]); scl = np.broadcast_to(scl, img.shape).copy()
    # fine veins
    import cv2
    vein = np.zeros((n, n), np.float32)
    for k in range(46):
        a = rg.uniform(0, 6.28); q = rg.uniform(.75, .98); px = [];
        for j in range(26):
            px.append((int((q * np.cos(a) * .5 + .5) * n), int((q * np.sin(a) * .5 + .5) * n))); q -= rg.uniform(.003, .016); a += rg.normal(0, .022)
        cv2.polylines(vein, [np.array(px, np.int32)], False, float(rg.uniform(.25, .8)), int(rg.integers(1, 4)), cv2.LINE_AA)
    vein = cv2.GaussianBlur(vein, (0, 0), 1.3)[..., None] * 0.55; scl = scl * (1 - vein) + np.array([.62, .16, .13]) * vein
    m = np.clip((r - ri) / 0.022, 0, 1)[..., None]; img = col * (1 - m) + scl * m
    p = f'{HERE}/iris.png'; cv2.imwrite(p, (np.clip(img[..., ::-1], 0, 1) ** (1 / 1.5) * 255).astype(np.uint8)); return p
em_, eb, ent = mat('eyeb', Roughness=0.18, Coat_Weight=1.0, Coat_Roughness=0.0, Coat_IOR=1.45, Subsurface_Weight=0.0)
tx = ent.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(iris_image()); ent.links.new(tx.outputs[0], eb.inputs['Base Color'])
# eyeball: sphere with a corneal bulge; projected UV from the front
vs = []; fs = []; nt_, np_ = 140, 200
for i in range(nt_ + 1):
    a = math.pi * 0.62 * i / nt_; bul = 0.10 * RE * math.exp(-(a / 0.36) ** 4)
    for j in range(np_):
        p = 2 * math.pi * j / np_; q = RE + bul; vs.append((q * math.sin(a) * math.cos(p), -q * math.cos(a), q * math.sin(a) * math.sin(p)))
for i in range(nt_):
    for j in range(np_): fs.append((i * np_ + j, i * np_ + (j + 1) % np_, (i + 1) * np_ + (j + 1) % np_, (i + 1) * np_ + j))
me = bpy.data.meshes.new('eye'); me.from_pydata(vs, [], fs); L = me.uv_layers.new(name='uv')
for p in me.polygons:
    p.use_smooth = True
    for li in p.loop_indices:
        v = me.vertices[me.loops[li].vertex_index].co; s_ = Vector((v.x, v.z)); L.data[li].uv = (0.5 + v.x / (2 * RE), 0.5 + v.z / (2 * RE))
me.materials.append(em_); eyeo = link(bpy.data.objects.new('eye', me))
# skin with an almond opening; lids ride on the eyeball
SK, sb, snt = mat('skin', Base_Color=(0.56, 0.31, 0.21, 1), Roughness=0.46, Subsurface_Weight=0.0, Subsurface_Scale=0.35, Specular_IOR_Level=0.45); sb.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.18)
tcs = snt.nodes.new('ShaderNodeTexCoord'); n1 = snt.nodes.new('ShaderNodeTexVoronoi'); n1.inputs['Scale'].default_value = 3.2; n2 = snt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 0.9; n2.inputs['Detail'].default_value = 7
for x in (n1, n2): snt.links.new(tcs.outputs['Object'], x.inputs['Vector'])
bp1 = snt.nodes.new('ShaderNodeBump'); bp1.inputs['Strength'].default_value = 0.22; bp1.inputs['Distance'].default_value = 0.08; snt.links.new(n1.outputs['Distance'], bp1.inputs['Height']); snt.links.new(bp1.outputs[0], sb.inputs['Normal'])
crs = snt.nodes.new('ShaderNodeValToRGB'); crs.color_ramp.elements[0].position = .3; crs.color_ramp.elements[0].color = (0.53, 0.29, 0.205, 1); crs.color_ramp.elements[1].position = .7; crs.color_ramp.elements[1].color = (0.66, 0.41, 0.29, 1); snt.links.new(n2.outputs[0], crs.inputs[0]); snt.links.new(crs.outputs[0], sb.inputs['Base Color'])
NA, NS = 192, 84; AX = 3.75
def lid(th, up, lo):
    c, s_ = math.cos(th), math.sin(th); x = AX * c * (1.0 if c < 0 else 1.0); b = up if s_ >= 0 else lo
    z = b * abs(s_) ** 1.05 * (1 if s_ >= 0 else -1) - 0.22 * c; return x, z
def skin_co(up, lo):
    out = []; R1 = RE * 1.045
    for i in range(NA):
        th = 2 * math.pi * i / NA; ex, ez = lid(th, up, lo); s_ = math.sin(th)
        for j in range(NS):
            v = (j / (NS - 1)) ** 1.7; k = v * 8.0; g = 1 + k * (1.0 if s_ < 0 else 0.92); x = ex * (1 + k * 0.95); z = ez + (g - 1) * (2.9 * s_ + 0.25 * ez)
            r2 = x * x + z * z; ysp = -math.sqrt(max(R1 * R1 - r2, 0)) if r2 < R1 * R1 else 0.0
            face = -1.5 + 0.028 * (x * x) * 0.45 - 1.5 * math.exp(-((z - 6.4) / 2.2) ** 2) - 0.25 * math.exp(-((z + 5.6) / 2.8) ** 2) * math.exp(-(x / 9) ** 2) + 0.42 * 2.2 * math.log1p(math.exp(min(40, -(x + 9.5) / 2.2)))
            w_ = clamp((math.sqrt(r2) - RE * 0.80) / (RE * 0.42)); w_ = w_ * w_ * (3 - 2 * w_); y = ysp * (1 - w_) + face * w_
            if s_ > 0.05: y += 0.34 * math.exp(-((v - 0.20) / 0.028) ** 2) * min(1, s_ * 2.5)               # upper lid crease
            y -= 0.17 * math.exp(-(v / 0.035) ** 2)                                                             # lid margin thickness
            if s_ < -0.1: y += 0.12 * math.exp(-((v - 0.24) / 0.05) ** 2)
            out.append((x, y, z))
        # inner rim folds back to the eyeball
    for i in range(NA):
        x, y, z = out[i * NS]; out.append((x, y + 0.5, z * 1.0))
    return out
vs = skin_co(2.05, 1.55); fs = [(i * NS + j, i * NS + j + 1, ((i + 1) % NA) * NS + j + 1, ((i + 1) % NA) * NS + j) for i in range(NA) for j in range(NS - 1)]
fs += [(NA * NS + i, i * NS, ((i + 1) % NA) * NS, NA * NS + (i + 1) % NA) for i in range(NA)]
ms_ = bpy.data.meshes.new('skin'); ms_.from_pydata(vs, [], fs)
for p in ms_.polygons: p.use_smooth = True
ms_.materials.append(SK); link(bpy.data.objects.new('skin', ms_))
# lashes: one curve object, rebuilt from the lid edge each frame
LM, _, _ = mat('lash', Base_Color=(0.012, 0.008, 0.006, 1), Roughness=0.45)
lc = bpy.data.curves.new('lash', 'CURVE'); lc.dimensions = '3D'; lc.bevel_depth = 0.032; lc.bevel_resolution = 1; LA = []; RL = random.Random(8)
for k in range(150):
    up_ = k < 98; th = RL.uniform(0.10, math.pi - 0.10) if up_ else RL.uniform(math.pi + .25, 2 * math.pi - .25); sp_ = lc.splines.new('POLY'); sp_.points.add(8); LA.append((sp_, th, up_, RL.uniform(.75, 1.15), RL.uniform(-.25, .25)))
lc.materials.append(LM); link(bpy.data.objects.new('lash', lc))
# eyebrow
for k in range(330):
    pass
br = bpy.data.curves.new('brow', 'CURVE'); br.dimensions = '3D'; br.bevel_depth = 0.045; br.bevel_resolution = 1
for k in range(520):
    u = RL.random(); x = lerp(-6.2, 6.6, u); zc = 7.4 + 1.1 * math.sin(math.pi * u) - 0.5 * u; z = zc + RL.gauss(0, 0.42 * (1 - .5 * u)); sp_ = br.splines.new('POLY'); sp_.points.add(5); L_ = RL.uniform(1.0, 1.9); dx = 0.75 + .3 * u; dz = lerp(.75, -.35, u) + RL.uniform(-.15, .15)
    yb = -1.5 + 0.0126 * x * x - 1.5 * math.exp(-((z - 6.4) / 2.2) ** 2) + 0.92 * math.log1p(math.exp(-(x + 9.5) / 2.2))
    for j, p in enumerate(sp_.points): v = j / 5; p.co = (x + dx * L_ * v, yb - 0.02 - 0.55 * math.sin(math.pi * min(1, v * .8)) * .55, z + dz * L_ * v - .25 * v * v, 1); p.radius = 1 - .8 * v
br.materials.append(LM); link(bpy.data.objects.new('brow', br))
ck = cork_obj(); ck.scale = (1.25,) * 3
bokeh(R, 0)
area((3, -24, -14), (0, 0, -3), 10, 1500, (1, .8, .68)); area((-16, -20, 18), (0, 0, 0), 9, 5200, (1, .84, .66)); area((20, -10, 6), (0, 0, 0), 8, 4200, (.45, .65, 1)); area((2, -34, 14), (0, 0, 0), 5, 1500, (1, 1, 1)); area((0, 14, 26), (0, 0, 5), 10, 5000, (.5, .7, 1))
AXC = Vector((-0.66, -0.62, 0.46)).normalized()        # approach direction (from the cork toward the eye is -AXC)
def upd(t):
    t0 = E['reaches'] - 0.35; tf = E['ms'] + 0.1; k = prog(t, 0.0, tf); d = lerp(40, 7.6, k ** 0.8) - 0.35 * prog(t, tf, DUR)
    close = 0.16 * eio(prog(t, tf - 0.7, DUR))                                   # lids have barely started to move
    up, lo = 2.05 * (1 - close) + 0.12 * prog(t, 0.3, 1.0), 1.55 * (1 - 0.3 * close)
    co_ = skin_co(up, lo); ms_.vertices.foreach_set('co', np.array(co_, np.float32).ravel()); ms_.update()
    for sp_, th, u_, L_, tw in LA:
        x, z = lid(th, up, lo); r2 = x * x + z * z; y = -math.sqrt(max((RE * 1.045) ** 2 - r2, 0)) - .16; o_ = -math.cos(th) * -1; n = 8
        for j, p in enumerate(sp_.points):
            v = j / n; l_ = (1.9 if u_ else 0.95) * L_
            p.co = (x + l_ * v * (0.62 * math.cos(th) + .12 * tw), y - l_ * (0.85 * v - 0.28 * v * v), z + (l_ * (0.12 * v + 0.62 * v * v) if u_ else -l_ * (0.25 * v + .25 * v * v)), 1); p.radius = 1 - .82 * v
    P = AXC * d + Vector((0, 0, 0.1)); ck.rotation_euler = ((-AXC).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(1.2 * t, 3, 'Z')).to_euler(); ck.location = P - (-AXC) * 5.0 * 1.25
    k2 = eio(t / DUR); look(Vector((lerp(8.0, 4.5, k2), lerp(-40, -33, k2), lerp(3.4, 2.0, k2))) + drift(t, .08), (lerp(-3.4, -2.6, k2), -3.0, lerp(1.3, 1.0, k2)), 50, None, 0.6); cam.dof.focus_distance = (Vector((0, -4, 0)) - co.location).length
    proj('eye', (0, -4, 0)); proj('cork', P)
