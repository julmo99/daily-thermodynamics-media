# t.sh shot frame ... -> tst/<shot>/NNNN.jpg
cd /home/claude/krak; for q in "$@"; do s=${q%%:*}; for f in $(echo ${q#*:} | tr , ' '); do timeout 280 python3 n3d.py $s 8 360 $f $((f+1)) 1 tst/$s --force 2>&1 | grep -E "^F|Error|error|line|no input" | tail -4; done; done
