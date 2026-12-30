import dumbbell_curl as K
from solver import Move
M=K.MOVE; MOVE=Move('t','t',M.T,view=dict(az=0,el=5,height=.86,target=(0,0,1.0)),stance=M.stance,props=M.props,**{k:v for k,v in M.ch.items() if v})
