import pickle,json
P=pickle.load(open('out/plan.pkl','rb')); H=json.load(open('heard.json')); M={'3×':2,'55 km/h.':4,'dry ice.':2,'50 milliseconds.':2}
k=0; off=0; T={}
for i,((dur,segs),lines) in enumerate(zip(P['TIM'],P['WORDS'])):
    for ws in lines:
        for w in ws:
            n=M.get(w[0],1); w[2]=H[k][1]-off; w[3]=H[k+n-1][2]-off; k+=n
        for a,b in zip(ws,ws[1:]): a[3]=max(a[3],min(b[2],a[3]+.15)); 
        ws[0][2]=max(ws[0][2],0.05)
        for w in ws: T.setdefault(i,{}).setdefault(w[0].strip('.,?').lower(),(w[2],w[3]))
    off+=dur
assert k==len(H),(k,len(H)); pickle.dump(P,open('out/plan.pkl','wb'))
D=[d for d,_ in P['TIM']]; g=lambda i,w,e=0:round(T[i][w][e],3)
E=dict(hook=dict(dur=D[0]),press=dict(dur=D[1],press=g(1,'pressure')),pop=dict(dur=D[2],cork=g(2,'cork')),jet=dict(dur=D[3],sound=g(3,'breaks')),ice=dict(dur=D[4],cold=g(4,'cold'),freezes=g(4,'freezes')),
 eye=dict(dur=D[5],reaches=g(5,'reaches'),ms=g(5,'50 milliseconds',1)),chill=dict(dur=D[6]),safe=dict(dur=D[7],towel=g(7,'towel'),twist=g(7,'twist')))
json.dump(E,open('events.json','w'),indent=1); print(E, sum(round(d*30) for d in D),'frames')
