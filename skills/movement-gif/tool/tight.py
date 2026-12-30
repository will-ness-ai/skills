"""tight crop with a soft threshold so white shoes and pale shadows stay in"""
import sys,glob,os,numpy as np
from PIL import Image
src,out,stem,name=sys.argv[1:5]; BG=np.array((236,231,220),float)
fs=sorted(f for f in glob.glob(f'{src}/{stem}/*.png') if '_tmp' not in f); nums=[int(os.path.basename(f)[:3]) for f in fs]; assert nums==list(range(len(nums))) and nums, 'frames are missing: run render.py <file> --px <same px> --encode-only first, it fills in the repeated ones'
A=np.stack([np.asarray(Image.open(f).convert('RGB')) for f in fs]).astype('int16'); n=A.shape[1]
# solid = far from background, or brighter than it (shoes)
d=np.abs(A-BG).max(3); u=((d>55)|(A.min(3)>226)&(A[...,2]>228)).any(0); u[:, :]&=(np.lib.stride_tricks.sliding_window_view(np.pad(u,1),(3,3)).sum((2,3))>=6)
ys,xs=np.where(u.any(1))[0],np.where(u.any(0))[0]; m=round(n*.04); x0,x1=max(0,xs[0]-m),min(n,xs[-1]+m); y0,y1=max(0,ys[0]-m-int(n*float(os.environ.get("TOP","0")))),min(n,ys[-1]+m)
w,h=x1-x0,y1-y0
if w<h*.62: c=(x0+x1)//2; x0,x1=max(0,int(c-h*.31)),min(n,int(c+h*.31))
x0,x1,y0,y1=[v//2*2 for v in(x0,x1,y0,y1)]; C=A[:,y0:y1,x0:x1].astype(float); H,W=C.shape[1:3]; f=m*.9
r=lambda k:np.clip(np.minimum(np.arange(k),np.arange(k)[::-1])/f,0,1); s=lambda t:t*t*(3-2*t); a=np.minimum.outer(s(r(H)),s(r(W)))[...,None]
near=np.abs(C-BG).max(3,keepdims=True)>55; C=np.where(near,C,BG+(C-BG)*a).clip(0,255).round().astype('uint8')
pad=os.environ.get('PAD'); top=ys[0]-y0; p=int(pad)//2*2 if pad else (max(0,round(56/390*W-top))//2*2 if H>1.2*W else 0)   # empty stage above a tall picture, so the phone player's buttons don't cover a raised hand; PAD=px sets it by hand
if p: C=np.concatenate([np.broadcast_to(BG.astype('uint8'),(len(C),p,W,3)),C],1); H+=p
im=[Image.fromarray(x) for x in C]; os.makedirs(out,exist_ok=True); im[0].save(f'{out}/{name}.webp',save_all=True,append_images=im[1:],duration=80,loop=0,quality=84,method=4); im[len(im)//4].save(f'{out}/{name}.jpg',quality=88); print(name,len(fs),(W,H),os.path.getsize(f'{out}/{name}.webp')//1024,'KB')
