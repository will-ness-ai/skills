from solver import Move,H
# horse stance; fists wait palm-up at the waist, punch forward turning palm-down, open, grasp and return
w=H((.215,.075,-.315),(-.12,1,.05),(-.1,0,1),(.45,-.9,.05),'fist'); m=H((.15,.27,-.13),(-.15,1,.15),(-1,0,.1),(.55,-.6,-.6),'fist')
p=H((.055,.52,.03),(-.05,1,.02),(-.25,0,-1),(.75,-.1,-.65),'fist'); o=H((.055,.52,.03),(-.05,1,.12),(-.2,.1,-1),(.75,-.1,-.65),'flat'); g=H((.075,.48,.02),(-.05,1,.05),(-.4,0,.9),(.6,-.3,-.75),'grasp')
seq=[(0,w),(.8,m),(1.6,p),(2.1,p),(2.5,o),(3.3,g),(3.7,H((.10,.42,-.03),(-.08,1,.05),(-.2,0,1),(.5,-.6,-.6),'fist')),(4.6,w)]; h=4.8
sh=lambda K:[(t+h,x) for t,x in K]; mir=lambda K:[(t+h,(x[0],-x[1],-x[2])) for t,x in K]
pel=[(0,(0,0,-.19)),(1.6,(0,.02,-.25)),(3.3,(0,.02,-.25))]; sp=[(0,(1,0,0)),(1.6,(3,0,11)),(3.3,(3,0,9))]; hd=[(0,(1,0,0)),(1.6,(-2,0,-9)),(3.3,(-2,0,-7))]
MOVE=Move('baduanjin-7','Punch with angry eyes',2*h,view=dict(az=22,el=8,height=1.84,target=(0,-.06,.82)),stance=(.38,24),work=('arms','thighs'),R=seq,L=[(0,w)]+sh(seq),pelvis=pel+sh(pel),spine=sp+mir(sp),head=hd+mir(hd))
