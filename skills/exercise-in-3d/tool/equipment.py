"""Weights and gym machines, made of boxes, rollers and balls, so the renderer and the checks both understand them.
Each returns a list of props:   props=dumbbell('hand.L')+dumbbell('hand.R')      props=lat_pulldown()
A weight or handle goes along with the hand or foot that holds it; the examples show the pose that fits. Hands that hold something use the grip 'hold'."""
import math
from solver import H,K
from place import GRIP
IRON,PAD,FRAME,STEEL,WIRE='#3b3f47','#3f4a5c','#c9ccd0','#9aa0a8','#2b2d31'
# rot: degrees about (left, fwd, up). + about left tips the front edge down, + about fwd tips toward the left, + about up turns to the left. A roller lies along left until you turn it
def box(name,size,at,color=FRAME,rot=(0,0,0),**k): return dict(kind='box',name=name,size=size,at=at,rot=rot,color=color,**k)
# a and b: a point in the room, or ('hand.L', (x,y,z)) for an end that goes along with a hand, a foot or a shin (see place.py)
def bar(name,a,b,r=.022,color=FRAME,**k): return dict(kind='roller',name=name,radius=r,ends=(a,b),round=True,color=color,**k)
def pad(name,size,at,rot=(0,0,0)): return box(name,size,at,PAD,rot,soft=.02,rough=.65)
_u=lambda v:tuple(x/math.sqrt(sum(y*y for y in v)) for x in v)
def holding(at,fingers,palm,elbow,space='world'):
    """a hand key pose that closes round a handle whose middle is at (out, fwd, up). space: what that is measured from: 'world', 'chest', 'pelvis' ..."""
    f=_u(fingers); d=sum(a*b for a,b in zip(f,palm)); n=_u(tuple(b-d*a for a,b in zip(f,palm))); return H(tuple(p-GRIP[0]*a-GRIP[1]*b for p,a,b in zip(at,f,n)),f,n,elbow,'hold',space=space)
def swing(times,pose):
    """key poses along an arc: times=[(t, how far 0..1), ...], pose(how far) -> a key pose. Adds poses on the way, so hands and feet don't cut the corner"""
    o=[]
    for (t,a),(u,b) in zip(times,times[1:]): o+=[(t+(u-t)*i/6,pose(a+(b-a)*(i/6)**2*(3-2*i/6))) for i in range(6 if a!=b else 1)]
    return o+[(times[-1][0],pose(times[-1][1]))]
def dumbbell(on=None,at=(0,0),half=.052,end=.072,grip=.13):
    """A hex dumbbell. on='hand.L' puts it in that hand. Without on it lies at (left, fwd) on the floor, handle pointing fwd"""
    s=2*half/math.sqrt(3); c=(0,0,0) if on else (*at,half); z=0 if on else 90; d=(grip+end)/2; k=dict(on=on) if on else {}
    P=[box('dumbbell',(end-.003*i,s,2*half-.0004*i),(c[0]+(0 if z else e*d),c[1]+(e*d if z else 0),c[2]),IRON,(60*i,0,z),**k) for e in(-1,1) for i in range(3)]
    return P+[dict(kind='roller',name='dumbbell',radius=.0145,length=grip+.02,at=c,rot=(0,0,z),color=STEEL,rough=.45,metal=.5,**k)]
def kettlebell(on='hands',at=(0,0),r=.108):
    """A kettlebell hanging from the hand or hands that hold it. on=None stands it on the floor at (left, fwd)"""
    h=0 if on else .275; k=dict(on=on) if on else {}; p=(lambda x,y,z:(on,(x,y,z))) if on else (lambda x,y,z:(at[0]+x,at[1]+y,h+z)); c=(0,0) if on else at; b=lambda u,v:bar('kettlebell',p(*u),p(*v),.0155,IRON,rough=.5)
    return [dict(kind='ball',name='kettlebell',radius=r,at=(*c,h-.275+r+.006),color=IRON,rough=.55,**k),dict(kind='roller',name='kettlebell',radius=.06,length=.026,at=(*c,h-.262),rot=(0,90,0),color=IRON,rough=.55,**k),
            b((-.106,0,0),(.106,0,0)),b((-.106,0,0),(-.08,0,-.105)),b((.106,0,0),(.08,0,-.105))]
def goblet(tilt=6,r=.093,color='#949ba5'):
    """A kettlebell at the chest, held by the two sides of its handle, bell down. tilt: degrees the top leans back to the chin. Light iron, so it shows against dark trousers.
    The fists sit halfway down the sides of the handle: 9.3 cm out from the middle, fingers round the back of it"""
    a=math.radians(tilt); fist=-.0565; p=lambda x,z:('hands',(x,-(z-fist)*math.sin(a),(z-fist)*math.cos(a))); b=lambda u,v:bar('kettlebell',p(*u),p(*v),.0155,color,rough=.5); f=-.161-r
    return [dict(kind='ball',name='kettlebell',radius=r,at=p(0,-.161)[1],on='hands',color=color,rough=.55),dict(kind='roller',name='kettlebell',radius=.055,ends=(p(0,f-.006),p(0,f+.02)),color=color,rough=.55),
            b((-.106,0),(.106,0)),b((-.106,0),(-.08,-.105)),b((.106,0),(.08,-.105))]
# ---- machines. The figure faces fwd with the middle of its hips at (0, 0, hip). lean: degrees the back rest tips back
def stack(at,by,rate,n=9,up=4,h=1.25):
    """a weight stack at (left, fwd). Its top plates rise rate metres for every metre that part travels"""
    x,y=at; P=[box('stack',(.30,.12,.034),(x,y,.12+.038*i),IRON,**(dict(geared=(by,(0,0,rate))) if i>=n-up else {})) for i in range(n)]
    return P+[bar('frame',(x+e*.10,y,.06),(x+e*.10,y,h),.010,STEEL,metal=.5,rough=.4) for e in(-1,1)]+[bar('cable',(x,y,.10),(x,y,h),.005,WIRE),box('frame',(.40,.16,.06),(x,y,.05)),box('frame',(.40,.12,.05),(x,y,h))]
def seat(hip,lean=0,depth=.42,back=.53,front=.31):
    """a seat pad with its top under the thighs, its edge at front, and a back rest along the back"""
    a=math.radians(lean); u=(-math.sin(a),math.cos(a)); f=(math.cos(a),math.sin(a)); t=hip-.095; m=.09+back/2; d=-.148
    P=[pad('seat',(.40,depth,.07),(0,front-depth/2,t-.035)),box('frame',(.07,.30,t-.10),(0,.06,(t-.02)/2))]
    return P+([pad('backrest',(.36,.07,back),(0,f[0]*d+u[0]*m,hip+f[1]*d+u[1]*m),(-lean,0,0))] if back else [])
def rest_post(hip,lean,up=.30):
    """what holds a tipped back rest up: from the middle of its back down to the beam"""
    a=math.radians(lean); p=lambda d,m:(0,math.cos(a)*d-math.sin(a)*m,hip+math.sin(a)*d+math.cos(a)*m); b=p(-.18,up); return [bar('frame',b,(0,b[1],.05),.028)]
def handles(hip,out=.27,fwd=.02):
    """a grip on each side of the seat"""
    return [bar('handle',(e*out,fwd-.09,hip),(e*out,fwd+.08,hip),.013,WIRE) for e in(-1,1)]+[bar('frame',(e*out,fwd-.09,hip),(e*.10,fwd-.09,hip-.16),.013) for e in(-1,1)]
def lat_pulldown(hip=.50,knees=.31,high=2.02,fwd=.16):
    """Bar in the hands, cable over a pulley, pad over the thighs"""
    y=.86; c=lambda a,b:bar('cable',a,b,.004,WIRE)
    return seat(hip,back=0)+[dict(kind='roller',name='thigh pad',radius=.055,length=.46,at=(0,knees,hip+.135),color=PAD,rough=.65),bar('frame',(0,knees,hip+.135),(0,y,hip+.135),.018),
      box('frame',(.08,1.10,.06),(0,.40,.03)),box('frame',(.08,.07,high+.08),(0,y+.13,(high+.08)/2)),box('frame',(.07,y+.20-fwd+.10,.07),(0,(y+.20+fwd-.10)/2,high+.10)),
      dict(kind='roller',name='pulley',radius=.05,length=.03,at=(0,fwd+.05,high+.03),color=WIRE),dict(kind='roller',name='pulley',radius=.05,length=.03,at=(0,y-.05,high+.03),color=WIRE),
      c(('hands',(0,0,0)),(0,fwd,high+.03)),c((0,fwd+.05,high+.08),(0,y-.05,high+.08)),c((0,y,high+.03),(0,y,1.25)),
      dict(kind='roller',name='bar',radius=.0145,length=.84,at=(0,0,0),on='hands',color=STEEL,metal=.5,rough=.45)]+[bar('bar',('hands',(e*.42,0,0)),('hands',(e*.54,0,-.06)),.0145,STEEL,metal=.5,rough=.45) for e in(-1,1)]+stack((0,y),'hands',.55)
def leg_press(hip=.48,lean=40):
    """A seat that stays put and a foot plate on a rail that slides away"""
    return seat(hip,lean,depth=.40,back=.74)+rest_post(hip,lean)+handles(hip-.02)+[box('plate',(.52,.42,.035),(0,.02,-.0175),IRON,on='feet',soft=.01),box('frame',(.07,.50,.05),(0,-.24,-.06),on='feet'),
      box('frame',(.10,1.86,.06),(0,.13,.03)),bar('frame',(-.10,.45,.11),(-.10,1.04,.11),.014,STEEL,metal=.5),bar('frame',(.10,.45,.11),(.10,1.04,.11),.014,STEEL,metal=.5),bar('frame',(-.10,.45,.05),(.10,.45,.05),.014),bar('frame',(-.10,1.04,.05),(.10,1.04,.05),.014)]+stack((0,-.80),'feet',.8)
def chest_press(hip=.50,hinge=(.36,.28,.10)):
    """Two upright handles on levers that hinge by the floor. The hands travel on an arc round the hinge: press_arc() gives it"""
    o,f,u=hinge; P=seat(hip,0,back=.50)+[box('frame',(.80,.07,.06),(0,f,.05)),box('frame',(.08,1.20,.06),(0,-.10,.03)),box('frame',(.07,.07,1.0),(0,-.235,.5))]
    for s,e in(('L',1),('R',-1)): P+=[dict(kind='roller',name='handle',radius=.0145,length=.13,at=(0,0,0),on='hand.'+s,color=WIRE),bar('lever',(e*o,f,u),('hand.'+s,(0,.07,0)),.020,rigid=True),bar('lever',('hand.'+s,(-.06,.07,0)),('hand.'+s,(.06,.07,0)),.014)]+[bar('lever',('hand.'+s,(x,0,0)),('hand.'+s,(x,.07,0)),.012) for x in(-.06,.06)]
    return P+stack((0,-.42),'hands',.6)
def leg_extension(hip=.60,lean=12,thigh=.417,side=-1):
    """A padded lever in front of the ankles, hinged at the knee. side: which side the lever is on, -1 the right"""
    x=side*.24
    return seat(hip,lean)+rest_post(hip,lean)+handles(hip-.02)+[dict(kind='roller',name='ankle pad',radius=.048,length=.40,at=(0,.108,-.335),on='shins',color=PAD,rough=.65),bar('lever',('shins',(x,0,0)),('shins',(x,.108,-.335)),.020),bar('lever',('shins',(x,.108,-.335)),('shins',(0,.108,-.335)),.014),
      dict(kind='roller',name='hinge',radius=.055,length=.05,at=(x*1.12,thigh,hip-.01),color=IRON),box('frame',(.05,.07,hip-.02),(x*1.12,thigh,(hip-.02)/2)),box('frame',(abs(x)+.06,.07,.05),(x*.56,thigh,.03)),box('frame',(.08,1.25,.06),(0,-.12,.03))]+stack((0,-.58),'feet',.45)
def cable_row(hip=.47,foot=(.13,.785,.285),slope=65,pulley=(1.01,.65)):
    """A low cable with a close V-handle and two foot plates. foot: the ankle (out, fwd, up). slope: degrees the plates lean, 90 = upright. pulley: (fwd, up)"""
    a=math.radians(slope); toe,sole=(math.cos(a),math.sin(a)),(math.sin(a),-math.cos(a)); f,u=pulley; c=lambda i:foot[1+i]+sole[i]*.089+toe[i]*.055; hand=lambda s,x:('hand.'+s,(x,0,0)); ring=('hands',(0,.165,-.008))      # .089: ankle to sole, plus half a plate
    return seat(hip,depth=.50,back=0,front=.30)+[dict(kind='roller',name='handle',radius=.0145,length=.136,at=(0,0,0),on='hand.'+s,color=WIRE) for s in 'LR']+[bar('handle',hand(s,x),ring,.008,STEEL,metal=.5,rough=.4) for s in 'LR' for x in(-.068,.068)]+[
      bar('cable',ring,(0,f,u),.005,WIRE),dict(kind='roller',name='pulley',radius=.05,length=.03,at=(0,f+.03,u-.05),color=WIRE)]+[box('foot plate',(.15,.30,.03),(e*(foot[0]+.008),c(0),c(1)),IRON,(-slope,0,0),soft=.01) for e in(-1,1)]+[
      box('frame',(.40,.05,.05),(0,.90,.24)),box('frame',(.07,.05,.24),(0,.90,.12)),box('frame',(.08,1.45,.06),(0,.42,.03)),box('frame',(.07,.05,u+.03),(0,f+.04,(u+.03)/2))]+stack((0,1.18),'hands',1.)
