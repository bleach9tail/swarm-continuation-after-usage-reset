import mido,subprocess,random,os
from concurrent.futures import ThreadPoolExecutor
T=480
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def ch(c):
  r=N[c[0]]+(c[1:2]=='#')-(c[1:2]=='b');q=c[1:].lstrip('#b');i={'':[0,4,7],'m':[0,3,7],'7':[0,4,7,10],'M7':[0,4,7,11],'m7':[0,3,7,10],'6':[0,4,7,9]}[q];return r,i
class Song:
  def __init__(s,bpm,beats=4):s.bpm=bpm;s.b=beats;s.ev=[];s.ins=[];s.end=0;s.r=random.Random(4)
  def prog(s,c,p,vol=100,pan=64,rev=60):s.ins.append((c,p,vol,pan,rev))
  def n(s,c,t,d,p,v):
    j=s.r.uniform(0,.018);s.ev.append((t+j,1,c,p,max(1,min(127,int(v+s.r.uniform(-6,6))))));s.ev.append((t+j+d*.95,0,c,p,0))
  def save(s,f,bars):
    m=mido.MidiFile(ticks_per_beat=T);k=mido.MidiTrack();m.tracks.append(k);k.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(s.bpm)))
    for c,p,v,pan,rev in s.ins:
      k.append(mido.Message('program_change',channel=c,program=p))
      for a,b in((7,v),(10,pan),(91,rev)):k.append(mido.Message('control_change',channel=c,control=a,value=b))
    last=0
    for t,on,c,p,v in sorted(s.ev,key=lambda e:(e[0],e[1])):
      x=int(t*T);k.append(mido.Message('note_on' if on else 'note_off',channel=c,note=p,velocity=v,time=max(0,x-last)));last=max(last,x)
    m.save(f+'.mid');L=bars*s.b*60/s.bpm
    subprocess.run(['fluidsynth','-ni','-q','-g','.6','-r','44100','-F',f+'.wav','gu.sf2',f+'.mid'],check=True)
    # wrap the ringing tail onto the start so the loop has no seam
    import numpy as np,scipy.io.wavfile as w
    r,a=w.read(f+'.wav');a=a.astype('f4');n=int(L*r);body=a[:n].copy()
    if len(body)<n:body=np.vstack([body,np.zeros((n-len(body),2),'f4')])
    tail=a[n:n+int(3*r)];body[:len(tail)]+=tail;body*=.72*32767/np.abs(body).max();w.write(f+'.wav',r,body.astype('int16'))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-c:a','libmp3lame','-b:a','112k',os.path.dirname(os.path.abspath(__file__))+'/../../island-game/audio/m-%s.mp3'%f]);print(f,round(L,2))
SC=[0,2,4,5,7,9,11]
deg=lambda d,key=0,o=5:key+12*(o+(d//7))+SC[d%7]
def mel(s,c,t0,phr,key,o,v,oct2=None):
  t=t0
  for d,l in phr:
    if d is not None:
      p=deg(d,key,o);s.n(c,t,l,p,v)
      if oct2:s.n(oct2,t,l,p+12,v*.6)
    t+=l
  return t
x=None
def day():
  s=Song(108);[s.prog(*a) for a in((0,24,92,44,50),(1,12,80,86,60),(2,9,62,64,80),(3,32,100,64,20),(4,78,72,64,80),(5,48,42,64,90),(9,0,82,64,40))]
  A='C G Am F C G F G'.split();Bp='F G Em Am F G C C7'.split();P=A+A+Bp+A
  h=[[(4,1),(4,.5),(5,.5),(4,1),(2,1)],[(1,1),(1,.5),(2,.5),(1,2)],[(0,1),(0,.5),(1,.5),(2,1),(4,1)],[(5,1.5),(4,.5),(2,2)],[(4,1),(4,.5),(5,.5),(7,1),(4,1)],[(6,1),(5,.5),(4,.5),(1,2)],[(3,.5),(4,.5),(5,1),(4,1),(2,1)],[(1,2),(x,2)]]
  b=[[(5,1.5),(7,.5),(5,1),(3,1)],[(4,1.5),(6,.5),(4,2)],[(2,.5),(4,.5),(6,1),(4,1),(2,1)],[(0,1),(2,1),(5,2)],[(5,1.5),(7,.5),(8,1),(7,1)],[(6,1),(4,1),(8,2)],[(7,3),(x,1)],[(x,4)]]
  M=h+h+b+h
  for i,c in enumerate(P):
    t=i*4;r,q=ch(c);v=[60+(r+k)%12+(0 if (r+k)%12>=0 else 0) for k in q]
    for k,a in((0,70),(1,54),(1.5,60),(2.5,58),(3,64),(3.5,50)):
      for j,p in enumerate(sorted(v)):s.n(0,t+k+j*.018,.45,p,a)
    for k,p in((0,r),(1.5,r+7),(2,r),(3,r+7 if i%2 else r+4 if q[1]==4 else r+3)):s.n(3,t+k,.8,36+p%12+(12 if p%12<4 else 0),92)
    mel(s,4 if i//8!=1 else 1,t,M[i],0,5 if i//8!=1 else 5,86,2 if i//8 in(1,3) else None)
    if i>=8:
      for k in range(8):s.n(1,t+k*.5,.4,sorted(v)[[0,2,1,2,0,2,1,2][k]%len(v)]+12,42)
    if i>=16:
      for p in v:s.n(5,t,4,p,52)
    for k in range(8):s.n(9,t+k*.5,.2,70,46 if k%2 else 62)
    for k,p,a in((0,36,82),(1,37,60),(2,36,74),(2.5,36,50),(3,37,64)):s.n(9,t+k,.2,p,a)
    if i%8==7:[s.n(9,t+3+k*.25,.2,75 if k%2 else 76,70) for k in range(4)]
  s.save('day',32)
def night():
  s=Song(74);[s.prog(*a) for a in((0,10,86,64,100),(1,46,70,40,90),(2,89,56,64,90),(3,32,70,64,50),(4,73,54,80,100))]
  P='CM7 Am7 FM7 G CM7 Em7 FM7 G Am7 Em7 FM7 C Dm7 G CM7 CM7'.replace('Em7','Em7').split()
  M=[[(4,2),(2,1),(4,1)],[(7,3),(x,1)],[(5,2),(4,1),(2,1)],[(1,3),(x,1)],[(4,2),(7,1),(8,1)],[(9,2),(6,2)],[(7,1),(5,1),(4,1),(2,1)],[(1,4)],[(9,2),(7,2)],[(8,1),(6,1),(4,2)],[(5,1),(7,1),(9,2)],[(7,4)],[(3,1),(5,1),(8,2)],[(6,1),(4,1),(1,2)],[(0,4)],[(x,4)]]
  for i,c in enumerate(P):
    t=i*4;r,q=ch(c);v=sorted(60+(r+k)%12 for k in q)
    mel(s,0,t,M[i],0,5,74)
    if i>=8:mel(s,4,t,M[i],0,5,46)
    for p in v:s.n(2,t,4,p,46)
    a=v+[v[0]+12];
    for k in range(8):s.n(1,t+k*.5,1.2,a[[0,1,2,3,2,1,2,1][k]%len(a)]-0,48)
    s.n(3,t,3.6,36+r%12,60)
  s.save('night',16)
def home():
  s=Song(96);[s.prog(*a) for a in((0,4,84,54,60),(1,11,82,78,70),(2,32,96,64,20),(3,25,60,34,50),(9,40,74,64,40))]
  P='FM7 Em7 Dm7 CM7 FM7 Em7 Dm7 G7 FM7 G7 Em7 Am7 Dm7 G7 CM7 C6'.split();P=P+P
  M=[[(x,.5),(4,.5),(5,.5),(7,1),(5,.5),(4,1)],[(2,1.5),(4,.5),(6,2)],[(x,.5),(3,.5),(4,.5),(5,1),(4,.5),(3,1)],[(2,3),(x,1)],[(x,.5),(4,.5),(5,.5),(7,1),(8,.5),(9,1)],[(8,1.5),(6,.5),(4,2)],[(5,1),(3,1),(1,1),(3,1)],[(4,3),(x,1)],[(7,1.5),(5,.5),(4,1),(5,1)],[(6,1.5),(4,.5),(1,2)],[(4,1),(6,1),(8,1),(6,1)],[(7,2),(4,2)],[(5,.5),(4,.5),(3,1),(5,1),(7,1)],[(6,1),(5,1),(4,1),(1,1)],[(2,3),(x,1)],[(x,4)]]
  for i,c in enumerate(P):
    t=i*4;r,q=ch(c);v=sorted(55+(r+k-55)%12 for k in q)
    for k,d,a in((0,1.3,62),(1.5,.4,48),(2.5,1.2,58)):
      for p in v:s.n(0,t+k,d,p,a)
    for k,p,a in((0,r,84),(1.5,r,60),(2,r+7,76),(3.5,r+(11 if q[1]==4 else 10),58)):s.n(2,t+k,.7,36+p%12,a)
    mel(s,1,t,M[i%16],0,5,72)
    if i>15:
      for k in range(4):s.n(3,t+k+.5,.3,v[k%len(v)]+12,50)
    for k in range(8):s.n(9,t+k*.5+(0.08 if k%2 else 0),.2,42,34 if k%2 else 46)
    for k,p,a in((0,36,70),(1,38,46),(2.5,36,58),(3,38,48)):s.n(9,t+k,.2,p,a)
  s.save('home',32)
def shop():
  s=Song(126);[s.prog(*a) for a in((0,24,86,46,50),(1,73,80,74,70),(2,32,98,64,20),(3,13,70,90,60),(4,4,56,34,60),(9,0,76,64,30))]
  P='CM7 CM7 Dm7 G7 CM7 Am7 Dm7 G7 FM7 FM7 Em7 A7 Dm7 G7 C6 C6'.split();P=P+P
  M=[[(4,1.5),(2,.5),(4,1),(6,1)],[(7,2.5),(6,.5),(4,1)],[(5,1.5),(3,.5),(5,1),(7,1)],[(8,3),(x,1)],[(9,1.5),(7,.5),(4,1),(2,1)],[(5,2),(4,1),(2,1)],[(3,.5),(4,.5),(5,1),(3,1),(1,1)],[(4,3),(x,1)],[(9,1.5),(7,.5),(5,2)],[(4,1),(5,1),(7,1),(9,1)],[(8,1.5),(6,.5),(4,2)],[(9,2),(8,1),(7,1)],[(8,1.5),(7,.5),(5,1),(3,1)],[(6,1),(5,1),(4,1),(1,1)],[(0,3),(x,1)],[(x,4)]]
  for i,c in enumerate(P):
    t=i*4;r,q=ch(c);v=sorted(57+(r+k-57)%12 for k in q)
    for k in(0,1,1.5,2.5,3.5):
      for p in v:s.n(0,t+k,.4,p,58)
    for k,p in((0,r),(1.5,r+7),(2,r+7),(3.5,r)):s.n(2,t+k,.8,36+p%12,84)
    mel(s,1 if i<16 else 3,t,M[i%16],0,5,78)
    if i>=16:
      for p in v:s.n(4,t,3.5,p,44)
    for k in range(16):s.n(9,t+k*.25,.1,70,54 if k%4==0 else 30)
    for k,p,a in((0,36,66),(1.5,36,50),(2,36,62),(3.5,36,50),(0,37,46),(1.5,37,52),(3,37,50)):s.n(9,t+k,.2,p,a)
  s.save('shop',32)
def party():
  s=Song(122);[s.prog(*a) for a in((0,81,54,44,50),(1,62,72,80,60),(2,38,100,64,10),(3,16,60,40,40),(4,12,84,64,60),(9,24,100,64,30))]
  P='Am F C G Am F C G F G Am C F G C C'.split();P=P+P
  M=[[(5,.5),(5,.5),(7,.5),(5,1),(4,.5),(2,1)],[(3,.5),(3,.5),(5,.5),(3,1),(2,.5),(0,1)],[(2,.5),(2,.5),(4,.5),(7,1),(4,.5),(2,1)],[(1,1.5),(2,.5),(1,2)],[(5,.5),(5,.5),(7,.5),(5,1),(4,.5),(2,1)],[(3,.5),(5,.5),(7,.5),(9,1),(8,.5),(7,1)],[(9,.5),(7,.5),(4,.5),(7,1.5),(x,1)],[(8,1),(8,.5),(7,.5),(6,2)],[(9,1),(9,.5),(8,.5),(7,1),(5,1)],[(8,1),(8,.5),(7,.5),(6,1),(4,1)],[(7,.5),(8,.5),(9,1),(7,1),(5,1)],[(4,2),(2,2)],[(3,.5),(5,.5),(7,1),(5,1),(7,1)],[(6,.5),(8,.5),(6,1),(4,1),(6,1)],[(7,3),(x,1)],[(x,4)]]
  for i,c in enumerate(P):
    t=i*4;r,q=ch(c);v=sorted(60+(r+k)%12 for k in q)
    for k in range(4):
      s.n(2,t+k,.3,33+(r-9)%12,96);s.n(2,t+k+.5,.3,45+(r-9)%12,80)
      for p in v:s.n(3,t+k+.5,.3,p,64)
      s.n(9,t+k,.2,36,104);s.n(9,t+k+.5,.2,46,54);s.n(9,t+k+.25,.1,42,40);s.n(9,t+k+.75,.1,42,40)
    s.n(9,t+1,.2,39,86);s.n(9,t+3,.2,39,86)
    mel(s,4,t,M[i%16],0,5,92,0 if i>15 else None)
    if i%4==3:
      for k in(0,.75,1.5):
        for p in v:s.n(1,t+k,.4,p+12,78)
  s.save('party',32)
with ThreadPoolExecutor(1) as e:[f.result() for f in [e.submit(q) for q in(day,night,home,shop,party)]]
