cd /home/claude/nuke
r(){ python3 n3d_run.py $1 $2 648 0 999 $3 > log_$1.txt 2>&1; python3 n3d_run.py $1 1 72 0 1 1 /tmp/x --proj >/dev/null 2>&1; }
r hook 6 1; r launch 6 1; r dive 5 1; r camr 5 2; r button 6 1; r blast 5 1
for f in fA fB fC; do python3 n3d_run.py $f 24 900 0 1 1 > log_$f.txt 2>&1; done
r end 6 2; r star 6 2; r speed 5 2; r heat 5 2; r weld 5 1
echo ok > farm.done
for s in heat speed star end camr; do python3 n3d_run.py $s 5 648 0 999 1 > log2_$s.txt 2>&1; done; echo ok > farm2.done
