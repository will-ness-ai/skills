# Template for kneeling: hips over the knees, shins on the floor, one slow reach overhead.
from solver import Move,H,K
s=H((.245,.045,-.485),(.02,.15,-1),(-1,.1,0),(.5,-.85,0),'soft'); up=H((.17,.03,.56),(-.05,.1,1),(0,1,-.05),(1,.1,0),'open'); m=H((.30,.42,.0),(.1,1,.1),(-.6,.1,-.7),(.6,-.3,-.7),'soft')
MOVE=Move('example-kneeling','Kneeling reach',5,view=dict(az=50,el=6,height=2.0,target=(0,0,.85)),both=[(0,s),(1,m),(2,up),(3,up),(4,m)],
 body=[(0,(0,0,.505,0,0,0))],feet=[(0,K((.12,-.385,.105),toe=(0,-1,-.72),sole=(0,-.72,1),knee=(0,1,-.3)))])
