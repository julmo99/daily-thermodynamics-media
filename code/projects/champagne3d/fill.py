"""fill missing frames of a shot by bidirectional optical-flow interpolation"""
import cv2, numpy as np, os, sys, json
E=json.load(open('events.json'))
for shot in sys.argv[1:]:
    n=int(round(E[shot]['dur']*30)); p=lambda k:f'r3d/{shot}/{k:04d}.jpg'; have=[k for k in range(n) if os.path.exists(p(k)) and not os.path.exists(p(k)+'.i')]
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx,gy=None,None
    for k in range(n):
        if k in have: continue
        a=max([h for h in have if h<k],default=None); b=min([h for h in have if h>k],default=None)
        if b is None: cv2.imwrite(p(k),cv2.imread(p(a)),[1,96]); open(p(k)+'.i','w'); continue
        A,Bm=cv2.imread(p(a)),cv2.imread(p(b)); u=(k-a)/(b-a); ga,gb=cv2.cvtColor(A,6),cv2.cvtColor(Bm,6); f=dis.calc(ga,gb,None); r=dis.calc(gb,ga,None); h,w=ga.shape
        y,x=np.mgrid[0:h,0:w].astype(np.float32); wa=cv2.remap(A,x-u*f[...,0],y-u*f[...,1],1,borderMode=1); wb=cv2.remap(Bm,x-(1-u)*r[...,0],y-(1-u)*r[...,1],1,borderMode=1)
        cv2.imwrite(p(k),cv2.addWeighted(wa,1-u,wb,u,0),[1,96]); open(p(k)+'.i','w')
    print(shot,n,len(have))
