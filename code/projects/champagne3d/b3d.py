"""3D shots for the champagne reel (Blender/Cycles via bpy). usage: python3 b3d.py <shot> <samples> <resx> <f0> <f1> <step> [outdir]
World: 1 unit = 1 cm (bottle slightly stylised). Bottle axis = local +z of 'root', mouth at z = 15."""
import sys, math, time, random, json, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/blender')
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
HERE = '/home/claude/champ'
SHOT = sys.argv[1]; SPP = int(sys.argv[2]); RX = int(sys.argv[3]); F0, F1, STEP = map(int, sys.argv[4:7])
if SHOT in ('press', 'jet', 'ice') and F1 > 500: STEP = 2
OD = sys.argv[7] if len(sys.argv) > 7 else f'{HERE}/r3d/{SHOT}'
os.makedirs(OD, exist_ok=True)
EV = json.load(open(f'{HERE}/events.json'))          # {shot: {dur, words...}}
E = EV[SHOT]; DUR = E['dur']; FPS = 30
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def lerp(a, b, u): return a + (b - a) * u
def eio(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= b)

# ------------------------------------------------------------------ materials
def mat(name, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for a, v in k.items():
        n = a.replace('_', ' ')
        if n in b.inputs: b.inputs[n].default_value = v
        else: print('no input', n)
    return m, b, m.node_tree
def link(o, parent=None, coll=None):
    sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def lathe(name, prof, m, seg=128, uv=False, parent=None):
    vs = []; fs = []; n = len(prof)
    for i in range(seg + (1 if uv else 0)):
        a = 2 * math.pi * i / seg
        for r, z in prof: vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        for j in range(n - 1):
            p = i * n + j; q = ((i + 1) * n + j) if uv else (((i + 1) % seg) * n + j); fs.append((p, q, q + 1, p + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    if uv:
        L = me.uv_layers.new(name='uv')
        z0, z1 = prof[0][1], prof[-1][1]
        for p in me.polygons:
            for li in p.loop_indices:
                v = me.loops[li].vertex_index; L.data[li].uv = ((v // n) / seg, (prof[v % n][1] - z0) / (z1 - z0))
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); return link(bpy.data.objects.new(name, me), parent)
def smooth_prof(pts, n=6):
    """Catmull-Rom densify"""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[a]) + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    out.append(pts[-1]); return out
def curve(name, pts, r, m, parent=None, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    cu.materials.append(m); return link(bpy.data.objects.new(name, cu), parent)

GLASS, gb, gnt = mat('glass', Base_Color=(0.006, 0.035, 0.012, 1), Roughness=0.05, Transmission_Weight=0.22, IOR=1.5, Coat_Weight=1.0, Coat_Roughness=0.02)
FOIL, fb, fnt = mat('foil', Base_Color=(0.95, 0.6, 0.17, 1), Metallic=1.0, Roughness=0.24)
_n = fnt.nodes.new('ShaderNodeTexNoise'); _n.inputs['Scale'].default_value = 2.2; _n.inputs['Detail'].default_value = 5; _b = fnt.nodes.new('ShaderNodeBump'); _b.inputs['Strength'].default_value = 0.16
fnt.links.new(_n.outputs[0], _b.inputs['Height']); fnt.links.new(_b.outputs[0], fb.inputs['Normal'])
WIRE, _, _ = mat('wire', Base_Color=(0.8, 0.8, 0.82, 1), Metallic=1.0, Roughness=0.2)
CORK, cb, cnt = mat('cork', Base_Color=(0.62, 0.38, 0.19, 1), Roughness=0.88)
def cork_nodes():
    tc = cnt.nodes.new('ShaderNodeTexCoord')
    nz = cnt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.6; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = 0.62
    vo = cnt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5.5
    for x in (nz, vo): cnt.links.new(tc.outputs['Object'], x.inputs['Vector'])
    cr = cnt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.34; e[0].color = (0.13, 0.055, 0.02, 1); e[1].position = 0.6; e[1].color = (0.74, 0.49, 0.27, 1)
    k = cr.color_ramp.elements.new(0.45); k.color = (0.56, 0.33, 0.16, 1)
    cnt.links.new(nz.outputs[0], cr.inputs[0])
    mx = cnt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.35
    cnt.links.new(cr.outputs[0], mx.inputs[6]); cnt.links.new(vo.outputs['Color'], mx.inputs[7])
    hs = cnt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.0; cnt.links.new(vo.outputs['Color'], hs.inputs['Color']); cnt.links.new(hs.outputs[0], mx.inputs[7])
    cnt.links.new(mx.outputs[2], cb.inputs['Base Color'])
    bp = cnt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.12
    cnt.links.new(nz.outputs[0], bp.inputs['Height']); cnt.links.new(bp.outputs[0], cb.inputs['Normal'])
cork_nodes()
LIQ, _, _ = mat('liq', Base_Color=(1, 0.86, 0.55, 1), Roughness=0.0, Transmission_Weight=1.0, IOR=1.33)
WATER, _, _ = mat('water', Base_Color=(0.95, 0.98, 1, 1), Roughness=0.0, Transmission_Weight=1.0, IOR=1.33)

def label_image():
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (4096, 1000), (232, 222, 198)); d = ImageDraw.Draw(im)
    fb_ = lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', z)
    for cx in (512, 1536, 2560, 3584):
        d.rectangle([cx - 470, 30, cx + 470, 970], outline=(150, 110, 40), width=8); d.rectangle([cx - 452, 48, cx + 452, 952], outline=(150, 110, 40), width=3)
        d.text((cx, 210), 'GRANDE CUVÉE', font=fb_(62), fill=(150, 110, 40), anchor='mm')
        d.text((cx, 420), 'THERMO', font=fb_(200), fill=(24, 30, 24), anchor='mm'); d.text((cx, 600), 'BRUT · 6 BAR', font=fb_(104), fill=(24, 30, 24), anchor='mm')
        d.line([cx - 300, 710, cx + 300, 710], fill=(150, 110, 40), width=5); d.text((cx, 800), 'daily.thermodynamics', font=fb_(62), fill=(90, 74, 44), anchor='mm')
    p = f'{HERE}/label.png'; im.save(p); return p

# ------------------------------------------------------------------ bottle
root = link(bpy.data.objects.new('root', None))
PROF = smooth_prof([(4.4, -13.5), (4.4, -8), (4.4, -3), (4.2, -0.5), (3.5, 2.5), (2.5, 5.5), (1.8, 8.5), (1.5, 11), (1.45, 12.9)], 6)
def rr(z):
    for (r0, z0), (r1, z1) in zip(PROF, PROF[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return 4.4
def bottle(foil=True, label=True):
    prof = [(0, -14), (3.9, -14), (4.3, -13.85)] + PROF + [(1.68, 13.05), (1.74, 13.3), (1.74, 13.6), (1.66, 13.85), (1.46, 13.95), (1.44, 14.8), (1.38, 14.97), (1.24, 15.0), (1.1, 14.95), (1.05, 14.7), (1.05, 9)]
    b = lathe('bottle', prof, GLASS, 160, parent=root)
    if foil: lathe('foil', [(rr(z) + 0.05, z) for z in np.linspace(8.0, 12.9, 24)] + [(1.75, 13.02), (1.8, 13.15)], FOIL, 160, parent=root)
    if label:
        lm, lb, lnt = mat('label', Roughness=0.55); tx = lnt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(label_image()); lnt.links.new(tx.outputs[0], lb.inputs['Base Color'])
        lathe('label', [(4.45, -11.5), (4.45, -3.6)], lm, 160, uv=True, parent=root)
    return b
def cork_obj(parent=None):
    prof = smooth_prof([(0.02, 0), (1.06, 0.0), (1.2, 0.12), (1.2, 0.5), (1.08, 1.6), (1.03, 2.5), (1.12, 2.9), (1.45, 3.15), (1.62, 3.5), (1.64, 4.1), (1.5, 4.65), (1.15, 4.95), (0.02, 5.05)], 7)
    return lathe('cork', prof, CORK, 96, parent=parent)
def cage(parent):
    g = link(bpy.data.objects.new('cage', None), parent)
    curve('ring', [(1.72 * math.cos(a), 1.72 * math.sin(a), 13.98) for a in np.linspace(0, 2 * math.pi, 65)[:-1]], 0.055, WIRE, g, True)
    curve('ring2', [(1.5 * math.cos(a), 1.5 * math.sin(a), 17.72) for a in np.linspace(0, 2 * math.pi, 65)[:-1]], 0.05, WIRE, g, True)
    for k in range(4):
        a0 = k * math.pi / 2 + 0.5
        for s_ in (-1, 1):
            pts = [((lerp(1.72, 1.78, math.sin(math.pi * u)) if u < .8 else lerp(1.75, 1.5, (u - .8) / .2)) * math.cos(a0 + s_ * 0.16 * (1 - u) + 0.05 * math.sin(u * 22) * s_), 0, lerp(13.98, 17.72, u)) for u in np.linspace(0, 1, 26)]
            pts = [(p[0] / math.cos(a0 + s_ * 0.16 * (1 - u) + 0.05 * math.sin(u * 22) * s_) * math.cos(a0 + s_ * 0.16 * (1 - u) + 0.05 * math.sin(u * 22) * s_),
                    p[0] / math.cos(a0 + s_ * 0.16 * (1 - u) + 0.05 * math.sin(u * 22) * s_) * math.sin(a0 + s_ * 0.16 * (1 - u) + 0.05 * math.sin(u * 22) * s_), p[2]) for p, u in zip(pts, np.linspace(0, 1, 26))]
            curve('w', pts, 0.045, WIRE, g)
    lathe('cap', smooth_prof([(0.02, 17.98), (0.9, 17.98), (1.35, 17.9), (1.5, 17.72), (1.52, 17.5)], 5), FOIL, 96, parent=g)
    return g
_ball = {}
def ball(m, seg=16):
    if m.name not in _ball:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 2, radius=1); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); me = o.data; bpy.data.objects.remove(o); _ball[m.name] = me
    return link(bpy.data.objects.new('b', _ball[m.name]))
def condensation(n, z0, z1, R, a0=-3.1, a1=0.1, big=0.075):
    for i in range(n):
        z = R.uniform(z0, z1); a = R.uniform(a0, a1); o = ball(WATER); o.parent = root; k = 0.022 + big * R.random() ** 4
        q = rr(z); o.location = (q * math.cos(a), q * math.sin(a), z); o.scale = (k, k, k * 1.2)
def bokeh(R, n=48, col=None, depth=(55, 85), xr=34, zr=(-24, 54), off=Vector((0, 0, 0)), rot=None):
    for i in range(n):
        c = R.choice(col or [(1, .5, .14), (1, .25, .1), (.3, .5, 1), (1, .72, .35)])
        m, b, _ = mat('e'); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = R.uniform(1.0, 3.4); b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        o = ball(m); k = R.uniform(.7, 2.3); o.scale = (k, k, k); p = Vector((R.uniform(-xr, xr), R.uniform(*depth), R.uniform(*zr)))
        o.location = (rot @ p if rot else p) + off
def area(loc, tgt, size, e, col, parent=None):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = col; o = link(bpy.data.objects.new('a', l), parent); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def lights(k=1.0, cool=0.0):
    w = (1, .86, .68) if cool < .5 else (.72, .86, 1)
    return [area((-20, -14, 26), (2, 0, 10), 12, 16000 * k, w), area((22, 12, 24), (2, 0, 14), 10, 22000 * k, (.45, .65, 1)), area((0, -30, 8), (0, 0, 6), 16, 2500 * k, (1, .95, .9))]
def world(c=(0.006, 0.009, 0.025)):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*c, 1)
cam = bpy.data.cameras.new('c'); co = link(bpy.data.objects.new('c', cam)); sc.camera = co
cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.dof.use_dof = True
def look(loc, tgt, lens, focus=None, fstop=0.25, roll=0.0):
    co.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); co.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
    cam.lens = lens; cam.dof.focus_distance = focus if focus else (Vector(tgt) - Vector(loc)).length; cam.dof.aperture_fstop = fstop
def drift(t, a=0.12): return Vector((a * math.sin(t * 1.3), a * 0.5 * math.sin(t * 0.9 + 1), a * math.sin(t * 1.7 + 2)))

# ------------------------------------------------------------------ smoke planes (from the fluid solver)
class Smoke:
    def __init__(s, seq, w, y, strength=1.0, tint=(0.80, 0.90, 1.0), parent=root, z0=14.9, rot=0.0):
        s.seq = seq; h = w * 640 / 384
        me = bpy.data.meshes.new('sm'); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
        L = me.uv_layers.new(name='uv')
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): L.data[i].uv = uv
        m = bpy.data.materials.new('sm'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); out = nt.nodes['Material Output']
        s.tx = nt.nodes.new('ShaderNodeTexImage'); s.tx.extension = 'CLIP'; s.img = bpy.data.images.load(f'{HERE}/smk/{seq}/0000.png', check_existing=False); s.tx.image = s.img
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.75
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (*tint, 1)
        nt.links.new(s.tx.outputs['Color'], mx.inputs[6]); nt.links.new(mx.outputs[2], em.inputs['Color'])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ms = nt.nodes.new('ShaderNodeMixShader'); s.ma = nt.nodes.new('ShaderNodeMath'); s.ma.operation = 'MULTIPLY'; s.ma.inputs[1].default_value = strength
        nt.links.new(s.tx.outputs['Alpha'], s.ma.inputs[0]); nt.links.new(s.ma.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface'])
        me.materials.append(m); s.o = link(bpy.data.objects.new('sm', me), parent); s.o.location = (0, y, z0); s.o.rotation_euler = (0, 0, rot); s.o.visible_shadow = False; s.mx = mx
        s.n = len(os.listdir(f'{HERE}/smk/{seq}'))
    def set(s, f):
        f = int(clamp(f, 0, s.n - 1)); s.img.filepath = f'{HERE}/smk/{s.seq}/{f:04d}.png'; s.img.reload()
class Spray:
    """champagne droplets thrown out of the mouth; positions analytic in slow-mo time"""
    def __init__(s, n, R, vmax=26, spread=0.26):
        s.o = []
        for i in range(n):
            o = ball(LIQ, 14); o.parent = root; a = R.uniform(0, 6.283); th = spread * math.sqrt(R.random()); v = vmax * (0.15 + 0.85 * R.random() ** 1.4)
            d = Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th))); k = 0.028 + 0.12 * R.random() ** 3
            s.o.append((o, d, v, k, R.uniform(0, 0.5), R.uniform(0.8, 2.2), R.uniform(0, 6)))
    def set(s, tau):
        for o, d, v, k, t0, st, ph in s.o:
            u = tau - t0
            if u <= 0: o.hide_render = True; continue
            o.hide_render = False
            dist = v * (1 - math.exp(-1.3 * u)) / 1.3; p = d * dist; p.z += 15.0 - 0.6 * u * u; p.x += d.x * 0.8; p.y += d.y * 0.8
            o.location = p; w = 1 + 0.18 * math.sin(u * 9 + ph); o.scale = (k * w, k * w, k * lerp(st, 1, clamp(u / 1.5)) / w); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
PROJ = {}
def proj(name, p):
    v = world_to_camera_view(sc, co, Vector(p)); PROJ.setdefault(name, []).append([round(v.x, 4), round(1 - v.y, 4)])

# ------------------------------------------------------------------ shots
R = random.Random(4)
upd = None
def W(o_local): bpy.context.view_layer.update(); return root.matrix_world @ Vector(o_local)

if SHOT == 'hook':
    world(); bottle(label=False); ck = cork_obj(); sm = Smoke('a', 22, 0.6, 0.85); sm2 = Smoke('b', 18, -0.7, 0.45); sp = Spray(330, R, 30, 0.3); condensation(700, 1, 8, R)
    root.rotation_euler = (math.radians(47), math.radians(14), 0); area((-16, -40, 0), (-3, -6, 4), 14, 14000, (1, .9, .78)); area((9, -52, 40), (0, -30, 20), 9, 5200, (.8, .9, 1)); bokeh(R, 46, off=Vector((0, 0, 0)), zr=(-40, 40)); lights()
    def upd(t):
        tau = 0.42 + t * 0.34                                   # slow motion; cork already out in frame 0
        sm.set(10 + tau * 46); sm2.set(8 + tau * 40); sp.set(tau * 1.0)
        look(Vector((-3.2 + 0.7 * t, -46, 24 + 0.9 * t)) + drift(t), (lerp(4.0, 4.6, eio(t / DUR)), -10, lerp(10.6, 12.2, eio(t / DUR))), 64, None, 0.22)
        bpy.context.view_layer.update(); u = prog(t, 0, DUR); Bp = co.matrix_world @ Vector((0.5, -1.0, -11.5)); P = W((0.2, 0, 18.6)).lerp(Bp, 0.93 * (0.25 * u + 0.75 * u ** 2.0))
        ax = (Bp - W((0, 0, 15))).normalized(); q0 = root.matrix_world.to_quaternion(); ck.rotation_euler = (q0 @ Euler((0.25 + 1.0 * u, 0.15 - 0.5 * u, 1.6 * u)).to_quaternion()).to_euler(); ck.location = P - ck.rotation_euler.to_matrix() @ Vector((0, 0, 2.5))
        cam.dof.focus_distance = lerp((P - co.location).length, 40, 0.12); proj('cork', P)

if SHOT == 'press':
    world(); bottle(label=False); ck = cork_obj(root); ck.location = (0, 0, 12.85); cg = cage(root); condensation(1100, 1, 8, R); bokeh(R); lights()
    def upd(t):
        k = prog(t, E['press'] - 0.1, E['press'] + 0.4); q = 0.018 * k * (0.5 + 0.5 * prog(t, 0, DUR))
        ck.location = (q * math.sin(t * 61), q * math.cos(t * 53), 12.85 + 0.03 * k * math.sin(t * 70)); cg.location = (q * math.sin(t * 61), q * math.cos(t * 53), 0)
        a = lerp(-0.55, 0.2, eio(t / DUR)); r = lerp(34, 25, eio(t / DUR))
        look(Vector((r * math.sin(a), -r * math.cos(a), 19)) + drift(t, .06), (0, 0, 13.2), 50, None, 0.3); proj('mouth', W((0, 0, 14.5))); proj('cork', W((0, 0, 17.6))); proj('neck', W((0, 0, 11)))

if SHOT == 'pop':
    world(); bottle(label=False); ck = cork_obj(root); sm = Smoke('a', 21, 0.55, 0.85); sm2 = Smoke('b', 17, -0.65, 0.42); sp = Spray(330, R); condensation(900, -3, 8, R); root.rotation_euler = (0, math.radians(13), 0); bokeh(R, 52, zr=(-24, 70)); lights()
    def upd(t):
        T0 = E['cork'] - 0.12; u = t - T0
        if u < 0: z = 12.85 + 0.02 * math.sin(t * 66) + 0.35 * prog(t, 0.2, T0) ** 2; tau = 0
        else: tau = u * 0.7; z = 13.2 + 3.0 * eout(u / 0.18) + 11.5 * tau
        ck.location = (0.15 * tau, 0, z); ck.rotation_euler = (0.18 * tau, 0.55 * tau, 0.5 * tau)
        sm.set(max(0, tau * 48)); sm2.set(max(0, tau * 42)); sp.set(tau); sm.o.hide_render = sm2.o.hide_render = tau <= 0
        f = eio(prog(u, 0.1, 2.4)); c = W((0, 0, lerp(13.2, 13.5 + 11 * max(0, tau) * 0.62, f)))
        look(Vector((-4 + 1.2 * f, -40, 8 + c.z * 0.25)) + drift(t), (c.x * 0.8, 0, c.z), 50, 41, 0.25); proj('cork', W(ck.location + Vector((0, 0, 2.5))))

if SHOT in ('jet', 'ice'):
    ice = SHOT == 'ice'
    world((0.004, 0.012, 0.035) if ice else (0.006, 0.009, 0.025)); bottle(label=False); sm = Smoke('a', 20, 0.5, 0.9, (0.55, 0.78, 1) if ice else (0.82, 0.9, 1)); sm2 = Smoke('b', 16, -0.6, 0.5, (0.5, 0.75, 1) if ice else (0.82, 0.9, 1)); condensation(1300, 4, 8, R)
    root.rotation_euler = (0, math.radians(7), 0); bokeh(R, 40, [(.25, .5, 1), (.4, .7, 1), (.6, .8, 1)] if ice else None); L = lights(0.9, 1.0 if ice else 0.0)
    CR = []
    if ice:
        m, b, _ = mat('crys', Base_Color=(0.85, 0.94, 1, 1), Roughness=0.08, Transmission_Weight=0.6, IOR=1.31); b.inputs['Emission Color'].default_value = (.6, .85, 1, 1); b.inputs['Emission Strength'].default_value = 0.35
        vs = [(0.5 * math.cos(a), 0.5 * math.sin(a), z) for z in (-0.09, 0.09) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]; fs = [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
        me = bpy.data.meshes.new('cr'); me.from_pydata(vs, [], fs); me.materials.append(m)
        for i in range(320):
            o = link(bpy.data.objects.new('cr', me)); CR.append((o, R.uniform(0, 6.283), math.sqrt(R.random()), R.random(), R.uniform(0.05, 0.3) * (1.6 if R.random() < .08 else 1), R.uniform(1, 4), R.uniform(0, 6)))
        # frost creeping over the glass
        nz = gnt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 9; mr = gnt.nodes.new('ShaderNodeMapRange'); gnt.links.new(nz.outputs[0], mr.inputs['Value'])
        mc = gnt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs[6].default_value = (0.006, 0.035, 0.012, 1); mc.inputs[7].default_value = (0.75, 0.86, 0.95, 1); gnt.links.new(mr.outputs[0], mc.inputs[0]); gnt.links.new(mc.outputs[2], gb.inputs['Base Color'])
        ro = gnt.nodes.new('ShaderNodeMapRange'); ro.inputs['To Min'].default_value = 0.05; ro.inputs['To Max'].default_value = 0.75; gnt.links.new(mr.outputs[0], ro.inputs['Value']); gnt.links.new(ro.outputs[0], gb.inputs['Roughness'])
    def upd(t):
        sm.set(95 + t * 34); sm2.set(110 + t * 30)
        if ice:
            fz = prog(t, 0.2, DUR * 0.8); mr.inputs['From Min'].default_value = lerp(0.78, 0.36, fz); mr.inputs['From Max'].default_value = lerp(0.95, 0.56, fz)
            g = prog(t, E['cold'] - 0.4, E['freezes'] + 0.3)
            for (o, a, q, h, k, w, ph) in CR:
                zz = (h + t * 0.16) % 1; r = (0.6 + 3.6 * zz) * q; p = W((r * math.cos(a + 0.4 * t), r * math.sin(a + 0.4 * t), 15.4 + 11 * zz)); o.location = p
                s_ = k * eout(clamp(g * 1.8 - h * 0.8)); o.scale = (s_ + 1e-4,) * 3; o.rotation_euler = (t * w + ph, t * w * 0.7, ph)
            a = lerp(0.35, -0.25, eio(t / DUR)); r = lerp(24, 19, eio(t / DUR)); tg = W((0, 0, 18.4))
        else: a = lerp(-0.3, 0.3, eio(t / DUR)); r = lerp(30, 21, eio(prog(t, 0, E['sound'] + 0.4))); tg = W((0, 0, lerp(16.5, 18.6, eio(t / DUR))))
        look(Vector((r * math.sin(a), -r * math.cos(a), tg.z - 1.5)) + drift(t, .06), tg, 50, None, 0.3); [proj(f'd{k}', W((0, 0, 16.0 + 1.75 * k))) for k in range(6)]; proj('mouth', W((0, 0, 15)))

if SHOT == 'eye':
    exec(open(f'{HERE}/eye.py').read())
if SHOT in ('chill', 'safe'):
    exec(open(f'{HERE}/still_life.py').read())

# ------------------------------------------------------------------ render
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = SPP; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.use_denoising = True
cy.max_bounces = 7; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 10; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 4
try: cy.denoising_quality = 'BALANCED'
except Exception: pass
sc.render.use_persistent_data = True; sc.render.threads_mode = 'AUTO'
sc.render.resolution_x = RX; sc.render.resolution_y = RX * 16 // 9; sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex: print(ex)
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
N = int(round(DUR * FPS))
if '--proj' in sys.argv:
    for f in range(N): upd(f / FPS); bpy.context.view_layer.update()
    json.dump(PROJ, open(f'{HERE}/proj_{SHOT}.json', 'w')); sys.exit()
for f in range(F0, min(F1, N), STEP):
    fp = f'{OD}/{f:04d}.jpg'
    upd(f / FPS); bpy.context.view_layer.update()
    if os.path.exists(fp) and '--force' not in sys.argv: continue
    t0 = time.time(); sc.render.filepath = fp; bpy.ops.render.render(write_still=True); print('F', f, N, round(time.time() - t0, 1), flush=True)
