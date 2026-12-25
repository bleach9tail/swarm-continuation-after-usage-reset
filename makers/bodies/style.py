from body import *
from scipy.sparse import coo_matrix, diags
WH=weights(['head','jaw','eye','lev','ocul','orb','oris','ris','spec','temp','tongue']); WN=weights(['neck'])
FV=BA['faceVerts'].reshape(-1,4).astype(int); FU=BA['faceUVs'].reshape(-1,4).astype(int); RG=BA['regions']; NV=len(P0)
_e=np.concatenate([FV[:,[0,1]],FV[:,[1,2]],FV[:,[2,3]],FV[:,[3,0]]]); _k=(RG[_e]!=255).all(1); _e=_e[_k]
_A=coo_matrix((np.ones(len(_e)*2),(np.r_[_e[:,0],_e[:,1]],np.r_[_e[:,1],_e[:,0]])),(NV,NV)).tocsr(); _A.data[:]=1; _D=np.asarray(_A.sum(1)).ravel(); LAP=diags(1/np.maximum(_D,1))@_A
def tmask(names,hi=.6):
    m=np.zeros(NV)
    for n in names:
        i,d=target(n); m[i]=np.maximum(m[i],np.linalg.norm(d,axis=1))
    return np.clip(m/(m.max()*hi),0,1)
LIPS=tmask(['mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'],.45)
LIDS=tmask(['expression/units/caucasian/eye-left-closure','expression/units/caucasian/eye-right-closure'],.5)
NOSE=tmask(['nose/nose-volume-incr'],.6); EAR=tmask(['ears/l-ear-scale-incr','ears/r-ear-scale-incr'],.4)
MOUTH=tmask(['expression/units/caucasian/mouth-corner-puller','expression/units/caucasian/mouth-open'],.7)
def G(q): return np.exp(-q*q)
def headmix(g,age,race,o):
    """whole body for this age, with the head softened toward a child's head"""
    V=human(g,age,race,o.get('extra',{})); C=human(g,7,race,o.get('extra',{})); c=o.get('young',.55)*(0 if age<=10 else ss(10,20,age))
    if c:
        a=jt(V,'head____head'); b=jt(C,'head____head'); ha=V[WH>.9][:,1].max()-a[1]; hb=C[WH>.9][:,1].max()-b[1]; Q=(C-b)*ha/hb+a; w=(WH*c)[:,None]; V=V*(1-w)+Q*w
    return V
def smooth(V,o):
    keep=np.clip(np.maximum.reduce([LIPS*o.get('klip',.97),NOSE*o.get('knose',.8),MOUTH*.9,LIDS*o.get('klid',.97),EAR*.75]),0,1); w=(ss(.55,.95,WH)*(1-keep)*(RG!=255))[:,None]*o.get('soft',.55); Q=V.copy()
    for _ in range(o.get('it',14)): Q=Q+(LAP@Q-Q)*w
    return Q
HW=WH.copy()
for _ in range(10): HW=.4*HW+.6*(LAP@HW)
HW=np.where(RG==255,WH,HW); HW=ss(.1,.93,HW)
def stylize(V,age,o={}):
    head=jt(V,'head____head'); e=jt(V,'eye.L____head'); hh=V[WH>.9][:,1].max()-head[1]; g=o.get
    nose=V[NOSE>.3].mean(0); nose[0]=0; lip=V[LIPS>.8].mean(0); lip[0]=0; k=g('head',1.35); ek=g('eye',.75)
    def warp(Q,hw):
        Q=Q.copy(); h0=head[1]; D=np.zeros_like(Q); z=ss(head[2]-.05*hh,head[2]+.38*hh,Q[:,2])
        for s in (1,-1):
            c=np.array([e[0]*s,e[1]+.02*hh,0]); d=Q-c; q=np.hypot(d[:,0]/(.25*hh),d[:,1]/(.23*hh)); f=G(q)*z
            D[:,0]+=d[:,0]*ek*f*g('ew',.92)+s*g('eapart',.03)*hh*f; D[:,1]+=d[:,1]*ek*f*g('eh',1.15)+g('edown',-.03)*hh*f; D[:,2]+=g('ez',.0)*hh*f
            c=np.array([.34*hh*s,lip[1]+.09*hh,head[2]+.36*hh]); d=Q-c; f=G(np.linalg.norm(d/np.array([.3,.26,.4]),axis=1)/hh); D[:,0]+=s*g('cheek',.05)*hh*f; D[:,2]+=g('cheek',.05)*.6*hh*f
        d=Q-nose; f=G(np.linalg.norm(d/np.array([.15,.17,.3]),axis=1)/hh); D+=d*np.array([-.3,-.3,-.3])*f[:,None]*g('nose',1); D[:,2]-=g('nin',.05)*hh*f; D[:,1]+=g('nup',.015)*hh*f
        # the bridge between the eyes sinks in, as on a young face
        d=Q-np.array([0,e[1]-.02*hh,head[2]+.6*hh]); f=G(np.linalg.norm(d/np.array([.11,.17,.3]),axis=1)/hh); D[:,2]-=g('bridge',.05)*hh*f
        d=Q-lip; f=G(np.linalg.norm(d/np.array([.28,.15,.4]),axis=1)/hh); D+=d*np.array([g('mw',-.08),g('mh',.05),0])*f[:,None]; D[:,1]+=g('mup',.02)*hh*f
        f=ss(lip[1]+.02*hh,lip[1]-.34*hh,Q[:,1])*ss(head[2]-.2*hh,head[2]+.35*hh,Q[:,2]); D[:,1]+=.085*g('chin',1)*hh*f; D[:,0]-=Q[:,0]*.2*g('chin',1)*f; D[:,2]-=.02*hh*g('chin',1)*f
        Q+=D*hw[:,None]
        Q[:,0]*=1+(k*g('wide',1.04)-1)*hw; Q[:,1]+=(Q[:,1]-(h0-.38*hh))*(k-1)*hw; Q[:,2]+=(Q[:,2]-head[2])*(k*g('deep',.98)-1)*hw; return Q
    return warp
