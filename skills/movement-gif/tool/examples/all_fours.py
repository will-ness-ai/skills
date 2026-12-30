# Template for hands and knees: hands under the shoulders, knees under the hips, back flat.
from solver import Move,H,K
from supine import MAT
h=H((.19,.44,.042),(.02,1,-.035),(0,0,-1),(.5,-1,.1),'rest',space='world')
MOVE=Move('example-all-fours','Hands and knees',5,view=dict(az=72,el=8,height=1.65,target=(0,-.10,.36)),both=[(0,h)],props=[MAT],
 body=[(0,(0,0,.52,78.2,0,0))],spine=[(0,(8,0,0))],upper=[(0,(-10,0,0))],head=[(0,(-4,0,0))],
 feet=[(0,K((.12,-.385,.095),toe=(0,-1,-.80),sole=(0,-.80,1),knee=(0,1,-.3)))],
 rules=[('hand.L','mat',1),('hand.R','mat',1),('shin.L','mat',1),('shin.R','mat',1),('elbow.L','bend',20),('elbow.R','bend',20)])
