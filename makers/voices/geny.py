import sherpa_onnx as so,numpy as np,json,sys,subprocess,scipy.signal as ss
V={'girl':(1,.86,1.27),'boy':(3,.84,1.17),'teeng':(4,.95,1.09),'teenb':(6,.92,1.10),'woman':(2,.98,1.02),'man':(6,.96,.99),'gran':(7,.86,.99),'gramp':(9,.86,.96),'fairy':(1,.78,1.5),'elf':(3,.8,1.36)}
YK={'skate':["Whoa! It's slippery!","Look at me skate!","Hold my hand!"],'cocoa':["Hot cocoa! Yummy!","Extra marshmallows, please!","Mmm, so warm and chocolatey."],'plane':["We're going on a plane!","I want the window seat!","Up, up, and away!"],'swiss':["Wow, look at the big mountains!","I hear the cows ringing their bells!","The chocolate here is so good!"],'hawaii':["Aloha! I love the beach here!","Let's catch a wave!","Look, a sea turtle!"],'mexico':["Hola! Let's break the pinata!","I want three tacos, please!","The music makes me want to dance!"],'sled':["Faster! Faster!"]}
YA={'skate':["Careful, the ice is slippery!","You're a wonderful skater!","Let's skate together."],'cocoa':["Who wants hot cocoa?","A warm cup for a cold day.","I put extra marshmallows in yours."],'plane':["Welcome aboard! Please buckle up.","We are ready for takeoff!","We have landed. Have a wonderful trip!"],'swiss':["Welcome to Switzerland!","The mountain air is so fresh.","Try our chocolate. It's the best!"],'hawaii':["Aloha! Welcome to Hawaii!","Here is a flower necklace for you.","The waves are perfect today."],'mexico':["Hola! Welcome to Mexico!","Fresh tacos! Come and get them!","Mi casa es su casa. My house is your house!"],'sled':["Hold on tight!"]}
n=sys.argv[1];sid,sp,pf=V[n]
L=YA if n in('woman','man','gran','gramp') else YK
d='kokoro-en-v0_19/'
t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data'),num_threads=1)))
SR=24000;out=[np.zeros(int(SR*.1),'f4')];pos=.1;M={}
for g,ls in L.items():
  M[g]=[]
  for s in ls:
    a=np.array(t.generate(s,sid=sid,speed=sp).samples,'f4')
    if pf!=1:a=ss.resample_poly(a,100,int(round(100*pf))).astype('f4')
    k=np.where(np.abs(a)>.012)[0];a=a[max(0,k[0]-400):k[-1]+1400]
    f=np.linspace(0,1,240);a[:240]*=f;a[-240:]*=f[::-1]
    a=a*(.13/max(1e-4,np.sqrt(np.mean(a**2))));a=np.tanh(a*1.05)*.95
    M[g].append([round(pos,3),round(len(a)/SR,3),s]);gap=np.zeros(int(SR*.18),'f4');out+=[a,gap];pos+=(len(a)+len(gap))/SR
x=np.concatenate(out);(x*32767).astype('<i2').tofile('y-'+n+'.raw')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar','24000','-ac','1','-i','y-'+n+'.raw','-af','highpass=f=90,treble=g=1.5:f=5000','-b:a','48k','../../island-game/audio/y-%s.mp3'%n])
json.dump(M,open('y-'+n+'.json','w'));print(n,round(pos),'s')
