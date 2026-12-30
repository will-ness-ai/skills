# Seated leg extension machine. Rules and sources are in leg_extension.json.
import math
from solver import Move,K
from equipment import leg_extension,holding,swing
HIP,LEAN=.60,12
def feet(k):
    a=math.radians(-8+88*k); s,c=math.sin(a),math.cos(a); return K((.12,.417+.420*s,HIP-.01-.420*c),toe=(.06,c,s),sole=(0,s,-c),knee=(0,.6,1))      # a: shin off straight down
MOVE=Move('leg-extension','Leg extension',5.4,view=dict(az=70,el=10,height=1.75,target=(0,-.12,.72)),both=[(0,holding((.27,.02,HIP-.02),(0,0,-1),(-1,0,0),(.5,-1,.2)))],
 body=[(0,(0,0,HIP,-LEAN,0,0))],spine=[(0,(-6,0,0))],head=[(0,(8,0,0))],feet=swing([(0,0),(.4,0),(1.7,1),(2.4,1),(4.6,0)],feet),props=leg_extension(HIP,LEAN))
