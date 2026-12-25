from mh import *
def lerp(a,b,t): return a+(b-a)*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ages(y): # weights child, young, old
    if y<=12: return (1,0,0)
    if y<25: t=(y-12)/13; return (1-t,t,0)
    t=min(1,(y-25)/55); return (0,1-t,t)
def human(g,age,race,extra={}):
    V=P0.copy()
    for a,w in zip(('child','young','old'),ages(age)):
        for gg,gw in (('female',g),('male',1-g)):
            if not w*gw: continue
            for r,rw in race.items(): add(V,f'macrodetails/{r}-{gg}-{a}',w*gw*rw)
            add(V,f'macrodetails/universal-{gg}-{a}-averagemuscle-averageweight',w*gw)
    for k,w in extra.items(): add(V,k,w)
    return V
J=BM['joints']
def jt(V,n): return V[J[n]].mean(0)
def weights(names):
    B=[b['name'] for b in BM['bones']]; W=np.zeros(len(P0)); o=BA['wOff']; ids=set(i for i,b in enumerate(B) if any(b.startswith(n) for n in names))
    for v in range(len(P0)):
        for k in range(o[v],o[v+1]):
            if BA['wBone'][k] in ids: W[v]+=BA['wVal'][k]
    return W
