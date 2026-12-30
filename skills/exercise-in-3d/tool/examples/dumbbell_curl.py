# Two dumbbells, elbows by the ribs, both arms together. Rules and sources are in dumbbell_curl.json.
import math
from solver import Move,H
from equipment import dumbbell,swing
def curl(k):
    b=math.radians(12+118*k); s,c=math.sin(b),math.cos(b); w=.7*max(0,1-1.6*k)+.25; arm=(.155-.035*k,.02+.514*s,-.486-.514*c)     # b: elbow bend, w: how far the palm still faces the thigh
    return H(arm,(.06,s,-c),(-w,c*(1-w),s*(1-w)),(.25,-c-.2,-s),'hold',space='arm')
MOVE=Move('dumbbell-curl','Dumbbell curl',5.6,view=dict(az=42,el=5,height=1.95,target=(0,0,.88)),stance=(.13,8),
 both=swing([(0,0),(.4,0),(1.8,1),(2.4,1),(4.8,0)],curl),pelvis=[(0,(0,0,-.012))],spine=[(0,(1,0,0))],head=[(0,(4,0,0))],props=dumbbell('hand.L')+dumbbell('hand.R'))
