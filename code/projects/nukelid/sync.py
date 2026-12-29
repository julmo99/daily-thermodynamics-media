import pickle,json
P=pickle.load(open('out/plan.pkl','rb')); H=json.load(open('heard.json')); M={'nuclear bomb?':2,'one-ton':2,'150 meters':2,'nuclear bomb.':2,'high-speed camera':3,'31 milliseconds.':2,'one single frame.':3,'6×':2,'escape Earth.':2,'2 seconds.':2,'surface of the Sun.':4,'shooting star,':2,'manhole cover':2,'38 days.':2}
k=0; off=0; T={}
for i,((dur,segs),lines) in enumerate(zip(P['TIM'],P['WORDS'])):
    for ws in lines:
        for w in ws:
            n=M.get(w[0],1); w[2]=H[k][1]-off; w[3]=H[k+n-1][2]-off; k+=n
        for a,b in zip(ws,ws[1:]):
            if b[2]<a[2]+.06: b[2]=a[2]+.06
            a[3]=max(a[3],min(b[2],a[3]+.15))
        ws[0][2]=max(ws[0][2],0.05)
        for w in ws: T.setdefault(i,{}).setdefault(w[0].strip('.,?:').lower(),(w[2],w[3]))
    off+=dur
assert k==len(H),(k,len(H)); pickle.dump(P,open('out/plan.pkl','wb'))
D=[d for d,_ in P['TIM']]; g=lambda i,w,e=0:round(T[i][w][e],3); W=4.2; B=g(2,'then'); LN=2.35
E=dict(hook=dict(dur=D[0],slam=.42),weld=dict(dur=W),dive=dict(dur=D[1]-W,bomb=round(g(1,'nuclear bomb')-W+.1,3)),camr=dict(dur=B),button=dict(dur=D[2]-B,press=round(g(2,'button')-B+.08,3)),blast=dict(dur=D[3]),
 launch=dict(dur=LN,gone=1.15),fA=dict(dur=.1),fB=dict(dur=.1),fC=dict(dur=.1),speed=dict(dur=D[5],space=g(5,'2 seconds')),heat=dict(dur=D[6],crushed=g(6,'crushed')),star=dict(dur=D[7]),end=dict(dur=D[8],sput=g(8,'sputnik')))
json.dump(E,open('events.json','w'),indent=1); print(E); print(T); print(sum(round(e['dur']*30) for e in E.values()),'frames',sum(D))
