from solver import Move,H
# Back against the wall, arms in a goalpost, sliding up and down without leaving the wall.
lo=H((.46,-.115,.12),(.05,-.02,1),(0,1,0),(.35,-.6,-1),'open'); hi=H((.24,-.055,.50),(-.05,-.02,1),(0,1,0),(1,-.5,-.4),'open')
MOVE=Move('posture-5','Wall angels',6,view=dict(az=28,el=5,height=2.35,target=(0,0,1.03)),stance=(.13,6),work=('shoulder blades','upper back'),both=[(0,lo),(.4,lo),(2.7,hi),(3.3,hi),(5.6,lo)],
 pelvis=[(0,(0,-.055,-.004))],spine=[(0,(-4,0,0))],head=[(0,(3,0,0))],glide=[(0,-13)],
 rules=[('head','wall',1.5),('torso','wall',1.5),('pelvis','wall',1.5)]+[(p+s,'wall',2.) for s in('.L','.R') for p in('hand','forearm','uparm')],allow={'forearm.L in wall':1.6,'forearm.R in wall':1.6},
 props=[dict(kind='box',name='wall',size=(1.7,.05,2.15),at=(0,-.22,1.075),color='#dccfb8')])
