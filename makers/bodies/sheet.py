import sys; from proto import *
O=dict(eye=.8,ew=.85,eh=1.1,nose=.35,nin=.0,bridge=.05,mw=-.12,mup=.0,edown=-.05,knose=.95,chin=.9,cheek=.045,head=1.4,extra=SM)
k=sys.argv[1]; import glob,os
if k=='hair':
    H=sorted(os.path.basename(f)[5:-5] for f in glob.glob(A+'proxies/hair_*.pack')); print(list(enumerate(H)))
    P=[person(9,1,C,h,'outfit_female_casualsuit01','shoes_shoes02','#8a5a34','#f3c3a0',O) for h in H]
else:
    lo,hi=int(sys.argv[2]),int(sys.argv[3])
    H=sorted(os.path.basename(f)[:-5] for f in glob.glob(A+'proxies/outfit_*.pack'))[lo:hi]; print(list(enumerate(H)))
    P=[person(28,0 if re.search(r'_male|man|dinner|bowtie',h) else 1,C,'short01','outfit_female_casualsuit01' if 0 else h,'shoes_shoes0%d'%(i%6+1),'#8a5a34','#f3c3a0',O) for i,h in enumerate(H)]
json.dump(P,open(k+(sys.argv[2] if len(sys.argv)>2 else '')+'.json','w'))
