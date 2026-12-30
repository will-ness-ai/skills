"""The faults people spotted by eye, measured. lint.py runs these on every move.
  weight   the body would fall over: its centre of mass is outside what it stands, lies or leans on        float   nothing touches anything
  hover    a part hangs 1.2 to 4 cm over the floor for most of the loop: it reads as a mistake             hidden  a hand, foot or face the card wants seen is behind something
  small    the figure or its movement is too small to follow on a phone                                    hand    a stiff flat hand in the air, or a wrist cranked back"""
import numpy as np, solver as S, body as B
MASS=dict(head=.07,neck=.01,torso=.36,pelvis=.14); [MASS.update({f'{k}.{s}':v}) for s in 'LR' for k,v in dict(uparm=.027,forearm=.016,hand=.006,thigh=.10,shin=.043,foot=.014).items()]
def cam(v):
    a,e=np.radians(v.get('az',0)),np.radians(v.get('el',4)); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); rt=np.array([np.cos(a),np.sin(a),0]); return d,rt,np.cross(d,rt)
def project(Q,v,px=1.):
    """picture coordinates (x right, y down, 0..px) and depth"""
    d,rt,up=cam(v); q=Q-np.array(v['target']); z=7.5-q@d; s=7.5/z/v['height']; return ((q@rt)*s+.5)*px,(.5-(q@up)*s)*px,z
def hull(p):
    p=sorted(set(map(tuple,np.round(p,3)))); 
    if len(p)<3: return np.array(p)
    def half(p):
        h=[]
        for q in p:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(q[0]-h[-2][0])<=0: h.pop()
            h.append(q)
        return h[:-1]
    return np.array(half(p)+half(p[::-1]))
def outside_hull(c,h):
    """metres from point c to polygon h, 0 inside"""
    if len(h)<3: return np.min(np.linalg.norm(h-c,axis=1))
    a,b=h,np.roll(h,-1,0); e=b-a; cr=e[:,0]*(c[1]-a[:,1])-e[:,1]*(c[0]-a[:,0])
    if (cr>=0).all(): return 0.
    u=np.clip(((c-a)*e).sum(1)/np.maximum((e*e).sum(1),1e-12),0,1); return np.linalg.norm(a+e*u[:,None]-c,axis=1).min()
def weight(m,X,t):
    """(cm the centre of mass lies outside its support, cm from the nearest surface)"""
    import place as W
    com=sum(MASS[p]*X[B.PART==i].mean(0) for p,i in B.PI.items())/sum(MASS.values()); d=X[:,2].copy()
    for p,w in zip(m.props,W.props(m,t)): d=d if W.follows(p) else np.minimum(d,W.sdf(X,p,w))
    s=X[d<.02]
    if not len(s): return 99.,100*d.min()
    if s[:,2].max()>com[2]+.35 and s[:,2].min()>.3: return 0.,100*d.min()        # hanging
    return 100*outside_hull(com[:2],hull(s[:,:2])),100*d.min()
def hover(m,X,t):
    """cm from each part to the nearest surface under it"""
    import place as W
    d=X[:,2].copy()
    for p,w in zip(m.props,W.props(m,t)): d=d if W.follows(p) else np.minimum(d,W.sdf(X,p,w))
    return {p:100*d[B.PART==i].min() for p,i in B.PI.items()}
def seen(m,X,t,parts,px=170):
    """share of each part's outline that isn't hidden behind the body, a prop or the picture's edge"""
    import preview as V, place as W
    f=B.T[V.FI]; Q=(X[f]*V.BC[...,None]).sum(1); lab=B.TP[V.FI]; x,y,z=project(Q,m.view,px); qs=[(x,y,z,lab)]
    for p,w in zip(m.props,W.props(m,t)):
        a,_=V.surf(p,w); x1,y1,z1=project(a,m.view,px); qs.append((x1,y1,z1,np.full(len(a),-1)))
    x,y,z,l=map(np.concatenate,zip(*qs)); g=(x>=0)&(x<px)&(y>=0)&(y<px); k=(y.clip(0,px-1).astype(int)*px+x.clip(0,px-1).astype(int)); o=np.argsort(-z); o=o[g[o]]; top=np.full(px*px,-2); zb=np.full(px*px,9e9); top[k[o]]=l[o]; zb[k[o]]=z[o]; r={}
    for p in parts:
        w=l==B.PI[p]; own=np.unique((np.floor(y[w])*10000+np.floor(x[w])).astype(int)); n=len(own); vis=len(np.unique(k[w&g&(z<zb[k]+.03)])); r[p]=vis/max(n,1)
    return r
def size(m,XS):
    """(share of the picture the body fills, longest side; biggest travel of any point across the picture; both as a share of its width)"""
    P=[project(X[::7],m.view)[:2] for X in XS]; x=np.stack([p[0] for p in P]); y=np.stack([p[1] for p in P]); c=lambda v:v.clip(0,1); return max(np.ptp(c(x)),np.ptp(c(y))),float(np.hypot(np.ptp(c(x),0),np.ptp(c(y),0)).max())
