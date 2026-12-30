cd /home/claude/krak; cat base.py kbase.py kscene.py > n3d.py; echo 'def world_dark(c=(.002,.002,.003)):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*c, 1)' >> n3d.py; cat kshots.py krender.py >> n3d.py; python3 -m py_compile n3d.py
