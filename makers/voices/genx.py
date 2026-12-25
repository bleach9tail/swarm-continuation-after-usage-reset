import sherpa_onnx as so,numpy as np,json,sys,subprocess,scipy.signal as ss
V={'girl':(1,.86,1.27),'boy':(3,.84,1.17),'teeng':(4,.95,1.09),'teenb':(6,.92,1.10),'woman':(2,.98,1.02),'man':(6,.96,.99),'gran':(7,.86,.99),'gramp':(9,.86,.96),'fairy':(1,.78,1.5),'elf':(3,.8,1.36)}
M1={'magic':["Look! A fairy!","Magic is everywhere!","I saw a tiny dragon!","The fairies live at the end of the road."],'fly':["I'm flying!","Whee! Look at me up here!"]}
T={'teach':["Good morning, class!","Eyes up here, please.","Who knows the answer?","Today we will learn something new.","Raise your hand if you know."],
'l_sums':["It's math time! Can you count with me?"],'l_spell':["Let's spell some words!"],'l_paint':["Grab a brush. It's art time!"],'l_song':["Listen, then play it back to me."],'l_mix':["Goggles on! It's science time!"],'l_hoops':["Let's shoot some hoops!"],'l_next':["What comes next? Think about it."],'l_moves':["Follow my moves. One, two, three!"],
'praise':["You did great! I'm so proud of you.","A gold star for you!","Good try! You learn something every day."],'grad':["Congratulations! You did it!"]}
K={'pupil':["I love school!","Can I sit with you?","What did you get for lunch?","Art is my favorite class.","Yay! Recess!","I finished my homework!","Do you like my uniform?"],'grad':["We did it! Hooray!"]}
F={'hi':["Hello! I'm a fairy!","Oh! You can see me!","Welcome to the fairy glade!"],'chat':["I made this dress from a flower petal.","Fairies sleep inside tulips.","I ride a butterfly to work.","When I sneeze, glitter comes out. Achoo!"],'wish':["Make a wish!","Sparkle, sparkle, here it comes!","Your wish is coming true!"],'laugh':["Hee hee hee!","That tickles!"],'nodust':["Oh dear, I need more stardust for that."],'bye':["Bye bye! Fly safe!"],'dance':["Let's dance in the moonlight!"],'gift':["This is for you!"],'wow':["Oh, how magical!"]}
E={'hi':["Hello there, my friend!","Hi! I'm an elf!","Welcome to the forest!"],'chat':["I fixed forty toys today.","I can talk to squirrels.","My ears can hear a cookie crumble.","I live inside a tree. It's very cozy."],'laugh':["Ha ha ha! Good one!","Hee hee! My ears are wiggling!"],'nodust':["Bring me five stardust, and I'll make you something."],'bye':["Goodbye! Watch out for the mushrooms!"],'dance':["Elves love to dance! Hop, hop, hop!"],'gift':["I made this just for you!","Ta da! A magic present!"],'wow':["Oh my! Look at that!"],'wish':["Wishes are fairy work. I make toys!"]}
n=sys.argv[1];sid,sp,pf=V[n]
L={'fairy':F,'elf':E}.get(n) or {**M1,**(T if n in('woman','man','gran','gramp') else K)}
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
x=np.concatenate(out);(x*32767).astype('<i2').tofile('x-'+n+'.raw')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar','24000','-ac','1','-i','x-'+n+'.raw','-af','highpass=f=90,treble=g=1.5:f=5000','-b:a','48k','../../island-game/audio/x-%s.mp3'%n])
json.dump(M,open('x-'+n+'.json','w'));print(n,round(pos),'s')
