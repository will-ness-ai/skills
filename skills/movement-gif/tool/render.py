"""Render one move to frames, then to a looping GIF and WebP.
   python render.py <move file stem> [--fps 12.5] [--px 400] [--out 320] [--spp 8] [--threads 1] [--encode-only]
   A move that fails lint.py is refused. Frames that look the same are rendered once (twins.py)."""
import sys,os,argparse,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves']
from PIL import Image
ap=argparse.ArgumentParser(); ap.add_argument('stem'); ap.add_argument('--fps',type=float,default=12.5); ap.add_argument('--px',type=int,default=400); ap.add_argument('--out',type=int,default=320); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--threads',type=int,default=1); ap.add_argument('--part',default='0/1',help='k/n: render every n-th frame starting at k, no encoding'); ap.add_argument('--encode-only',action='store_true'); ap.add_argument('--force',action='store_true',help='render even when lint finds a problem'); a=ap.parse_args()
m=importlib.import_module(a.stem).MOVE; n=round(m.T*a.fps); fd=f'{HERE}/build/frames/{a.stem}'; os.makedirs(fd,exist_ok=True); od=f'{HERE}/out'; os.makedirs(od,exist_ok=True)
import twins; rep=twins.twins(m,n,a.px); need=sorted(set(rep))
if not a.encode_only:
    import lint
    if lint.lint(m,.25) and not a.force: sys.exit(f'{a.stem}: fix these first, or use --force')
    import bpy, solver as S, rig as R, stage
    bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); stage.stage(a.px,a.spp,threads=a.threads); rig=bpy.data.objects['rig']; stage.props(m.props)
    k_,n_=map(int,a.part.split('/'))
    for i in need[k_::n_]:
        p=f'{fd}/{i:03d}.png'
        if os.path.exists(p): continue
        R.apply(rig,*S.solve(m,m.T*i/n)); stage.move_props(m.props,m.T*i/n,m.T); im=stage.shot(m.view,f'{fd}/_tmp{k_}.png'); im.save(p+'.tmp','PNG'); os.replace(p+'.tmp',p)
if a.part!='0/1': sys.exit()
for i,j in enumerate(rep):
    if i!=j: p=f'{fd}/{i:03d}.png'; os.path.exists(p) and os.remove(p); os.link(f'{fd}/{j:03d}.png',p)
fr=[Image.open(f'{fd}/{i:03d}.png').convert('RGB').resize((a.out,a.out),Image.LANCZOS) for i in range(n)]; ms=round(1000/a.fps)
fr[0].save(f'{od}/{a.stem}.webp',save_all=True,append_images=fr[1:],duration=ms,loop=0,quality=90,method=4)
k=[fr[i].resize((160,160)) for i in range(0,n,max(1,n//12))]; s=Image.new('RGB',(160*len(k),160)); [s.paste(x,(160*i,0)) for i,x in enumerate(k)]; pal=s.quantize(200,method=Image.MEDIANCUT)   # one palette for the whole loop: no flicker
g=[x.quantize(palette=pal,dither=Image.NONE) for x in fr]; g[0].save(f'{od}/{a.stem}.gif',save_all=True,append_images=g[1:],duration=ms,loop=0,optimize=False,disposal=1)
fr[0].save(f'{od}/{a.stem}.jpg',quality=88)
print(a.stem,n,'frames',{e:os.path.getsize(f'{od}/{a.stem}.{e}')//1024 for e in('webp','gif','jpg')},'KB')
