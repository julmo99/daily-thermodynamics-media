# ================================================================= ocean (camera-centred polar grid, waves sampled from the FFT ocean modifier)
class Sea:
    def __init__(s, tile=90., scale=1.4, chop=1.1, r0=.6, r1=9000., nr=430, na=430, half=58, col=(.004, .030, .042), wind=14., rough=.07, dirv=0.0):
        s.tile = tile; o = s.src = bpy.data.objects.new('osrc', bpy.data.meshes.new('osrc')); sc.collection.objects.link(o); o.hide_render = True; m = s.mod = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.resolution = m.viewport_resolution = 14; m.spatial_size = int(tile); m.wave_scale = scale; m.choppiness = chop; m.wind_velocity = wind; m.use_foam = True; m.foam_layer_name = 'foam'; m.foam_coverage = .12; m.wave_alignment = .25; m.wave_direction = dirv
        s.R = np.geomspace(r0, r1, nr); s.A = np.radians(np.linspace(-half, half, na)); s.rr, s.aa = np.meshgrid(s.R, s.A, indexing='ij'); s.step = np.gradient(s.R)[:, None]
        idx = np.arange(nr * na).reshape(nr, na); fs = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); me = s.me = bpy.data.meshes.new('sea'); me.from_pydata(np.zeros((nr * na, 3)).tolist(), [], fs.tolist()); [setattr(p, 'use_smooth', True) for p in me.polygons]
        me.attributes.new('foamv', 'FLOAT', 'POINT'); mt, b, nt = mat('sea', Base_Color=(*col, 1), Roughness=rough, IOR=1.33); at = nd(nt, 'ShaderNodeAttribute'); at.attribute_name = 'foamv'; tc = nd(nt, 'ShaderNodeTexCoord')
        n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 5; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); n1 = nd(nt, 'ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .13; n1.inputs['Detail'].default_value = 5; nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); s.nw = n
        f = ramp(nt, math_(nt, 'ADD', at.outputs['Fac'], math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n.outputs[0], .5), .9)), [(.42, (0, 0, 0)), (.72, (1, 1, 1))]).outputs[0]
        nt.links.new(mixc(nt, f, col, (.78, .84, .86)), b.inputs['Base Color']); nt.links.new(math_(nt, 'ADD', rough, math_(nt, 'MULTIPLY', f, .7)), b.inputs['Roughness'])
        bp = nd(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .18; nt.links.new(math_(nt, 'ADD', math_(nt, 'MULTIPLY', n.outputs[0], .35), math_(nt, 'MULTIPLY', n1.outputs[0], 3.0)), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); me.materials.append(mt); s.o = link(bpy.data.objects.new('sea', me)); s.mat = mt; s.b = b
    def field(s, t):
        s.mod.time = t; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = s.src.evaluated_get(dg).data; n = int(round(math.sqrt(len(e.vertices)))); P = np.empty(n * n * 3, np.float32); e.vertices.foreach_get('co', P); P = P.reshape(n, n, 3)[:-1, :-1]; m = n - 1; g = np.linspace(-s.tile / 2, s.tile / 2, n)[:-1]; gx, gy = np.meshgrid(g, g); s.D = np.stack([P[..., 0] - gx, P[..., 1] - gy, P[..., 2]], -1); s.D[..., :2] -= s.D[..., :2].mean((0, 1))
        a = e.attributes['foam']; F = np.zeros(len(a.data) * (4 if a.data_type.endswith('COLOR') else 1), np.float32); a.data.foreach_get('color' if a.data_type.endswith('COLOR') else 'value', F); F = F.reshape(len(a.data), -1)[:, 0]
        if len(F) != n * n: vi = np.empty(len(F), int); e.loops.foreach_get('vertex_index', vi); G = np.zeros(n * n, np.float32); G[vi] = F; F = G
        s.F = F.reshape(n, n)[:-1, :-1]; s.m = m
    def sample(s, x, y):
        X = (x / s.tile + .5) % 1 * s.m; Y = (y / s.tile + .5) % 1 * s.m; i = np.floor(X).astype(int); j = np.floor(Y).astype(int); u = (X - i)[..., None]; v = (Y - j)[..., None]; i %= s.m; j %= s.m; i1 = (i + 1) % s.m; j1 = (j + 1) % s.m; D = s.D; d = (1 - v) * ((1 - u) * D[j, i] + u * D[j, i1]) + v * ((1 - u) * D[j1, i] + u * D[j1, i1]); return d, s.F[j, i]
    def height(s, x, y): return float(s.sample(np.array([x]), np.array([y]))[0][0, 2])
    def set(s, t, c, head, extra=None, fk=1.0):
        """c: camera ground point, head: view azimuth (0 = +y); extra(x, y) -> (dz, foam)"""
        s.field(t); a = s.aa + head; x = c[0] + s.rr * np.sin(a); y = c[1] + s.rr * np.cos(a); d, f = s.sample(x, y); k = np.clip(1.4 - s.step / (s.tile * .06), .0, 1); d = d * k[..., None]; f = f * k * fk; z = d[..., 2]
        if extra: dz, ff = extra(x, y); z = z + dz; f = np.maximum(f, ff)
        s.me.vertices.foreach_set('co', np.stack([x + d[..., 0], y + d[..., 1], z], -1).astype(np.float32).ravel()); s.me.attributes['foamv'].data.foreach_set('value', f.astype(np.float32).ravel()); s.me.update()
# ================================================================= sky
def skyworld(el=14, az=200, st=.2, sun=6., suncol=(1, .78, .55), dust=2.0, extra_el=4):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sun_elevation = math.radians(el); sky.sun_rotation = math.radians(az); sky.sun_disc = False
    for a in ('dust_density', 'aerosol_density'):
        if hasattr(sky, a): setattr(sky, a, dust)
    nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = st
    L = bpy.data.lights.new('sun', 'SUN'); L.energy = sun; L.color = suncol; L.angle = .012; o = link(bpy.data.objects.new('sun', L)); a = math.radians(az); e = math.radians(el + extra_el); o.rotation_euler = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); return nt, L
def gloom(az=232, el=11, st=1.0, sun=6.5, suncol=(1, .66, .40), hor=(.95, .50, .24), mid=(.23, .20, .20), top=(.050, .054, .066)):
    """ash-choked sky: burning horizon, dark lid of cloud"""
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; tc = nd(nt, 'ShaderNodeTexCoord'); sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); mp = nd(nt, 'ShaderNodeMapping'); mp.inputs[3].default_value = (1, 1, 3.4); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.9; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .58; n.inputs['Distortion'].default_value = .5; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    e = math_(nt, 'ADD', sx.outputs[2], math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n.outputs[0], .5), math_(nt, 'MULTIPLY', math_(nt, 'MAXIMUM', sx.outputs[2], 0.0), 2.2))); c = ramp(nt, e, [(0, hor), (.055, tuple(v * .82 for v in hor)), (.17, mid), (.42, top), (1, tuple(v * .8 for v in top))]).outputs[0]; nt.links.new(mixc(nt, 1.0, c, ramp(nt, n.outputs[0], [(.3, (.62, .60, .60)), (.7, (1.35, 1.28, 1.2))]).outputs[0], 'MULTIPLY'), nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = st
    L = bpy.data.lights.new('sun', 'SUN'); L.energy = sun; L.color = suncol; L.angle = .02; o = link(bpy.data.objects.new('sun', L)); a = math.radians(az); e = math.radians(el); o.rotation_euler = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler(); return nt, L
def haze(m, dist, col=(.55, .60, .68), st=.5):
    """aerial perspective on a material"""
    nt = m.node_tree; out = nt.nodes['Material Output']; src = out.inputs[0].links[0].from_socket; cd = nd(nt, 'ShaderNodeCameraData'); f = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'POWER', 2.718, math_(nt, 'DIVIDE', cd.outputs['View Distance'], -dist))); em = nd(nt, 'ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = st; ms = nd(nt, 'ShaderNodeMixShader'); nt.links.new(f, ms.inputs[0]); nt.links.new(src, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0]); return em
# ================================================================= ash plume made of solid cauliflower puffs
def puffmesh(sd, m, sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; me = o.data; P = np.array([v.co[:] for v in me.vertices]); g = np.random.default_rng(sd); N = P / np.linalg.norm(P, axis=1)[:, None]; r = np.ones(len(P))
    for sz, n, amp in ((.95, 9, .24), (.55, 34, .20), (.28, 150, .15), (.15, 520, .095), (.085, 1500, .05)):            # billows: unions of bumps at 4 scales
        C = g.normal(size=(n, 3)); C /= np.linalg.norm(C, axis=1)[:, None]; b = np.zeros(len(P))
        for c in C: q = np.arccos(np.clip(N @ c, -1, 1)) / sz; b = np.maximum(b, np.sqrt(np.clip(1 - q * q, 0, 1)) * g.uniform(.7, 1))
        r += amp * (b - .4)
    me.vertices.foreach_set('co', (N * r[:, None]).astype(np.float32).ravel()); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); bpy.data.objects.remove(o); return me
def ashmat(col=(.115, .098, .088), hz=None, hc=(.5, .55, .62), hs=.45):
    m, b, nt = mat('ash', Roughness=1.0); b.inputs['Specular IOR Level'].default_value = 0; tc = nd(nt, 'ShaderNodeTexCoord'); n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 7; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .7; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    oi = nd(nt, 'ShaderNodeObjectInfo'); sp = nd(nt, 'ShaderNodeSeparateColor'); nt.links.new(oi.outputs['Color'], sp.inputs[0]); c = mixc(nt, n.outputs[0], tuple(v * .7 for v in col), tuple(v * 1.5 for v in col)); vl = nd(nt, 'ShaderNodeVectorMath'); vl.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], vl.inputs[0]); cv = ramp(nt, math_(nt, 'SUBTRACT', vl.outputs['Value'], .55), [(.30, (.16, .15, .15)), (.72, (1.25, 1.2, 1.15))]).outputs[0]; nt.links.new(mixc(nt, sp.outputs[1], mixc(nt, 1.0, c, cv, 'MULTIPLY'), (.62, .60, .58)), b.inputs['Base Color'])
    bp = nd(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .12; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    vv = nd(nt, 'ShaderNodeVectorMath'); vv.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], vv.inputs[0]); crease = math_(nt, 'SUBTRACT', 1.32, vv.outputs['Value']); h = math_(nt, 'MULTIPLY', math_(nt, 'POWER', math_(nt, 'MAXIMUM', math_(nt, 'ADD', math_(nt, 'MULTIPLY', crease, 1.5), math_(nt, 'SUBTRACT', n.outputs[0], .55)), 0.0), 2.2), sp.outputs[0])
    cr = ramp(nt, h, [(0, (.0, .0, .0)), (.12, (.45, .03, .002)), (.35, (1, .22, .02)), (.7, (1, .62, .16)), (1, (1, .93, .65))]); nt.links.new(cr.outputs[0], b.inputs['Emission Color']); nt.links.new(math_(nt, 'MULTIPLY', h, 7.0), b.inputs['Emission Strength'])
    if hz: haze(m, hz, hc, hs)
    return m
class Plume:
    """puffs: (birth, path fn) with per-puff noise; heat in object colour R, whiteness in G"""
    def __init__(s, meshes): s.M = meshes; s.P = []
    def add(s, birth, fn): o = link(bpy.data.objects.new('puff', R.choice(s.M))); s.P.append((o, birth, fn, Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))), Euler((R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6)))))
    def set(s, t):
        for o, b, fn, w, e in s.P:
            a = t - b; o.hide_render = a <= 0
            if a <= 0: continue
            p, r, h, g = fn(a); o.location = p; o.scale = (r, r, r * .95); o.rotation_euler = (e.x + w.x * a * .35, e.y + w.y * a * .35, e.z + w.z * a * .35); o.color = (h, g, 0, 1)
            if r < 1e-3: o.hide_render = True
def cone_mesh(R0, H, rc, m, seed=4, n=220, gull=.35):
    a, q = np.meshgrid(np.linspace(0, 2 * math.pi, n + 1), np.linspace(0, 1, 90)); r = R0 * (1 - q) + rc * q; z = H * q ** 1.55; nn = noise2(a * 6 + seed, q * 3 + seed, seed, 6); g = np.abs(np.sin(a * 17 + 3 * noise2(a * 2, q * 2 + 5, seed + 3, 3))) ; r = r * (1 + .22 * nn * (1 - q * .5)) - gull * .12 * R0 * g * (1 - q) * q * 2; z = z * (1 + .18 * nn) - .02 * H; crater = q > .955; z[crater] -= H * .09 * ((q[crater] - .955) / .045)
    V = np.stack([r * np.cos(a), r * np.sin(a), z], -1).reshape(-1, 3); k = np.arange((n + 1) * 90).reshape(90, n + 1); fs = np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('vol'); me.from_pydata(V.tolist(), [], fs.tolist()); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.materials.append(m); return link(bpy.data.objects.new('vol', me))
def volmat(H, R0, hz=None, hc=(.5, .55, .62), hs=.45, jungle=.5):
    m, b, nt = mat('volc', Roughness=.95); tc = nd(nt, 'ShaderNodeTexCoord'); sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0]); n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 26 / R0; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .65; nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    q = math_(nt, 'ADD', math_(nt, 'DIVIDE', sx.outputs[2], H), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', n.outputs[0], .5), .55)); c = ramp(nt, q, [(jungle * .5, (.022, .045, .016)), (jungle, (.055, .06, .03)), (jungle + .12, (.075, .06, .05)), (.95, (.045, .036, .034))]).outputs[0]; nt.links.new(c, b.inputs['Base Color']); bp = nd(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = R0 * .012; nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    lv = nd(nt, 'ShaderNodeTexNoise'); lv.inputs['Scale'].default_value = 7 / R0; lv.inputs['Detail'].default_value = 6; mp = nd(nt, 'ShaderNodeMapping'); mp.inputs[3].default_value = (1, 1, .22); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], lv.inputs['Vector']); v = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', lv.outputs[0], .5)), 34.0)); k = nd(nt, 'ShaderNodeMath'); k.operation = 'MULTIPLY'; nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'MAXIMUM', v, 0.0), math_(nt, 'POWER', math_(nt, 'MAXIMUM', math_(nt, 'DIVIDE', sx.outputs[2], H), 0.0), .8)), k.inputs[0]); k.inputs[1].default_value = 0; cr = ramp(nt, k.outputs[0], [(0, (0, 0, 0)), (.3, (.8, .06, .004)), (1, (1, .5, .08))]); nt.links.new(cr.outputs[0], b.inputs['Emission Color']); nt.links.new(math_(nt, 'MULTIPLY', k.outputs[0], 6.0), b.inputs['Emission Strength'])
    if hz: haze(m, hz, hc, hs)
    return m, k.inputs[1]
def dome(m_st=1.0):
    """condensation shell of the blast wave"""
    m = bpy.data.materials.new('dome'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.95, .96, .98, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Emission Color'].default_value = (.8, .88, 1, 1); b.inputs['Emission Strength'].default_value = .22; lw = nd(nt, 'ShaderNodeLayerWeight'); lw.inputs[0].default_value = .22; tc = nd(nt, 'ShaderNodeTexCoord'); n = nd(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 7; nt.links.new(tc.outputs['Object'], n.inputs['Vector']); k = nd(nt, 'ShaderNodeMath'); k.operation = 'MULTIPLY'; sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0]); low = math_(nt, 'POWER', math_(nt, 'SUBTRACT', 1.0, math_(nt, 'ABSOLUTE', sx.outputs[2]), clampit=True), 1.2)
    nt.links.new(math_(nt, 'MULTIPLY', math_(nt, 'ADD', math_(nt, 'POWER', lw.outputs[1], 1.6), math_(nt, 'MULTIPLY', low, .13)), math_(nt, 'ADD', .35, math_(nt, 'MULTIPLY', n.outputs[0], 1.1))), k.inputs[0]); k.inputs[1].default_value = m_st; nt.links.new(math_(nt, 'MINIMUM', k.outputs[0], .97), b.inputs['Alpha']); bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=100, radius=1); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.visible_shadow = False; return o, k.inputs[1]
def flashlight(loc, r=1): return point(loc, 0, (.72, .82, 1), r)
def bolt(m, p, q, w, sd):
    g = random.Random(sd); pts = [Vector(p), Vector(q)]; amp = (pts[1] - pts[0]).length * .16
    for _ in range(6):
        n = []
        for a, b in zip(pts, pts[1:]): n += [a, (a + b) / 2 + Vector((g.uniform(-1, 1), g.uniform(-1, 1) * .5, g.uniform(-1, 1))) * amp]
        pts = n + [pts[-1]]; amp *= .52
    return curve('bolt', [v[:] for v in pts], w, m)
# ================================================================= steamship with sails (1880s), bow toward +x, 1 unit = 1 m
def ship():
    g = link(bpy.data.objects.new('ship', None)); L = 34.; n = 61; X = np.linspace(-L, L, n); vs = []; fs = []
    hull, hb, nt = mat('hull', Roughness=.45); tc = nd(nt, 'ShaderNodeTexCoord'); sx = nd(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0]); nz = nd(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .8; nz.inputs['Detail'].default_value = 7; nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); r = ramp(nt, math_(nt, 'DIVIDE', math_(nt, 'ADD', sx.outputs[2], 3.0), 9.0), [(0, (.22, .03, .02)), (.36, (.22, .03, .02)), (.365, (.014, .014, .016)), (.80, (.014, .014, .016)), (.805, (.70, .66, .58)), (.84, (.70, .66, .58)), (.845, (.016, .016, .018))]); r.color_ramp.interpolation = 'CONSTANT'; nt.links.new(mixc(nt, math_(nt, 'MULTIPLY', ramp(nt, nz.outputs[0], [(.55, (0, 0, 0)), (.72, (1, 1, 1))]).outputs[0], .45), r.outputs[0], (.16, .06, .03)), hb.inputs['Base Color'])
    S = 13
    for x in X:
        u = x / L; bow = max(0, u); st = max(0, -u); B = 4.7 * (1 - bow ** 3.2) * (1 - .45 * st ** 4) + .03; zt = 4.1 + 2.0 * bow ** 2 + .9 * st ** 2; zb = -3 + 1.2 * bow ** 6 + 1.6 * st ** 5
        for k in range(S): q = k / (S - 1); y = B * min(1, (q * 1.9) ** (.55 + .9 * bow ** 2 + .6 * st ** 3)) * (1 + .10 * bow * q); vs.append((x + 2.6 * bow ** 3 * q, y, lerp(zb, zt, q)))
        for k in range(S): v = vs[-S + 0]; pass
    m_ = n * S; vs += [(x, -y, z) for x, y, z in vs]
    for i in range(n - 1):
        for k in range(S - 1): a = i * S + k; b = a + S; fs.append((a, b, b + 1, a + 1)); fs.append((m_ + a, m_ + a + 1, m_ + b + 1, m_ + b))
    k0 = (n - 1) * S; fs += [(k, m_ + k, m_ + k + 1, k + 1) for k in range(S - 1)]
    me = bpy.data.meshes.new('hull'); me.from_pydata(vs, [], fs); me.materials.append(hull); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = link(bpy.data.objects.new('hull', me), g); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .12
    wood = plain('deckw', (.30, .19, .10), .7); dv = [];
    for x in X: u = x / L; bow = max(0, u); st = max(0, -u); B = 4.55 * (1 - bow ** 3.2) * (1 - .45 * st ** 4) + .02; z = 3.05 + 2.0 * bow ** 2 + .9 * st ** 2; dv += [(x + 2.0 * bow ** 3, B, z), (x + 2.0 * bow ** 3, -B, z)]
    me = bpy.data.meshes.new('deck'); me.from_pydata(dv, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]); me.materials.append(wood); link(bpy.data.objects.new('deck', me), g)
    wh = plain('wht', (.72, .69, .62), .5); dk = plain('dkm', (.03, .03, .032), .45, .6); spar = plain('spar', (.26, .15, .07), .55); red = plain('fun', (.42, .05, .025), .5); lit = emis('wlit', (1, .62, .25), 5)[0]
    box(13, 4.6, 2.3, (-3, 0, 4.2), wh, g, .06); box(7, 3.8, 1.9, (-1.5, 0, 6.2), wh, g, .06); box(5, 4, 2, (-22, 0, 4.4), wh, g, .06); box(3.2, 6.6, .18, (.8, 0, 7.2), dk, g, .03)
    for sx_ in (-1, 1):
        for k in range(8): cyl(.23, .06, (-8.4 + k * 1.5, sx_ * 2.31, 4.35), lit if k % 3 else dk, g, (math.pi / 2, 0, 0), 20)
        for k in range(20): cyl(.17, .05, (-26 + k * 2.6, sx_ * 4.72 * (1 if abs(-26 + k * 2.6) < 17 else .965), 2.0), lit if k % 2 else dk, g, (math.pi / 2, 0, 0), 16)
        for k in range(3): o = ball(wh); o.parent = g; o.scale = (2.0, .55, .5); o.location = (-7 + k * 5, sx_ * 3.3, 6.2)
    lathe('funnel', [(1.0, 0), (1.0, 6.4), (1.08, 6.4), (1.08, 6.9), (.9, 6.9), (.9, 5)], red, 48, parent=g).location = (-3.5, 0, 6.8); lathe('ftop', [(1.03, 5.3), (1.03, 6.3)], dk, 48, parent=g).location = (-3.5, 0, 6.8)
    sail, sb, sn = mat('sail', Base_Color=(.62, .54, .41, 1), Roughness=.9); sb.inputs['Transmission Weight'].default_value = 0; wv = nd(sn, 'ShaderNodeTexWave'); wv.inputs['Scale'].default_value = .55; wv.bands_direction = 'Y'; tc = nd(sn, 'ShaderNodeTexCoord'); sn.links.new(tc.outputs['Object'], wv.inputs['Vector']); sn.links.new(mixc(sn, ramp(sn, wv.outputs[0], [(.0, (1, 1, 1)), (.05, (0, 0, 0))]).outputs[0], (.62, .54, .41), (.40, .33, .24)), sb.inputs['Base Color'])
    sails = []; rope = dk
    for mx, H in ((17, 25), (1.5, 28), (-14.5, 24)):
        lathe('mast', [(.30, 0), (.24, H * .6), (.10, H), (0, H)], spar, 16, parent=g).location = (mx, 0, 3.2)
        zz = [H * .30, H * .52, H * .71, H * .87]; W = [7.6, 6.6, 5.3, 4.0]
        for z, w in zip(zz, W): cyl(.13, 2 * w, (mx + .35, w, z + 3.2), spar, g, (math.pi / 2, 0, 0), 10)
        for k in range(3):
            nu, nv = 17, 13; me = bpy.data.meshes.new('sail'); me.from_pydata([(0, 0, 0)] * (nu * nv), [], [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]); me.materials.append(sail); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = link(bpy.data.objects.new('sail', me), g); u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); sails.append((me, u, v, mx + .4, zz[k] + 3.35, zz[k + 1] + 3.05, W[k] * .95, W[k + 1] * .95, R.uniform(0, 6)))
        for sy in (-1, 1):
            for k in range(4): curve('sh', [(mx - 1.4 + k * .8, sy * 4.5, 4.1), (mx, 0, H * .62 + 3.2)], .035, rope, g)
            for q in (.2, .38, .56, .74): curve('rl', [(mx - 1.4 * (1 - q), sy * 4.5 * (1 - q), lerp(4.1, H * .62 + 3.2, q)), (mx + 1.0 * (1 - q), sy * 4.5 * (1 - q), lerp(4.1, H * .62 + 3.2, q))], .025, rope, g)
            curve('bs', [(mx, 0, H + 3), (mx - 9, sy * 3.6, 4.3)], .03, rope, g)
    curve('bow', [(33, 0, 6.0), (44, 0, 9.2)], .22, spar, g); [curve('st', [(43, 0, 9), (17, 0, z)], .035, rope, g) for z in (26, 20, 14)]; curve('st2', [(17, 0, 27.5), (1.5, 0, 30.5), (-14.5, 0, 26.5), (-33, 0, 5.5)], .035, rope, g)
    # rail
    for sx_ in (-1, 1): curve('rail', [(x + 2.6 * max(0, x / L) ** 3, sx_ * (4.7 * (1 - max(0, x / L) ** 3.2) * (1 - .45 * max(0, -x / L) ** 4) + .03), 5.05 + 2.0 * max(0, x / L) ** 2 + .9 * max(0, -x / L) ** 2) for x in X[::2]], .05, wh, g)
    def setsails(t, bil):
        for me, u, v, x0, z0, z1, w0, w1, ph in sails:
            w = w0 + (w1 - w0) * v; y = u * w * (1 - .05 * np.sin(math.pi * v)); b = np.sin(math.pi * v) ** .8 * (1 - u ** 2) ** .7; x = x0 + bil * b * 2.2 + .10 * np.sin(u * 7 + t * 11 + ph) * np.sin(v * 5 + t * 8) * (1 + abs(bil) * .4); z = z0 + (z1 - z0) * v; me.vertices.foreach_set('co', np.stack([x, y, z], -1).astype(np.float32).ravel()); me.update()
    return g, setsails
