import base64, sys, glob, os; from style import *; from style import _A
from scipy.sparse.csgraph import connected_components
X='expression/units/caucasian/'; T=TM['targets']
def both(n,w): return {n.replace('/l-','/%s-'%s):w for s in 'lr'}
LOOK={X+'mouth-corner-puller':.35,'mouth/mouth-scale-horiz-decr':.45,'mouth/mouth-upperlip-volume-incr':.0,'mouth/mouth-lowerlip-volume-incr':.04,'mouth/mouth-cupidsbow-incr':.3,'nose/nose-scale-horiz-decr':.5,'nose/nose-base-up':.12,'nose/nose-point-up':.22,
 **both('eyes/l-eye-height2-incr',1),**both('eyes/l-eye-height1-incr',.6),**both('eyes/l-eye-height3-incr',.8),**both('eyes/l-eye-corner2-up',.4),**both('eyes/l-eye-scale-incr',.7)}
OPT=dict(eye=.8,ew=.85,eh=1.1,nose=.35,nin=.0,bridge=.05,mw=-.12,mup=.0,edown=-.05,knose=.95,chin=.9,cheek=.045)
RACE={'caucasian':.6,'african':.2,'asian':.2}
# age, height in the game, head size, leg length, body width
VAR={'f':[(1.6,1.20,1.95,.70,1.16),(5,1.62,1.72,.84,1.05),(9,1.92,1.5,.96,1.0),(13,2.18,1.38,1.02,.97),(18,2.38,1.32,1.05,.96),(35,2.42,1.3,1.03,1.0),(75,2.30,1.32,.98,1.03)],
     'm':[(1.6,1.20,1.95,.70,1.16),(5,1.62,1.72,.84,1.05),(9,1.92,1.5,.96,1.0),(13,2.20,1.38,1.02,.98),(18,2.52,1.28,1.05,.98),(35,2.58,1.26,1.03,1.02),(75,2.42,1.3,.98,1.04)]}
B163=[b['name'] for b in BM['bones']]; PAR={b['name']:b['parent'] for b in BM['bones']}
def rotpts(V,o,ax,an,w):
    ax=ax/np.linalg.norm(ax); d=V-o; c,s=np.cos(an*w)[:,None],np.sin(an*w)[:,None]; return o+d*c+np.cross(np.broadcast_to(ax,d.shape),d)*s+ax*(d@ax)[:,None]*(1-c)
FW={}
for sd in 'LR':
    for f in range(1,6):
        for j in (1,2,3): FW[sd,f,j]=weights([f'finger{f}-{k}.{sd}' for k in range(j,4)])
CS=1
def curl(V):
    V=V.copy()
    for sd in 'LR':
        a=jt(V,f'finger2-1.{sd}____head'); b=jt(V,f'finger5-1.{sd}____head'); lat=b-a
        for f in range(2,6):
            for j in (1,2,3):
                o=jt(V,f'finger{f}-{j}.{sd}____head'); V=rotpts(V,o,lat,(.14+.05*f if j<3 else .2)*(1 if sd=='L' else -1)*CS,FW[sd,f,j])
        o=jt(V,f'finger1-1.{sd}____head'); V=rotpts(V,o,lat,.2*(1 if sd=='L' else -1)*CS,FW[sd,1,1])
    return V
def fingercheck(V): return
BRE=[k for k in T if k.startswith('breast/female-young-averagemuscle-averageweight-mincup-averagefirmness')]
def raw(sx,age,extra={},race=RACE,wt=0):
    g=1. if sx=='f' else 0.; ex={**LOOK,**extra}
    if sx=='m': ex={**ex,'mouth/mouth-upperlip-volume-incr':.0,'mouth/mouth-lowerlip-volume-incr':.0,'mouth/mouth-scale-horiz-decr':.25}
    if wt: # heavier or lighter build
        for a,w in zip(('child','young','old'),ages(age)):
            if w: ex[f"macrodetails/universal-{'female' if g else 'male'}-{a}-averagemuscle-{'maxweight' if wt>0 else 'minweight'}"]=w*abs(wt); ex[f"macrodetails/universal-{'female' if g else 'male'}-{a}-averagemuscle-averageweight"]=-w*abs(wt)
    o=dict(OPT); o['extra']=ex; o['young']=(.62 if sx=='f' else .5)*(.45 if age>60 else 1); return flat(headmix(g,max(age,4),race,o)),o
class Body: pass
from scipy.spatial import cKDTree as KD
def flat(V): # a plain, smooth chest for everyone: this is a game for children
    n=jt(V,'neck01____head'); h=(jt(V,'upperleg01.L____head')+jt(V,'upperleg01.R____head'))/2; sh=abs(jt(V,'upperarm01.L____head')[0]); L=n[1]-h[1]; y=(V[:,1]-h[1])/L; zc=jt(V,'spine02____head')[2]; m=ss(.3,.48,y)*ss(.98,.84,y)*ss(1.02,.8,np.abs(V[:,0])/sh)*ss(zc-.05*L,zc+.08*L,V[:,2])*(RG!=255)*(WH<.05); r=np.where(m>.02)[0]; K=LAP[r]; A_=(diags(np.ones(len(r)))-K[:,r]).tocsc(); fx=np.ones(NV,bool); fx[r]=0; from scipy.sparse.linalg import splu
    lu=splu(A_); rest=np.where(fx)[0]; H1=lu.solve(K[:,rest]@V[rest]); Q=V.copy(); Q[r]=V[r]+(H1-V[r])*np.minimum(1,m[r]*1.6)[:,None]; Q[r,2]+=.055*L*(m[r]**1.5) # nearly flat, with the slight curve of a ribcage
    D=Q-V; b=np.where((RG!=255)&(m>0))[0]; hp=np.where((RG==255)&(y>.2)&(y<1.1)&(np.abs(V[:,0])<sh*1.1)&(V[:,2]>zc))[0]; d,i=KD(V[b]).query(V[hp],k=6); wt=1/(d+1e-3)**2; wt/=wt.sum(1,keepdims=True); D[hp]=(D[b][i]*wt[...,None]).sum(1); return V+D
def body(sx,row,extra={},race=RACE,wt=0,ref=None):
    age,H,k,lg,wd=row; b=Body(); b.R,o=raw(sx,age,extra,race,wt); o['head']=k; o['soft']=(.55 if sx=='f' else .5)*(.62 if age>60 else 1); b.S=smooth(b.R,o); b.W0=stylize(b.R if ref is None else ref.R,age,o); b.o=o
    R0=b.R if ref is None else ref.R; hipy=(jt(R0,'upperleg01.L____head')[1]); hd=jt(R0,'head____head')
    def post(Q,hw):
        Q=Q.copy(); y=Q[:,1]; Q[:,1]=np.where(y<hipy,hipy+(y-hipy)*lg,y); Q[:,[0,2]]*=1+(wd-1)*(1-np.asarray(hw))[:,None]; return Q
    b.f=lambda Q,hw: post(b.W0(Q,hw),hw)
    if ref is None:
        P=b.f(curl(b.S),HW); m=RG!=255; y0=P[m][:,1].min(); y1=P[m][:,1].max(); b.sc=H/(y1-y0); b.y0=y0
    else: b.sc=ref.sc; b.y0=ref.y0
    b.g=lambda Q,hw:(b.f(Q,hw)-[0,b.y0,0])*b.sc
    b.P=b.g(curl(b.S),HW); b.PR=b.g(curl(b.R),HW); return b
BODIES=[(sx,row,body(sx,row)) for sx in 'fm' for row in VAR[sx]]
CHILD=BODIES[2][2]; ADF=BODIES[5][2]; ADM=BODIES[12][2]
# ---- bones: 17 joints of the game
def bw(n): return weights(n)
W17=np.zeros((NV,17)); sidemap={'R':0,'L':1}
nk=bw(['neck']); W17[:,12]=nk; W17[:,9]=WH
for s,i in sidemap.items():
    W17[:,1+i]=bw([f'upperleg01.{s}',f'upperleg02.{s}']); W17[:,3+i]=bw([f'lowerleg01.{s}',f'lowerleg02.{s}']); W17[:,15+i]=bw([f'foot.{s}']+[f'toe{a}-{b}.{s}' for a in range(1,6) for b in range(1,4)])
    sh=bw([f'shoulder01.{s}']); W17[:,5+i]=bw([f'upperarm01.{s}',f'upperarm02.{s}'])+sh*.55
    W17[:,7+i]=bw([f'lowerarm01.{s}',f'lowerarm02.{s}']); W17[:,13+i]=bw([f'wrist.{s}']+[f'metacarpal{a}.{s}' for a in range(1,5)]+[f'finger{a}-{b}.{s}' for a in range(1,6) for b in range(1,4)])
tot=bw(['']); W17[:,1:9]/=np.maximum(tot,1e-6)[:,None]; W17[:,12:]/=np.maximum(tot,1e-6)[:,None]; print('weight totals skin',np.quantile(tot[RG!=255],[0,.5,1]),'helpers',np.quantile(tot[RG==255],[0,.5,1])); W17[:,0]=np.clip(1-W17[:,1:].sum(1),0,1); W17/=W17.sum(1,keepdims=True)
for _ in range(2): # a softer bend at every joint
    Q=.5*W17+.5*(LAP@W17); W17=np.where((RG!=255)[:,None],Q,W17)
def pack4(W):
    i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w=w/np.maximum(w.sum(1,keepdims=True),1e-9); q=np.round(w*255).astype(int); q[:,0]+=255-q.sum(1); i[q==0]=0; return i.astype(np.uint8),q.astype(np.uint8)
JN=['spine05____head','upperleg01.R____head','upperleg01.L____head','lowerleg01.R____head','lowerleg01.L____head','upperarm01.R____head','upperarm01.L____head','lowerarm01.R____head','lowerarm01.L____head','head____head','eye.R____head','eye.L____head','neck02____head','wrist.R____head','wrist.L____head','foot.R____head','foot.L____head','finger3-1.R____head','finger3-1.L____head','toe2-1.R____head','toe2-1.L____head','neck01____head']
def joints(b):
    P=np.array([jt(b.R,n) for n in JN]); hw=np.array([0]*9+[.35,1,1,.0]+[0]*9,float); J=b.g(P,hw); hy=(J[1,1]+J[2,1])/2; J[0]=[0,hy,0]; J[[9,12,21],0]=0; return J
# ---- the face parts: eyes, lashes, brows, teeth
hhA=lambda b:b.R[WH>.9][:,1].max()-jt(b.R,'head____head')[1]
def opening(b,s):
    e=jt(b.R,'eye.%s____head'%('L' if s>0 else 'R')); m,Q=fit('eyes_low-poly',b.R); R=np.linalg.norm(Q[Q[:,0]*s>0]-e,axis=1).max(); d=b.R-e; r=np.linalg.norm(d,axis=1); th=np.arccos(np.clip(d[:,2]/r,-1,1)); ph=np.arctan2(d[:,1],d[:,0]*s); ok=(RG!=255)&(WH>.9)&(r>R*.93)&(r<R*1.35)&(d[:,2]>0); ids=[]
    for k in range(40):
        a=-np.pi+(k+.5)/40*2*np.pi; q=ok&(np.abs(np.angle(np.exp(1j*(ph-a))))<.16)
        if q.any(): i=np.where(q)[0][np.argmin(th[q])]; ids.append((ph[i],i))
    o=[]; [o.append(i) for a,i in sorted(ids) if i not in o]; return o
OP={s:opening(ADF,s) for s in (1,-1)}; print('margin points',len(OP[1]),len(OP[-1]))
def resample(P,t):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; d/=d[-1]; return np.stack([np.interp(t,d,P[:,k]) for k in range(3)],1)
from scipy.interpolate import LinearNDInterpolator
class Kit: # extra points that belong to the head, the same list for every body
    def __init__(s): s.V=[]; s.F=[]; s.part=[]; s.mor=[]; s.d=[]
    def add(s,P,F,part,near=None,dirs=None):
        o=sum(map(len,s.V)); s.V.append(np.asarray(P,float)); s.F.append(np.asarray(F,int)+o); s.part+= [part]*len(P); s.mor+= list(near) if near is not None else [-1]*len(P); s.d+= [list(x) for x in dirs] if dirs is not None else [[0,0,0]]*len(P)
def strip(rows,cols,flip=0):
    F=[]
    for i in range(rows-1):
        for j in range(cols-1):
            a=i*cols+j; b=a+1; c=a+cols; d=c+1; F+= [[a,c,b],[b,c,d]] if flip else [[a,b,c],[b,d,c]]
    return F
def facekit(b,sx):
    K=Kit(); hh=hhA(b)*b.sc*b.o['head']; P=b.P; m,Q=fit('eyes_low-poly',b.R); F,_=tris(m['a'])
    front=(RG!=255)&(HW>.95)&(P[:,2]>jt(b.R,'eye.L____head')[2]*0+np.median(P[HW>.95][:,2])); zs=LinearNDInterpolator(P[front][:,:2],P[front][:,2])
    def Z(x,y):
        z=[]
        for a,c in zip(x,y): # the outermost skin at this spot
            q=front&(np.abs(P[:,0]-a)<.075*hh)&(np.abs(P[:,1]-c)<.075*hh); d=np.hypot(P[q][:,0]-a,P[q][:,1]-c)+.004*hh; w=1/d**2; z.append((P[q][:,2]*w).sum()/w.sum())
        return np.array(z)
    for s in (1,-1):
        E,f,d=ball(b,s); K.add(E,f,1 if s>0 else 2,dirs=d)
    for s in (1,-1):
        M=P[OP[s]]; c=np.array([(M[:,0].min()+M[:,0].max())/2,(M[:,1].min()+M[:,1].max())/2,M[:,2].mean()]); w=np.ptp(M[:,0]); h=np.ptp(M[:,1]); a=np.arctan2((M[:,1]-c[1])/h,(M[:,0]-c[0])*s/w)
        # outer corner is a=0, inner corner a=pi: walk over the top from the inner corner to the outer one
        fem=sx=='f'; fz=np.array([0,0,1.]); f2=1 if fem else .5
        def smooth_(L):
            for _ in range(3): L[1:-1]=.5*L[1:-1]+.25*(L[:-2]+L[2:])
            return L
        up=[i for i in np.argsort(-a) if -.1<a[i]<np.pi*.985]; U=M[up]; n=20; t=np.linspace(0,1,n); L=smooth_(resample(U,t)); near=[OP[s][up[int(np.argmin(np.linalg.norm(U-p,axis=1)))]] for p in L]
        tg=np.gradient(L,axis=0); out=np.stack([-tg[:,1],tg[:,0]],1)*s; out/=np.linalg.norm(out,axis=1)[:,None]; out*=np.sign((out*(L-c)[:,:2]).sum(1))[:,None]; out=np.c_[out,np.zeros(n)]; wid=(.012+.036*t**1.1)*hh*f2; wid[0]*=.3; rows=[]; nr=[]
        ext=.075*hh*f2; L=np.r_[L,[L[-1]+np.array([s*ext,ext*.42,-ext*.55])]]; out=np.r_[out,[out[-1]]]; wid=np.r_[wid,0]; near.append(near[-1]); n+=1
        A1,B1=L+out*wid[:,None]*.5,L+out*wid[:,None]; z1,z2=np.maximum(Z(A1[:,0],A1[:,1]),L[:,2]),Z(B1[:,0],B1[:,1]); z1=np.maximum(z1,(np.r_[z1[0],z1[:-1]]+np.r_[z1[1:],z1[-1]])/2); z1=smooth_(z1)+.01*hh; z2=smooth_(z2)+.006*hh; z1[-1]=z2[-1]=L[-1,2]; A1[:,2]=z1+.013*hh; B1[:,2]=z2+.006*hh
        for i in range(n): rows+=[L[i]-out[i]*.005*hh+fz*.003*hh,A1[i],B1[i]]; nr+=[near[i]]*3
        K.add(rows,strip(n,3,s>0),3,nr)
        for k,(u,ln) in enumerate([(.68,.05),(.8,.062),(.93,.07)]): # little lashes that grow out of the line, longer toward the outside
            i=int(round(u*19)); j=min(19,i+1); q0,q1=(L[i-1]+L[i])/2+out[i]*wid[i]*.5,(L[i]+L[j])/2+out[i]*wid[i]*.5; zq=B1[i,2]+.002*hh; q0[2]=q1[2]=zq; dr=out[i]*.75+np.array([s*(.2+.5*u),.15,0]); dr/=np.linalg.norm(dr); m1=(q0+q1)/2+dr*ln*hh*.6+fz*.012*hh; tip=(q0+q1)/2+dr*ln*hh+np.array([0,.012,.0])*hh+fz*.01*hh; sd_=(q1-q0)*.28
            K.add([q0,q1,m1-sd_,m1+sd_,tip],[[0,1,2],[1,3,2],[2,3,4],[0,2,1],[1,2,3],[2,4,3]],4,[near[i]]*5)
        lo=[i for i in np.argsort(a) if -np.pi*.86<a[i]<-.1]; U=M[lo]; n=12; t=np.linspace(0,1,n); L=smooth_(resample(U,t)); out=L-c; out[:,2]=0; out/=np.linalg.norm(out,axis=1)[:,None]; wd=.012*hh*np.sin(np.pi*np.clip(t*.86+.1,0,1)); near=[OP[s][lo[int(np.argmin(np.linalg.norm(U-p,axis=1)))]] for p in L]; rows=[]
        for i in range(n): rows+= [L[i]-out[i]*.004*hh+fz*.002*hh, L[i]+out[i]*wd[i]+fz*.007*hh]
        K.add(rows,strip(n,2,s<0),5,[x for x in near for _ in (0,1)])
        # the brow
        n=12; t=np.linspace(0,1,n); x=c[0]+s*w*(-.52+1.16*t); y=c[1]+h*.5+hh*(.085+.05*np.sin(np.pi*np.clip(t*.86+.08,0,1))-.018*t+(0 if fem else -.012)); th=hh*(.024 if fem else .034)*ss(-.12,.22,t)*(.55+.75*np.sin(np.pi*np.clip(t*.62+.2,0,1)))*(1-ss(.55,1,t)*.75); rows=[]
        z=Z(x,y); z=np.convolve(np.r_[z[0],z,z[-1]],[.25,.5,.25],'valid')
        for i in range(n): rows+= [[x[i],y[i]-th[i]*.5,z[i]+.006*hh],[x[i],y[i]+th[i]*.1,z[i]+.02*hh],[x[i],y[i]+th[i]*.6,z[i]+.004*hh]]
        K.add(rows,strip(n,3,s>0),6,[int(np.where(front)[0][np.argmin(np.linalg.norm(P[front]-np.array(q),axis=1))]) for q in rows])
    lp=P[LIPS>.8]; lc=lp.mean(0); n=11; rows=[]
    for i in range(n):
        a=(i/(n-1)-.5)*2.2; rows+= [[np.sin(a)*.115*hh,lc[1]+.012*hh,lc[2]-.085*hh+np.cos(a)*.07*hh-.045*hh],[np.sin(a)*.112*hh,lc[1]-.03*hh,lc[2]-.08*hh+np.cos(a)*.07*hh-.045*hh]]
    K.add(rows,strip(n,2),7); return K
EU,EVn=20,8
def ball(b,s):
    e=jt(b.R,'eye.%s____head'%('L' if s>0 else 'R')); m,Q=fit('eyes_low-poly',b.R); q=Q[Q[:,0]*s>0]-e; r=np.quantile(np.linalg.norm(q,axis=1),.6); d=[[0,0,1.]]; f=[]
    for i in range(1,EVn+1):
        t=i/EVn*1.75
        for j in range(EU): a=j/EU*2*np.pi; d.append([np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)])
    for j in range(EU): f.append([0,1+j,1+(j+1)%EU])
    for i in range(EVn-1):
        for j in range(EU): p,q_,u,v=1+i*EU+j,1+i*EU+(j+1)%EU,1+(i+1)*EU+j,1+(i+1)*EU+(j+1)%EU; f+=[[p,u,q_],[q_,u,v]]
    d=np.array(d); return b.g(e+d*r,np.ones(len(d))),np.array(f),d
FT=np.concatenate([FV[(RG[FV]!=255).all(1)][:,[0,1,2]],FV[(RG[FV]!=255).all(1)][:,[0,2,3]]])
RING={} # skin right around each eye
def lidfix(b):
    D=np.zeros((NV,3)); fix=np.zeros(NV,bool)
    for s in (1,-1):
        o=np.array(OP[s]); M=b.P[o]; c=M.mean(0); w,h=np.ptp(M[:,0]),np.ptp(M[:,1]); a=np.arctan2((M[:,1]-c[1])/h,(M[:,0]-c[0])*s/w); X=np.stack([np.ones(len(a))]+[f(k*a) for k in (1,2,3) for f in (np.cos,np.sin)],1); Y=M.copy()
        co=np.linalg.lstsq(X.T@X+np.diag([0,0,0,.6,.6,3,3]),X.T@M,rcond=None)[0]; Y=X@co; E,_,_=ball(b,s); hs=np.ptp(E[:,1])
        rx,ry=np.ptp(E[:,0])/2,np.ptp(E[:,1])/2; zc=E[1+6*EU:1+7*EU,2].mean()-.04*ry
        def zb(p): return zc+(E[0,2]-zc)*np.sqrt(1-min(.97,((p[0]-E[0,0])/rx)**2+((p[1]-E[0,1])/ry)**2))
        Y[:,2]=np.maximum(Y[:,2],np.array([zb(p) for p in Y])+.03*hs); D[o]=Y-M; fix[o]=1
    D0=D.copy()
    for _ in range(9): D=.92*(LAP@D); D[fix]=D0[fix]
    # skin around the eye that the round eyeball would poke through is lifted just over it
    for s in (1,-1):
        o=np.array(OP[s]); P=b.P+D; M=P[o]; c=M.mean(0); E,_,_=ball(b,s); rx,ry=np.ptp(E[:,0])/2,np.ptp(E[:,1])/2; e0=E[0]; zc=E[1+6*EU:1+7*EU,2].mean()-.04*ry
        am=np.arctan2(M[:,1]-c[1],M[:,0]-c[0]); k=np.argsort(am); rm=np.hypot(M[:,0]-c[0],M[:,1]-c[1]); q=((P[:,0]-e0[0])/rx)**2+((P[:,1]-e0[1])/ry)**2; I=np.where((RG!=255)&(HW>.9)&(q<1.15)&(P[:,2]>zc-ry*.2))[0]; a=np.arctan2(P[I,1]-c[1],P[I,0]-c[0]); I=I[np.hypot(P[I,0]-c[0],P[I,1]-c[1])>np.interp(a,am[k],rm[k],period=2*np.pi)*1.01]
        t=FT[np.isin(FT,I).any(1)|np.isin(FT,o).any(1)]; keep=[]
        for i in I:
            if i in OP[s]: continue
            A,B,C=P[t[:,0]],P[t[:,1]],P[t[:,2]]; p=P[i]; d=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(B[:,1]-A[:,1]); d=np.where(np.abs(d)<1e-14,1e-14,d); u=((p[0]-A[:,0])*(C[:,1]-A[:,1])-(C[:,0]-A[:,0])*(p[1]-A[:,1]))/d; v=((B[:,0]-A[:,0])*(p[1]-A[:,1])-(p[0]-A[:,0])*(B[:,1]-A[:,1]))/d; z=A[:,2]+u*(B[:,2]-A[:,2])+v*(C[:,2]-A[:,2])
            if not ((u>=0)&(v>=0)&(u+v<=1)&(z>p[2]+.0015)&~(t==i).any(1)).any(): keep.append(i)
        I=np.array(keep); RING[s]=np.union1d(RING.get(s,np.array([],int)),o).astype(int); need=zc+(e0[2]-zc)*np.sqrt(1-np.minimum(.995,q[I]))+.05*ry-P[I,2]; L=np.zeros(NV); L[I]=np.maximum(0,need)*ss(1.15,.95,q[I]); L0=L.copy()
        for _ in range(4): L=np.maximum(L0,.85*(LAP@L)*np.isin(np.arange(NV),I))
        D[:,2]+=L
    D[RG==255]=0; return D
for _,_,b in BODIES: b.fix=lidfix(b); b.P=b.P+b.fix
KITS=[facekit(b,sx) for sx,row,b in BODIES]; K0=KITS[4]; NK=sum(map(len,K0.V)); print('face points',NK,'triangles',sum(map(len,K0.F)))
# ---- clothes, shoes, hats: which pieces of each real garment we use
IT=[('tee','female_casualsuit01',lambda k:k==0),('blouse','female_elegantsuit01',lambda k:k==1),('mtee','male_casualsuit06',lambda k:k==0),('longtee','male_casualsuit02',lambda k:k==1),('shirtjeans','male_casualsuit01',None),('shirt','male_casualsuit03',lambda k:k==0),('field','male_casualsuit05',lambda k:k!=3),
 ('slimjeans','female_casualsuit01',lambda k:k==1),('denimshorts','female_casualsuit02',lambda k:k in(0,1)),('leggings','female_sportsuit01',lambda k:k==1),('jeans','male_casualsuit02',lambda k:k==0),('pencil','female_elegantsuit01',lambda k:k==0),
 ('overalls','male_worksuit01',None),('suit','male_elegantsuit01',None),('robe','mindfront_kimono',None),('ruffledress','toigo_bodice_dress_with_lace_ruffle_skirt',None),('tierdress','toigo_dress_with_tiered_skirt',None),('dbsuit','toigo_female_double-breasted_suit',None),('dbsuitm','toigo_male_double-breasted_suit',None),
 ('dinner','toigo_suit_with_dinner_jacket',None),('mididress','toigo_halter_dress_midi',None),('gown','toigo_halter_dress_with_fluted_skirt',None),('partydress','toigo_strapless_ruffle_top_dress',None),('shift','wdg_mycenaean_tunic',None),('wrapdress','aethelraed_flapper_dress',None),
 ('sneak','S:shoes_shoes01',None),('loafer','S:shoes_shoes02',None),('brogue','S:shoes_shoes03',None),('fedora','H:hat_fedora01',None)]
MENS={'mtee','longtee','shirtjeans','shirt','field','jeans','overalls','suit','dbsuitm','dinner'}
def seams(F,U,uv): # split points where the picture on the cloth has a seam
    key=F.astype(np.int64).ravel()*100000+U.ravel(); u,inv=np.unique(key,return_inverse=True); return (u//100000).astype(int),(u%100000).astype(int),inv.reshape(-1,3)
def cut(F,U,used):
    mp=-np.ones(used.max()+1 if len(used) else 1,int); return mp
OUT={}; NEED=set()
for nm,src,pick in IT:
    full=src[2:] if src[1]==':' else 'outfit_'+src; hat=src.startswith('H:'); b=ADM if nm in MENS else ADF; m,Q=fit(full,b.R); a=m['a']; F,U=tris(a); g=coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(Q),)*2); k,l=connected_components(g,False)
    if pick is not None: ok=np.array([pick(int(l[f[0]])) for f in F]); F,U=F[ok],U[ok]
    vs=np.unique(F); mp=-np.ones(len(Q),int); mp[vs]=np.arange(len(vs)); F=mp[F]; refs=a['refs'].reshape(-1,3).astype(int)[vs]; w=a['weights'].reshape(-1,3)[vs]; off=a['offsets'].reshape(-1,3).astype(float)[vs]
    uv=a['uvs'].reshape(-1,2); bi,ui,I=seams(F,U,uv); w17=(W17[refs]*np.abs(w)[...,None]).sum(1); w17/=np.maximum(w17.sum(1,keepdims=True),1e-9)
    if hat: w17[:]=0; w17[:,9]=1
    hide=np.zeros(NV,bool); hide[a['deleteVerts']]=True
    if pick is not None: # only skin that this piece really covers
        from scipy.spatial import cKDTree as KDT
        tr_=KDT(np.concatenate([Q[vs],Q[vs][F].mean(1)])); dd,_=tr_.query(b.R); hide&=dd<.42
    OUT[nm]=dict(n=len(vs),refs=refs,w=w,off=off,scale=m.get('scale'),uv=uv[ui],map=bi,I=I,sk=pack4(w17),hide=hide,tex=m['material']['diffuse'],nor=m['material'].get('normal'),men=nm in MENS); NEED|=set(refs.ravel().tolist()); [NEED.update((s[0],s[1])) for s in (m.get('scale') or []) if s]
# ---- hair, fitted once on a child and moved to every other head
HAIR=['afro01','bob01','bob02','braid01','culturalibre_hair_01','culturalibre_hair_02','elvs_double_mh_braid','elvs_french_braid_variation','elvs_reverse_french_braid_bun','long01','ponytail01','rehmanpolanski_hair_bun_brown','short01','short02','short03','short04','toigo_blunt_bob','toigo_blunt_bob_with_bangs','toigo_curled_under_bob','toigo_curled_under_bob_with_bangs','toigo_inverted_bob','toigo_inverted_bob_with_bangs','culturalibre_hair_05']
HO={}; J9=joints(CHILD)
for h in HAIR:
    m,Q=fit('hair_'+h,CHILD.R); a=m['a']; F,U=tris(a); uv=a['uvs'].reshape(-1,2); bi,ui,I=seams(F,U,uv); P=CHILD.g(Q,np.ones(len(Q)))-J9[9]; HO[h]=dict(P=P,uv=uv[ui],map=bi,I=I,tex=m['material']['diffuse'],nor=m['material'].get('normal'))
PIECE={'pcap':('ponytail01',lambda q:q[:,1].min()>-.1),'ptail':('ponytail01',lambda q:q[:,1].min()<=-.1),'bcap':('rehmanpolanski_hair_bun_brown',lambda q:q[:,2].mean()>-.175),'bbun':('rehmanpolanski_hair_bun_brown',lambda q:q[:,2].mean()<=-.175),
 'bangs':('toigo_blunt_bob_with_bangs',lambda q:q[:,2].min()>.05),'braid':('braid01',lambda q:q[:,1].max()<.02),'brcap':('braid01',lambda q:q[:,1].max()>=.02)}
for n,(h,pick) in PIECE.items():
    o=HO[h]; I0=o['map'][o['I']]; N=len(o['P']); g=coo_matrix((np.ones(len(I0)*2),(np.r_[I0[:,0],I0[:,1]],np.r_[I0[:,1],I0[:,2]])),(N,N)); k,l=connected_components(g,False); ok=np.array([pick(o['P'][l==i]) for i in range(k)]); I=o['I'][ok[l[I0[:,0]]]]; u=np.unique(I); mp=np.zeros(len(o['map']),int); mp[u]=np.arange(len(u)); vb=np.unique(o['map'][u]); mb=np.zeros(N,int); mb[vb]=np.arange(len(vb)); HO[n]=dict(P=o['P'][vb],uv=o['uv'][u],map=mb[o['map'][u]],I=mp[I],tex=o['tex'],nor=o['nor'],src=h); print(' piece',n,len(vb),len(I))
SC=(WH>.98)&(RG!=255)&(LIPS<.05)&(LIDS<.05)&(NOSE<.05)&(EAR<.1); e9=jt(CHILD.R,'eye.L____head'); SCP=SC&((CHILD.R[:,1]>e9[1]+.35*hhA(CHILD))|(CHILD.R[:,2]<jt(CHILD.R,'head____head')[2]+.1)); print('scalp points',SCP.sum())
def headfit(b,J):
    A=CHILD.P[SCP]-J9[9]; B=b.P[SCP]-J[9]; r=[]
    for k in range(3): c=np.polyfit(A[:,k],B[:,k],1); r+=[c[0],c[1]]
    return r
# ---- tables that wrap the older clothes, hats and bags onto these bodies
TV=np.arange(-.16,.801,.06); NA=24
def slices(P,F,ys,cx=0):
    out=[]
    for y in ys:
        d=P[F][:,:,1]-y; pts=[]
        for i,j in ((0,1),(1,2),(2,0)):
            c=(d[:,i]*d[:,j]<0); t=d[c,i]/(d[c,i]-d[c,j]); pts.append(P[F[c,i]]+(P[F[c,j]]-P[F[c,i]])*t[:,None])
        out.append(np.concatenate(pts))
    return out
ARMW=W17[:,[5,6,7,8,13,14]].sum(1); TORF=FT[(ARMW[FT].max(1)<.55)&(W17[FT][:,:,9].max(1)<.3)]; HEADF=FT[(HW[FT].min(1)>.97)&(EAR[FT].max(1)<.05)]
def table(b,J):
    hy=J[0,1]; nb=J[21,1]; ys=hy+TV/.7*(nb-hy); r=[]
    for y,p in zip(ys,slices(b.P,TORF,ys)):
        if len(p)<6: r+=r[-NA-1:]; continue
        cz=(p[:,2].min()+p[:,2].max())/2; a=np.arctan2(p[:,0],p[:,2]-cz); q=np.hypot(p[:,0],p[:,2]-cz); s=np.array([q[np.abs(np.angle(np.exp(1j*(a-k/NA*2*np.pi))))<.2].max() if (np.abs(np.angle(np.exp(1j*(a-k/NA*2*np.pi))))<.2).any() else np.nan for k in range(NA)]); i=np.isnan(s)
        if i.any() and not i.all(): s[i]=np.interp(np.where(i)[0],np.where(~i)[0],s[~i],period=NA)
        r+= [cz]+s.tolist()
    # the head: how far the skin is from the middle, in every direction
    mid=headmid(b,J); d=b.P[(HW>.97)&(RG!=255)&(EAR<.05)]-mid; l=np.linalg.norm(d,axis=1); u=d/l[:,None]; h=[]
    for i in range(9):
        th=i/8*np.pi
        for k in range(16):
            v=np.array([np.sin(th)*np.sin(k/16*2*np.pi),np.cos(th),np.sin(th)*np.cos(k/16*2*np.pi)]); c=u@v; q=c>np.cos(.3); h.append(np.quantile(l[q],.75) if q.sum()>3 else np.nan)
    h=np.array(h); g=h.reshape(9,16)
    for i in range(9):
        z=np.isnan(g[i]); g[i][z]=np.nanmean(g[i]) if not z.all() else np.nanmean(g[i-1])
    limb=[]
    for i,(a,m,z,ids) in enumerate(((5,7,13,(5,7)),(1,3,15,(1,3)))): # radius of the arm and of the leg along the way
        w=W17[:,ids].sum(1)>.6; Q=b.P[w&(RG!=255)]; A,M,Z=J[a],J[m],J[z]; l1,l2=np.linalg.norm(M-A),np.linalg.norm(Z-M)
        t1=((Q-A)@(M-A))/l1**2; t2=((Q-M)@(Z-M))/l2**2; first=(t1<1)&~((t2>0)&(np.linalg.norm(Q-M-np.outer(t2,Z-M),axis=1)<np.linalg.norm(Q-A-np.outer(t1,M-A),axis=1))); t=np.where(first,t1*.5,.5+t2*.5); rr=np.where(first,np.linalg.norm(Q-A-np.outer(t1,M-A),axis=1),np.linalg.norm(Q-M-np.outer(t2,Z-M),axis=1)); limb+=[float(np.quantile(rr[np.abs(t-x/8)<.09],.6)) if (np.abs(t-x/8)<.09).sum()>3 else np.nan for x in range(9)]
    limb=np.array(limb); limb=np.where(np.isnan(limb),np.nanmean(limb),limb); return r,mid.tolist()+h.tolist(),limb.tolist()
def headmid(b,J):
    p=b.P[(HW>.97)&(RG!=255)&(EAR<.05)]; e=J[11]; return np.array([0,e[1]*.88+p[:,1].max()*.12,(p[(p[:,1]>e[1])][:,2].min()+p[(p[:,1]>e[1])][:,2].max())/2])
# ---- which points we keep
KEEP=(RG!=255); KEEP[list(NEED)]=True; ID=-np.ones(NV,int); ID[KEEP]=np.arange(KEEP.sum()); NB=KEEP.sum(); print('body points',(RG!=255).sum(),'with helpers',NB)
b=ADF; J=joints(b); part=np.zeros(NV,np.uint8); at=W17[:,[5,7,13]].sum(1),W17[:,[6,8,14]].sum(1),W17[:,[1,3,15]].sum(1),W17[:,[2,4,16]].sum(1); part[WH+nk*.5>.5]=5
for i,x in enumerate(at): part[x>.5]=i+1
tt=np.zeros(NV); hy,nb=J[0,1],J[21,1]; tt=(b.P[:,1]-hy)/(nb-hy)*.7
for i,(a,m,z) in enumerate(((5,7,13),(6,8,14),(1,3,15),(2,4,16))):
    q=part==i+1; A,M,Z=J[a],J[m],J[z]; P=b.P[q]; l1,l2=np.linalg.norm(M-A),np.linalg.norm(Z-M); t1=((P-A)@(M-A))/l1**2; t2=((P-M)@(Z-M))/l2**2; d1=np.linalg.norm(P-A-np.outer(np.clip(t1,0,1),M-A),axis=1); d2=np.linalg.norm(P-M-np.outer(np.clip(t2,0,1),Z-M),axis=1); tt[q]=np.where(d1<d2,np.clip(t1,-.2,1)*.5,.5+np.clip(t2,0,1.6)*.5)
# colour masks on the skin
hh=hhA(ADF); R=ADF.R; e=jt(R,'eye.L____head'); lipc=R[LIPS>.8].mean(0); nz=R[NOSE>.9].mean(0); bl=np.zeros(NV); sh_=np.zeros(NV)
for s in (1,-1):
    c=np.array([s*.42*hh,lipc[1]+.2*hh,e[2]-.02*hh]); bl=np.maximum(bl,G(np.linalg.norm((R-c)/np.array([.17,.13,.4]),axis=1)/hh)); q=OP[s]; M=R[q]; c=np.array([M[:,0].mean(),M[:,1].max()+.02*hh,M[:,2].mean()]); sh_=np.maximum(sh_,G(np.linalg.norm((R-c)/np.array([.2,.075,.4]),axis=1)/hh)*(R[:,1]>M[:,1].mean()))
nm_=G(np.linalg.norm((R-nz)/np.array([.1,.1,.2]),axis=1)/hh); lips=ss(.35,.8,LIPS)
# points inside the mouth and behind the eyelids
inn=np.zeros(NV); N_=np.zeros_like(R); fn=np.cross(R[FT[:,1]]-R[FT[:,0]],R[FT[:,2]]-R[FT[:,0]]); [np.add.at(N_,FT[:,k],fn) for k in range(3)]; N_/=np.maximum(np.linalg.norm(N_,axis=1),1e-12)[:,None]
if N_[3750,2]<0: N_=-N_
q_=(RG!=255)&(np.abs(R[:,0])<.32*hh)&(R[:,1]>lipc[1]-.2*hh)&(R[:,1]<lipc[1]+.3*hh)&(R[:,2]<lipc[2]-.004*hh)&(LIPS<.6); BX=FT[(np.abs(R[FT][:,:,0]).min(1)<.4*hh)&(np.abs(R[FT][:,:,1]-lipc[1]).min(1)<.45*hh)]; A_,E1,E2=R[BX[:,0]],R[BX[:,1]]-R[BX[:,0]],R[BX[:,2]]-R[BX[:,0]]
for v in np.where(q_)[0]: # a point is inside the mouth when, looking straight out of the skin, more skin is close by
    d=N_[v]; t=R[v]+d*1e-4*hh-A_; p=np.cross(d,E2); det=(E1*p).sum(1); ok=np.abs(det)>1e-14; iv=np.where(ok,1/np.where(ok,det,1),0); u=(t*p).sum(1)*iv; q=np.cross(t,E1); w=(q@d)*iv; r=(E2*q).sum(1)*iv
    if (ok&(u>=0)&(w>=0)&(u+w<=1)&(r>5e-4*hh)&(r<.4*hh)&~(BX==v).any(1)).any(): inn[v]=1
q_=inn>0; go=[642,625,608]; got=set(go)
while go:
    x=go.pop()
    for y in _A.indices[_A.indptr[x]:_A.indptr[x+1]]:
        if q_[y] and y not in got: got.add(y); go.append(y)
inn[:]=0; inn[list(got)]=1; print('mouth cavity',len(got),((R[list(got)]-lipc)/hh).min(0).round(2),((R[list(got)]-lipc)/hh).max(0).round(2))
masks=np.stack([lips,np.clip(bl,0,1),np.clip(nm_,0,1),np.clip(sh_,0,1),inn,tmask(['ears/l-ear-scale-incr','ears/r-ear-scale-incr'],1.)],1); print('inside mouth',int(inn.sum()))
# ---- faces that move, and faces that differ
MOR={'blink':both(X+'eye-left-closure',0),'open':{X+'mouth-open':.85},'smile':{X+'mouth-corner-puller':1.3,X+'mouth-elevation':.2,X+'mouth-open':.1}}; MOR['blink']={X+'eye-left-closure':1.,X+'eye-right-closure':1.}
SHAPE=[('african',{},{'african':1.}),('asian',{},{'asian':1.}),('euro',{},{'caucasian':1.}),('round',{'head/head-round':1.,**both('cheek/l-cheek-volume-incr',.8)},RACE),('square',{'head/head-square':.9,'chin/chin-width-incr':.6},RACE),('oval',{'head/head-oval':1.,'chin/chin-height-incr':.5},RACE),('nosew',{'nose/nose-scale-horiz-incr':1.,'nose/nose-volume-incr':.8},RACE),('eyeup',{**both('eyes/l-eye-corner2-up',.8)},RACE),('heavy',{},RACE)]
HEAD=np.where(KEEP&(HW>.02))[0]
def lobe(b):
    Q=b.P[(EAR>.45)&(b.P[:,0]>0)&(RG!=255)]; i=Q[:,1]<np.quantile(Q[:,1],.12); return np.array([Q[i][:,0].max(),Q[i][:,1].mean(),Q[i][:,2].mean()])
def eyer(b):
    m,Q=fit('eyes_low-poly',b.R); E=b.g(Q,np.ones(len(Q))); return float(E[:,2].max()-joints(b)[11][2])
def foot(b):
    Q=b.P[(W17[:,16]>.5)&(RG!=255)]; return np.array([Q[:,0].min(),Q[:,0].max(),Q[:,2].min(),Q[:,2].max(),Q[:,1].max()])
class Bin:
    def __init__(s): s.b=bytearray(); s.h={}
    def put(s,n,a,dt):
        a=np.asarray(a); 
        if dt in('i2','u2','u1','i1'): lo,hi=np.iinfo(dt).min,np.iinfo(dt).max; assert np.nanmin(a)>=lo-.6 and np.nanmax(a)<=hi+.6,(n,a.min(),a.max()); a=np.round(a)
        while len(s.b)%4: s.b.append(0)
        r=a.astype('<'+dt).tobytes(); o=len(s.b); s.b+=r; return [dt,o,a.size]
def crease(): # the smile lines and folds of an older face: where the unsmoothed old face dips in more than the young one
    out=np.zeros(NV)
    for i,j in ((6,5),(13,12)):
        c=[]
        for b in (BODIES[i][2],BODIES[j][2]):
            V=b.R; N=np.zeros_like(V); f=np.cross(V[FT[:,1]]-V[FT[:,0]],V[FT[:,2]]-V[FT[:,0]]); [np.add.at(N,FT[:,k],f) for k in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; N*=np.sign(N[3750,2]); c.append(((LAP@V-V)*N).sum(1)/hhA(b))
        d=c[0]-c[1]*.8; d[(RG==255)|(HW<.6)|(EAR>.1)|(LIPS>.25)]=0; d=np.maximum(0,d); d=d/np.quantile(d[(HW>.9)&(RG!=255)],.985); out=np.maximum(out,np.clip(d,0,1)*(1-inn))
    out=.6*out+.4*(LAP@out); return np.clip(out,0,1)*((RG!=255)&(HW>.6))
from scipy.sparse.linalg import splu
def blinkD(b,K): # eyes that really close: the upper lid slides down over the round eye to meet the lower one
    P=b.P; D=np.zeros((NV,3)); G=np.zeros(NV); kv=np.concatenate(K.V); kp=np.array(K.part); kd=np.zeros((len(kv),3)); kg=np.zeros(len(kv))
    for s in (1,-1):
        o=np.array(OP[s]); M=P[o]; c=np.array([(M[:,0].min()+M[:,0].max())/2,(M[:,1].min()+M[:,1].max())/2]); w,h=np.ptp(M[:,0]),np.ptp(M[:,1]); a=np.arctan2((M[:,1]-c[1])/h,(M[:,0]-c[0])*s/w); E,_,_=ball(b,s); ec=E[0]*0+np.array([E[:,0].mean(),E[:,1].mean(),0]); rx,ry=np.ptp(E[:,0])/2,np.ptp(E[:,1])/2; mg=.035*2*ry; zc=E[1+6*EU:1+7*EU,2].mean()-.04*ry
        e0=E[0]; 
        def zb(x,y): # the front of the eye at a spot, falling away outside it
            q=np.clip(((x-e0[0])/rx)**2+((y-e0[1])/ry)**2,0,.96); return zc+(e0[2]-zc)*np.sqrt(1-q)
        up=np.where((a>-.12)&(a<np.pi*.97))[0]; lo=np.where((a<=-.12)|(a>=np.pi*.97))[0]; f=lambda I:(lambda i:(M[I[i],0],M[I[i],1]))(np.argsort(M[I,0])); xl,yl=f(lo); xu,yu=f(up)
        low=lambda x:np.interp(x,xl,yl); top=lambda x:np.interp(x,xu,yu); line=lambda x:low(x)+.3*np.maximum(0,top(x)-low(x))
        T=M.copy(); T[:,1]=line(M[:,0]); T[lo,1]-=.01*h; T[:,2]=np.maximum(zb(T[:,0],T[:,1])+mg,M[:,2]*0-9); T[up,2]+=.012*h; dl=T-M; edge=np.clip(np.abs(M[:,0]-c[0])/(w/2),0,1); 
        rad=np.hypot((P[:,0]-c[0])/(w*.78),(P[:,1]-c[1]-.12*h)/(h*1.02)); reg=(RG!=255)&(HW>.9)&(rad<1)&(P[:,2]>np.quantile(E[:,2],.02)-.3*ry); reg[o]=False; r=np.where(reg)[0]; fixed=np.zeros((NV,3)); fixed[o]=dl; Kq=LAP[r]; A=(diags(np.ones(len(r)))-Kq[:,r]).tocsc(); d=splu(A).solve(Kq@fixed); D[o]=dl; D[r]=d
        ids=np.r_[r,o]; p=P[ids]; q0=((p[:,0]-e0[0])/rx)**2+((p[:,1]-e0[1])/ry)**2; outer=(p[:,2]>zb(p[:,0],p[:,1])+.001)|(q0>.96)
        n=p+D[ids]; need=zb(n[:,0],n[:,1])+mg-n[:,2]; D[ids,2]+=np.where(outer&(((n[:,0]-e0[0])/rx)**2+((n[:,1]-e0[1])/ry)**2<.96),np.maximum(0,need),0); m2=p+D[ids]/2; need=zb(m2[:,0],m2[:,1])+mg-m2[:,2]; G[ids]=np.where(outer&(((m2[:,0]-e0[0])/rx)**2+((m2[:,1]-e0[1])/ry)**2<.96),np.maximum(0,need),0)
        kd[kp==(1 if s>0 else 2),2]=-.2*ry; kg[kp==(1 if s>0 else 2)]=.05*ry # the eye sinks back a little behind the closing lid
        k=np.where((kv[:,0]*s>0)&np.isin(kp,(3,4,5)))[0]; q=kv[k]; pt=kp[k]; x=np.clip(q[:,0],xu.min(),xu.max()); isu=pt!=5; base=np.where(isu,top(x),low(x)); oy=q[:,1]-base; ty=np.where(isu,line(x)+np.where(pt==4,-.3,.4)*oy,line(x)-.012*h+oy*.5); zu=np.interp(x,xu,M[up][np.argsort(M[up,0]),2]); zl=np.interp(x,xl,M[lo][np.argsort(M[lo,0]),2]); oz=q[:,2]-np.where(isu,zu,zl); tz=zb(x,line(x))+mg+.014*h+np.maximum(oz,0); fade=1.; kd[k,1]=(ty-q[:,1])*fade; kd[k,2]=(tz-q[:,2])*fade; my=q[:,1]+kd[k,1]/2; mz=q[:,2]+kd[k,2]/2; kg[k]=np.maximum(0,zb(x,(base+line(x))/2)+mg+.016*h+np.maximum(oz,0)-mz)*fade*isu
    return D,G,kd,kg
if __name__=='__main__':
    B=Bin(); H=dict(nb=int(NB),nk=NK,bodies=[],items={},hair={}); 
    print('writing bodies'); keep=np.where(KEEP)[0]; H['pos']=1/12000
    for (sx,row,b),K in zip(BODIES,KITS):
        J=joints(b); tb,hd,lb=table(b,J); P=np.concatenate([b.PR[keep]*0+np.where((RG[keep]!=255)[:,None],b.P[keep],b.PR[keep]),np.concatenate(K.V)]); d=dict(sx=sx,age=row[0],H=row[1],J=np.round(J,4).ravel().tolist(),tab=B.put('tab',np.array(tb)*20000,'i2'),mid=np.round(hd[:3],4).tolist(),head=B.put('head',np.array(hd[3:])*20000,'i2'),limb=np.round(lb,4).tolist(),hair=np.round(headfit(b,J),4).tolist(),hh=round(float(hhA(b)*b.sc*b.o['head']),4),lobe=np.round(np.sort(b.P[(EAR>.45)&(b.P[:,0]>0)],0)[0:0].mean(0) if 0 else lobe(b),4).tolist(),er=round(eyer(b),4),foot=np.round(foot(b),4).tolist(),P=B.put('P',P*12000,'i2'))
        d['mor']=[]
        for n,ex in MOR.items():
            q=body(sx,row,ex,ref=b); D=(q.P+(0 if n=='blink' else b.fix)-b.P)[keep]
            Dk=np.array([D[ID[i]] if i>=0 else [0,0,0] for i in K.mor])
            if n=='blink': bd,bg,Dk,kg=blinkD(b,K); D=bd[keep]; d['_g']=np.r_[bg[keep],kg]
            d['mor'].append(np.concatenate([D,Dk]))
        d['_m']=d.pop('mor'); H['bodies'].append(d)
    mv=np.zeros(NB+NK,bool)
    for d in H['bodies']:
        for D in d['_m']: mv|=np.abs(D).max(1)>.0006
    mi=np.where(mv)[0]; H['mi']=B.put('mi',mi,'u2'); print('moving points',len(mi))
    for d in H['bodies']: d['bul']=B.put('bul',d.pop('_g')[mi]*50000,'i2')
    for d in H['bodies']: d['mor']=B.put('mor',np.concatenate([D[mi] for D in d.pop('_m')])*50000,'i2')
    print('shapes'); H['shape']={}
    for n,ex,race in SHAPE:
        for sx,row,b in (BODIES[5],BODIES[12]) if n=='heavy' else (BODIES[5],):
            q=body(sx,row,ex,race,ref=b,wt=1 if n=='heavy' else 0); D=(q.P+b.fix-b.P)[keep]; 
            if n!='heavy': D=(D-(joints(q)[9]-joints(b)[9]))*ss(.05,.7,HW[keep])[:,None]
            for s in (1,-1): # the lids move together with the eye, so any face shape keeps a clean eye
                o=ID[np.array(OP[s])]; Pk=b.P[keep]; M=Pk[o]; c=M.mean(0); w_,h_=np.ptp(M[:,0]),np.ptp(M[:,1]); m=ss(3.1,1.15,np.hypot((Pk[:,0]-c[0])/(w_/2),(Pk[:,1]-c[1])/(h_/2)))*ss(c[2]-h_*1.1,c[2]-h_*.6,Pk[:,2]); mn=D[o].mean(0); D=D+(mn-D)*m[:,None]*np.array([.3,.3,1.] if n=='eyeup' else [.85,.85,1.])
            q=np.abs(D).max(); H['shape'][n+(sx if n=='heavy' else '')]=[float(q),B.put(n,D/q*127,'i1')]
    i,w=pack4(W17[keep]); H['si']=B.put('si',i,'u1'); H['sw']=B.put('sw',w,'u1'); H['mask']=B.put('mask',masks[keep]*255,'u1'); H['part']=B.put('part',part[keep],'u1'); H['t']=B.put('t',np.clip((tt[keep]+.5)*20000,0,65535),'u2'); F=ID[FT]; H['F']=B.put('F',F,'u2')
    ki=keep; sk=RG[ki]!=255; P0=np.where((RG!=255)[:,None],BODIES[2][2].P,BODIES[2][2].PR); _,j=KD(P0[ki[sk]]).query(P0[ki]); H['ringl']=B.put('ringl',ID[RING[1]],'u2'); H['ringr']=B.put('ringr',ID[RING[-1]],'u2'); print('ring',len(RING[1]),len(RING[-1])); H['age']=B.put('age',crease()[keep]*255,'u1'); H['near']=B.put('near',np.where(sk)[0][j],'u2')
    ZO={}; [ZO.update(np.load(f'zones{i}.npy',allow_pickle=True).item()) for i in range(3)]
    H['kpart']=B.put('kp',K0.part,'u1'); H['kd']=B.put('kd',np.array(K0.d)*127,'i1'); H['kF']=B.put('kF',np.concatenate(K0.F),'u2'); H['kn']=B.put('kn',[ID[i] if i>=0 else 65535 for i in K0.mor],'u2'); H['TV']=[float(TV[0]),.06,len(TV)]; H['NA']=NA
    for n,o in OUT.items():
        sc=max(abs(o['off']).max(),1e-6); uv=o['uv']; H['items'][n]=dict(n=o['n'],r=B.put('r',ID[o['refs']],'u2'),w=B.put('w',np.clip(o['w'],-3.9,3.9)*8000,'i2'),o=B.put('o',o['off']/sc*32000,'i2'),q=sc/32000,s=[[int(ID[s[0]]),int(ID[s[1]]),s[2]] if s else None for s in o['scale']] if o['scale'] else None,uv=B.put('uv',(uv+2)*8000,'u2'),m=B.put('m',o['map'],'u2'),I=B.put('I',o['I'],'u2'),si=B.put('si',o['sk'][0],'u1'),sw=B.put('sw',o['sk'][1],'u1'),h=B.put('h',np.packbits(o['hide'][keep]),'u1'),z=B.put('z',ZO[n],'u1'),tex='c-'+n,nor='n-'+n if o['nor'] else 0,men=int(o['men']))
    from PIL import Image
    def alpha(o,n):
        im=np.asarray(Image.open('../../island-game/h-'+o.get('src',n)+'.webp').convert('RGBA').split()[-1].resize((256,256),Image.BOX)); u=np.mod(o['uv'],1); x=np.clip((u[:,0]*256).astype(int),0,255); y=(u[:,1]*256).astype(int); p,q=im[np.clip(255-y,0,255),x],im[np.clip(y,0,255),x]
        if n in('ponytail01','long01','short02'): print('alpha',n,p.mean().round(),q.mean().round())
        return p
    for n,o in HO.items(): H['hair'][n]=dict(al=B.put('al',alpha(o,n),'u1'),P=B.put('P',o['P']*20000/1.6,'i2'),uv=B.put('uv',(o['uv']+2)*8000,'u2'),m=B.put('m',o['map'],'u2'),I=B.put('I',o['I'],'u2'),tex='h-'+o.get('src',n))
    js=json.dumps(H,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); raw_=len(js).to_bytes(4,'little')+js+bytes(B.b); open('folk.bin','wb').write(raw_); import zlib; json.dump({'b':base64.b64encode(raw_).decode()},open('../../island-game/folk.json','w')); print('size',len(raw_)/1e6,'squeezed',len(zlib.compress(raw_,9))/1e6)
