from solver import Move,H,K
# Facing the wall, forearms on a foam roller; it rolls from the wrists toward the elbows as the arms go up.
lo=H((.17,.30,1.36),(0,.05,1),(-1,.15,0),(.15,-.3,-1),'flat',space='world'); hi=H((.20,.335,1.73),(0,.05,1),(-1,.15,0),(.25,-.3,-1),'flat',space='world')
MOVE=Move('posture-9','Wall slides',6,view=dict(az=112,el=6,height=2.3,target=(0,-.12,1.03)),work=('shoulder blades',),both=[(0,lo),(.4,lo),(2.7,hi),(3.3,hi)],
 body=[(0,(0,-.12,.875,4,0,0))],spine=[(0,(0,0,0))],head=[(0,(-2,0,0))],
 footL=[(0,K((.11,.02,.075),toe=(.08,1,0),knee=(0,1,.2)))],footR=[(0,K((.11,-.26,.075),toe=(.12,1,0),knee=(0,1,.2)))],
 props=[dict(kind='box',size=(1.5,.05,2.15),at=(0,.485,1.075),color='#dccfb8'),dict(kind='roller',radius=.065,length=.62,at=(0,.392,1.30),color='#5f86a6',move=[(0,(0,0,0)),(.4,(0,0,0)),(2.7,(0,0,.185)),(3.3,(0,0,.185))])])
