# chill: bottle in an ice bucket / safe: tilted bottle with a towel, rotating around its axis
if SHOT == 'chill':
    world((0.006, 0.014, 0.034)); bottle(); ck = cork_obj(root); ck.location = (0, 0, 12.85); cage(root); condensation(2300, -6, 8.5, R, big=0.09)
    root.rotation_euler = (0, math.radians(11), 0)
    ST, _, _ = mat('steel', Base_Color=(0.75, 0.78, 0.82, 1), Metallic=1.0, Roughness=0.13)
    lathe('bucket', smooth_prof([(7.2, -20), (8.6, -13), (9.8, -7.2)], 8) + [(10.15, -7.0), (10.2, -6.7), (9.95, -6.5), (9.6, -6.7), (8.5, -13)], ST, 128)
    IC, ib, int_ = mat('icem', Base_Color=(0.62, 0.80, 0.92, 1), Roughness=0.04, Transmission_Weight=0.72, IOR=1.31, Coat_Weight=1.0); ib.inputs['Emission Color'].default_value = (.55, .8, 1, 1); ib.inputs['Emission Strength'].default_value = 0.05; nn = int_.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 1.1; bb = int_.nodes.new('ShaderNodeBump'); bb.inputs['Strength'].default_value = .35; int_.links.new(nn.outputs[0], bb.inputs['Height']); int_.links.new(bb.outputs[0], ib.inputs['Normal'])
    bpy.ops.mesh.primitive_cube_add(size=1); cu = bpy.context.object; bv = cu.modifiers.new('b', 'BEVEL'); bv.width = .16; bv.segments = 4; bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_smooth(); cu.data.materials.append(IC); cume = cu.data; bpy.data.objects.remove(cu)
    for i in range(120):
        a = R.uniform(0, 6.283); lay = i % 4; q = R.uniform(5.3, 7.9 - 0.35 * lay); o = link(bpy.data.objects.new('ice', cume)); k = R.uniform(1.9, 2.7); o.scale = (k,) * 3
        k = R.uniform(1.8, 2.4); o.scale = (k,) * 3; o.location = (q * math.cos(a) + 0.0, q * math.sin(a), -5.6 - 1.75 * lay + R.uniform(-.5, .5) + (0.9 if lay == 0 and R.random() < .5 else 0)); o.rotation_euler = (R.uniform(0, 3), R.uniform(0, 3), R.uniform(0, 3))
    # frost on the shoulder of the bottle
    nz = gnt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 9; mr = gnt.nodes.new('ShaderNodeMapRange'); gnt.links.new(nz.outputs[0], mr.inputs['Value'])
    mc = gnt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'; mc.inputs[6].default_value = (0.006, 0.035, 0.012, 1); mc.inputs[7].default_value = (0.45, 0.62, 0.66, 1); gnt.links.new(mr.outputs[0], mc.inputs[0]); gnt.links.new(mc.outputs[2], gb.inputs['Base Color'])
    ro = gnt.nodes.new('ShaderNodeMapRange'); ro.inputs['To Min'].default_value = 0.05; ro.inputs['To Max'].default_value = 0.6; gnt.links.new(mr.outputs[0], ro.inputs['Value']); gnt.links.new(ro.outputs[0], gb.inputs['Roughness'])
    bokeh(R, 44, [(.25, .5, 1), (.45, .7, 1), (1, .62, .25)]); lights(1.0, 0.7); area((0, -22, 24), (0, 0, -7), 8, 15000, (.8, .92, 1)); area((-14, -30, -10), (0, 0, -12), 9, 5000, (.5, .75, 1))
    def upd(t):
        k = eio(t / DUR); fz = prog(t, 0.1, DUR * .7); mr.inputs['From Min'].default_value = lerp(.8, .5, fz); mr.inputs['From Max'].default_value = lerp(1.0, .78, fz)
        a = lerp(-0.42, 0.12, k); r = lerp(50, 43, k); look(Vector((r * math.sin(a), -r * math.cos(a), 17)) + drift(t), (0.8, 0, 3.4), 50, None, 0.3); proj('cork', W((0, 0, 17)))

if SHOT == 'safe':
    world(); spin = link(bpy.data.objects.new('spin', None), root); bottle(); ck = cork_obj(root); ck.location = (0, 0, 12.9)
    cond0 = len(bpy.data.objects); condensation(900, -3, 7.5, R, 0, 6.283)
    for o in list(root.children):
        if o not in (spin, ck): o.parent = spin
    root.rotation_euler = (0, math.radians(48), 0); root.location = (-6.5, 0, -4.5)
    # towel: cloth simulation, dropped onto cork + neck
    bpy.context.view_layer.update()
    TW, tb, tnt = mat('towel', Base_Color=(0.86, 0.83, 0.78, 1), Roughness=0.95); tb.inputs['Sheen Weight'].default_value = .4
    tc = tnt.nodes.new('ShaderNodeTexCoord'); wv = tnt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 60; tnt.links.new(tc.outputs['UV'], wv.inputs['Vector']); bp = tnt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .3; bp.inputs['Distance'].default_value = .05; tnt.links.new(wv.outputs[0], bp.inputs['Height']); tnt.links.new(bp.outputs[0], tb.inputs['Normal'])
    sx = tnt.nodes.new('ShaderNodeSeparateXYZ'); tnt.links.new(tc.outputs['UV'], sx.inputs[0]); cr = tnt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; e = cr.color_ramp.elements; e[0].color = (.86, .83, .78, 1); e[1].position = .07; e[1].color = (.55, .05, .05, 1)
    for p_, c_ in ((.10, (.86, .83, .78, 1)), (.12, (.55, .05, .05, 1)), (.135, (.86, .83, .78, 1)), (.865, (.55, .05, .05, 1)), (.88, (.86, .83, .78, 1)), (.90, (.55, .05, .05, 1)), (.93, (.86, .83, .78, 1))): q = e.new(p_); q.color = c_
    tnt.links.new(sx.outputs[0], cr.inputs[0]); tnt.links.new(cr.outputs[0], tb.inputs['Base Color'])
    tip = root.matrix_world @ Vector((0, 0, 14.6))
    cache = f'{HERE}/towel.npy'; NG = 96
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=NG, y_subdivisions=NG, size=15, location=(tip.x + 0.6, 0, tip.z + 3.4), rotation=(0, 0, 0.5)); tw = bpy.context.object; tw.data.materials.append(TW); bpy.ops.object.shade_smooth()
    if not os.path.exists(cache):
        prox = [lathe('px', [(0.02, 7.5), (1.95, 7.6), (1.7, 11), (1.85, 13.5), (1.8, 15), (1.75, 17.5), (1.2, 18.1), (0.02, 18.2)], CORK, 40, parent=root)]
        bpy.context.view_layer.update(); prox[0].modifiers.new('c', 'COLLISION'); prox[0].collision.thickness_outer = 0.06; prox[0].collision.cloth_friction = 40
        cl = tw.modifiers.new('cl', 'CLOTH'); cl.settings.quality = 6; cl.settings.mass = 0.35; cl.settings.air_damping = 2.5; cl.settings.bending_stiffness = 0.8; cl.settings.tension_stiffness = 18; cl.settings.compression_stiffness = 18
        cl.collision_settings.collision_quality = 3; cl.collision_settings.distance_min = 0.06; cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = 0.06
        cl.settings.effector_weights.gravity = 10.0; cl.point_cache.frame_end = 200; sc.frame_end = 200; fr = []
        for f in range(1, 111):
            sc.frame_set(f); ev = tw.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); fr.append(a); ev.to_mesh_clear()
        np.save(cache, np.array(fr)); tw.modifiers.clear(); bpy.data.objects.remove(prox[0]); sc.frame_set(1)
    CL = np.load(cache); so = tw.modifiers.new('s', 'SOLIDIFY'); so.thickness = 0.1; su = tw.modifiers.new('u', 'SUBSURF'); su.levels = su.render_levels = 1
    bokeh(R, 50); lights(1.15); area((-4, -30, 16), (0, 0, 4), 12, 5000, (1, .95, .9))
    sm = Smoke('a', 12, 0, 0.0); sm.o.hide_render = True
    def upd(t):
        d0 = E['towel'] - 0.75; f = clamp((t - d0) / 1.0) * (len(CL) - 1); tw.hide_render = t < d0 - 0.05
        i = int(f); a_ = f - i; v = CL[i] * (1 - a_) + CL[min(i + 1, len(CL) - 1)] * a_; v = v.copy()
        if t < d0 + .05: v[2::3] += 14 * (1 - prog(t, d0 - .05, d0 + .05)) * 0
        tw.data.vertices.foreach_set('co', v); tw.data.update()
        spin.rotation_euler = (0, 0, -1.0 + 0.15 * t + 2.6 * eio(prog(t, E['twist'] - 0.25, DUR - 0.2)))
        k = eio(t / DUR); a = lerp(-0.22, 0.14, k); r = lerp(60, 53, k); look(Vector((r * math.sin(a), -r * math.cos(a), 9)) + drift(t), (-2.3, 0, 0.4), 50, None, 0.35); proj('tip', W((0, 0, 18))); proj('body', W((0, 0, -7))); proj('mid', W((0, 0, 2)))
