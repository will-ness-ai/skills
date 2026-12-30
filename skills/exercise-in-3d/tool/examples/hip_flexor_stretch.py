# Half-kneeling hip flexor stretch: tuck first, then slide forward without losing the tuck. Rules and sources are in hip_flexor_stretch.json.
# Numbers are (left, fwd, up). The right knee stays put on the towel, so the hips travel on an arc round it; the hands go along with the left thigh.
import math
from solver import Move,H,K,R0
L1,L2=R0['L'].L1,R0['L'].L2; HALF=.106; TOP=.03
KNEE=(0,TOP+.091)                       # right knee joint (fwd, up)
FOOT=(.43,.069)                         # left ankle (fwd, up)
def hip(deg): a=math.radians(deg); return KNEE[0]+L1*math.sin(a),KNEE[1]+L1*math.cos(a)
def front_knee(h):
    dx,dz=FOOT[0]-h[0],FOOT[1]-h[1]; d=math.hypot(dx,dz); c=(L1*L1+d*d-L2*L2)/(2*d); s=math.sqrt(L1*L1-c*c); return h[0]+c*dx/d-s*dz/d,h[1]+c*dz/d+s*dx/d
def pose(deg,tilt,spine,upper,head):
    """deg: how far the hips are past the right knee; tilt: pelvis, + = tipped forward (arched), - = tucked"""
    h=hip(deg); k=front_knee(h); u=((k[0]-h[0])/L1,(k[1]-h[1])/L1); n=(-u[1],u[0]); on=lambda a,b:(h[0]+a*u[0]+b*n[0],h[1]+a*u[1]+b*n[1])
    l,r=on(.19,.150),on(.245,.142)
    return dict(body=(0,h[0],h[1],tilt,0,0),spine=(spine,0,0),upper=(upper,0,0),head=(head,0,0),
      L=H((.165,*l),(-.10,u[0],u[1]-.10),(0,-.10,-1),(.8,-.7,.1),'soft',space='world'),R=H((-.035,*r),(-.12,u[0],u[1]-.13),(0,-.10,-1),(1,-.25,.1),'soft',space='world'))
ARCH=pose(-1,14,-22,7,2); T_=(-13,24,-6,-2); TUCK=pose(-1,*T_); HALFWAY=pose(5,*T_); FWD=pose(11,*T_)
KEYS=[(0,ARCH),(.6,ARCH),(2.0,TUCK),(2.7,HALFWAY),(3.4,FWD),(5.2,FWD),(5.9,HALFWAY),(6.6,TUCK)]
MOVE=Move('hip-flexor-stretch','Half-kneeling hip flexor stretch',8,view=dict(az=-78,el=6,height=1.55,target=(0,-.10,.66)),
 **{c:[(t,p[c]) for t,p in KEYS] for c in('body','spine','upper','head','L','R')},
 footL=[(0,K((HALF,*FOOT),toe=(.06,1,0),knee=(.03,1,.6)))],footR=[(0,K((HALF,-.42,.088),toe=(0,-1,-.80),sole=(0,-.80,1),knee=(0,1,-.3)))],
 props=[dict(kind='box',name='towel',size=(.30,.26,TOP),at=(-HALF,-.05,TOP/2),color='#8fb0c9',soft=.012)])
