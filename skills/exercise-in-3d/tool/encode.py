"""Make the loop from the rendered frames: fill in the repeated ones, crop tight around everything the figure does, fade the edge into the stage colour.
   python encode.py <name>   -> out/<name>.webp at full size, and out/<name>.gif, 480 px on its long side, with the sources in its comment"""
import sys,os,importlib,numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']; import twins
s=sys.argv[1]; m=importlib.import_module(s).MOVE; fd=f'{HERE}/build/frames/{s}'; od=f'{HERE}/out'; os.makedirs(od,exist_ok=True); n=round(m.T*twins.FPS); BG=np.array((236,231,220),float)
one=next((f for f in sorted(os.listdir(fd)) if f.endswith('.png') and f[0]!='_'),None) if os.path.isdir(fd) else None
if not one: sys.exit('no frames yet: run make.sh')
rep=twins.twins(m,n,Image.open(f'{fd}/{one}').size[0]); miss=[i for i in set(rep) if not os.path.exists(f'{fd}/{i:03d}.png')]
if miss: sys.exit(f'{len(miss)} frames are missing: run make.sh again')
A=np.stack([np.asarray(Image.open(f'{fd}/{i:03d}.png').convert('RGB')) for i in rep]).astype('int16'); w=A.shape[1]
# solid = far from the background, or brighter than it (white shoes)
u=((np.abs(A-BG).max(3)>55)|(A.min(3)>226)&(A[...,2]>228)).any(0); u&=np.lib.stride_tricks.sliding_window_view(np.pad(u,1),(3,3)).sum((2,3))>=6
ys,xs=np.where(u.any(1))[0],np.where(u.any(0))[0]; g=round(w*.04); x0,x1=max(0,xs[0]-g),min(w,xs[-1]+g); y0,y1=max(0,ys[0]-g),min(w,ys[-1]+g)
if x1-x0<(y1-y0)*.62: c=(x0+x1)//2; h=(y1-y0)*.31; x0,x1=max(0,int(c-h)),min(w,int(c+h))
x0,x1,y0,y1=[v//2*2 for v in(x0,x1,y0,y1)]; C=A[:,y0:y1,x0:x1].astype(float); H,W=C.shape[1:3]
r=lambda k:np.clip(np.minimum(np.arange(k),np.arange(k)[::-1])/(g*.9),0,1); e=lambda t:t*t*(3-2*t); a=np.minimum.outer(e(r(H)),e(r(W)))[...,None]
near=np.abs(C-BG).max(3,keepdims=True)>55; C=np.where(near,C,BG+(C-BG)*a).clip(0,255).round().astype('uint8'); ms=round(1000/twins.FPS)
im=[Image.fromarray(x) for x in C]; im[0].save(f'{od}/{s}.webp',save_all=True,append_images=im[1:],duration=ms,loop=0,quality=84,method=4)
z=min(1,480/max(W,H)); sm=[x.resize((round(W*z),round(H*z)),Image.LANCZOS) for x in im]; k=sm[::max(1,n//12)]; p=Image.new('RGB',(sm[0].width*len(k),sm[0].height)); [p.paste(x,(x.width*i,0)) for i,x in enumerate(k)]
pal=p.quantize(200,method=Image.MEDIANCUT); q=[x.quantize(palette=pal,dither=Image.NONE) for x in sm]          # one palette for the whole loop: no flicker
src='; '.join(f"{x['by']} {x['url']}" for x in (m.card or {}).get('sources',[])); note=f'{m.title}.'+(f' Posed from: {src}' if src else '')
q[0].save(f'{od}/{s}.gif',save_all=True,append_images=q[1:],duration=ms,loop=0,optimize=False,disposal=1,comment=note.encode())
print(f"{m.title}: {m.T:g} s, "+', '.join(f'out/{s}.{x} {i.width}x{i.height} {os.path.getsize(f"{od}/{s}.{x}")/1e6:.1f} MB' for x,i in(('gif',sm[0]),('webp',im[0]))))
