from solver import Move,H,K
# Facing the wall, a foam roller under the forearms, elbows bent at shoulder height.
# 0.0-0.4 set | 0.4-2.7 forearms press and slide up, the roller travels half as far | 2.7-3.3 top | 3.3-5.6 slide down
lo=H((.17,.314,1.42),(0,.04,1),(-1,.1,0),(.2,.55,-1),'flat',space='world'); hi=H((.19,.329,1.72),(0,.04,1),(-1,.1,0),(.35,.55,-1),'flat',space='world')
MOVE=Move('posture-9','Wall slides',6,view=dict(az=112,el=6,height=2.3,target=(0,-.12,1.03)),work=('shoulder blades',),both=[(0,lo),(.4,lo),(2.7,hi),(3.3,hi),(5.6,lo)],
 body=[(0,(0,-.06,.885,4,0,0))],spine=[(0,(0,0,0))],head=[(0,(-2,0,0))],
 footL=[(0,K((.11,.06,.075),toe=(.08,1,0),knee=(0,1,.2)))],footR=[(0,K((.11,-.20,.075),toe=(.12,1,0),knee=(0,1,.2)))],
 props=[dict(kind='box',name='wall',size=(1.5,.05,2.15),at=(0,.485,1.075),color='#dccfb8'),dict(kind='roller',name='roller',radius=.065,length=.62,at=(0,.394,1.33),color='#5f86a6',move=[(0,(0,0,0)),(.4,(0,0,0)),(2.7,(0,0,.15)),(3.3,(0,0,.15)),(5.6,(0,0,0))])],
 rules=[('forearm.L','roller',1),('forearm.R','roller',1),('foot.L','floor',1),('foot.R','floor',1)],allow={'forearm.L in roller':1.4,'forearm.R in roller':1.4})  # foam gives a little
