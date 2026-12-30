from solver import Move
from prone import PRONE
from equipment import dumbbell
# Face down, hands behind the low back, chest a little off the floor. A dumbbell stands under the face.
# 0.0-0.5 chin on the dumbbell | 0.5-1.5 lift | 1.5-2.6 tuck, forehead comes down | 2.6-3.1 forehead on it | 3.1-4.1 lift | 4.1-5.2 chin comes down
CH,UP,FH=(-40,0,0),(-32,0,0),(18,0,0); LO,HI,LF=(-14,0,0),(-24,0,0),(-19,0,0)
MOVE=Move('chin-to-forehead','Chin to forehead',5.2,view=dict(az=68,el=10,height=1.08,target=(0,-.45,.17)),**PRONE,
 upper=[(0,LO),(.5,LO),(1.5,HI),(2.6,LF),(3.1,LF),(4.1,HI)],head=[(0,CH),(.5,CH),(1.5,UP),(2.6,FH),(3.1,FH),(4.1,UP)],
 props=dumbbell(at=(0,.827),half=.062,end=.085,grip=.125),rules=[('head','dumbbell',1.,0,.5),('head','dumbbell',1.,2.6,3.1),('torso','floor',1.5),('foot.L','floor',1.5),('hand.L','hand.R',2.)])
