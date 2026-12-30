cd /home/claude/krak; while [ ! -f farm.done ]; do sleep 3; done
python3 n3d_end.py dome 6 648 0 15 1 --force > log_dome2.txt 2>&1
mkdir -p old; [ -d old/wall ] || mv r3d/wall old/wall; python3 n3d_end.py wall 6 648 0 999 1 > log_wall2.txt 2>&1
[ -d old/glass ] || mv r3d/glass old/glass; python3 n3d_end.py glass 6 648 0 999 1 > log_glass2.txt 2>&1
[ -d old/end ] || mv r3d/end old/end; python3 n3d_end.py end 6 648 0 999 1 > log_end2.txt 2>&1; echo ok > farm2.done
