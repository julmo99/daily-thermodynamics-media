import cv2,numpy as np,sys
F=sys.argv[2:]; w=int(sys.argv[1]); I=[]
for q in F:
    s,f=q.split(':'); I+= [cv2.imread(f'tst/{s}/{int(k):04d}.jpg') for k in f.split(',')]
I=[cv2.resize(i,(w,w*16//9)) if i is not None else np.zeros((w*16//9,w,3),np.uint8) for i in I]; n=min(len(I),max(1,1900//w)); 
while len(I)%n: I.append(np.zeros_like(I[0]))
cv2.imwrite('sheet.png',np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]))
