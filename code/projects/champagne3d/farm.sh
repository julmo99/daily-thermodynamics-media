cd /home/claude/champ
for a in "hook 1" "press 1" "pop 1" "jet 1" "ice 1" "safe 2" "chill 2" "eye 2"; do set -- $a
 python3 b3d.py $1 10 720 0 999 $2 > log_$1.txt 2>&1
 python3 b3d.py $1 1 72 0 1 1 /tmp/x --proj > /dev/null 2>&1
done; echo ALLDONE > farm.done
