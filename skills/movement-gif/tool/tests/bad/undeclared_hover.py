# Dead bug. Contacts, clearances and sources are in core_1_dead_bug.json, the finished example of a card.
from solver import Move,H,K
a=lambda d,l=.989:tuple(l*x/sum(y*y for y in d)**.5 for x in d)
arm=lambda d,p:H(a(d),d,(-1,0,0),p,'flat',space='arm')
UP=arm((.0,1,.0),(.35,0,-1)); MID=arm((.10,.72,.70),(.35,.7,-.7)); BK=arm((.08,.11,1),(.35,1,-.2))
T=K((.10,.415,.53),toe=(.05,.15,1),sole=(0,1,-.15),knee=(0,-.1,1)); X=K((.10,.836,.112),toe=(.08,.12,1),sole=(0,1,-.12),knee=(0,0,1))
MOVE=Move('core-1','Dead bug',8,view=dict(az=72,el=20,height=2.3,target=(0,.15,.30)),work=('deep abs','low back'),
 R=[(0,UP),(.4,UP),(1.15,MID),(1.9,BK),(2.6,BK),(3.3,MID),(4.0,UP)],L=[(0,UP),(4.4,UP),(5.15,MID),(5.9,BK),(6.6,BK),(7.3,MID)],
 footL=[(0,T),(.4,T),(1.9,X),(2.6,X),(4.0,T)],footR=[(0,T),(4.4,T),(5.9,X),(6.6,X)],
 props=[dict(kind='box',name='mat',size=(.66,1.95,.02),at=(0,-.10,-.004),color='#a9b8b0')],  # top is 6 mm up
 body=[(0,(0,0,.110,-97,0,0))],spine=[(0,(10,0,0))],upper=[(0,(-6,0,0))],glide=[(0,-8)],head=[(0,(9,0,0))],  # hips tipped back a little, so the low back lies flat
 )
