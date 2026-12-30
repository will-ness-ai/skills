"""Snap a roughly posed move onto its contacts.   python fit.py <stem> path path ...     e.g.  L.0.pos  body.0.2  head.0.0
Moves the named numbers until every rule holds and nothing is inside anything else, then saves the small corrections in moves/fits.json (solver applies them)."""
import sys,os,json,importlib,copy,numpy as np
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']; stem=sys.argv[1]
import solver as S; FJ=HERE+'/moves/fits.json'; FITS=json.load(open(FJ)) if os.path.exists(FJ) else {}
import lint as L, body as B
BASE=importlib.import_module(stem); ID=BASE.MOVE.id; old=dict(FITS.get(ID,{}))
def fresh(fit):
    S._FITS=dict(FITS); S._FITS[ID]=fit; return importlib.reload(sys.modules[stem]).MOVE
def expand(m,ps):
    out=[]
    for p in ps:
        q=p.split('.'); v=m.ch[q[0]][0 if q[1]=='*' else int(q[1])][1]
        if isinstance(v,dict) and len(q)==3: out+=[f'{p}.{j}' for j in range(3)]
        elif isinstance(v,tuple) and len(q)==2: out+=[f'{p}.{j}' for j in range(len(v))]
        else: out.append(p)
    return out
def unit(p):
    q=p.split('.'); 
    if q[0]=='body': return .01 if int(q[2])<3 else 1.
    if q[0]=='pelvis' or 'pos' in q: return .01
    if q[0] in('L','R','both') and q[2]=='pole': return .15
    if q[0] in('L','R') or q[0].startswith('foot') or q[0]=='feet' or q[0]=='both': return .06
    return 1.
def times(m):
    ts={round(t%m.T,3) for k,tr in m.ch.items() if tr for t,_ in tr}; ts=sorted(ts); ts+=[(a+b)/2 for a,b in zip(ts,ts[1:]+[ts[0]+m.T])]; ts=sorted({round(t%m.T,3) for t in ts})
    while len(ts)>12: ts=ts[::2]
    return ts
def resid(a):
    fit,t=a; m=fresh(fit); D,P,X,d=L.pose(m,t); r=[]; h=L.body_hits(X); al=m.allow or {}
    for a_,b_ in L.PAIR: k=f'{a_} in {b_}'; r.append(max(0,h.get(k,0)-min(.5,al.get(k,.5)) if k not in al else max(0,h.get(k,0)-al[k])))
    for p in B.PARTS: r.append(max(0,-100*X[L.sel(p),2].min()-.5)*1.5)
    for p,w in zip(m.props,L.W.props(m,t)): s=L.W.sdf(X,p,w); r.append(max(0,-100*s.min()-.7)*1.5)
    for c in m.rules:
        t0,t1=(c[3],c[4]) if len(c)>3 else (0,m.T); on=str(c[1])
        r.append(0 if not t0<=t<=t1 else max(0,d[c[0].replace('.','')]-.9*c[2])/8 if on=='bend' else max(0,L.tilt(P,c[0])-.9*c[2])/8 if on=='level' else max(0,L.hollow(X,D)-.9*c[2]) if on=='tucked' else max(0,c[2]+.3-100*L.dist(m,X,c[0],on[6:],t).min()) if on.startswith('clear ') else max(0,100*L.dist(m,X,c[0],c[1],t).min()-.3*min(c[2],2)))
    r+=[max(0,(v-.92*l)/6) for v,l in L.anatomy(D,P,d).values()] if False else [max(0,(L_an.get(k,(0,1))[0]-.94*L_an.get(k,(0,1))[1])/5) for L_an in [L.anatomy(D,P,d)] for k in KEYS]
    r+=[100*d.get(k+s,0) for k in('overreach','legreach') for s in 'LR']; return r
m0=fresh(old); D,P,X,d=L.pose(m0,0); KEYS=[]
for t in np.linspace(0,m0.T,9): D,P,X,d=L.pose(m0,t); KEYS+=[k for k in L.anatomy(D,P,d) if k not in KEYS]
if __name__=='__main__':
    ps=expand(m0,sys.argv[2:]); U=np.array([unit(p) for p in ps]); ts=times(m0); x=np.array([0.]*len(ps)); base={p:old.get(p,0) for p in ps}
    mk=lambda x:{**old,**{p:round(base[p]+float(v*u),4) for p,v,u in zip(ps,x,U)}}
    with Pool(4) as pool:
        def R(xs):
            j=[(mk(x),t) for x in xs for t in ts]; o=pool.map(resid,j,chunksize=max(1,len(ts)//2)); n=len(ts); return [np.concatenate([np.array(o[i*n+k]) for k in range(n)]) for i in range(len(xs))]
        r=R([x])[0]; lam=.3; print('start',round(float((r**2).sum()),2),'params',len(ps),'poses',len(ts))
        for it in range(int(os.environ.get('IT',10))):
            J=np.array(R([x+.5*np.eye(len(x))[i] for i in range(len(x))]))-r; J=J.T/.5; w=.02
            cand=[]
            for l in(lam*.1,lam,lam*10): cand.append(x+np.clip(np.linalg.solve(J.T@J+(l+w)*np.eye(len(x)),-(J.T@r)-w*x),-4,4))
            rs=R(cand); c=[(q**2).sum()+w*(z**2).sum() for q,z in zip(rs,cand)]; i=int(np.argmin(c)); now=(r**2).sum()+w*(x**2).sum()
            if c[i]>now-.02: 
                if lam>200: break
                lam*=12; continue
            x,r=cand[i],rs[i]; lam=max(1e-3,lam*(.1,1,10)[i]); print(it,round(float((r**2).sum()),2)); 
            if (r**2).sum()<.05: break
    FITS[ID]={k:v for k,v in mk(x).items() if abs(v)>1e-4}; json.dump(FITS,open(FJ,'w'),indent=1); print(FITS[ID]); sys.stdout.flush(); os._exit(0)
