import chest_press as K
from solver import Move
from equipment import holding
M=K.MOVE; h=lambda k:holding((.29-.11*k,.25+.30*k,.86),(0,1,0),(-1,0,0),(.8,-.6,-.4)); MOVE=Move('t','t',M.T,view=M.view,props=M.props,**{**{k:v for k,v in M.ch.items() if v and k not in 'LR'},'both':[(0,h(0)),(1.8,h(1)),(2.4,h(1)),(4.8,h(0))]})
