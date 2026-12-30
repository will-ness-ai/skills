"""Check a move before rendering a single frame.   python lint.py <name> [step seconds]
Poses the real clothed mesh on every step and reports, in cm and degrees with the times:
  hit    a body part inside another body part, a prop or the floor          gap   a contact the move promises (rules=) that isn't there, near = a clearance it promises (target 'clear floor')
  joint  a joint past what a person can do                                  skin  cloth or skin stretched out of shape          jerk  sudden motion
  frame  a part that moves past the edge of the picture
  gear   something held or worked goes through the floor or out of the picture, or a rigid arm changes length
  tuck   the low back dips in where the card wants the tailbone tucked under
  level  a limb or back that the card wants level isn't
  weight float hover hidden small hand  see sense.py              arc  a big swing with no key pose on the way
Exit code 1 if anything fails, so make.sh and render.py can refuse to spend time on it."""
import sys,os,re,importlib,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
import bpy; from mathutils.bvhtree import BVHTree
import solver as S, body as B, place as W
P_=B.PI; ang=lambda a,b:np.degrees(np.arccos(np.clip(np.dot(S.unit(a),S.unit(b)),-1,1)))
def parts(*n): return np.array([P_[x] for x in n])
sel=lambda *n:np.where(np.isin(B.PART,parts(*n)))[0]
def tri(*n): return np.where(np.isin(B.TP,parts(*n)))[0]
# solid volumes to test against, and which points to test
ARM={s:[f'uparm{s}',f'forearm{s}',f'hand{s}'] for s in('.L','.R')}; LEG={s:[f'thigh{s}',f'shin{s}'] for s in('.L','.R')}
SOL={'torso':('torso','pelvis'),'head':('head','neck')}; SOL.update({f'thigh{s}':(f'thigh{s}',) for s in('.L','.R')}); SOL.update({f'shin{s}':(f'shin{s}',) for s in('.L','.R')}); SOL.update({f'arm{s}':(f'uparm{s}',f'forearm{s}') for s in('.L','.R')})
PAIR=[]
for s,o in(('.L','.R'),('.R','.L')):
    for a in(f'hand{s}',f'forearm{s}'): PAIR+=[(a,'torso'),(a,'head'),(a,'thigh.L'),(a,'thigh.R'),(a,f'arm{o}')]
    PAIR+=[(f'uparm{s}','head'),(f'foot{s}',f'shin{o}'),(f'foot{s}',f'thigh{o}'),(f'foot{s}',f'thigh{s}')]
PAIR+=[('head',f'arm{s}') for s in('.L','.R')]+[('shin.L','shin.R'),('thigh.L','thigh.R'),('head','torso')]
OK=dict(head_torso=99); LIM=1.2
def border(T):
    from collections import Counter
    c=Counter(tuple(sorted(e)) for t in T for e in((t[0],t[1]),(t[1],t[2]),(t[2],t[0]))); return {i for e,k in c.items() if k==1 for i in e}
STR={}
for k,n in SOL.items():
    t=B.T[tri(*n)]
    if k in('torso','thigh.L','thigh.R','shin.L','shin.R'): t=t[np.isin(B.M[t[:,0]],[1,2])]
    b=border(t); STR[k]=(t,np.array([any(i in b for i in x) for x in t]))
def pose(m,t):
    d={}; D,P=S.solve(m,t,d); return D,P,B.skin(D,P),d
LOW=(np.isin(B.PART,parts('torso','pelvis')))&(B.V[:,1]>.02)&(np.abs(B.V[:,0])<.09)
def near(m,v,target,t):
    """signed distance from points to a prop, by number or name"""
    return np.min([W.sdf(v,p,w) for i,(p,w) in enumerate(zip(m.props,W.props(m,t))) if target in(i,p.get('name'))],0)
def dist(m,X,part,target,t):
    """signed distance (m) from every vertex of a part to a target: 'floor', a prop number or name, or a body part"""
    if part=='lowback':   # the worst of three strips across the small of the back, so an arch shows as a gap ('back' is happy if any one point touches)
        w=[np.where(LOW&(B.V[:,2]>=z)&(B.V[:,2]<z+.05))[0] for z in(.98,1.03,1.08)]
        f=lambda q:X[q][:,2] if target=='floor' else near(m,X[q],target,t)
        return np.array([max(f(q).min() for q in w)])
    v=X[sel(*([part] if part in P_ else {'arms':ARM['.L']+ARM['.R'],'back':['torso'],'seat':['pelvis','thigh.L','thigh.R']}[part]))]
    if target=='floor': return v[:,2]
    if target in SOL or target in P_:
        T=STR[target][0] if target in STR else B.T[tri(target)]; bv=BVHTree.FromPolygons(X.tolist(),T.tolist()); return np.array([bv.find_nearest(p)[3] for p in v[::3]])
    return near(m,v,target,t)
def tilt(P,a):
    """degrees a limb or the back is off level"""
    q=a[-2:]; u=P['wrist'+q]-P['upperarm01'+q] if a.startswith('arm') else P['foot'+q]-P['upperleg01'+q] if a.startswith('leg') else P['neck01']-P['root']; return abs(np.degrees(np.arcsin(S.unit(u)[2])))
BANDS=[np.where(np.isin(B.PART,parts('torso','pelvis'))&(B.V[:,1]>.02)&(np.abs(B.V[:,0])<.07)&(np.abs(B.V[:,2]-z)<.02))[0] for z in(.96,1.,1.04,1.08,1.12,1.16,1.20)]
def hollow(X,D):
    """cm the small of the back dips in from a straight line between the tailbone and the ribs, along the skin and shirt. Standing at ease 2, arched 2.7 and more, tucked under 1.5"""
    a,b=X[BANDS[0]].mean(0),X[BANDS[-1]].mean(0); u=S.unit(b-a); n=S.unit(np.cross(u,D['root']@[1.,0,0])); n=n if n@(D['root']@[0,1.,0])>0 else -n; h=np.array([(X[q]@n).max() for q in BANDS]); z=np.array([(X[q]@u).mean() for q in BANDS]); return 100*max(0,(h[0]+(h[-1]-h[0])*(z-z[0])/(z[-1]-z[0])-h).max())
def body_hits(X):
    out={}
    trees={}
    for a,b in PAIR:
        va=X[sel(a)]
        T,bo=STR[b]; lo,hi=X[T].min((0,1))-.0,X[T].max((0,1)); va=va[((va>lo)&(va<hi)).all(1)]
        if len(va)==0: continue
        if b not in trees: trees[b]=BVHTree.FromPolygons(X.tolist(),T.tolist())
        va=va[::max(1,len(va)//160)]; d=0
        for p in va:
            q,n,i,r=trees[b].find_nearest(p)
            if not bo[i] and (np.array(p)-np.array(q))@np.array(n)<0 and r<.12: d=max(d,r)
        if d>0: out[f'{a} in {b}']=100*d
    return out
def anatomy(D,P,d):
    o={}; C=D['spine01']; fw,up=C@[0,-1,0],C@[0,0,1]
    for s,sg in(('.L',1),('.R',-1)):
        u=S.unit(P['lowerarm01'+s]-P['upperarm01'+s]); w=S.unit(P['wrist'+s]-P['lowerarm01'+s]); lat=C@np.array([sg,0,0]); el=ang(u,-up); eb=ang(u,w); f=S.unit(P['finger3-1'+s]-P['wrist'+s])
        o['elbow behind body'+s]=(np.degrees(np.arcsin(np.clip(-u@fw,-1,1))),55); o['arm across body'+s]=(np.degrees(np.arcsin(np.clip(-u@lat,-1,1))),50)
        o['elbow bend'+s]=(eb,150); o['wrist bend'+s]=(ang(w,f),72)
        if eb>35 and 35<el<135 and abs(u@fw)<.75:
            a=S.unit(fw-(fw@u)*u); b=np.cross(u,a)*sg; b=b if b@up>0 or abs(b@up)<.2 else b; r=np.degrees(np.arctan2(w@b,w@a)); r=r if (np.cross(u,a)*sg)@up>0 else -r; o['arm rolled back'+s]=(r,112); o['arm rolled in'+s]=(-r,95)
        tw=d[f'forearm_twist{s[1]}']*sg; o['forearm twist'+s]=(max(tw-85,-tw-95)+90,90)
        th=S.unit(P['lowerleg01'+s]-P['upperleg01'+s]); sh=S.unit(P['foot'+s]-P['lowerleg01'+s]); toe=S.unit(P['toes'+s]-P['foot'+s]); kb=ang(th,sh); o['knee bend'+s]=(kb,152)
        if kb>25: # toes should point the way the knee points
            k=S.unit(th-(th@sh)*sh); t=toe-(toe@sh)*sh
            if np.linalg.norm(t)>.6: o['shin twist'+s]=(ang(k,t),40)
        fa=ang(toe,-sh); so=D['foot'+s]@np.array([0,0,-1.]); fa=360-fa if toe@(so-(so@sh)*sh)>0 and fa>140 else fa; rest=ang(S.h0('toes'+s)-S.h0('foot'+s),S.h0('lowerleg01'+s)-S.h0('foot'+s)); o['toes pulled up'+s]=(rest-fa,28); o['toes pointed'+s]=(fa-rest,58)
        Rp=D['root']; o['hip bend'+s]=(np.degrees(np.arctan2(th@(Rp@[0,-1,0]),-(th@(Rp@[0,0,1])))),130); o['leg behind'+s]=(-o['hip bend'+s][0] if abs(o['hip bend'+s][0])<100 else 0,28); o['leg out'+s]=(np.degrees(np.arcsin(np.clip(th@(Rp@np.array([sg,0,0])),-1,1))),50); o['leg across'+s]=(-o['leg out'+s][0],28)
    def bend(A,Bm): R=A.T@Bm; z=R@[0,0,1]; x=R@[1,0,0]; return np.degrees(np.arctan2(-z[1],z[2])),np.degrees(np.arcsin(np.clip(z[0],-1,1))),np.degrees(np.arctan2(x[1],x[0]))
    f,l,t=bend(C,D['head']); o['neck forward']=(f,48); o['neck back']=(-f,52); o['neck side']=(abs(l),42); o['neck turn']=(abs(t),78)
    f,l,t=bend(D['root'],C); o['spine forward']=(f,75); o['spine back']=(-f,38); o['spine side']=(abs(l),38); o['spine turn']=(abs(t),62)
    return o
def outside(m,X):
    """cm each part sticks out of the picture (a 2% margin all round counts as outside)"""
    v=m.view; a,e=np.radians(v.get('az',0)),np.radians(v.get('el',6)); d=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]); rt=np.array([np.cos(a),np.sin(a),0]); up=np.cross(d,rt)
    q=X-np.array(v['target']); s=7.5/(7.5-q@d); o=100*(np.maximum(np.abs(q@rt),np.abs(q@up))*s-.48*v['height'])
    return {p:o[B.PART==B.PI[p]].max() for p in B.PARTS}
def spans(ts,dt):
    ts=sorted(ts); r=[[ts[0],ts[0]]]
    for t in ts[1:]:
        if t-r[-1][1]<dt*1.5: r[-1][1]=t
        else: r.append([t,t])
    return ', '.join(f'{a:.1f}-{b:.1f}s' if b>a else f'{a:.1f}s' for a,b in r)
SPIN=float(os.environ.get('SPIN',200))
def during(m,names,t): return any(a-1e-6<=t<=b+1e-6 for a,b in m.card and _when(m.card,names) or [])
def _when(c,w):
    import cards; return cards.when(c,w)
def gear(m,p,w,name,t,add):
    """what goes along with the body: not through the floor, not out of the picture, and a rigid arm keeps its length"""
    import sense as Z
    if p.get('rigid'): l=m.__dict__.setdefault('_len',{}).setdefault(id(p),w[2]); add('gear',f'{name} gets longer or shorter, cm (move the hand on an arc round its hinge)',100*abs(w[2]-l),1.5,t)
    if not p.get('on'): return
    c=W.corners(p,w); add('hit',f'{name} in floor',-100*c[:,2].min(),1.,t); x,y,_=Z.project(c,m.view); add('frame',f'{name} out of picture',100*m.view['height']*max(-x.min(),x.max()-1,-y.min(),y.max()-1),0,t)
def senses(m,X,D,P,t,i,n,add):
    import sense as Z
    w,f=Z.weight(m,X,t); add('weight','body would tip over, cm outside its base',w,4,t); add('float','nothing touches the ground, cm',f,1.5,t); m._xs.append(X)
    H=[]
    for q in('.L','.R'):
        u=S.unit(P['lowerarm01'+q]-P['upperarm01'+q]); w=S.unit(P['wrist'+q]-P['lowerarm01'+q]); x=np.cross(u,w); H.append((D['spine01'].T@u,D['spine01'].T@S.unit(x)) if np.linalg.norm(x)>.2 else None)
    m._el.append(H)
    c=m.card
    if not c or not c.get('segments'): return
    h=Z.hover(m,X,t); m._hv.append(h)
    if c.get('hold') and during(m,c['hold'],t) or not c.get('hold') and i%4==0:
        for p,v in Z.seen(m,X,t,c.get('show',[])).items(): add('hidden',f'{p}, % out of sight',100*(1-v),60,t)
    for s in 'LR':
        ks=m.ch[s]; k=min(ks,key=lambda q:min(abs(q[0]-t),m.T-abs(q[0]-t)))[1]
        if k['grip']=='flat' and h['hand.'+s]>5 and not c.get('reasons',{}).get('flat hands'): add('hand',f"hand.{s} held stiff and flat in the air (grip 'soft' or 'open')",1,0,t)
def overall(m,F,add,n):
    import sense as Z
    for j,q in enumerate('LR'):                                          # an elbow that flips round while the hand hardly moves
        for i in range(n):
            a,b=m._el[i-1][j],m._el[i][j]
            if a and b: add('spin',f'elbow.{q} flips round the arm, degrees a second',ang(S.minrot(a[0],b[0])@a[1],b[1])*n/m.T,SPIN,i*m.T/n)
    if m.card and m.card.get('segments') and 'close-up' not in m.card.get('reasons',{}):
        for p,w in zip(m.props,W.props(m,0)):
            if p.get('name')=='mat':
                a=np.array(p['size'])/2; at=w[0]; x,y,_=Z.project(np.array([at+a*[i,j,1] for i in(-1,1) for j in(-1,1)]),m.view); add('frame','mat cut off by the picture, % of its width (or give reasons.close-up)',100*max(-x.min(),x.max()-1,-y.min(),y.max()-1),0,0)
    big,mv=Z.size(m,m._xs); add('small','figure fills too little of the picture, % missing from 68',68-100*big,0,0); c=m.card
    if not c or not c.get('segments'): return
    if not c.get('reasons',{}).get('small motion'): add('small','movement hard to see on a phone, % of the picture missing from 5',5-100*mv,0,0)
    say={x[0] for x in c['touch']}|{x[0] for x in c.get('clear',[])}
    for p in('head','pelvis','torso','hand.L','hand.R','foot.L','foot.R'):
        v=np.array([h[p] for h in m._hv]); k=(v>1.3)&(v<4)
        if k.mean()>.6 and p not in say and not(p in('pelvis','torso') and {'lowback','back','seat'}&say): add('hover',f'{p} hangs just above a surface, cm (say touch or clear in the card)',float(np.median(v)),1.3,0)
    for s in 'LR':                                                       # big arcs and palm turns need a key pose on the way
        ks=[t for t,_ in m.ch[s]]
        if len(ks)<2: continue
        G=[]
        for t in ks: D,P=S.solve(m,t); C=D['spine01']; G.append((S.unit(C.T@(P['wrist.'+s]-P['upperarm01.'+s])),C.T@D['wrist.'+s]))
        for (t0,(a,Ra)),(t1,(b,Rb)) in zip(zip(ks,G),list(zip(ks,G))[1:]+[(m.T,G[0])]):
            arc=ang(a,b); tw=np.degrees(np.arccos(np.clip((np.trace(Ra.T@Rb)-1)/2,-1,1)))
            if max(arc,tw-20)>115: add('arc',f'hand.{s} swings or turns {max(arc,tw):.0f} degrees with no key pose between {t0:g} and {t1:g} s',max(arc,tw-20),115,t0)
def lint(m,dt=.2,verbose=True):
    F={}; allow=dict(getattr(m,'allow',{}) or {}); JP=[]; m._xs=[]; m._hv=[]; m._el=[]
    def add(kind,what,v,lim,t):
        lim=allow.get(what,lim)
        if v>lim: k=(kind,what); w=F.setdefault(k,[v,lim,[]]); w[0]=max(w[0],v); w[2].append(t)
    n=max(8,round(m.T/dt)); dt=m.T/n
    for i in range(n):
        t=i*dt; D,P,X,d=pose(m,t); JP.append(np.stack([P[k] for k in S.NAMES if 'finger' not in k]))
        for k,v in body_hits(X).items(): add('hit',k,v,LIM,t)
        for p in B.PARTS:
            z=X[sel(p),2].min(); add('hit',f'{p} in floor',-100*z,1.6 if p in('torso','pelvis','thigh.L','thigh.R') else 1.,t)
        for j,(p,w) in enumerate(zip(m.props,W.props(m,t))):
            s=W.sdf(X,p,w)
            for q in np.unique(B.PART[s<-.008]): add('hit',f'{B.PARTS[q]} in {p.get("name",j)}',-100*s[B.PART==q].min(),1.8 if B.PARTS[q] in('torso','pelvis','thigh.L','thigh.R','head') else 1.2,t)
            gear(m,p,w,p.get('name',j),t,add)
        for p,v in outside(m,X).items(): add('frame',f'{p} out of picture',v,0,t)
        senses(m,X,D,P,t,i,n,add)
        for r in m.rules:
            a,b,c=r[:3]; t0,t1=(r[3],r[4]) if len(r)>3 else (0,m.T)
            if t0<=t<=t1 and b=='bend': add('joint',f'{a} not straight',d[a.replace('.','')],c,t)
            elif t0<=t<=t1 and b=='tucked': add('tuck','low back hollow, cm (tip body back at the hips, bend spine the other way)',hollow(X,D),c,t)
            elif t0<=t<=t1 and b=='level': add('level',f'{a} not level, degrees',tilt(P,a),c,t)
            elif t0<=t<=t1 and str(b).startswith('clear '): add('near',f'{a} closer to {b[6:]} than {c:g} cm, short by',c-100*dist(m,X,a,b[6:],t).min(),0,t)
            elif t0<=t<=t1: add('gap',f'{a} to {b if isinstance(b,str) else m.props[b].get("name",b)}',100*dist(m,X,a,b,t).min(),c,t)
        for r in m.rules:                                                # a planted palm: one touching knuckle isn't enough, the heel and the fingers must be down too
            if r[0] in('hand.L','hand.R') and len(r)>2 and (r[1]=='floor' or any(p.get('name')==r[1] for p in m.props)) and (len(r)<4 or r[3]<=t<=r[4]):
                q=r[0][-1]; h=S.R0[q]; f=D['wrist.'+q]@h.f
                if (D['wrist.'+q]@h.n)[2]>-.94 or S.unit(P['lowerarm01.'+q]-P['wrist.'+q])[2]<.6: continue   # only a hand that bears weight: palm down, forearm upright
                x=X[sel(r[0])]@f; e=dist(m,X,r[0],r[1],t); a_,b_=x.min(),x.max(); w=max(e[x<a_+.25*(b_-a_)].min(),e[x>b_-.25*(b_-a_)].min())
                add('gap',f'{r[0]} only partly down on {r[1]}, heel or fingers hang (lower the wrist, tilt the fingers, or grip \'rest\')',100*w,1.3,t)
        an=anatomy(D,P,d)
        for q in('.L','.R'):                                             # a palm with weight on it bends further back than a free one
            if X[sel('hand'+q),2].min()<.025: an['wrist bend'+q]=(an['wrist bend'+q][0],85)
        for k,(v,l) in an.items(): add('joint',k,v,l,t)
        for s in 'LR': add('gap',f'arm too short {s}',100*d.get('overreach'+s,0),1.5,t); add('gap',f'leg too short {s}',100*d.get('legreach'+s,0),1.,t)
        r=B.e(X)/np.maximum(B.EL0,.004); bad=(r>2.3).any(1)&(B.TM!=0)
        for q in np.unique(B.TP[bad]): 
            c=(B.TP[bad]==q).sum(); add('skin',f'{B.PARTS[q]} stretched (faces)',c,95 if B.PARTS[q]=='torso' else 34,t)
    for k in [k for k,w in F.items() if k[0]=='frame' and len(w[2])==n]: del F[k]   # out the whole time is a close-up on purpose
    overall(m,F,add,n)
    J=np.array(JP); v=np.linalg.norm(np.roll(J,-1,0)-J,axis=2)/dt; a=np.linalg.norm(np.roll(J,-1,0)-2*J+np.roll(J,1,0),axis=2)/dt**2; nm=[k for k in S.NAMES if 'finger' not in k]
    i,j=np.unravel_index(v.argmax(),v.shape); add('jerk',f'{nm[j]} speed m/s',v.max(),1.4,i*dt); i,j=np.unravel_index(a.argmax(),a.shape); add('jerk',f'{nm[j]} acceleration',a.max(),4.5,i*dt)
    if verbose:
        print(f'{m.id} {m.title}:','clean' if not F else f'{len(F)} problems')
        for (k,w),(x,l,ts) in sorted(F.items(),key=lambda z:(z[0][0],-z[1][0]/(z[1][1] or 1))): print(f'   {k:5} {w}: {x:.{1+(round(x,1)<=l)}f} (limit {l:g}) at {spans(ts,dt)}')
    return F
if __name__=='__main__':
    a=re.sub(r'\.py$','',os.path.basename(sys.argv[1]))
    if not any(os.path.exists(f'{HERE}/{d}/{a}.py') for d in('moves','examples')): print(f'no move called {a}'); sys.stdout.flush(); os._exit(2)
    F=lint(importlib.import_module(a).MOVE,float(sys.argv[2]) if len(sys.argv)>2 else .2); sys.stdout.flush(); os._exit(bool(F))
