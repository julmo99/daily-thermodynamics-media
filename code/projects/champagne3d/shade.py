import numpy as np, cv2, os, subprocess
for name,args in (('a',('300','7.5','0.5','3')),('b',('300','7.0','0.8','11'))):
    os.path.exists(f'{name}.bin') or subprocess.run(['./smoke',f'{name}.bin',*args],check=True)
    A=np.fromfile(f'{name}.bin',np.uint8).reshape(-1,640,384); os.makedirs(f'smk/{name}',exist_ok=True)
    for k,a in enumerate(A):
        d=cv2.resize(a,(768,1280),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
        b=cv2.GaussianBlur(d,(0,0),7); gx=cv2.Sobel(b,cv2.CV_32F,1,0)*1.0; gy=cv2.Sobel(b,cv2.CV_32F,0,1)
        warm=np.clip(0.5+gx*3.2+gy*1.6,0,1); cool=np.clip(0.5-gx*3.2+gy*1.6,0,1)      # key from the left (warm), rim from the right (blue)
        thick=cv2.GaussianBlur(d,(0,0),18); base=0.26+0.16*(1-thick)
        col=np.stack([base+0.30*cool+0.26*warm, base+0.23*cool+0.31*warm, base*0.96+0.15*cool+0.37*warm],-1)*0.95   # BGR
        al=np.clip(d*1.25,0,1)**0.9
        h=np.linspace(1,0,1280)[:,None]; al=al*np.clip((1-h)*7,0,1)*0.95; x=np.abs(np.linspace(-1,1,768))[None]; al=al*np.clip((1-x)*8,0,1)
        cv2.imwrite(f'smk/{name}/{k:04d}.png',np.dstack([np.clip(col,0,1)*255,al*255]).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
