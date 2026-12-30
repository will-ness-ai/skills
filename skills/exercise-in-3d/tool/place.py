"""Where every prop is at a moment. The renderer, the checks and the preview all ask here, so they can't disagree.
A prop stays where `at` and `rot` put it, unless it has one of these:
  move=[(t,(left,fwd,up) offset)]    slides along the loop
  on='hand.L'                        goes along with a part of the body; at and rot are then measured from that part (see ANCHORS)
  ends=(A,B)                         a bar or cable from A to B. Each is a point in the room, or ('hand.L',(x,y,z)) for a point that goes along. rigid=True: it may not get longer or shorter
  geared=('hands',(left,fwd,up))     moves this far for every metre that part has travelled since the start: a weight stack on its cable"""
import numpy as np, solver as S
ANCHORS="""hand.L hand.R   the middle of the closed fist. x runs along the handle to the thumb's side, y to the knuckles, z completes them
  hands           halfway between the fists. x runs from the right fist to the left, z is as upright as that allows
  shin.L shin.R   the knee. z runs up the shin, x is the knee's hinge, y is the front of the shin.   shins: halfway between the two
  foot.L foot.R   the middle of the sole. z runs up into the foot, y to the toes.                      feet: halfway between the two
  torso           between the shoulders. x its left, y its front, z up the back"""
__doc__+='\nANCHORS (x,y,z)\n  '+ANCHORS
GRIP=(.097,.0365)                # the middle of a closed fist (grip 'hold'): from the wrist along the hand, and out of the palm
bl=lambda v:np.array([v[0],-v[1],v[2]],float)                     # (left, fwd, up) -> Blender's axes
turn=lambda r:S.rot((0,0,1),r[2])@S.rot((0,1,0),-r[1])@S.rot((1,0,0),r[0])      # degrees about left, fwd and up
def axes(x,y,z):                                                    # the anchor's own left, fwd and up -> a rotation for things modelled in (left, -fwd, up)
    return np.stack([x,-np.asarray(y),z],1)
def square(z,y): z=S.unit(z); y=S.unit(y-(y@z)*z); return axes(np.cross(z,y),y,z)
def anchor(a,D,P):
    """(point, rotation) of a part of the body"""
    k,_,q=a.partition('.')
    if k=='hand':
        r=S.R0[q]; R=D['wrist.'+q]; f,n=R@r.f,S.unit(R@r.n); x=S.unit(np.cross(n,f))*S.SG[q]; return P['wrist.'+q]+f*GRIP[0]+n*GRIP[1],axes(x,f,np.cross(f,x))
    if k=='shin': z=P['lowerleg01.'+q]-P['foot.'+q]; h=D['lowerleg01.'+q]@np.array([1.,0,0]); return P['lowerleg01.'+q].copy(),square(z,np.cross(h,z))
    if k=='foot':
        r=S.R0[q]; R=D['foot.'+q]; t=R@S.unit((r.ball-r.ankle)*[1,1,0]); u=R@np.array([0,0,1.]); return P['foot.'+q]+t*.055-u*r.ankle[2],square(u,t)
    if k=='torso': R=D['spine01']; return P['spine01']+R@(S.CH0-S.h0('spine01')),R
    if a not in('hands','shins','feet'): raise ValueError(f'no anchor called {a}: hand.L hand.R hands shin.L shin.R shins foot.L foot.R feet torso')
    (p,A),(o,C)=[anchor({'hands':'hand.','shins':'shin.','feet':'foot.'}[a]+s,D,P) for s in 'LR']; m=(p+o)/2
    if a=='hands': x=S.unit(p-o); z=np.array([0,0,1.]); z=S.unit(z-(z@x)*x); return m,axes(x,np.cross(x,z),z)
    return m,square(A[:,2]+C[:,2],-A[:,1]-C[:,1])
def follows(p):
    """it moves with the body, so the body can't lean on it"""
    return bool(p.get('on') or p.get('geared') or any(isinstance(e[0],str) for e in p.get('ends',())))
def solved(m,t,D,P):
    A={}; get=lambda a:A.setdefault(a,None) or A.__setitem__(a,anchor(a,D,P)) or A[a]; o=[]
    for p in m.props:
        n=p.get('length',0.)
        if p.get('ends'):
            a,b=[(lambda c:c[0]+c[1]@bl(e[1]))(get(e[0])) if isinstance(e[0],str) else bl(e) for e in p['ends']]; n=float(np.linalg.norm(b-a)); o.append(((a+b)/2,S.minrot((1,0,0),b-a),n)); continue
        at=np.array(p['at'],float)
        if p.get('move'): at=at+S.loop([a for a,_ in p['move']],[b for _,b in p['move']],t%m.T,m.T)
        R=turn(p.get('rot',(0,0,0))); q=bl(at)
        if p.get('on'): c,C=get(p['on']); q,R=c+C@q,C@R
        if p.get('geared'):
            a,g=p['geared']; k='_from_'+a
            if k not in m.__dict__: m.__dict__[k]=anchor(a,*S.solve(m,0))[0]
            q=q+bl(g)*float(np.linalg.norm(get(a)[0]-m.__dict__[k]))
        o.append((q,R,n))
    return o
def props(m,t):
    """[(middle, rotation, length), ...] for the props of a move at t seconds"""
    if getattr(m,'_at',(None,))[0]!=t: D,P=S.solve(m,t) if any(map(follows,m.props)) else (None,None); m._at=(t,solved(m,t,D,P))
    return m._at[1]
def sdf(X,p,w):
    """signed distance in metres from points to a prop that sits at w"""
    at,R,n=w; q=(X-at)@R; k=p['kind']
    if k=='ball': return np.linalg.norm(q,axis=1)-p['radius']
    if k=='roller' and p.get('round'): return np.linalg.norm(q-np.clip(q,[-n/2,0,0],[n/2,0,0]),axis=1)-p['radius']
    d=np.abs(q)-np.array(p['size'])/2 if k=='box' else np.stack([np.abs(q[:,0])-n/2,np.hypot(q[:,1],q[:,2])-p['radius']],1)
    return np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0)
def corners(p,w):
    """points that span a prop, for what is in the picture and what is under the floor"""
    at,R,n=w; k=p['kind']
    if k=='ball': return at+p['radius']*np.concatenate([np.eye(3),-np.eye(3)])
    h=np.array(p['size'])/2 if k=='box' else np.array([n/2,p['radius'],p['radius']])
    if k=='box': return np.array([at+R@(h*[i,j,l]) for i in(-1,1) for j in(-1,1) for l in(-1,1)])
    return np.array([at+R@(h*[i,np.cos(a),np.sin(a)]) for i in(-1,1) for a in np.arange(0,6.28,.785)])
if __name__=='__main__': print(__doc__)
