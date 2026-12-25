# makes the cloth pictures: grey where the game adds color, the real color where it should stay
from bake import *
from PIL import Image, ImageDraw, ImageFilter
D='../../island-game/'; TX='../src/A/textures/'
def hexc(c): return tuple(int(x) for x in c)
ZN={'shirtjeans':lambda i,c,y,n:2 if y[1]<1.52 else 1,'field':lambda i,c,y,n:2 if c[0]>c[2]+0 and c[0]>c[1]+8 else 1,'overalls':lambda i,c,y,n:2 if c.min()>230 else 1 if (n>70 and c[2]>150) or c[2]>c[0]+22 else 0,'suit':lambda i,c,y,n:1 if c.max()<60 and n>200 else 0,
 'dbsuit':lambda i,c,y,n:0 if c.min()>190 or n<60 else 2 if c[0]>c[2]+12 else 1,'dbsuitm':lambda i,c,y,n:0 if c.min()>150 or n<60 else 1,'dinner':lambda i,c,y,n:1 if c.min()>200 and n>250 and i!=68 else 0,'robe':lambda i,c,y,n:2 if c[0]>222 else 1,
 'ruffledress':lambda i,c,y,n:1 if y[1]-y[0]>.3 else 2,'tierdress':lambda i,c,y,n:1 if (c[0]>c[1]+20) else 0,'partydress':lambda i,c,y,n:1 if c[0]>100 else 0}
rng=np.random.default_rng(3); ZONE={}
def weave(S): # a fine jersey knit
    y,x=np.mgrid[0:S,0:S]; return .93+.018*np.sin(x*2*np.pi/4)*np.sin(y*2*np.pi/3)+.02*rng.normal(size=(S,S))
def bake_item(n,o,S=1024):
    I=o['I']; N=len(o['uv']); g=coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(N,N)); k,l=connected_components(g,False); b=ADM if o['men'] else ADF; P=(b.PR[o['refs']]*o['w'][...,None]).sum(1)[o['map']]
    f=TX+o['tex']; org=Image.open(f).convert('RGBA' if f.endswith('png') else 'RGB').resize((S,S),Image.LANCZOS); al=np.asarray(org)[:,:,3] if org.mode=='RGBA' else None; org=np.asarray(org.convert('RGB')).astype(float)/255; dy=next((f.rsplit('.',1)[0]+'_dye'+e for e in('.png','.jpg') if os.path.exists(f.rsplit('.',1)[0]+'_dye'+e)),''); dye=np.asarray(Image.open(dy).convert('L').resize((S,S),Image.LANCZOS)).astype(float)/255 if os.path.exists(dy) else None
    u=o['uv'].copy(); px=np.stack([u[:,0]*S,(1-u[:,1])*S],1); out=org.copy() if dye is None else np.repeat(dye[:,:,None],3,2); z=np.zeros(N,np.uint8); tiled=(u.min()<-.02 or u.max()>1.02)
    for i in range(k):
        q=l==i; t=I[q[I[:,0]]]; c=org[np.clip(((1-u[q,1]%1)*(S-1)).astype(int),0,S-1),np.clip((u[q,0]%1*(S-1)).astype(int),0,S-1)].mean(0)*255; zi=ZN[n](i,c,(P[q][:,1].min(),P[q][:,1].max()),q.sum()) if n in ZN else (1 if dye is not None else 0); z[q]=zi
        if dye is None or tiled: 
            if tiled and zi==0: out=org.copy()
            continue
        m=Image.new('L',(S,S),0); d=ImageDraw.Draw(m); [d.polygon([tuple(px[j]) for j in tr],fill=255) for tr in t.tolist()]; m=np.asarray(m.filter(ImageFilter.MaxFilter(9)))>0
        if zi==0: out[m]=org[m]
        else:
            v=dye[m]
            if n in('tee','longtee','mtee') : out[m]=weave(S)[m][:,None]
            else: s=.9/np.quantile(v,.6); out[m]=np.clip(v*s,0,1)[:,None]
    if tiled: print('  repeats',n,u.min(0).round(2),u.max(0).round(2))
    im=(np.clip(out,0,1)*255).astype(np.uint8); cutout=al is not None and al.min()<200 and np.percentile(al,2)<200
    if cutout: # lace: check that the see-through part is really on the cloth
        a=al[np.clip(((1-u[:,1]%1)*(S-1)).astype(int),0,S-1),np.clip((u[:,0]%1*(S-1)).astype(int),0,S-1)]; cutout=(a<128).mean()>.02
    Image.fromarray(np.dstack([im,al]) if cutout else im).save(D+f'c-{n}.webp',quality=84,method=6)
    if o['nor']: Image.open(TX+o['nor']).convert('RGB').resize((512,512),Image.LANCZOS).save(D+f'n-{n}.webp',quality=86,method=6)
    print(n,'zones',np.bincount(z).tolist(),os.path.getsize(D+f'c-{n}.webp')//1000,'KB','lace' if cutout else '',o['nor'] or ''); return z
if __name__=='__main__':
    import sys
    W=sys.argv[1]
    for n,o in (list(OUT.items())[int(W)::3] if W!='hair' else []): ZONE[n]=bake_item(n,o,1024 if n not in('sneak','loafer','brogue','fedora') else 512)
    if W!='hair': np.save(f'zones{W}.npy',ZONE,allow_pickle=True)
    for h in HAIR if W=='hair' else []:
        f=TX+HO[h]['tex']; dy=f.rsplit('.',1)[0]+'_dye.png'; 
        im=Image.open(dy if os.path.exists(dy) else f).convert('RGBA'); a=np.asarray(im).astype(float); w=a[:,:,3]>120; q=np.quantile(a[:,:,:3].max(2)[w],.8); a[:,:,:3]=np.clip(a[:,:,:3].mean(2,keepdims=True)*(235/q),0,255)
        # carry the hair color past the edges so they never look white
        im=Image.fromarray(a.astype(np.uint8)); bg=Image.fromarray(a[:,:,:3].astype(np.uint8)); mk=im.split()[3].point(lambda v:255 if v>100 else 0); B=Image.new('RGB',im.size,(150,150,150)); 
        for r in (24,8,3): x=Image.composite(bg,Image.new('RGB',im.size,(0,0,0)),mk).filter(ImageFilter.GaussianBlur(r)); m=np.asarray(mk.filter(ImageFilter.GaussianBlur(r))).astype(float)/255; X=np.asarray(x).astype(float)/np.maximum(m,.02)[:,:,None]; B=Image.fromarray(np.where((m>.04)[:,:,None],np.clip(X,0,255),np.asarray(B)).astype(np.uint8))
        B=Image.composite(bg,B,mk); B.putalpha(im.split()[3]); S=1024 if im.size[0]>=1024 else 512; B=B.resize((S,S),Image.LANCZOS); B.save(D+f'h-{h}.webp',quality=80,method=6,exact=True); print('hair',h,im.size,os.path.getsize(D+f'h-{h}.webp')//1000,'KB')
