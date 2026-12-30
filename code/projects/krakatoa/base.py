"""3D scenes for the nuclear-lid reel. usage: python3 n3d.py <shot> <spp> <resx> <f0> <f1> <step> [outdir] [--force] [--proj]"""
import sys, math, time, random, json, os, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/blender')
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
HERE = '/home/claude/krak'
SHOT = sys.argv[1]; SPP = int(sys.argv[2]); RX = int(sys.argv[3]); F0, F1, STEP = map(int, sys.argv[4:7])
OD = sys.argv[7] if len(sys.argv) > 7 and not sys.argv[7].startswith('--') else f'{HERE}/r3d/{SHOT}'
os.makedirs(OD, exist_ok=True)
E = json.load(open(f'{HERE}/events.json'))[SHOT]; DUR = E['dur']; FPS = 30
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

_ball = {}
def ball(m, seg=16):
    if m.name not in _ball:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 2, radius=1); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); me = o.data; bpy.data.objects.remove(o); _ball[m.name] = me
    return link(bpy.data.objects.new('b', _ball[m.name]))
def area(loc, tgt, size, e, col, parent=None):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = col; o = link(bpy.data.objects.new('a', l), parent); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
cam = bpy.data.cameras.new('c'); co = link(bpy.data.objects.new('c', cam)); sc.camera = co
cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.dof.use_dof = True
def look(loc, tgt, lens, focus=None, fstop=0.25, roll=0.0):
    co.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); co.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
    cam.lens = lens; cam.dof.focus_distance = focus if focus else (Vector(tgt) - Vector(loc)).length; cam.dof.aperture_fstop = fstop
def drift(t, a=0.12): return Vector((a * math.sin(t * 1.3), a * 0.5 * math.sin(t * 0.9 + 1), a * math.sin(t * 1.7 + 2)))

PROJ = {}
def proj(name, p):
    v = world_to_camera_view(sc, co, Vector(p)); PROJ.setdefault(name, []).append([round(v.x, 4), round(1 - v.y, 4)])
