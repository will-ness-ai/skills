from solver import Move,H,K
# Forearms on the door frame, one foot through. The body drifts forward until the chest opens.
a=H((.47,.080,1.60),(.0,.02,1),(0,1,0),(.35,-.1,-1),'flat',space='world')
MOVE=Move('posture-6','Doorway chest stretch',7,view=dict(az=132,el=7,height=2.45,target=(0,-.14,1.08)),work=('chest','front of shoulders'),both=[(0,a)],
 body=[(0,(0,-.03,.856,3,0,0)),(.5,(0,-.03,.856,3,0,0)),(2.6,(0,.12,.842,4,0,0)),(4.6,(0,.12,.842,4,0,0)),(6.6,(0,-.03,.856,3,0,0))],spine=[(0,(0,0,0))],
 footL=[(0,K((.10,.225,.075),toe=(.08,1,0),knee=(0,1,.2)))],footR=[(0,K((.10,-.20,.125),toe=(.15,1,-.35),sole=(0,-.35,-1),knee=(0,1,.2)))],
 rules=[('forearm.L','frame',1.6),('forearm.R','frame',1.6),('hand.L','frame',1.2),('hand.R','frame',1.2),('foot.L','floor',1),('foot.R','floor',1)],
 props=[dict(kind='box',name='frame',size=(.10,.12,2.16),at=(x,.17,1.08),color='#b98d5e') for x in(-.50,.50)]+[dict(kind='box',size=(1.10,.12,.10),at=(0,.17,2.21),color='#b98d5e')])
