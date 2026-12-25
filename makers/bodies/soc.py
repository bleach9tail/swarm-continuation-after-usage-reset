import runpy,numpy as np
g=runpy.run_path('bake.py',run_name='x'); A=g['_A']; RG=g['RG']; HW=g['HW']
o=np.array(g['OP'][1]); os=set(o.tolist()); print('margin links',[int(sum(int(n) in os for n in A.indices[A.indptr[i]:A.indptr[i+1]])) for i in o])
b=g['CHILD']; c=b.P[o].mean(0); start=[int(np.argmin(np.linalg.norm(b.P-(c+[0,.12,.05]),axis=1)+(RG==255)*9))]; got=set(start); go=start[:]
while go:
    x=go.pop()
    for y in A.indices[A.indptr[x]:A.indptr[x+1]]:
        y=int(y)
        if y not in got and y not in os and RG[y]!=255 and HW[y]>.5: got.add(y); go.append(y)
rest=[i for i in np.where((RG!=255)&(HW>.5))[0] if i not in got and i not in os]; print(len(got),len(rest)); r=b.P[rest]; print(r.min(0),r.max(0),c); 
for k in range(3): print(k,[round(float(v),3) for v in np.quantile(r[:,k],[0,.25,.5,.75,1])])
