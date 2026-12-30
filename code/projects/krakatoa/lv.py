import soundfile as sf,numpy as np,sys
b,r=sf.read(sys.argv[1]); b=b if b.ndim==1 else b.mean(1); h=r//2
L=[20*np.log10(np.sqrt((b[k*h:(k+1)*h]**2).mean())+1e-6) for k in range(len(b)//h)]
print(len(b)/r, abs(b).max()); print(' '.join(f'{k/2:.1f}:{v:.0f}' for k,v in enumerate(L)))
