"""Load MakeHuman's CC0 base mesh, targets, skeleton and weights (data files only)."""
import json, os, numpy as np
D=os.environ.get('MH_DATA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'base'))
def load_obj():
    V=[];F=[];G=[];g=''
    for l in open(f'{D}/3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append([float(x) for x in p[1:4]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.append([int(x.split('/')[0])-1 for x in p[1:]]);G.append(g)
    return np.array(V),F,G
def target(V,name,w=1.0):
    for l in open(f'{D}/targets/{name}.target'):
        if l[0]=='#' or not l.strip(): continue
        p=l.split(); V[int(p[0])]+=w*np.array([float(x) for x in p[1:4]])
def to_blender(V):  # decimetres, Y up, facing +Z  ->  metres, Z up, facing -Y
    return np.stack([V[:,0],-V[:,2],V[:,1]],1)*0.1
def skeleton(V):
    s=json.load(open(f'{D}/rigs/default.mhskel'))
    J={k:V[v].mean(0) for k,v in s['joints'].items()}
    return {b:dict(parent=d['parent'],head=J[d['head']],tail=J[d['tail']]) for b,d in s['bones'].items()}
def weights(): return json.load(open(f'{D}/rigs/default_weights.mhw'))['weights']
