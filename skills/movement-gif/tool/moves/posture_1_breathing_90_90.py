from solver import Move,H,K
# Lying, hips and knees at 90, calves on a chair, elbows on the floor. One hand on the belly, one on the ribs.
# 0.0-2.6 breath in, both hands ride up | 2.6-3.1 pause | 3.1-6.6 long breath out | then rest
belly=lambda u:H((.10,-.165,.290+u),(-1,.12,-.06),(-.04,0,-1),(1.5,-.1,-1),'rest',space='world')
ribs=lambda u:H((.10,-.325,.293+u),(-1,.10,-.06),(-.04,0,-1),(1.5,-.1,-1),'rest',space='world')
foot=K((.09,.44,.548),toe=(.1,.1,1),sole=(0,1,-.1),knee=(.03,-.1,1))
MOVE=Move('posture-1','90-90 breathing',7,view=dict(az=112,el=26,height=1.55,target=(0,.06,.30)),work=('ribs','deep belly'),
 L=[(0,belly(0)),(2.6,belly(.016)),(3.1,belly(.016)),(6.6,belly(0))],R=[(0,ribs(0)),(2.6,ribs(.016)),(3.1,ribs(.016)),(6.6,ribs(0))],breath=[(0,0),(2.6,1.6),(3.1,1.6),(6.6,0)],
 body=[(0,(0,0,.105,-92,0,0))],spine=[(0,(2,0,0))],head=[(0,(4,0,0))],feet=[(0,foot)],
 props=[dict(kind='box',name='chair',size=(.44,.42,.05),at=(0,.355,.425),color='#b98d5e')]+[dict(kind='box',name='chair leg',size=(.04,.04,.40),at=(x,y,.20),color='#8d6a45') for x in(-.19,.19) for y in(.175,.535)]
  +[dict(kind='box',name='towel',size=(.30,.26,.06),at=(0,-.68,.03),color='#cdbfa6')],
 rules=[('hand.L','torso',.6),('hand.R','torso',.6),('uparm.L','floor',8),('uparm.R','floor',8),('back','floor',.5),('pelvis','floor',1.5),('head','towel',.6),('shin.L','chair',.6),('shin.R','chair',.6)])
