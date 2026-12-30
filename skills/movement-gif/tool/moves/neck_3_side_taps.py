from solver import Move
from prone import PRONE
from dumbbell import dumbbell
# 0.0-0.5 side of the forehead on the dumbbell, face turned left | 0.5-1.8 lift through the middle | 2.0 face forward | 2.2-3.5 lower on the other side | 3.5-4.0 tap | back
f=lambda v,s:(v[0],s*v[1],s*v[2])
HL,HU=(2,-14,56),(-32,0,0); UL,UU=(-12.5,0,6),(-24,0,0)
def tr(lo,up): return [(0,f(lo,1)),(.5,f(lo,1)),(2.,up),(3.5,f(lo,-1)),(4.,f(lo,-1)),(5.5,up)]
MOVE=Move('neck-3','Side taps',7,view=dict(az=28,el=20,height=1.0,target=(0,-.52,.17)),work=('neck',),**PRONE,
 upper=tr(UL,UU),head=tr(HL,HU),props=dumbbell(0,.70),rules=[('head','dumbbell',1.,0,.5),('head','dumbbell',1.,3.5,4.),('torso','floor',1.5),('foot.L','floor',1.5),('hand.L','hand.R',2.)])
