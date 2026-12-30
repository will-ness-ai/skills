"""See a move in a second, before rendering: python preview.py <stem> [n poses] [px] [views az:el,az:el]   -> build/pre_<stem>.png
Rows = the move's own camera, then two others.  Red = inside something else, orange = stretched skin."""
import sys,os,importlib,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
import solver as S, body as B, place as W
from PIL import Image,ImageDraw
rng=np.random.default_rng(1); A0=np.linalg.norm(np.cross(B.V[B.T[:,1]]-B.V[B.T[:,0]],B.V[B.T[:,2]]-B.V[B.T[:,0]]),axis=1)/2
FI=rng.choice(len(B.T),150000,p=A0/A0.sum()); r=rng.random((150000,2)); k=r.sum(1)>1; r[k]=1-r[k]; BC=np.stack([1-r.sum(1),r[:,0],r[:,1]],1)
def surf(p,w):
    """points and normals all over a prop that sits at w"""
    at,R,L=w; g=np.random.default_rng(2); k=p['kind']
    if k=='box':
        s=np.array(p['size']); n=int(np.clip(2*(s[0]*s[1]+s[1]*s[2]+s[0]*s[2])*60000,3000,260000)); a=np.array([s[1]*s[2],s[0]*s[2],s[0]*s[1]]); ax=g.choice(3,n,p=a/a.sum()); X=(g.random((n,3))-.5)*s; sg=np.where(g.random(n)<.5,-1,1); N=np.zeros((n,3)); N[np.arange(n),ax]=sg; X[np.arange(n),ax]=sg*s[ax]/2
    elif k=='ball': N=g.normal(size=(12000,3)); N/=np.linalg.norm(N,axis=1,keepdims=True); X=N*p['radius']
    else:
        r=p['radius']; n=int(np.clip(6.3*r*(L+r)*90000,3000,60000)); th=g.random(n)*6.283; x=(g.random(n)-.5)*L; c=np.stack([np.cos(th),np.sin(th)],1); X=np.column_stack([x,r*c]); N=np.column_stack([0*x,c]); e=g.random(n)<r/(L+r)      # e: the ends
        if p.get('round'): u=g.normal(size=(e.sum(),3)); u/=np.linalg.norm(u,axis=1,keepdims=True); N[e]=u; X[e]=u*r+np.column_stack([np.sign(u[:,0])*L/2,0*u[:,1:]])
        else: sg=np.sign(x[e]); X[e]=np.column_stack([sg*L/2,r*np.sqrt(g.random(e.sum()))[:,None]*c[e]]); N[e]=np.column_stack([sg,0*c[e]])
    return X@R.T+at,N@R.T
LT=S.unit([-.35,-.55,.8])
def shad(im,Q,v,rt,up,d,px):
    q=Q[::3].copy(); q[:,:2]+=q[:,2:]*.25; q[:,2]=0; q=q-np.array(v['target']); sc=7.5/(7.5-q@d); x=(((q@rt)*sc/v['height']+.5)*px).astype(int); y=((.5-(q@up)*sc/v['height'])*px).astype(int)
    for a in(0,1):
        for b in(0,1): g=(x+a>=0)&(x+a<px)&(y+b>=0)&(y+b<px); im[y[g]+b,x[g]+a]=(205,199,186)
def view(X,m,t,v,px,red=None):
    f=B.T[FI]; Q=(X[f]*BC[...,None]).sum(1); N=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,2]]-X[f[:,0]]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); C=B.COL[B.TM[FI]].copy()
    if red is not None: C[red[FI]]=(235,30,30)
    Qs=[Q];Ns=[N];Cs=[C]
    for p,w in zip(m.props,W.props(m,t)):
        a,b=surf(p,w); h=p.get('color','#b98d5e').lstrip('#'); Qs.append(a);Ns.append(b);Cs.append(np.tile([int(h[i:i+2],16) for i in(0,2,4)],(len(a),1)).astype(float))
    Q,N,C=map(np.concatenate,(Qs,Ns,Cs)); a,e=np.radians(v.get('az',0)),np.radians(v.get('el',4)); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); rt=np.array([np.cos(a),np.sin(a),0]); up=np.cross(d,rt)*1.; up=up if up[2]>=0 else -up
    q=Q-np.array(v['target']); D=7.5; z=D-q@d; sc=D/z; x=((q@rt)*sc/v['height']+.5)*px; y=(.5-(q@up)*sc/v['height'])*px; ok=(N@d)>-.02
    sh=.55+.45*np.clip(N@LT,0,1); im=np.tile(np.array([236,231,220.]),(px,px,1)); shad(im,Q,v,rt,up,d,px); o=np.argsort(-z); o=o[ok[o]]
    for dx in(0,.7):
        for dy in(0,.7):
            xi,yi=(x[o]+dx).astype(int),(y[o]+dy).astype(int); g_=(xi>=0)&(xi<px)&(yi>=0)&(yi<px)
            if dx==dy==0: Z=np.full((px,px),1e9)
            ii=o[g_]; flat=yi[g_]*px+xi[g_]; zz=Z.ravel(); 
            last=np.full(px*px,-1); last[flat]=ii; hit=np.where(last>=0)[0]; nz=z[last[hit]]; better=nz<zz[hit]-(0 if dx==dy==0 else .0)
            hit=hit[better]; zz[hit]=nz[better]; im.reshape(-1,3)[hit]=C[last[hit]]*sh[last[hit],None]; Z=zz.reshape(px,px)
    if red is not None and red.any():
        w=np.where(red[FI])[0]; xi,yi=x[w].astype(int),y[w].astype(int); g_=(xi>=0)&(xi<px)&(yi>=0)&(yi<px); im[yi[g_],xi[g_]]=(235,30,30)
    return Image.fromarray(im.clip(0,255).astype('uint8'))
def badfaces(m,X,t):
    import lint as L
    r=(B.e(X)/np.maximum(B.EL0,.004)>2.3).any(1)&(B.TM!=0); inside=np.zeros(len(X),bool); inside|=X[:,2]<-.012
    for p,w in zip(m.props,W.props(m,t)): inside|=W.sdf(X,p,w)<-.012
    trees={}
    for a,b in L.PAIR:
        va=L.sel(a); T,bo=L.STR[b]; lo,hi=X[T].min((0,1)),X[T].max((0,1)); va=va[((X[va]>lo)&(X[va]<hi)).all(1)]
        if not len(va): continue
        if b not in trees: trees[b]=L.BVHTree.FromPolygons(X.tolist(),T.tolist())
        for i in va[::2]:
            q,n,k,r_=trees[b].find_nearest(X[i])
            if not bo[k] and (X[i]-np.array(q))@np.array(n)<0 and .012<r_<.12: inside[i]=True
    return inside[B.T].any(1),r
def sheet(m,n=8,px=230,extra=((75,6),(-60,12)),ts=None):
    ts=ts or [m.T*i/n for i in range(n)]; vs=[{k:x for k,x in m.view.items() if k!='lens'}]+[dict(m.view,az=m.view.get('az',0)+a,el=e) for a,e in extra]; [v.pop('lens',0) for v in vs]
    o=Image.new('RGB',(px*len(ts),px*len(vs))); dr=ImageDraw.Draw(o)
    for i,t in enumerate(ts):
        D,P=S.solve(m,t); X=B.skin(D,P); red,_=badfaces(m,X,t)
        for j,v in enumerate(vs): o.paste(view(X,m,t,v,px,red),(px*i,px*j))
        dr.text((px*i+5,4),f'{t:.1f}s',fill=(90,90,90))
    return o
if __name__=='__main__':
    m=importlib.import_module(sys.argv[1]).MOVE; n=int(sys.argv[2]) if len(sys.argv)>2 else 8; px=int(sys.argv[3]) if len(sys.argv)>3 else 230
    ex=[tuple(map(float,x.split(':'))) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else ((75,6),(-60,12)); sheet(m,n,px,ex).save(f'{HERE}/build/pre_{sys.argv[1]}.png'); sys.stdout.flush(); os._exit(0)
