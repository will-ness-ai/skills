from solver import Move,H,K
# Sitting back toward the heels, folded forward, arms long. The breath widens the back.
h=H((.17,.66,.045),(-.05,1,-.05),(0,0,-1),(.9,.06,.35),'open',space='world')
MOVE=Move('posture-8','Kneeling back breathing',7,view=dict(az=66,el=14,height=1.7,target=(0,-.1,.26)),work=('back ribs',),both=[(0,h)],
 body=[(0,(0,-.27,.305,72,0,0)),(2.6,(0,-.27,.315,72,0,0)),(3.1,(0,-.27,.315,72,0,0)),(6.5,(0,-.27,.305,72,0,0))],spine=[(0,(34,0,0)),(2.6,(42,0,0)),(3.1,(42,0,0)),(6.5,(34,0,0))],head=[(0,(6,0,0))],breath=[(0,0),(2.6,1.4),(3.1,1.4),(6.5,0)],
 feet=[(0,K((.13,-.385,.075),toe=(0,-1,-.05),sole=(0,-.05,1),knee=(0,1,0)))])
