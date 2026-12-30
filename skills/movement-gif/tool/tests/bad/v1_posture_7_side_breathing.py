from solver import Move,H,K
# On the right side over a cushion, top arm long overhead; the upper ribs open on every breath in.
low=H((.84,.34,.05),(.4,1,0),(0,0,-1),(.9,-.36,-.1),'soft',space='world')
def reach(d): return H((-.93-d,.16,.34),(-1,.12,-.12),(.0,.2,-1),(.1,-.7,.7),'open',space='world')
MOVE=Move('posture-7','Side-lying breathing',7,view=dict(az=14,el=26,height=1.95,target=(-.22,.02,.2)),work=('side ribs',),
 R=[(0,low)],L=[(0,reach(0)),(2.6,reach(.04)),(3.1,reach(.04)),(6.5,reach(0))],breath=[(0,0),(2.6,1.2),(3.1,1.2),(6.5,0)],
 body=[(0,(0,0,.165,0,-90,0))],spine=[(0,(6,15,0)),(2.6,(6,21,0)),(3.1,(6,21,0)),(6.5,(6,15,0))],head=[(0,(6,-6,0)),(2.6,(6,-12,0)),(3.1,(6,-12,0)),(6.5,(6,-6,0))],
 footL=[(0,K((.42,.40,.245),toe=(.1,1,0),sole=(1,0,-.1),knee=(-1,.6,0)))],footR=[(0,K((-.42,.40,.075),toe=(-.1,1,0),sole=(-1,0,-.1),knee=(1,.6,0)))],
 props=[dict(kind='box',size=(.26,.42,.14),at=(-.72,.03,.07),color='#cdbfa6')])
