# prev.sh w i:t ... -> sheet.png
cd /home/claude/krak; W=$1; shift; python3 cz.py test "$@" 2>&1 | grep -v "^$" | tail -3; python3 - $W "$@" <<'PY'
import sys
from PIL import Image
w=int(sys.argv[1]); F=sys.argv[2:]; h=w*16//9; n=min(len(F),max(1,1900//w)); r=-(-len(F)//n); c=Image.new('RGB',(n*w,r*h))
for k,q in enumerate(F): i,t=q.split(':'); c.paste(Image.open(f'out/test_{i}_{float(t)}.png').resize((w,h)),((k%n)*w,(k//n)*h))
c.save('sheet.png')
PY
