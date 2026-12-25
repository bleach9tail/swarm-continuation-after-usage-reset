import re
import gzip,struct,json,numpy as np
A='../src/A/'
def pack(f):
    d=open(A+f,'rb').read()
    if d[:2]==b'\x1f\x8b': d=gzip.decompress(d)
    n=struct.unpack('<I',d[4:8])[0]; h=json.loads(d[8:8+n].rstrip(b' \0')); o=8+n; o+=(-o)%4
    T={'Uint32Array':'<u4','Float32Array':'<f4','Uint8Array':'u1','Uint16Array':'<u2','Int16Array':'<i2'}; r={}
    for a in h['arrays']:
        r[a['name']]=np.frombuffer(d,T[a['type']],a['length'],o+a['offset'])
    return h['meta'],r
BM,BA=pack('base.pack'); P0=BA['positions'].reshape(-1,3).astype(float); TM,TA=pack('targets.pack')
_i=TA['idx'].astype(int); _d=np.stack([(TA[c+'lo'].astype(int)|(TA[c+'hi'].astype(int)<<8)).astype(np.uint16).view(np.int16) for c in 'xyz'],1).astype(float)
def target(n):
    o,l,s=TM['targets'][n]; return np.cumsum(_i[o:o+l]),np.cumsum(_d[o:o+l],0)*s
def add(V,n,w):
    if w: i,d=target(n); V[i]+=d*w
def fit(name,V):
    m,a=pack('proxies/'+name+'.pack'); r=a['refs'].reshape(-1,3).astype(int); w=a['weights'].reshape(-1,3); o=a['offsets'].reshape(-1,3).astype(float)
    if m.get('scale'):
        sc=np.array([abs(V[s[0]][k]-V[s[1]][k])/s[2] if s else 1 for k,s in enumerate(m['scale'])]); o=o*sc
    m['a']=a; return m,(V[r]*w[...,None]).sum(1)+o
def tris(a):
    F=[];U=[];o=0; s=a.get('faceSizes'); fv=a['faceVerts'];fu=a['faceUVs']
    if s is None: s=np.full(len(fv)//4,4)
    for n in s.tolist():
        for k in range(1,n-1):
            F.append((fv[o],fv[o+k],fv[o+k+1]));U.append((fu[o],fu[o+k],fu[o+k+1]))
        o+=n
    return np.array(F,int),np.array(U,int)

def refw(a,W):
    r=a['refs'].reshape(-1,3).astype(int); w=np.abs(a['weights'].reshape(-1,3)); w=w/np.maximum(w.sum(1,keepdims=True),1e-6); return np.clip((W[r]*w).sum(1),0,1)
