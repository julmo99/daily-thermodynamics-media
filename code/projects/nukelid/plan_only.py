exec(open('/home/claude/fw/part_a.py').read()); exec(open('script.py').read())
for n in ('f_hook','f_dive','f_cam','f_blast','f_gone','f_speed','f_heat','f_star','f_end'):
    exec(f"def {n}(t,dur): return None")
exec(open('lines.py').read())
code=open('/home/claude/fw/part_b.py').read()+'\n'+open('/home/claude/fw/part_c.py').read().split("if __name__")[0]
exec(code); mix_bed=lambda: None
plan_all()
