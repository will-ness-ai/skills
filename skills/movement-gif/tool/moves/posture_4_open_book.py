from solver import Move,H,K
# On the right side, knees stacked, head on a pillow, both arms straight out in front, palms together.
# 0.0-0.4 closed | 0.4-1.9 top arm lifts to the ceiling | 1.9-3.4 chest and eyes turn, arm opens behind | 3.4-4.9 hold | 4.9-7.8 the same way back
low=H((.44,.56,.05),(0,1,0),(-.5,0,.85),(-1,0,-.12),'soft',space='world')
# the top arm is keyed as a direction from its own shoulder (out, fwd, up), so it stays long and swings with the chest
arm=lambda d,n,l=.978:H(tuple(l*x/sum(y*y for y in d)**.5 for x in d),d,n,(.1,-.2,-1),'flat',space='arm')
top=arm((-.52,1,-.03),(-1,-.42,0),.97); mid=arm((.80,.60,.0),(-.6,.8,0)); opn=arm((.97,-.22,.04),(.22,.97,0))
SC,SO=(6,15.5,0),(0,5,22)
MOVE=Move('posture-4','Open book',8,view=dict(az=40,el=34,height=1.82,target=(-.20,-.08,.33)),work=('upper back','chest'),
 R=[(0,low)],L=[(0,top),(.4,top),(1.9,mid),(3.4,opn),(4.9,opn),(6.4,mid),(7.8,top)],
 body=[(0,(0,0,.172,0,-90,0))],spine=[(0,SC),(1.0,SC),(3.4,SO),(4.9,SO),(7.3,SC)],upper=[(0,(0,0,0)),(1.0,(0,0,0)),(3.4,(-4,0,36)),(4.9,(-4,0,36)),(7.3,(0,0,0))],
 head=[(0,(4,-26,0)),(1.0,(4,-26,0)),(1.9,(1,-25,9)),(3.4,(-6,3,26)),(4.9,(-6,3,26)),(6.4,(1,-25,9)),(7.3,(4,-26,0))],
 footL=[(0,K((.42,.40,.250),toe=(.1,1,0),sole=(1,0,-.1),knee=(-1,.6,0)))],footR=[(0,K((-.42,.40,.080),toe=(-.1,1,0),sole=(-1,0,-.1),knee=(1,.6,0)))],
 props=[dict(kind='box',name='pillow',size=(.28,.42,.18),at=(-.75,.05,.09),color='#cdbfa6')],
 rules=[('hand.R','floor',2.6),('head','pillow',1.),('pelvis','floor',1.6),('thigh.R','floor',1.2),('hand.L','hand.R',3.5,0,.4),('thigh.L','thigh.R',1.5),('elbow.L','bend',30)],allow={'head in pillow':2.8})  # a pillow gives a little
