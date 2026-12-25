import numpy as np
from bake import *
R=ADF.R; hh=hhA(ADF); lc=R[LIPS>.8].mean(0); box=(RG!=255)&(HW>.95)&(np.abs(R[:,0])<.12*hh)&(R[:,1]>lc[1]+.05*hh)&(R[:,1]<lc[1]+.4*hh)&(R[:,2]>lc[2]-.45*hh)
T3=FT[box[FT].any(1)]; A,B,C=R[T3[:,0]],R[T3[:,1]],R[T3[:,2]]; N=np.zeros_like(R); fn=np.cross(R[FT[:,1]]-R[FT[:,0]],R[FT[:,2]]-R[FT[:,0]]); [np.add.at(N,FT[:,k],fn) for k in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
cav=[]
for v in np.where(box)[0]:
    o=R[v]+N[v]*1e-4*hh; d=N[v]; e1=B-A; e2=C-A; p=np.cross(d,e2); det=(e1*p).sum(1); ok=np.abs(det)>1e-14; inv=np.where(ok,1/np.where(ok,det,1),0); t=o-A; u=(t*p).sum(1)*inv; q=np.cross(t,e1); w=(q@d)*inv; r=(e2*q).sum(1)*inv; h=ok&(u>=0)&(w>=0)&(u+w<=1)&(r>1e-3*hh)&(r<.09*hh)&~(T3==v).any(1)
    if h.any(): cav.append(v)
cav=np.array(cav); print(box.sum(),len(cav)); 
adj=[(a,b) for f in FT for a,b in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))]; S=set(cav.tolist())
import collections; G2=collections.defaultdict(set); [ (G2[a].add(b),G2[b].add(a)) for a,b in adj]
seen=set(); comps=[]
for v in cav:
    if v in seen: continue
    st=[v]; c=[]; seen.add(v)
    while st:
        x=st.pop(); c.append(x)
        for y in G2[x]:
            if y in S and y not in seen: seen.add(y); st.append(y)
    comps.append(c)
P=ADF.P
for c in comps:
    if len(c)<4: continue
    c=np.array(c); rim={y for x in c for y in G2[x]}-S; rim=np.array(sorted(rim)); print(len(c),'cav',P[c].min(0).round(3),P[c].max(0).round(3),'rim',len(rim),P[rim].min(0).round(3),P[rim].max(0).round(3))
