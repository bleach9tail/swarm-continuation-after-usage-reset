from bake import *
from PIL import Image
for n in ['shirtjeans','field','overalls','suit','dbsuit','dinner','robe','ruffledress','tierdress','partydress','blouse','tee','longtee','mtee','shirt','denimshorts']:
    o=OUT[n]; I=o['I']; N=len(o['uv']); g=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(N,N)); k,l=connected_components(g,False); b=ADM if o['men'] else ADF
    P=(b.PR[o['refs']]*o['w'][...,None]).sum(1)[o['map']]; im=np.asarray(Image.open('../src/A/textures/'+o['tex']).convert('RGB').resize((256,256))); r=[]
    for i in np.argsort(-np.bincount(l))[:26]:
        q=l==i; u=o['uv'][q]; c=im[np.clip(((1-u[:,1]%1)*255).astype(int),0,255),np.clip((u[:,0]%1*255).astype(int),0,255)].mean(0).astype(int); r.append(f"{i}:{q.sum()} y{P[q][:,1].min():.2f}-{P[q][:,1].max():.2f} #{c[0]:02x}{c[1]:02x}{c[2]:02x}")
    print(n,k,' | '.join(r))
