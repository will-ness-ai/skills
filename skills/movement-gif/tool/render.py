"""Render the frames of one move that aren't there yet, into build/frames/<name>/.   python render.py <name> [--px 640] [--spp 8] [--threads 1] [--part k/n]
   A move that fails lint.py is refused. Frames that look the same are rendered once (twins.py). encode.py makes the loop from them."""
import sys,os,argparse,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
ap=argparse.ArgumentParser(); ap.add_argument('stem'); ap.add_argument('--px',type=int,default=640); ap.add_argument('--spp',type=int,default=8); ap.add_argument('--threads',type=int,default=1); ap.add_argument('--part',default='0/1',help='k/n: every n-th frame starting at k'); ap.add_argument('--force',action='store_true',help='render even when lint finds a problem'); a=ap.parse_args()
import twins, lint
m=importlib.import_module(a.stem).MOVE; n=round(m.T*twins.FPS); fd=f'{HERE}/build/frames/{a.stem}'; os.makedirs(fd,exist_ok=True); need=sorted(set(twins.twins(m,n,a.px)))
if lint.lint(m,.25) and not a.force: sys.exit(f'{a.stem}: fix these first, or use --force')
import bpy, solver as S, rig as R, stage
bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); stage.stage(a.px,a.spp,threads=a.threads); rig=bpy.data.objects['rig']; stage.props(m.props)
k_,n_=map(int,a.part.split('/'))
for i in need[k_::n_]:
    p=f'{fd}/{i:03d}.png'
    if os.path.exists(p): continue
    R.apply(rig,*S.solve(m,m.T*i/n)); stage.move_props(m.props,m.T*i/n,m.T); im=stage.shot(m.view,f'{fd}/_tmp{k_}.png'); im.save(p+'.tmp','PNG'); os.replace(p+'.tmp',p)
