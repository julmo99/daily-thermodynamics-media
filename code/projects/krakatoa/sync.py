import pickle,json
P=pickle.load(open('out/plan_raw.pkl','rb')); H=json.load(open('heard.json')); M={'64 kilometers':2,'160 kilometers':2,'172 decibels.':2,'Four hours':2,'4,800 kilometers':3,'cannon fire.':2,'keeps going.':2,'whole planet.':2,'three times.':2,'194 decibels,':2,'quiet half':2,'shock wave.':2,"New Year's:":2}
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
D=[d for d,_ in P['TIM']]; g=lambda i,w,e=0:round(T[i][w][e],3); r=lambda x:round(x,3)
print(json.dumps(T)); print(D,sum(D))
c1=g(0,'eardrums')-.12; c2=max(c1+.95,g(0,'64 kilometers')-.1); tb=[g(3,'people')+.05]
WL=g(6,"shock wave")-.12
E=dict(cut1=r(c1),cut2=r(c2),ship=dict(dur=D[0],hit=.5,crane=r(c2-.05)),ear=dict(dur=r(c2-c1+.05),tear=r(min(.55,(c2-c1)*.55))),erupt=dict(dur=D[1],blast=r(g(1,'blows')-.05)),gauge=dict(dur=D[2],spike=r(g(2,'spikes')),crack=r(g(2,'172 decibels')+.35)),
 glass=dict(dur=D[3],booms=[r(g(3,'four hours')+.35),r(g(3,'4,800 kilometers')+.1),r(g(3,'cannon fire')+.12)]),globe=dict(dur=D[4]),part=dict(dur=D[5],limit=r(g(5,'limit')+.1),vac=r(g(5,'vacuum')-.05)),wall=dict(dur=r(WL),front=.35),dome=dict(dur=r(D[6]-WL),blast=-.12),end=dict(dur=D[7],worse=r(g(7,'worse',1)-.10)))
E['end'].update(nfw=int((E['end']['worse']+.75)/.36),fwdt=.36)
E['erupt']['pass']=r(E['erupt']['blast']+(2690/1750)**(1/.92)); E['dome']['pass']=r((5440/4600)**(1/.92)-.12); E['cover']=dict(E['erupt'])
json.dump(E,open('events.json','w'),indent=1); print(E)
