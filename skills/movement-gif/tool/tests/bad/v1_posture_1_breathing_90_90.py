from solver import Move,H,K
# On the back, calves on a chair. One hand on the belly, one on the ribs; both ride up as the breath comes in.
def belly(u): return H((-.02,-.15,.225+u),(-.95,.25,-.05),(0,.12,-1),(.9,-.2,-.35),'soft',space='world')
def ribs(u): return H((.015,-.32,.262+u),(-.95,.15,-.05),(0,.05,-1),(.9,-.2,-.35),'soft',space='world')
foot=K((.10,.62,.50),toe=(.1,.25,1),sole=(0,1,-.25),knee=(.05,.15,1))
MOVE=Move('posture-1','90-90 breathing',7,view=dict(az=62,el=16,height=1.8,target=(0,-.05,.33)),work=('ribs','deep belly'),
 L=[(0,belly(0)),(2.4,belly(.045)),(2.9,belly(.045)),(6.4,belly(0))],R=[(0,ribs(0)),(2.4,ribs(.035)),(2.9,ribs(.035)),(6.4,ribs(0))],breath=[(0,0),(2.4,1.6),(2.9,1.6),(6.4,0)],
 body=[(0,(0,0,.10,-94,0,0))],spine=[(0,(3,0,0))],head=[(0,(12,0,0))],feet=[(0,foot)],
 props=[dict(kind='box',size=(.46,.44,.05),at=(0,.58,.40),color='#b98d5e')]+[dict(kind='box',size=(.04,.04,.38),at=(x,y,.19),color='#8d6a45') for x in(-.2,.2) for y in(.39,.77)])
