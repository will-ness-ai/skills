from solver import Move,H
import copy
# horse stance; wrists cross at the chest, one hand draws the string while the other pushes the bow out to the side
XL=H((-.045,.300,-.05),(-.75,.1,.66),(-.2,-1,.0),(.75,-.1,-.65),'soft'); XR=H((-.045,.205,-.07),(-.75,.1,.66),(-.2,-1,.0),(.75,-.1,-.65),'soft')
bow =H((.685,.045,.05),(.36,.1,.93),(.93,.12,-.36),(.0,-.35,-.9),'bow')
bow0=H((.33,.35,.0),(.35,.55,.75),(-.4,.7,-.55),(.4,-.3,-.85),'soft')
bow1=H((.54,.22,.03),(.3,.3,.9),(.75,.6,-.2),(.2,-.35,-.9),'bow')
pull=H((.185,.152,.015),(-1,.25,.05),(-.2,-1,-.1),(1,-.35,.05),'fist')
pull0=H((.03,.22,.0),(-1,.2,.1),(-.1,-1,.0),(1,-.1,-.1),'claw')
low =H((.50,.12,-.20),(.9,.25,-.25),(.1,.35,-.95),(.2,-.6,-.75),'open')
dn=lambda f,y=.35:H((.24,f,-.31),(-.45,y,-.75),(-.8,.2,.35),(.8,-.5,-.3),'soft')
A=[(0,XL),(.7,bow0),(1.2,bow1),(1.9,bow),(2.8,bow),(3.65,low),(4.2,dn(.20,.15)),(4.75,XR)]; B=[(0,XR),(.8,pull0),(1.9,pull),(2.8,pull),(3.65,low),(4.45,dn(.31))]; h=5.0
sh=lambda K:[(t+h,x) for t,x in K]; mir=lambda K:[(t+h,(x[0],-x[1],-x[2])) for t,x in K]
pel=[(0,(0,0,-.17)),(1.8,(0,0,-.25)),(2.8,(0,0,-.25)),(4.3,(0,0,-.15))]; sp=[(0,(1,0,0)),(1.8,(-2,0,6)),(2.8,(-2,0,6)),(4.3,(3,0,0))]; hd=[(0,(3,0,0)),(1.8,(0,0,68)),(2.8,(0,0,68)),(4.2,(4,0,0))]
MOVE=Move('baduanjin-2','Draw the bow',2*h,rules=[('hand.R','torso',4,1.9,2.8),('hand.L','torso',4,6.9,7.8)],view=dict(az=0,el=4,height=1.98,target=(0,0,.86)),stance=(.40,24),work=('upper back','thighs'),L=A+sh(B),R=B+sh(A),pelvis=pel+sh(pel),spine=sp+mir(sp),head=hd+mir(hd))
