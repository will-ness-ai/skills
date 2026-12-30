from solver import Move,H,K
# Long arms, feet just off the floor. Shoulders ease up by the ears as everything lets go.
h=H((.23,.0,2.05),(0,.05,1),(0,1,0),(1,-.2,0),'fist',space='world')
MOVE=Move('posture-10','Dead hang',6,view=dict(az=30,el=3,height=2.55,target=(0,0,1.13)),work=('lats','shoulders','grip'),both=[(0,h)],
 body=[(0,(0,0,1.06,0,0,0)),(1.5,(0,.012,1.035,-1.5,0,0)),(3,(0,.0,1.03,0,0,0)),(4.5,(0,-.012,1.035,1.5,0,0))],head=[(0,(4,0,0))],
 feet=[(0,K((.085,-.03,.25),toe=(.05,.7,-.75),sole=(0,-.75,-.7),knee=(0,1,.1))),(1.5,K((.085,.0,.225),toe=(.05,.7,-.75),sole=(0,-.75,-.7),knee=(0,1,.1))),(3,K((.085,-.03,.22),toe=(.05,.7,-.75),sole=(0,-.75,-.7),knee=(0,1,.1))),(4.5,K((.085,-.06,.225),toe=(.05,.7,-.75),sole=(0,-.75,-.7),knee=(0,1,.1)))],
 rules=[('hand.L','bar',.8),('hand.R','bar',.8)],allow={'hand.L in bar':2.0,'hand.R in bar':2.0},
 props=[dict(kind='roller',name='bar',radius=.017,length=1.16,at=(0,.03,2.12),color='#4a5058')]+[dict(kind='box',name='post',size=(.06,.06,2.19),at=(x,.03,1.095),color='#6b737c') for x in(-.58,.58)])
