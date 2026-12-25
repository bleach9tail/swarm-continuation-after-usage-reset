import runpy,numpy as np,sys
g=runpy.run_path('bake.py',run_name='x')
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,1000),'white'); dr=ImageDraw.Draw(im)
for bi,ox in ((4,0),(1,750)):
    b=g['BODIES'][bi][2]; K=g['KITS'][bi]; D,G,kd,kg=g['blinkD'](b,K); s=1; o=np.array(g['OP'][s]); M=b.P[o]; E,_,_=g['ball'](b,s)
    c=E.mean(0); sc=600/np.ptp(E[:,0]); f=lambda p:(ox+375+(p[0]-c[0])*sc*.8,500-(p[1]-c[1])*sc*.8)
    for p in E: x,y=f(p); dr.ellipse([x-1,y-1,x+1,y+1],fill='#bbbbff')
    w,h=np.ptp(M[:,0]),np.ptp(M[:,1]); cc=np.array([(M[:,0].min()+M[:,0].max())/2,(M[:,1].min()+M[:,1].max())/2]); a=np.arctan2((M[:,1]-cc[1])/h,(M[:,0]-cc[0])*s/w)
    for i,p in enumerate(M):
        x,y=f(p); q=f(p+D[o[i]]); up=(a[i]>-.12)&(a[i]<np.pi*.97); dr.line([x,y,*q],fill='#dddddd'); dr.ellipse([x-4,y-4,x+4,y+4],fill='red' if up else 'green'); dr.ellipse([q[0]-3,q[1]-3,q[0]+3,q[1]+3],fill='orange' if up else 'black'); dr.text((x+5,y),f'{a[i]:.2f}',fill='black')
    print(bi,len(o),'w',w,'h',h)
im.save('lid.png')
