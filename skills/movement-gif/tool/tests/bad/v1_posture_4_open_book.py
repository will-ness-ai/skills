from solver import Move,H,K
# On the right side, knees stacked. The top arm opens like a cover; chest and eyes follow, knees stay put.
low=H((.46,.58,.05),(0,1,0),(-.5,0,.85),(-1,0,-.12),'soft',space='world')
P=(1,.0,-.25)                                                              # elbow points toward the feet all the way round
top=H((-.46,.56,.10),(0,1,0),(0,0,-1),P,'flat',space='world'); up1=H((-.47,.47,.60),(0,.75,.65),(0,.65,-.75),P,'flat',space='world'); mid=H((-.47,.03,.90),(0,.05,1),(0,1,0),P,'flat',space='world')
up2=H((-.49,-.42,.66),(0,-.72,.68),(0,.68,.72),P,'flat',space='world'); opn=H((-.52,-.60,.07),(-.05,-1,-.05),(0,0,1),P,'flat',space='world')
MOVE=Move('posture-4','Open book',8,view=dict(az=40,el=34,height=1.75,target=(-.24,-.08,.24)),work=('upper back','chest'),
 R=[(0,low)],L=[(0,top),(.4,top),(1.2,up1),(1.9,mid),(2.6,up2),(3.4,opn),(4.9,opn),(5.7,up2),(6.4,mid),(7.1,up1),(7.8,top)],
 body=[(0,(0,0,.165,0,-90,0))],spine=[(0,(6,17,0)),(.5,(6,17,0)),(3.3,(0,5,22)),(5.0,(0,5,22)),(7.7,(6,17,0))],upper=[(0,(0,0,0)),(.5,(0,0,0)),(3.3,(-4,0,38)),(5.0,(-4,0,38)),(7.7,(0,0,0))],
 head=[(0,(4,-8,0)),(.5,(4,-8,0)),(3.3,(0,0,28)),(5.0,(0,0,28)),(7.7,(4,-8,0))],
 footL=[(0,K((.42,.40,.245),toe=(.1,1,0),sole=(1,0,-.1),knee=(-1,.6,0)))],footR=[(0,K((-.42,.40,.075),toe=(-.1,1,0),sole=(-1,0,-.1),knee=(1,.6,0)))],
 props=[dict(kind='box',size=(.26,.42,.12),at=(-.72,.03,.06),color='#cdbfa6')])
