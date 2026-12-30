from solver import Move,H,K
# On the right side, head on a pillow, lower arm resting in front, top arm long overhead.
# 0.0-2.6 breath in, upper ribs lift and the arm reaches | 2.6-3.1 pause | 3.1-6.5 long breath out
low=H((.44,.50,.05),(0,1,0),(-.5,0,.85),(-1,0,-.12),'soft',space='world')
# the top arm is a direction from its own shoulder (out, fwd, up): long, past the ear, clear of the face
reach=lambda o:H((o,.22,.93),(o*.6,.2,1),(-.75,.6,0),(.8,.5,0),'open',space='arm')
a,b=(6,15.5,0),(6,19,0)
MOVE=Move('posture-7','Side-lying breathing',7,view=dict(az=14,el=26,height=1.95,target=(-.22,.02,.2)),work=('side ribs',),
 R=[(0,low)],L=[(0,reach(.22)),(2.6,reach(.27)),(3.1,reach(.27)),(6.5,reach(.22))],breath=[(0,0),(2.6,1.2),(3.1,1.2),(6.5,0)],
 body=[(0,(0,0,.172,0,-90,0))],spine=[(0,a),(2.6,b),(3.1,b),(6.5,a)],head=[(0,(4,-31,0)),(2.6,(4,-39,0)),(3.1,(4,-39,0)),(6.5,(4,-31,0))],
 footL=[(0,K((.42,.40,.250),toe=(.1,1,0),sole=(1,0,-.1),knee=(-1,.6,0)))],footR=[(0,K((-.42,.40,.080),toe=(-.1,1,0),sole=(-1,0,-.1),knee=(1,.6,0)))],
 props=[dict(kind='box',name='pillow',size=(.28,.42,.18),at=(-.75,.05,.09),color='#cdbfa6')],
 rules=[('hand.R','floor',2.6),('head','pillow',1.),('pelvis','floor',1.2),('thigh.R','floor',1.2),('thigh.L','thigh.R',1.5),('elbow.L','bend',35)])
