# Seated chest press: levers hinge by the floor, hands push out from mid-chest. Rules and sources are in chest_press.json.
import math
from solver import Move,H,K
from equipment import chest_press,holding,swing
HIP,HINGE=.50,(.36,.28,.10)
def hand(k):
    o,f=.29-.11*k,.25+.30*k; L=.80; u=HINGE[2]+math.sqrt(L*L-(o-HINGE[0])**2-(f+.07-HINGE[1])**2)                # on the lever's arc
    return holding((o,f,u),(0,1,0),(-1,0,0),(.7,-.5,-1.1+.3*k))
MOVE=Move('chest-press','Chest press',5.6,view=dict(az=52,el=8,height=1.75,target=(0,-.02,.72)),both=swing([(0,0),(.4,0),(1.8,1),(2.4,1),(4.8,0)],hand),
 body=[(0,(0,0,HIP,0,0,0))],spine=[(0,(-6,0,0))],head=[(0,(6,0,0))],feet=[(0,K((.15,.43,.07),toe=(.12,1,0),knee=(.1,1,.6)))],props=chest_press(HIP,HINGE))
