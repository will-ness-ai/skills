import kettlebell_deadlift as K, copy
from solver import Move
M=K.MOVE; MOVE=Move('t','t',M.T,view=M.view,stance=M.stance,props=M.props,**{**{k:v for k,v in M.ch.items() if v},'pelvis':[(t,(a,b,c-.05 if c<-.2 else c)) for t,(a,b,c) in M.ch['pelvis']]})
