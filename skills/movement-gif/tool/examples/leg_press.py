# Seated leg press: the seat stays, the foot plate slides away. Rules and sources are in leg_press.json.
from solver import Move,K
from equipment import leg_press,holding,swing
HIP,LEAN=.48,40
def feet(k): return K((.13,.565+.245*k,HIP+.10),toe=(.12,.24,1),sole=(0,1,-.24),knee=(.12,-.1,1))
MOVE=Move('leg-press','Leg press',5.8,view=dict(az=68,el=10,height=1.95,target=(0,-.08,.62)),both=[(0,holding((.27,.02,HIP-.04),(0,0,-1),(-1,0,0),(.6,-1,.1)))],
 body=[(0,(0,0,HIP,-LEAN,0,0))],spine=[(0,(-6,0,0))],head=[(0,(-3,0,0))],feet=swing([(0,0),(.4,0),(1.9,1),(2.5,1),(5.0,0)],feet),props=leg_press(HIP,LEAN))
