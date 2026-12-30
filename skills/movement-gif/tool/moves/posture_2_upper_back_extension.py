from solver import Move,H,K
# Hips down, knees bent, a firm towel roll across the shoulder blades, hands holding the head.
# 0.0-0.6 head and chest level | 0.6-2.6 lean back over the roll | 2.6-3.6 hold, breathe out | 3.6-5.6 come back up
h=H((.075,-.125,.05),(-.80,-.05,.45),(-.1,1,.1),(1,.55,.1),'rest',space='head')
foot=K((.13,.42,.075),toe=(.05,1,0),sole=(0,0,-1),knee=(0,.3,1))
MOVE=Move('posture-2','Upper-back extension',6,view=dict(az=72,el=9,height=1.6,target=(0,.12,.30)),work=('upper back','chest'),both=[(0,h)],
 body=[(0,(0,0,.105,-81.5,0,0)),(.6,(0,0,.105,-81.5,0,0)),(2.6,(0,0,.114,-77.5,0,0)),(3.6,(0,0,.114,-77.5,0,0)),(5.6,(0,0,.105,-81.5,0,0))],spine=[(0,(2,0,0))],upper=[(0,(10,0,0)),(.6,(10,0,0)),(2.6,(-22,0,0)),(3.6,(-22,0,0)),(5.6,(10,0,0))],head=[(0,(12,0,0)),(.6,(12,0,0)),(2.6,(9,0,0)),(3.6,(9,0,0)),(5.6,(12,0,0))],feet=[(0,foot)],
 props=[dict(kind='roller',name='towel roll',radius=.045,length=.62,at=(0,-.38,.045),color='#d9b48a')],
 rules=[('pelvis','floor',1),('torso','towel roll',1.),('hand.L','head',.8),('hand.R','head',.8),('foot.L','floor',1),('foot.R','floor',1),('head','floor',9,2.6,3.6)],allow={'torso in towel roll':2.4})
