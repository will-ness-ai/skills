"""python strip.py <name> [n]  -> build/strip_<name>.png: n moments of the finished loop, then the last frame beside the first (the seam), at phone width"""
import sys,os,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); im=Image.open(f'{HERE}/out/{sys.argv[1]}.webp'); n=int(sys.argv[2]) if len(sys.argv)>2 else 8; N=im.n_frames; F=[]
for i in range(N): im.seek(i); F.append(im.convert('RGB'))
w,h=F[0].size; W=390; H=round(W*h/w); g=[F[i*N//n].resize((W,H)) for i in range(n)]+[F[-1].resize((W,H)),F[0].resize((W,H))]; c=(n+3)//2
o=Image.new('RGB',(W*c,H*2),'white'); [o.paste(x,(W*(i%c),H*(i//c))) for i,x in enumerate(g)]; p=f'build/strip_{sys.argv[1]}.png'; o.save(f'{HERE}/{p}')
A=np.stack([np.asarray(f.resize((160,round(160*h/w)))) for f in F]).astype(float); d=np.abs(np.roll(A,-1,0)-A).mean((1,2,3)); jump=d[-1]>max(d[:-1].max(),.3)*1.3
print(f'{p}   seam step {d[-1]:.2f}, biggest step inside the loop {d[:-1].max():.2f}'+('  THE LOOP JUMPS' if jump else '')); sys.exit(int(jump))
