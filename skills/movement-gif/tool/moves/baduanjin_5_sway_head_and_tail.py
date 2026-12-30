from solver import Move,H
import math
# hands rest on the thighs; the torso rolls in a slow arc: right, low through the middle, left, and back
hand=H((.035,.128,.50),(-.42,.02,-.9),(-.12,-1,.0),(.85,-.45,.25),'rest',space='thigh')
T=8.8; hips=[];spine=[];head=[];pel=[]
for i in range(16):
    a=2*math.pi*i/16; s=math.sin(a); c=math.cos(a); low=max(0,1-abs(s))*1.0       # s: which side; c>0 passes low, c<0 passes a little higher
    f=math.cos(a)**2; t=T*i/16
    hips.append((t,(20+f*(26 if c>0 else 12),9*s,0))); spine.append((t,(8+f*(20 if c>0 else 8),15*s,-5*s))); head.append((t,(-6+f*8,8*s,-20*s))); pel.append((t,(-.06*s,-.10,-.20-.02*f)))
MOVE=Move('baduanjin-5','Sway the head and tail',T,view=dict(az=0,el=6,height=1.78,target=(0,0,.74)),stance=(.40,26),work=('spine','hips'),both=[(0,hand)],hips=hips,spine=spine,head=head,pelvis=pel)
