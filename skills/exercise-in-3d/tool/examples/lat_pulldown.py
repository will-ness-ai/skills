# Lat pulldown: the bar comes to the upper chest, elbows down. Rules and sources are in lat_pulldown.json.
from solver import Move,K
from equipment import lat_pulldown,holding,swing
HIP=.50
def hand(k): return holding((.33,.13+.05*k,1.53-.53*k),(0,.25-.25*k,1),(0,1,-.1),(1,-.3+.1*k,-.6-.4*k))
MOVE=Move('lat-pulldown','Lat pulldown',5.8,view=dict(az=58,el=6,height=2.35,target=(0,-.25,1.08)),both=swing([(0,0),(.5,0),(1.9,1),(2.5,1),(4.9,0)],hand),
 body=[(0,(0,0,HIP,-10,0,0))],head=[(0,(-2,0,0)),(1.9,(4,0,0)),(2.5,(4,0,0))],feet=[(0,K((.14,.40,.07),toe=(.1,1,0),knee=(.1,1,.6)))],props=lat_pulldown(HIP))
