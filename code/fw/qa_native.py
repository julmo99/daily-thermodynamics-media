"""QA for native renders: does a caption box hide scene text/details? is anything important under the IG buttons?
usage: python3 qa_native.py X.py  (needs plan done). Renders NOCAPS frames at the middle of each caption chunk."""
import sys, os, subprocess, json
import numpy as np
from PIL import Image
X = sys.argv[1]; out = os.path.join(os.path.dirname(os.path.abspath(X)), 'out')
code = open(X).read().split("if __name__ == '__main__':")[0]
os.environ['NOCAPS'] = '1'
g = {'__name__': 'qa'}; sys.argv = [X, 'qa']
exec(compile(code, X, 'exec'), g)
g['_load_plan']()
TIM, WORDS, CHUNKS = g['TIM'], g['WORDS'], g['CHUNKS']
bad = 0
for i in range(len(TIM)):
    for k, ws in enumerate(WORDS[i]):
        for ch in CHUNKS[i][k]:
            t = (ws[ch[0]][2] + ws[ch[-1]][3]) / 2
            im = np.asarray(g['frame'](i, t).convert('L')).astype(np.float32)
            box = im[1470:1600, 140:940]
            gy = np.abs(np.diff(box, axis=0)); gx = np.abs(np.diff(box, axis=1))
            edges = int((gy > 60).sum() + (gx > 60).sum())
            right = im[1040:1770, 950:1080]; er = int((np.abs(np.diff(right, axis=1)) > 80).sum())
            if edges > 600 or er > 1500:
                bad += 1; print(f'{i}:{t:.2f}: covered detail px={edges}, under IG buttons px={er}')
print('QA done, flagged', bad)
