cd /home/claude/krak
r(){ python3 n3d_run.py $1 $2 648 $3 $4 $5 >> log_$1.txt 2>&1; }
p(){ python3 n3d_run.py $1 1 72 0 1 1 /tmp/x$1 --proj >/dev/null 2>&1; }
for s in ship ear erupt gauge glass globe part wall dome end; do p $s; done; echo ok > proj.done
r ship 6 0 27 1; r ship 6 52 999 1; r ear 5 0 999 1; r erupt 6 0 999 1; r end 6 0 999 1; r gauge 6 0 999 2; r globe 6 0 999 1; r dome 6 0 999 1; r part 6 0 999 1; r wall 6 0 999 1; r glass 7 0 999 1; r gauge 6 1 999 2
echo ok > farm.done
