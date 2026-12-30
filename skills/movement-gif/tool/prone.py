"""Shared start for the face-down neck moves: chest just off the floor, hands resting one on the other behind the low back."""
from solver import H,K
HAND_L=H((.085,-.147,.050),(-1,-.04,-.25),(.02,-1,.05),(1,-.25,.1),'rest',space='pelvis')
HAND_R=H((.088,-.199,.050),(-1,-.04,-.25),(.02,-1,.05),(1,-.25,.1),'rest',space='pelvis')
FOOT=K((.105,-.830,.094),toe=(.03,-1,-.80),sole=(0,-.80,1),knee=(0,0,-1))
PRONE=dict(L=[(0,HAND_L)],R=[(0,HAND_R)],body=[(0,(0,0,.148,88,0,0))],spine=[(0,(0,0,0))],feet=[(0,FOOT)])
