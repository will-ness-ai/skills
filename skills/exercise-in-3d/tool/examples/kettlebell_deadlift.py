# A hinge: the hips go back, the arms hang, the back stays long. Rules and sources are in kettlebell_deadlift.json.
import math
from solver import Move,H
from equipment import kettlebell,swing
LEAN=60                                                                                                    # how far the trunk tips forward
def hang(k):
    a=math.radians(LEAN*k+23-19*k); s,c=math.sin(a),math.cos(a); l=.991/math.hypot(1,.33); return H((-.33*l,s*l,-c*l),(0,s,-c),(0,-c,-s),(1,-.3*c,.2),'hold',space='arm')      # long arms that hang straight down, however far the trunk leans
def mix(a,b): return lambda k:tuple(x+(y-x)*k for x,y in zip(a,b))
T=[(0,0),(.5,0),(2.1,1),(2.7,1),(4.3,0)]
MOVE=Move('kettlebell-deadlift','Kettlebell deadlift',5.4,view=dict(az=68,el=6,height=1.95,target=(0,.02,.84)),stance=(.22,20),
 both=swing(T,hang),pelvis=swing(T,mix((0,0,-.012),(0,-.24,-.215))),hips=swing(T,mix((0,0,0),(LEAN+2,0,0))),spine=swing(T,mix((0,0,0),(-2,0,0))),head=swing(T,mix((2,0,0),(-18,0,0))),props=kettlebell())
