# Seated cable row, close V-handle. Rules and sources are in seated_cable_row.json.
from solver import Move,K
from equipment import cable_row,holding,swing
HIP=.47
ANKLE,TOE,SOLE=(.13,.785,.285),(.10,.42,.91),(0,.91,-.42)
def hand(k): return holding((.066,.603-.383*k,.672+.02*k),(-.34*k,1,-.06),(-1,0,0),(.45+.08*k,-1,-.9+.4*k))
MOVE=Move('seated-cable-row','Seated cable row',5.8,view=dict(az=64,el=8,height=1.60,target=(0,-.50,.70)),both=swing([(0,0),(.5,0),(1.8,1),(2.6,1),(5.0,0)],hand),
 body=[(0,(0,0,HIP,0,0,0))],spine=[(0,(-2,0,0))],upper=[(0,(4,0,0)),(.5,(4,0,0)),(1.8,(-4,0,0)),(2.6,(-4,0,0)),(5.0,(4,0,0))],head=[(0,(0,0,0))],
 feet=[(0,K(ANKLE,toe=TOE,sole=SOLE,knee=(.1,.2,1)))],props=cable_row(HIP,ANKLE))
