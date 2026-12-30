from solver import Move,H,K
# Knees bent, a towel roll under the shoulder blades, hands behind the head. Only the upper back opens over the roll.
h=H((.075,-.075,.045),(-.75,-.35,.35),(-.15,1,.1),(1,.25,.1),'soft',space='head')
foot=K((.13,.42,.075),toe=(.05,1,0),sole=(0,0,-1),knee=(0,.3,1))
MOVE=Move('posture-2','Upper-back extension',6,view=dict(az=72,el=9,height=1.6,target=(0,.12,.30)),work=('upper back','chest'),both=[(0,h)],
 body=[(0,(0,0,.10,-84,0,0))],spine=[(0,(8,0,0))],upper=[(0,(4,0,0)),(.4,(4,0,0)),(2.6,(-23,0,0)),(3.6,(-23,0,0))],head=[(0,(14,0,0)),(2.6,(12,0,0)),(3.6,(12,0,0))],feet=[(0,foot)],
 props=[dict(kind='roller',radius=.055,length=.62,at=(0,-.36,.055),color='#d9b48a')])
