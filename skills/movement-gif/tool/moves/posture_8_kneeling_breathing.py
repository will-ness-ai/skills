from solver import Move,H,K
# Sitting on the heels, folded over the thighs, forehead low, arms long on the floor.
# 0.0-2.6 breath in, the back widens and lifts | 2.6-3.1 pause | 3.1-6.5 long breath out, sink
h=H((.19,.60,.035),(-.05,1,-.03),(0,0,-1),(1,.06,.35),'flat',space='world')
A,Bq=(0,-.33,.262,70,0,0),(0,-.33,.265,70,0,0)
MOVE=Move('posture-8','Kneeling back breathing',7,view=dict(az=66,el=14,height=1.7,target=(0,-.05,.24)),work=('back ribs',),both=[(0,h)],
 body=[(0,A),(2.6,Bq),(3.1,Bq),(6.5,A)],spine=[(0,(34,0,0)),(2.6,(37,0,0)),(3.1,(37,0,0)),(6.5,(34,0,0))],head=[(0,(-2,0,0))],breath=[(0,0),(2.6,1.4),(3.1,1.4),(6.5,0)],
 feet=[(0,K((.13,-.385,.095),toe=(0,-1,-.8),sole=(0,-.8,1),knee=(.35,1,.85)))],
 rules=[('hand.L','floor',1),('hand.R','floor',1),('shin.L','floor',1),('shin.R','floor',1),('head','floor',4),('foot.L','floor',1),('thigh.L','foot.L',3),('torso','thigh.L',2)],
 allow={'torso stretched (faces)':150,'thigh.L stretched (faces)':50,'thigh.R stretched (faces)':50,'toes pointed.L':75,'toes pointed.R':75,'knee bend.L':162,'knee bend.R':162,'hip bend.L':145,'hip bend.R':145})
