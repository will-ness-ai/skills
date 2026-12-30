"""Pose solver.  A move is a set of keyed channels; every frame is solved from scratch:
planted feet -> legs -> spine -> shoulder girdle -> arms (two-bone IK) -> hands -> fingers.
Directions and positions for hands are (out, fwd, up): 'out' points away from the midline on either side.
Units are metres and degrees."""
import os, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); _d=np.load(os.path.join(HERE,'rest.npz'))
NAMES=[str(n) for n in _d['names']]; PAR=list(_d['parent']); HEAD=_d['head']; TAIL=_d['tail']; IX={n:i for i,n in enumerate(NAMES)}
h0=lambda b:HEAD[IX[b]]
unit=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def rot(ax,deg):
    ax=unit(ax); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def euler(fwd,side,twist): return rot((0,0,1),twist)@rot((0,1,0),side)@rot((1,0,0),fwd)   # forward bend, bend to its left, turn to its left
def frame(u,h):
    u=unit(u); h=unit(h-np.dot(h,u)*u); return np.stack([u,h,np.cross(u,h)],1)
def minrot(a,b):
    a,b=unit(a),unit(b); c=np.cross(a,b); s=np.linalg.norm(c); 
    if s<1e-7: return np.eye(3)
    return rot(c,np.degrees(np.arctan2(s,np.dot(a,b))))
def twist_about(R,u):  # signed angle of R around axis u
    p=unit(np.cross(u,[.123,.77,.31])); q=R@p; q=unit(q-np.dot(q,u)*u); return np.degrees(np.arctan2(np.dot(np.cross(p,q),u),np.dot(p,q)))
def quat(R):
    K=np.array([[R[0,0]-R[1,1]-R[2,2],0,0,0],[R[0,1]+R[1,0],R[1,1]-R[0,0]-R[2,2],0,0],[R[0,2]+R[2,0],R[1,2]+R[2,1],R[2,2]-R[0,0]-R[1,1],0],[R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],R[0,0]+R[1,1]+R[2,2]]])/3
    w,v=np.linalg.eigh(K); return v[[3,0,1,2],-1]
def unquat(q):
    w,x,y,z=q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def loop(ts,X,t,T):
    """periodic monotone cubic through keys (ts[k], X[k])"""
    ts=np.asarray(ts,float); X=np.asarray(X,float); n=len(ts)
    if n==1: return X[0]
    t=(t-ts[0])%T+ts[0]; tt=np.append(ts,ts[0]+T); XX=np.concatenate([X,X[:1]]); h=np.diff(tt); d=np.diff(XX,axis=0)/h.reshape(-1,*[1]*(X.ndim-1))
    def tan(i):
        a,b=d[(i-1)%n],d[i%n]; ha,hb=h[(i-1)%n],h[i%n]; w1,w2=2*hb+ha,hb+2*ha
        with np.errstate(divide='ignore',invalid='ignore'): m=(w1+w2)/(w1/a+w2/b)
        return np.where(a*b>0,m,0)
    i=min(max(np.searchsorted(tt,t,side='right')-1,0),n-1); s=(t-tt[i])/h[i]
    return XX[i]*(1+2*s)*(1-s)**2+tan(i)*h[i]*s*(1-s)**2+XX[i+1]*s*s*(3-2*s)+tan(i+1)*h[i]*s*s*(s-1)
# ---------------------------------------------------------------- hand shapes
# f: per finger (index..little) bend at knuckle, middle and tip joint, 0 = straight.  t: direction of each thumb bone as (toward the index side, toward the palm, toward the fingertips).  s: fan
_T=dict(rest=((.72,.42,.56),(.52,.30,.80),(.44,.24,.86)),flat=((.62,.30,.72),(.36,.16,.92),(.24,.10,.96)),wide=((.86,.34,.40),(.70,.22,.68),(.62,.18,.76)),fist=((.40,.64,.66),(-.28,.52,.80),(-.84,.28,.46)))
GRIPS={'open':dict(f=[(4,8,5),(4,8,5),(5,9,5),(6,10,6)],t=_T['wide'],s=3),'soft':dict(f=[(14,20,12),(16,22,13),(19,25,15),(22,28,17)],t=_T['rest'],s=1),'flat':dict(f=[(-6,3,2)]*4,t=_T['flat'],s=0),
 'lace':dict(f=[(24,18,10)]*4,t=_T['rest'],s=5),'fist':dict(f=[(78,102,62),(82,104,64),(85,104,64),(88,102,62)],t=_T['fist'],s=0),
 'hold':dict(f=[(41,53,33),(43,54,34),(44,54,34),(46,53,33)],t=((.40,.80,.45),(.0,.72,.70),(-.5,.5,.70)),s=0),
 'bow':dict(f=[(0,5,3),(66,98,58),(74,100,60),(78,100,60)],t=((.80,.30,.50),(.80,.20,.56),(.80,.16,.58)),s=0),'claw':dict(f=[(42,88,54),(44,90,54),(48,90,54),(50,90,54)],t=((.45,.70,.55),(.0,.70,.70),(-.3,.62,.7)),s=0),
 'rest':dict(f=[(10,16,10),(12,18,11),(12,18,11),(12,18,11)],t=_T['flat'],s=1),
 'grasp':dict(f=[(38,38,22),(40,40,24),(42,42,24),(44,44,26)],t=((.55,.66,.50),(.25,.62,.74),(.1,.5,.86)),s=2)}
gvec=lambda g:np.array([x for f in GRIPS[g]['f'] for x in f]+[GRIPS[g]['s']]+[x for t in GRIPS[g]['t'] for x in t],float)
def H(pos,f,n,pole=(.6,-.5,-.6),grip='soft',space='chest'): return dict(pos=pos,f=f,n=n,pole=pole,grip=grip,space=space)
def K(ankle,toe=(0,1,0),sole=(0,0,-1),knee=(0,1,.2)):
    """A free foot: ankle position in the room (out, fwd, up), where the toes point, which way the sole faces, which way the knee bends."""
    return dict(pos=ankle,toe=toe,sole=sole,knee=knee)
CH0=np.array([0,h0('upperarm01.L')[1],h0('upperarm01.L')[2]])
SPL=dict(spine05=.16,spine04=.18,spine03=.22,spine02=.24,spine01=.20); NKL=dict(neck01=.18,neck02=.18,neck03=.2,head=.44)
UPL=dict(spine03=.18,spine02=.36,spine01=.46)      # 'upper': bend only the upper back;  'glide': slide the head forward (+) or back (-) without tipping it
GLI=dict(neck01=.55,neck02=.45,neck03=-.35,head=-.65)
SG={'L':1,'R':-1}
def ofu(sd,v): return np.array([SG[sd]*v[0],-v[1],v[2]],float)
class Rest: pass
R0={}
for sd in 'LR':
    r=R0[sd]=Rest(); S,E,Wr=[h0(f'{b}.{sd}') for b in('upperarm01','lowerarm01','wrist')]
    r.l1,r.l2=np.linalg.norm(E-S),np.linalg.norm(Wr-E); r.u,r.w=unit(E-S),unit(Wr-E); r.h=unit(np.cross(r.u,r.w)); r.Fu,r.Fl=frame(r.u,r.h),frame(r.w,r.h)
    mid=h0(f'finger3-1.{sd}'); r.f=unit(mid-Wr); a=h0(f'finger2-1.{sd}')-h0(f'finger5-1.{sd}'); n=np.cross(r.f,a)*SG[sd]; r.n=unit(n)      # palm normal
    r.Fh=frame(r.f,r.n); r.hand=np.linalg.norm(mid-Wr)
    h,k,a=[h0(f'{b}.{sd}') for b in('upperleg01','lowerleg01','foot')]; r.L1,r.L2=np.linalg.norm(k-h),np.linalg.norm(a-k)
    toe=unit((h0(f'toes.{sd}')-a)*[1,1,0]); r.yaw=np.degrees(np.arctan2(SG[sd]*toe[0],-toe[1])); hh=np.cross(toe,a-h); r.Ful,r.Fll=frame(k-h,hh),frame(a-k,hh)
    r.ankle=a; r.ball=h0(f'toes.{sd}')
if np.dot(R0['L'].n,[0,0,-1])<0 and np.dot(R0['L'].n,[-1,0,0])<0:
    for r in R0.values(): r.n=-r.n; r.Fh=frame(r.f,r.n)
import json
try: _FITS=json.load(open(os.path.join(HERE,'moves','fits.json')))
except Exception: _FITS={}
import cards as _C
_CARDS=_C.load_all()
class Move:
    def __init__(s,id,title,seconds,view,stance=(.17,8),props=(),rules=(),allow=None,**ch):
        """stance=(half foot distance, toe-out deg); channels: pelvis=[(t,(left,fwd,up))], hips/spine/head=[(t,(fwd,side,twist))], heel=[(t,deg)], L/R/both=[(t,H(..))]
        Off the feet (lying, kneeling, sitting): body=[(t,(left,fwd,up, fwd bend,side,twist))] puts the middle of the hips anywhere in the room, and footL/footR/feet=[(t,K(..))] frees the feet.
        props=[dict(kind='box',name='mat',size=(x,y,z),at=(left,fwd,up),rot=(deg about left,fwd,up),color='#hex') or kind='roller',radius,length or kind='ball',radius]. equipment.py has weights and machines; place.py says how a prop slides along the loop or goes along with a hand or foot.
        Optional: upper=[(t,(fwd,side,twist))] bends just the upper back, glide=[(t,deg)] slides the head forward/back, breath=[(t,0..1)] swells belly and ribs."""
        s.id,s.title,s.T,s.view,s.stance,s.props=id,title,seconds,view,stance,list(props); s.own_rules,s.own_allow=list(rules),allow; s.card=_CARDS.get(id); s.rules,s.allow=(_C.rules(s.card),_C.allow(s.card)) if s.card and s.card.get('segments') else (s.own_rules,allow); s.ch=ch   # a move with a card gets its rules from the card
        for k in('L','R'): s.ch.setdefault(k,ch.get('both'))
        s.apply_fit(_FITS.get(id,{}))
        for k in('L','R'):
            if ch.get('feet') and not ch.get('foot'+k): s.ch['foot'+k]=ch['feet']
    def apply_fit(s,fit):
        """Small corrections found by fit.py, {'L.2.pos.1':metres, 'body.0.2':..}.  A key that is used twice moves in both places."""
        s.fit=fit; done={}
        for path,d in fit.items():
            p=path.split('.'); tr=s.ch[p[0]]
            if p[1]=='*':                                          # the same correction on every key
                if isinstance(tr[0][1],dict):
                    for v in {id(kk[1]):kk[1] for kk in tr}.values(): x=list(v[p[2]]); x[int(p[3])]+=d; v[p[2]]=tuple(x)
                else: s.ch[p[0]]=[(t_,w+d if len(p)<3 else tuple(x+(d if q==int(p[2]) else 0) for q,x in enumerate(w))) for t_,w in tr]
                continue
            k=int(p[1]); v=tr[k][1]
            if isinstance(v,dict):
                f=p[2]; j=int(p[3]); x=list(v[f]); x[j]+=d; v[f]=tuple(x)
            else:
                org=s.__dict__.setdefault('_org',{}).setdefault(p[0],[kk[1] for kk in tr]); same=[i for i,o in enumerate(org) if o==org[k]]; j=int(p[2]) if len(p)>2 else None; new=[]
                for i,(t_,w) in enumerate(s.ch[p[0]]):
                    if i in same: w=w+d if j is None else tuple(x+(d if q==j else 0) for q,x in enumerate(w))
                    new.append((t_,w))
                s.ch[p[0]]=new
    def val(s,k,t,z):
        tr=s.ch.get(k); return np.array(z,float) if not tr else loop([a for a,_ in tr],[b for _,b in tr],t%s.T,s.T)
def solve(mv,t,diag=None):
    D={};P={}
    def put(b,R): 
        i=IX[b]; p=PAR[i]; D[b]=R; P[b]=P[NAMES[p]]+D[NAMES[p]]@(HEAD[i]-HEAD[p])
    px,py,pz=mv.val('pelvis',t,(0,0,-.015)); hips=mv.val('hips',t,(0,0,0)); sp=mv.val('spine',t,(0,0,0)); hd=mv.val('head',t,(0,0,0)); heel=float(mv.val('heel',t,0.)); 
    hipc=(h0('upperleg01.L')+h0('upperleg01.R'))/2; Rp=euler(*hips); D['root']=Rp
    half,yaw=mv.stance[:2]; A={};F={}
    for sd in 'LR':                                                          # feet stay planted; heel>0 rolls up onto the ball
        r=R0[sd]; y=(yaw-r.yaw)*SG[sd]; Y=rot((0,0,1),y); ball0=np.array([SG[sd]*half,0,0])+Y@(r.ball-[r.ankle[0],r.ankle[1],0]); ball0[1]+=0
        side=Y@np.cross([0,0,1],unit((r.ball-r.ankle)*[1,1,0])); F[sd]=(rot(side,heel)@Y,Y); A[sd]=ball0+F[sd][0]@(r.ankle-r.ball)
    POLE={}
    for sd in 'LR':                                                          # free feet
        tr=mv.ch.get('foot'+sd)
        if not tr: continue
        r=R0[sd]; Fr=frame((r.ball-r.ankle)*[1,1,0],(0,0,-1)); Q=[]
        for _,k_ in tr:
            q=quat(frame(ofu(sd,k_['toe']),ofu(sd,k_['sole']))@Fr.T); Q.append(q if not Q or np.dot(q,Q[-1])>=0 else -q)
        ts=[a for a,_ in tr]; tm=t%mv.T; R_=unquat(loop(ts,Q,tm,mv.T)); F[sd]=(R_,R_); A[sd]=loop(ts,[ofu(sd,k_['pos']) for _,k_ in tr],tm,mv.T); POLE[sd]=unit(loop(ts,[unit(ofu(sd,k_['knee'])) for _,k_ in tr],tm,mv.T))
    free=mv.ch.get('body')
    base=np.array([0,(A['L'][1]+A['R'][1])/2,0]); lift=(A['L'][2]-R0['L'].ankle[2])
    hip=np.array([px,0,0])+np.array([0,hipc[1]-R0['L'].ankle[1]-py,hipc[2]+pz+lift])
    if free:
        b_=mv.val('body',t,None); hip=np.array([b_[0],-b_[1],b_[2]]); Rp=euler(*b_[3:]); D['root']=Rp
        for sd in 'LR':
            r=R0[sd]; j=hip+Rp@(h0(f'upperleg01.{sd}')-hipc); d=A[sd]-j; m=(r.L1+r.L2)*.9985; L=np.linalg.norm(d)
            if L>m:
                if diag is not None: diag[f'legreach{sd}']=L-m
                A[sd]=j+d/L*m
    for _ in range(0 if free else 8):                                                       # never let a leg over-stretch
        for sd in 'LR':
            r=R0[sd]; j=hip+Rp@(h0(f'upperleg01.{sd}')-hipc); d=np.linalg.norm(A[sd]-j); m=(r.L1+r.L2)*.9985
            if d>m: hip[2]-=(d-m)*1.02*d/max(abs(j[2]-A[sd][2]),.1)
    P['root']=hip+Rp@(h0('root')-hipc); G=Rp
    up=mv.val('upper',t,(0,0,0)); gl=float(mv.val('glide',t,0.)); D['_breath']=float(mv.val('breath',t,0.))
    for b,k in SPL.items(): G=G@euler(*(sp*k+up*UPL.get(b,0))); put(b,G)
    N=G
    for b,k in NKL.items(): N=N@euler(*(hd*k+np.array([gl*GLI[b],0,0]))); put(b,N)
    KN={}
    for sd in 'LR':
        r=R0[sd]; i=IX[f'upperleg01.{sd}']; j=P['root']+Rp@(HEAD[i]-h0('root')); d=A[sd]-j; L=np.linalg.norm(d); w=d/L
        toe=F[sd][1]@unit((r.ball-r.ankle)*[1,1,0]); pole=POLE.get(sd,toe); pole=pole-np.dot(pole,w)*w; pole=unit(pole); c=np.clip((r.L1**2+L*L-r.L2**2)/(2*r.L1*L),-1,1); k=j+r.L1*(c*w+np.sqrt(1-c*c)*pole); KN[sd]=(j,k,A[sd],toe)
        hh=np.cross(pole,w); Du=frame(k-j,hh)@r.Ful.T; Dl=frame(A[sd]-k,hh)@r.Fll.T
        Ds=minrot(Rp@r.Ful[:,0],k-j)@Rp; tw=twist_about(Du@Ds.T,unit(k-j)); put(f'upperleg01.{sd}',rot(k-j,.5*tw)@Ds); put(f'upperleg02.{sd}',Du); put(f'lowerleg01.{sd}',Dl); put(f'lowerleg02.{sd}',Dl)
        put(f'foot.{sd}',F[sd][0]); put(f'toes.{sd}',F[sd][1])
        if diag is not None: diag[f'knee{sd}']=np.degrees(np.arccos(np.clip(np.dot(unit(k-j),unit(A[sd]-k)),-1,1)))
    Dc=D['spine01']; Pc=P['spine01']+Dc@(CH0-h0('spine01'))
    def world(sd,key):
        sp_=key['space']; o,f,u=key['pos']; e=lambda v:ofu(sd,v)
        if sp_=='arm': return Pc+Dc@(h0(f'upperarm01.{sd}')-CH0)+Dc@e((o,f,u))*(R0[sd].l1+R0[sd].l2),Dc
        if sp_=='chest': return Pc+Dc@e((o,f,u)),Dc
        if sp_=='head': return P['head']+D['head']@e((o,f,u)),D['head']
        if sp_=='world': return e((o,f,u)),np.eye(3)
        if sp_=='pelvis': return hip+Rp@e((o,f,u)),Rp
        if sp_ in('leg','thigh'):  # 'thigh' also turns the directions with the leg, for a hand resting on it
            # u: 0 hip .. 1 knee .. 2 ankle, plus outward / forward offsets
            j,k,a,toe=KN[sd]; q=j+(k-j)*u if u<=1 else k+(a-k)*(u-1); ax=unit(k-j if u<=1 else a-k); fw=unit(toe-np.dot(toe,ax)*ax); ou=np.cross(fw,ax)*SG[sd]; ou=ou if ou[0]*SG[sd]>0 else -ou
            return q+ou*o+fw*f,(np.eye(3) if sp_=='leg' else np.stack([SG[sd]*ou,-fw,-ax],1))
    for sd in 'LR':
        r=R0[sd]; tr=mv.ch[sd]; ts=[a for a,_ in tr]; ks=[b for _,b in tr]; WP=[];Q=[];PO=[]
        for kk in ks:
            p,B=world(sd,kk); WP.append(p); q=quat(frame(B@ofu(sd,kk['f']),B@ofu(sd,kk['n']))@r.Fh.T); PO.append(unit(B@ofu(sd,kk['pole'])))
            Q.append(q if not Q or np.dot(q,Q[-1])>=0 else -q)
        tm=t%mv.T
        if len(Q)>1 and np.dot(Q[0],Q[-1])<0 and tm>=ts[-1]: Q=[-q if i<len(Q)-1 else q for i,q in enumerate(Q)]     # shortest way around the seam
        W=loop(ts,WP,tm,mv.T); Dh=unquat(loop(ts,Q,tm,mv.T)); pole=loop(ts,PO,tm,mv.T); g=loop(ts,[gvec(kk['grip']) for kk in ks],tm,mv.T)
        AR=None
        if all(kk['space']=='arm' for kk in ks):                                 # arm keys: a direction from the shoulder, in the chest's own frame; the length is how straight the arm is (1 = locked)
            q=loop(ts,[unit(ofu(sd,kk['pos'])) for kk in ks],tm,mv.T); AR=Dc@unit(q)*float(loop(ts,[np.linalg.norm(kk['pos']) for kk in ks],tm,mv.T))*(r.l1+r.l2); W=Pc+Dc@(h0(f'upperarm01.{sd}')-CH0)+AR
        S0=Pc+Dc@(h0(f'upperarm01.{sd}')-CH0); v=Dc.T@(W-S0); v=v*[SG[sd],-1,1]; n=np.linalg.norm(v); el=np.degrees(np.arcsin(np.clip(v[2]/n,-1,1)))*min(1,n/.42); fw=np.degrees(np.arctan2(v[1],max(v[0],-.2)+.35))
        gd=np.interp(el,[-90,-50,-10,25,60,85],[-6,-3,5,16,28,35]); gp=np.clip(fw,-25,70)*.24
        C=Dc@rot((0,0,1),-SG[sd]*gp)@rot((0,1,0),-SG[sd]*gd*.42); put(f'clavicle.{sd}',C); Sh=C@rot((0,1,0),-SG[sd]*gd*.58); put(f'shoulder01.{sd}',Sh); i=IX[f'upperarm01.{sd}']
        S=P[f'shoulder01.{sd}']+Sh@(HEAD[i]-HEAD[PAR[i]]); W=W if AR is None else S+AR; d=W-S; L=np.linalg.norm(d); m=r.l1+r.l2; Lm=.992*m
        if L>Lm: 
            if diag is not None: diag[f'overreach{sd}']=L-Lm
            L=Lm
        w=unit(d); pole=unit(pole-np.dot(pole,w)*w); c=np.clip((r.l1**2+L*L-r.l2**2)/(2*r.l1*L),-1,1); E=S+r.l1*(c*w+np.sqrt(1-c*c)*pole); W=S+w*L
        hh=np.cross(pole,w); Du=frame(E-S,hh)@r.Fu.T; Dl=frame(W-E,hh)@r.Fl.T; ua=unit(E-S); fa=unit(W-E)
        Ds=minrot(Sh@r.u,ua)@Sh; tw=twist_about(Du@Ds.T,ua); put(f'upperarm01.{sd}',rot(ua,.45*tw)@Ds); put(f'upperarm02.{sd}',Du)
        Dsw=minrot(Dl@r.w,Dh@r.w)@Dl; tf=twist_about(Dh@Dsw.T,unit(Dh@r.w)); put(f'lowerarm01.{sd}',rot(fa,.12*tf)@Dl); put(f'lowerarm02.{sd}',rot(fa,.62*tf)@Dl); put(f'wrist.{sd}',Dh)
        if diag is not None:
            diag[f'elbow{sd}']=np.degrees(np.arccos(np.clip(np.dot(ua,fa),-1,1))); diag[f'forearm_twist{sd}']=tf; diag[f'upperarm_twist{sd}']=tw; diag[f'wrist_bend{sd}']=np.degrees(np.arccos(np.clip(np.dot(Dh@r.f,fa),-1,1)))
        nrm=Dh@r.n
        f_=Dh@r.f; rad=Dh@unit(np.cross(r.f,r.n)); rad=rad if np.dot(rad,Dh@(h0(f'finger2-1.{sd}')-h0(f'finger5-1.{sd}')))>0 else -rad
        for fi in range(2,6):
            a=g[(fi-2)*3:(fi-2)*3+3]; i0=IX[f'finger{fi}-1.{sd}']; b0=TAIL[i0]-HEAD[i0]; b0=unit(b0-np.dot(b0,r.n)*r.n); ax0=np.cross(b0,r.n)
            k=np.clip(a[0]/80,0,1)*.9+.25*(1-np.clip(a[0]/80,0,1)); b=unit((Dh@b0)*(1-k)+f_*k); b=unit(b+rad*np.tan(np.radians(g[12]*(3.5-fi)))); ax=np.cross(b,nrm); cum=0
            for q in range(3):
                i=IX[f'finger{fi}-{q+1}.{sd}']; cum+=a[q]; put(NAMES[i],frame(rot(ax,cum)@b,ax)@frame(TAIL[i]-HEAD[i],ax0).T)
        R=Dh
        for q in range(3):
            i=IX[f'finger1-{q+1}.{sd}']; v=g[13+3*q:16+3*q]; R=minrot(R@unit(TAIL[i]-HEAD[i]),rad*v[0]+nrm*v[1]+f_*v[2])@R; put(NAMES[i],R)
    return D,P
