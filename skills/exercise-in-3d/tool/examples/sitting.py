# Template for sitting: thighs flat on the seat, feet on the floor, hands on the thighs, one slow breath and nod.
from solver import Move,H,K
from equipment import seat
rest=H((.165,.235,.632),(-.06,1,-.10),(0,-.10,-1),(.8,-.7,.1),'soft',space='world')
MOVE=Move('sitting','Sitting tall',5,view=dict(az=50,el=8,height=1.6,target=(0,-.10,.64)),both=[(0,rest)],
 body=[(0,(0,0,.50,0,0,0))],spine=[(0,(6,0,0)),(1.5,(-2,0,0)),(3,(-2,0,0))],head=[(0,(14,0,0)),(1.5,(-2,0,0)),(3,(-2,0,0))],breath=[(0,0),(1.5,1),(3,1)],
 feet=[(0,K((.13,.42,.07),toe=(.1,1,0),knee=(.1,1,.6)))],props=seat(.50,back=0),rules=[('pelvis','seat',1.5),('hand.L','thigh.L',1.5),('hand.R','thigh.R',1.5),('foot.L','floor',1.)])
