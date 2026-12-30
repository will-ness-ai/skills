from solver import Move,H,K
# Lying down, close on the head: chin slides out, then draws straight back and the back of the neck gets long.
rest=H((.33,-.02,.055),(.12,1,0),(0,0,-1),(.8,-.3,-.35),'soft',space='world')
foot=K((.13,.42,.075),toe=(.05,1,0),sole=(0,0,-1),knee=(0,.3,1))
MOVE=Move('posture-3','Lying chin tuck',6,view=dict(az=78,el=7,height=.95,target=(0,.50,.17)),work=('deep neck',),both=[(0,rest)],
 body=[(0,(0,0,.10,-92,0,0))],spine=[(0,(2,0,0))],head=[(0,(-6,0,0)),(.5,(-6,0,0)),(1.8,(12,0,0)),(4.4,(12,0,0))],glide=[(0,8),(.5,8),(1.8,-9),(4.4,-9)],feet=[(0,foot)],
 rules=[('head','towel',1.),('torso','floor',.8),('hand.L','floor',1)],props=[dict(kind='box',name='towel',size=(.34,.30,.05),at=(0,-.70,.025),color='#cdbfa6')])
