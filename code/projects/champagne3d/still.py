import sys, math, time, random
sys.path.insert(0,'/home/claude/blender')
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items():
        n=a.replace('_',' ')
        if n in b.inputs: b.inputs[n].default_value=v
    return m,b
def lathe(name,prof,m,seg=96):
    vs=[];fs=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        for j in range(n-1):
            p=i*n+j;q=((i+1)%seg)*n+j; fs.append((p,q,q+1,p+1))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.validate(); 
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for p in me.polygons: p.use_smooth=True
    me.materials.append(m); return o
# units: 1 = 1 cm/2
glass,_=mat('glass',Base_Color=(0.006,0.035,0.012,1),Roughness=0.06,Transmission_Weight=0.25,IOR=1.5,Coat_Weight=1.0)
foil,_=mat('foil',Base_Color=(0.95,0.62,0.18,1),Metallic=1.0,Roughness=0.24)
label,_=mat('label',Base_Color=(0.9,0.86,0.76,1),Roughness=0.6)
cork,b=mat('cork',Base_Color=(0.62,0.38,0.19,1),Roughness=0.85)
nt=cork.node_tree; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=14; nz.inputs['Detail'].default_value=8
cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=0.36; cr.color_ramp.elements[0].color=(0.2,0.09,0.035,1); cr.color_ramp.elements[1].position=0.55; cr.color_ramp.elements[1].color=(0.72,0.46,0.24,1)
nt.links.new(nz.outputs['Fac'],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Base Color'])
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.5; nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
prof=[(0,-14),(3.9,-14),(4.4,-13.5),(4.4,-3),(4.2,-0.5),(3.5,2.5),(2.5,5.5),(1.8,8.5),(1.5,11),(1.45,13),(1.72,13.1),(1.72,13.8),(1.45,13.95),(1.4,15),(1.0,15),(1.0,8)]
root=bpy.data.objects.new('root',None); sc.collection.objects.link(root)
bot=lathe('bottle',prof,glass); fo=lathe('foil',[(1.88,8.2),(1.57,11),(1.52,12.9),(1.8,13.0),(1.8,13.35)],foil); la=lathe('label',[(4.44,-11),(4.44,-4.5)],label)
for o in (bot,fo,la): o.parent=root
ck=lathe('cork',[(0,0),(1.12,0),(1.22,0.25),(1.08,1.6),(1.02,2.6),(1.35,3.0),(1.62,3.5),(1.62,4.3),(1.3,4.9),(0,5.1)],cork); ck.parent=root; ck.location=(0.25,0,20.5); ck.rotation_euler=(0.12,0.22,0)
# droplets and foam streaks
liq,_=mat('liq',Base_Color=(1,0.86,0.55,1),Roughness=0.0,Transmission_Weight=1.0,IOR=1.33)
bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); ball=bpy.context.object; bpy.ops.object.shade_smooth(); ball.data.materials.append(liq); ball.hide_render=True
R=random.Random(4)
for i in range(420):
    o=ball.copy(); o.hide_render=False; sc.collection.objects.link(o); o.parent=root
    h=R.random()**1.3*9; sp=0.5+h*0.33; a=R.uniform(0,6.28); q=sp*math.sqrt(R.random())
    o.location=(q*math.cos(a),q*math.sin(a),15.1+h); k=0.03+0.13*R.random()**3; o.scale=(k,k,k*R.uniform(1,2.2))
def rr(z):
    for (r0,z0),(r1,z1) in zip(prof[2:9],prof[3:10]):
        if z0<=z<=z1: return r0+(r1-r0)*(z-z0)/(z1-z0)
    return 4.4
for i in range(1500):
    z=R.uniform(-3,8); a=R.uniform(-3.0,0.0); o=ball.copy(); o.hide_render=False; sc.collection.objects.link(o); o.parent=root
    q=rr(z); k=0.025+0.075*R.random()**4; o.location=(q*math.cos(a),q*math.sin(a),z); o.scale=(k,k,k*1.15)
# CO2 fog plume (volume)
bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=1.1,radius2=5.6,depth=13,location=(0,0,21.4)); fog=bpy.context.object; fog.parent=root
fm=bpy.data.materials.new('fog'); fm.use_nodes=True; n=fm.node_tree; n.nodes.remove(n.nodes['Principled BSDF'])
v=n.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(0.75,0.86,1,1)
no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=0.75; no.inputs['Detail'].default_value=6; no.inputs['Distortion'].default_value=1.2
tc=n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'],no.inputs['Vector'])
mr=n.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.48; mr.inputs['From Max'].default_value=0.75; mr.inputs['To Max'].default_value=0.75
n.links.new(no.outputs['Fac'],mr.inputs['Value']); sx=n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(tc.outputs['Object'],sx.inputs[0])
def M(op,a,b):
    q=n.nodes.new('ShaderNodeMath'); q.operation=op
    for i,x in enumerate((a,b)):
        if isinstance(x,(int,float)): q.inputs[i].default_value=x
        else: n.links.new(x,q.inputs[i])
    return q.outputs[0]
rad=M('SQRT',M('ADD',M('MULTIPLY',sx.outputs[0],sx.outputs[0]),M('MULTIPLY',sx.outputs[1],sx.outputs[1])),0)
hh=M('DIVIDE',M('ADD',sx.outputs[2],6.5),13.0)
rm=M('ADD',M('MULTIPLY',hh,3.9),0.8)
ed=M('SUBTRACT',1.0,M('DIVIDE',rad,rm)); ed.node.use_clamp=True
tp=M('SUBTRACT',1.0,hh); tp.node.use_clamp=True
n.links.new(M('MULTIPLY',M('MULTIPLY',mr.outputs[0],M('MULTIPLY',ed,2.6)),M('MULTIPLY',tp,1.7)),v.inputs['Density']); n.links.new(v.outputs[0],n.nodes['Material Output'].inputs['Volume']); fog.data.materials.append(fm)
root.rotation_euler=(0,math.radians(14),0)
# bokeh lights
for i in range(46):
    o=ball.copy(); o.data=ball.data.copy(); o.hide_render=False; sc.collection.objects.link(o)
    o.location=(R.uniform(-34,34),R.uniform(55,85),R.uniform(-22,52)); k=R.uniform(.9,2.4); o.scale=(k,k,k)
    c=R.choice([(1,.55,.18),(1,.3,.12),(.35,.55,1),(1,.75,.4)]); m=bpy.data.materials.new('e'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=R.uniform(1.2,3.2)
    o.data.materials.clear(); o.data.materials.append(m)
def area(loc,tgt,size,e,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-20,-14,26),(2,0,10),12,16000,(1,.86,.68)); area((22,12,24),(2,0,14),10,22000,(.45,.65,1)); area((0,-30,8),(0,0,6),16,2500,(1,.95,.9))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.006,0.009,0.025,1)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(-3,-42,9); tg=Vector((3.6,0,14.0)); co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler(); cam.lens=52; cam.sensor_fit='VERTICAL'; cam.sensor_height=36
cam.dof.use_dof=True; cam.dof.focus_distance=42.5; cam.dof.aperture_fstop=0.25
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(sys.argv[1]); cy.use_denoising=True; cy.max_bounces=8; cy.volume_bounces=0; cy.use_adaptive_sampling=True
fog.hide_render=(len(sys.argv)>4)
sc.render.resolution_x=int(sys.argv[2]); sc.render.resolution_y=int(sys.argv[2])*16//9
sc.view_settings.view_transform='AgX'; sc.render.filepath=sys.argv[3]
t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER_S',round(time.time()-t,1))
