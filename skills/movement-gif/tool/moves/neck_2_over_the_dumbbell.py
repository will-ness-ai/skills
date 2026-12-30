from solver import Move
from prone import PRONE
from dumbbell import dumbbell
# 0.0-0.5 head low on the left of the dumbbell, face turned away | 0.5-1.8 lift | 1.8-2.2 up and over the middle | 2.2-3.5 lower on the right | 3.5-4.0 low | the same way back
f=lambda v,s:(v[0],s*v[1],s*v[2])
HL,HU=(7,35,52),(-34,0,0); UL,UU=(5,7,8),(-26,0,0); SL,SU=(0,3,0),(0,0,0)
def tr(lo,up): return [(0,f(lo,1)),(.5,f(lo,1)),(2.,up),(3.5,f(lo,-1)),(4.,f(lo,-1)),(5.5,up)]
P={**PRONE,'spine':tr(SL,SU)}
MOVE=Move('neck-2','Over the dumbbell',7,view=dict(az=28,el=20,height=1.0,target=(0,-.52,.17)),work=('neck','upper back'),**P,
 upper=tr(UL,UU),head=tr(HL,HU),props=dumbbell(0,.70),rules=[('head','floor',2.5,0,.5),('head','floor',2.5,3.5,4.),('torso','floor',1.5),('foot.L','floor',1.5),('hand.L','hand.R',2.)])
