import numpy as np, cv2, os, sys
def seq(name, W, H, kind, up=2):
    A=np.fromfile(f'{name}.bin',np.uint8).reshape(-1,2,H,W); os.makedirs(f'smk/{name}',exist_ok=True)
    ramp=np.array([[0,0,0],[2,6,40],[4,22,120],[8,70,220],[30,150,255],[120,215,255],[215,245,255],[255,255,255]],np.float32)/255; xs=np.array([0,.07,.18,.32,.5,.68,.85,1])
    for k,(d,T) in enumerate(A):
        d=cv2.resize(d,(W*up,H*up),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; T=cv2.resize(T,(W*up,H*up),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
        b=cv2.GaussianBlur(d,(0,0),6); gx=cv2.Sobel(b,cv2.CV_32F,1,0); gy=cv2.Sobel(b,cv2.CV_32F,0,1); b2=cv2.GaussianBlur(d,(0,0),1.6); gx+=.35*cv2.Sobel(b2,cv2.CV_32F,1,0); gy+=.35*cv2.Sobel(b2,cv2.CV_32F,0,1)
        lit=np.clip(.42+gx*2.2+gy*2.4,0.05,1.1)                      # sun from upper left
        if kind=='dust': col=np.dstack([lit*.36+.05,lit*.52+.06,lit*.72+.07]); al=np.clip(d*1.35,0,1)**.8*.96; img=col
        else:
            sm=np.dstack([lit*.30+.05,lit*.33+.045,lit*.40+.05]); TT=np.clip(T*1.05+.25*(T>.02)*(b2-cv2.GaussianBlur(d,(0,0),10)),0,1); f=np.dstack([np.interp(TT,xs,ramp[:,c]) for c in range(3)]).astype(np.float32)
            w=np.clip(TT*3.2-.15,0,1)[...,None]; img=sm*(1-w)+f*w; al=np.clip(np.maximum(d*1.3,TT*2.2),0,1)**.85
        hh,ww=al.shape; x=np.abs(np.linspace(-1,1,ww))[None]; y=np.linspace(0,1,hh)[:,None]; al=al*np.clip((1-x)*9,0,1)*np.clip(y*9,0,1)
        cv2.imwrite(f'smk/{name}/{k:04d}.png',np.dstack([np.clip(img,0,1)*255,al*255]).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
seq('col',384,640,'fire'); seq('dust',768,320,'dust'); seq('bur',768,320,'fire')
