import dumbbell_curl as K
from solver import Move,K as F
M=K.MOVE; MOVE=Move('t','t',M.T,view=M.view,props=M.props,**{k:v for k,v in M.ch.items() if v and k!='pelvis'},body=[(0,(0,0,.99,0,0,0))],feet=[(0,F((.13,.0,.17),toe=(.1,1,0)))])
