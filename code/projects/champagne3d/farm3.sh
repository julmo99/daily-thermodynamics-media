cd /home/claude/champ
for s in chill eye; do python3 b3d.py $s 10 720 0 999 2 > log_$s.txt 2>&1; python3 b3d.py $s 1 72 0 1 1 /tmp/x --proj >/dev/null 2>&1; done
echo ok > farm.done
for s in ice jet press safe; do python3 b3d.py $s 10 720 0 400 1 > log2_$s.txt 2>&1; done
echo ok > farm2.done
