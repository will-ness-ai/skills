"""python strip.py <loop.webp> [n]  -> <loop>_strip.png: n moments, then last frame beside first (the seam), at phone width"""
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]); n=int(sys.argv[2]) if len(sys.argv)>2 else 8; N=im.n_frames; F=[]
for i in range(N): im.seek(i); F.append(im.convert('RGB'))
w,h=F[0].size; W=390; H=round(W*h/w); g=[F[i*N//n].resize((W,H)) for i in range(n)]+[F[-1].resize((W,H)),F[0].resize((W,H))]; c=(n+3)//2
o=Image.new('RGB',(W*c,H*2),'white'); [o.paste(x,(W*(i%c),H*(i//c))) for i,x in enumerate(g)]; p=sys.argv[1].rsplit('.',1)[0]+'_strip.png'; o.save(p)
A=np.stack([np.asarray(f.resize((160,round(160*h/w)))) for f in F]).astype(float); d=np.abs(np.roll(A,-1,0)-A).mean((1,2,3)); print(f'{p}   {N} frames   seam step {d[-1]:.2f}, biggest step inside the loop {d[:-1].max():.2f}','' if d[-1]<=max(d[:-1].max(),.3)*1.3 else '  THE LOOP JUMPS'); sys.exit(int(d[-1]>max(d[:-1].max(),.3)*1.3))
