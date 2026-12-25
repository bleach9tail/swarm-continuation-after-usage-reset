import re
import sys; from style import *
def person(age,g,race,hair,outfit,shoes,hairc,skin,o={},eye='#5a3420',lip='#c9626a',brow='002'):
    V=headmix(g,age,race,o); H=V if not o.get('soft',.55) else smooth(V,o); W=stylize(V,age,o); out=[]; vis=np.ones(NV,bool); parts=[]
    for n in (outfit,shoes):
        m,Q=fit(n,V); vis[m['a']['deleteVerts']]=False; parts.append((n,m,Q))
    ok=(vis[FV].any(1))&((RG[FV]!=255).all(1)); F=np.concatenate([FV[ok][:,[0,1,2]],FV[ok][:,[0,2,3]]]); U=np.concatenate([FU[ok][:,[0,1,2]],FU[ok][:,[0,2,3]]])
    def hx(c): return (np.array([int(c[i:i+2],16) for i in (1,3,5)])/255)**2.2
    def emit(name,Q,F,U,uv,col=None,hw=None,**k):
        P=W(Q,np.ones(len(Q)) if hw is None else hw); d=dict(name=name,pos=np.round(P,4)[F].ravel().tolist(),uv=np.round(uv.reshape(-1,2),4)[U].ravel().tolist(),key=F.ravel().tolist(),**k)
        if col is not None: d['col']=np.round(col[F],3).ravel().tolist()
        out.append(d)
    sk=hx(skin); C=np.tile(sk,(NV,1)); P=W(V,HW); e=jt(V,'eye.L____head'); hh=V[WH>.9][:,1].max()-jt(V,'head____head')[1]; lipc=V[LIPS>.8].mean(0)
    for s in (1,-1):
        c=np.array([s*.42*hh,lipc[1]+.2*hh,e[2]-.02*hh]); f=.5*G(np.linalg.norm((V-c)/np.array([.17,.13,.4]),axis=1)/hh); C=C*(1-f[:,None])+hx('#ff6f61')*f[:,None]*(.35+.65*sk.mean()/.6)+0*C
    nz=V[NOSE>.9].mean(0); f=.18*G(np.linalg.norm((V-nz)/np.array([.1,.1,.2]),axis=1)/hh)[:,None]; C=C*(1-f)+hx('#ff8a78')*(.25+.75*sk.mean()/.6)*f
    l=(ss(.35,.8,LIPS)*o.get('lip',.75))[:,None]; C=C*(1-l)+hx(lip)*l
    lr=(ss(.80,.97,LIDS)*.85*(V[:,1]>e[1]+.0*hh))[:,None]; C=C*(1-lr)+hx('#2a1712')*lr
    emit('body',H,F,U,BA['uvs'],col=C,rough=.5,hw=HW)
    for n,m,Q in parts: F,U=tris(m['a']); mt=m['material']; emit(n,Q,F,U,m['a']['uvs'],tex=mt['diffuse'],nor=mt.get('normal'),rough=.85,hw=refw(m['a'],HW))
    m,Q=fit('eyes_low-poly',V); F,U=tris(m['a']); uv=np.zeros((len(Q),2))
    for s in (1,-1):
        c=jt(V,'eye.%s____head'%('L' if s>0 else 'R')); w=Q[:,0]*s>0; d=Q[w]-c; d/=np.linalg.norm(d,axis=1)[:,None]; th=np.arccos(np.clip(d[:,2],-1,1)); r=np.hypot(d[:,0],d[:,1])+1e-9; uv[w]=np.stack([.5+d[:,0]/r*th/np.pi*.98,.5+d[:,1]/r*th/np.pi*.98],1)
    emit('eyes',Q,F,F,uv,eye=eye,rough=.06)
    m,Q=fit('eyelashes_eyelashes0'+str(o.get('lash',1)),V); F,U=tris(m['a']); emit('lash',Q,F,U,m['a']['uvs'],tex=f"eyelashes_eyelashes0{o.get('lash',1)}.png",mask=.3,rough=.9)
    m,Q=fit('eyebrows_eyebrow'+brow,H); F,U=tris(m['a']); emit('brow',Q+[0,o.get('bup',.05)*hh,.0],F,U,m['a']['uvs'],tex='eyebrows_eyebrow'+brow+'.png',mask=.3,rough=.9,color=hairc)
    m,Q=fit('teeth_teeth_base',V); F,U=tris(m['a']); emit('teeth',Q,F,U,m['a']['uvs'],tex='teeth_teeth_base.png',rough=.4)
    m,Q=fit('hair_'+hair,V); F,U=tris(m['a']); emit('hair',Q,F,U,m['a']['uvs'],tex=m['material']['diffuse'].replace('.png','_dye.png'),mask=.35,rough=.5,color=hairc,hair=1)
    E=W(e[None],np.ones(1))[0]; return dict(parts=out,y0=float(P[(RG!=255)][:,1].min()),eye=E.tolist(),top=float(P[(WH>.9)][:,1].max()))
C={'caucasian':1}; AF={'african':1}; AS={'asian':1}; X='expression/units/caucasian/'
T=TM['targets']
def both(n,w): return {n.replace('/l-','/%s-'%s):w for s in 'lr'}
SM={X+'mouth-corner-puller':.45,'mouth/mouth-scale-horiz-decr':.9,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.4,'mouth/mouth-cupidsbow-incr':.5,'nose/nose-scale-horiz-decr':.5,'nose/nose-base-up':.6,'nose/nose-point-up':.7,
 **both('eyes/l-eye-height2-incr',1),**both('eyes/l-eye-height1-incr',.6),**both('eyes/l-eye-height3-incr',.8),**both('eyes/l-eye-corner2-up',.4),**both('eyes/l-eye-scale-incr',.7)}
SM={k:v for k,v in SM.items() if k in T or print('missing',k)}
def six(o={}):
    o={**dict(extra=SM),**o}
    return [person(8,1,C,'long01','outfit_female_casualsuit01','shoes_shoes02','#7a4a2a','#f3c3a0',o),
        person(8,0,AF,'afro01','outfit_male_casualsuit02','shoes_shoes06','#2a1c16','#7a4a30',o,lip='#8a4a44'),
        person(15,1,AS,'elvs_double_mh_braid','outfit_female_casualsuit02','shoes_shoes02','#241812','#eab58c',o),
        person(32,1,AF,'ponytail01','outfit_female_elegantsuit01','shoes_shoes02','#2a1c16','#94603f',o,lip='#a2504e'),
        person(34,0,C,'short02','outfit_male_casualsuit06','shoes_shoes06','#5a3420','#eebb95',o,lip='#c98070'),
        person(68,1,C,'rehmanpolanski_hair_bun_brown','outfit_toigo_halter_dress_midi','shoes_shoes02','#e8e4e0','#efc4a6',o)]
if __name__=='__main__':
    json.dump(six(eval(sys.argv[1]) if len(sys.argv)>1 else {}),open('p.json','w'))
