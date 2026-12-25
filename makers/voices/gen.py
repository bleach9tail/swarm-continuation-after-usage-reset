import sherpa_onnx as so,numpy as np,json,sys,subprocess,scipy.signal as ss
# name: speaker id, speaking speed, pitch factor (raises pitch and formants together, so it sounds smaller)
V={'girl':(1,.86,1.27),'boy':(3,.84,1.17),'teeng':(4,.95,1.09),'teenb':(6,.92,1.10),'woman':(2,.98,1.02),'man':(6,.96,.99),'gran':(7,.86,.99),'gramp':(9,.86,.96),'baby':(4,.72,1.52)}
n=sys.argv[1];sid,sp,pf=V[n]
d='kokoro-en-v0_19/'
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data'),num_threads=1)))
L=json.load(open('lines.json'))
if n=='baby': L={'hi':["Bah bah!","Goo goo!"],'laugh':["Hee hee hee hee!","Ha ha ha!"],'yum':["Num num num!","Yummy!"],'chat':["Bah bah bah boo!","Ma ma ma!","Da da da!","Ooh, ooh!"],'sad':["Waah.","Uh oh!"],'wow':["Ooooh!","Wheee!"],'sleepy':["Mmm, nigh nigh."],'hug':["Aww, goo."]}
SR=24000;out=[];pos=.1;M={};out.append(np.zeros(int(SR*.1),'f4'))
for g,ls in L.items():
  M[g]=[]
  for s in ls:
    a=np.array(t.generate(s,sid=sid,speed=sp).samples,'f4')
    if pf!=1:a=ss.resample_poly(a,100,int(round(100*pf))).astype('f4')
    k=np.where(np.abs(a)>.012)[0];a=a[max(0,k[0]-400):k[-1]+1400]
    f=np.linspace(0,1,240);a[:240]*=f;a[-240:]*=f[::-1]
    a=a*(.13/max(1e-4,np.sqrt(np.mean(a**2))));a=np.tanh(a*1.05)*.95
    M[g].append([round(pos,3),round(len(a)/SR,3),s]);gap=np.zeros(int(SR*.18),'f4');out+=[a,gap];pos+=(len(a)+len(gap))/SR
x=np.concatenate(out);(x*32767).astype('<i2').tofile(n+'.raw')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar','24000','-ac','1','-i',n+'.raw','-af','highpass=f=90,treble=g=1.5:f=5000','-b:a','48k','../../island-game/audio/v-%s.mp3'%n])
json.dump(M,open(n+'.json','w'));print(n,round(pos),'s')
