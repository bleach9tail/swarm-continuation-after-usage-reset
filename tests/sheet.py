import sys
from PIL import Image
o,c,*n=sys.argv[1:]; c=int(c); im=[Image.open(f'V-{i}.png').convert('RGB') for i in n]; w,h=im[0].size; r=(len(im)+c-1)//c; O=Image.new('RGB',(w*c,h*r))
for i,m in enumerate(im): O.paste(m,((i%c)*w,(i//c)*h))
k=min(1,2000/O.size[0]); O=O.resize((int(O.size[0]*k),int(O.size[1]*k))); O.save(o)
