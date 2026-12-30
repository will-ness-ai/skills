# Goblet squat. Rules and sources are in goblet_squat.json. A kettlebell held by the sides of its handle, bell down, against the chest.
import math
from solver import Move
from equipment import goblet,holding,swing
LEAN,TILT=20,6                                      # degrees the trunk tips forward at the bottom; the handle tips back towards the chin
FIST=-.0565                                         # where the fists sit on the kettlebell: halfway down the two sides of the handle (0 = the top bar)
BELL=((.262,-.102),(.264,-.098))                    # middle of the bell from between the shoulders (fwd, up), in the chest's own frame: standing, at the bottom
def mix(a,b): return lambda k:tuple(x+(y-x)*k for x,y in zip(a,b))
def hold(k):
    a=math.radians(TILT+LEAN*k); s,c=math.sin(a),math.cos(a); d=.161+FIST; y,z=mix(*BELL)(k); at=(.093,y-d*s,z+d*c)
    return holding(at,(0,c,s),(-.97,-.24*s,.24*c),mix((.17,-.1,-1),(.10,.1,-1))(k),space='chest')       # fingers go round the sides of the handle, elbows point down
def sit(k): return (0,-.19*k**.75,.002-.50*k)       # the hips go back a little sooner than down, so the shins don't tip too far
T=[(0,0),(.6,0),(2.4,1),(3.1,1),(4.6,0)]
MOVE=Move('goblet-squat','Goblet squat',5.6,view=dict(az=60,el=6,height=1.95,target=(0,.02,.84)),stance=(.21,26),
 both=swing(T,hold),pelvis=swing(T,sit),hips=swing(T,mix((0,0,0),(LEAN+2,0,0))),spine=swing(T,mix((0,0,0),(-2,0,0))),head=swing(T,mix((2,0,0),(-16,0,0))),props=goblet(TILT))
