exec(open('/home/claude/fw/part_a.py').read()); exec(open('script.py').read())
for n in ('f_hook','f_kra','f_db','f_far','f_globe','f_limit','f_shock','f_end'):
    exec(f"def {n}(t,dur): return None")
exec(open('lines.py').read())
code=open('/home/claude/fw/part_b.py').read()+'\n'+open('/home/claude/fw/part_c.py').read().split("if __name__")[0]
exec(code); mix_bed=lambda: None
plan_all()
