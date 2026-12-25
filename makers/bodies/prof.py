import sys; from bake import *
b=BODIES[2][2]; hh=hhA(b); lc=b.R[LIPS>.8].mean(0); e=jt(b.R,'eye.L____head'); W0=b.W0(b.S,HW)
q=np.where((RG!=255)&(WH>.9)&(np.abs(b.R[:,0])<.004*hh)&(b.R[:,2]>lc[2]-.3*hh)&(b.R[:,1]>lc[1]-.25*hh)&(b.R[:,1]<e[1]+.3*hh))[0]; q=q[np.argsort(-b.R[q,1])]
print('head h',hh,'eye',(e-lc)/hh)
for i in q: print(i,'raw',((b.R[i]-lc)/hh)[1:].round(3),'smooth',((b.S[i]-lc)/hh)[1:].round(3),'final',b.P[i][1:].round(4),'nose %.2f lips %.2f hw %.2f'%(NOSE[i],LIPS[i],HW[i]))
A=CHILD.P[SCP]-J9[9]; print('scalp',A.min(0),A.max(0))
for h in ('pcap','afro01','short03'): print(h,HO[h]['P'].min(0).round(3),HO[h]['P'].max(0).round(3))
