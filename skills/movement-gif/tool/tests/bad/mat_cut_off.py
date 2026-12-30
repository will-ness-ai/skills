# Bird dog. Contacts, clearances and sources are in cards/core_2_bird_dog.json.
from solver import Move,H,K
from supine import MAT
h=H((.19,.44,.042),(.02,1,-.035),(0,0,-1),(.5,-1,.1),'rest',space='world')           # planted, whole palm down
q=H((.19,.48,.10),(.02,1,-.25),(-.1,0,-1),(.5,-1,.1),'soft',space='world')          # the hand peels off
m=H((.20,.78,.22),(.02,1,-.35),(-.6,0,-.8),(.9,-.5,-.2),'open',space='world')       # halfway, sweeping forward
r=H((.03,.25,1.13),(-.02,.17,1),(-1,.25,0),(.8,.7,-.2),'soft',space='arm')             # long, level with the ear. Longer than 1 because the shoulder blade glides forward
k=K((.12,-.385,.095),toe=(0,-1,-.80),sole=(0,-.80,1),knee=(0,1,-.3))                # shin on the mat
n=K((.115,-.60,.24),toe=(0,-.45,-1),sole=(0,-1,.45),knee=(0,.6,-1))                # halfway, sliding back
x=K((.10,-.838,.49),toe=(0,-.25,-1),sole=(0,-1,.25),knee=(0,0,-1))                  # long, heel pushed to the wall behind
arm=lambda t0,e=1:[(0,h),(t0,h),(t0+.25,q),(t0+.8,m),(t0+1.6,r),(t0+3.1,r),(t0+3.75,m),(t0+4.25,q),(t0+4.5,h)][:None if e else -1]
leg=lambda t0,e=1:[(0,k),(t0,k),(t0+.8,n),(t0+1.6,x),(t0+3.1,x),(t0+3.75,n),(t0+4.5,k)][:None if e else -1]
MOVE=Move('core-2','Bird dog',10,view=dict(az=72,el=8,height=2.36,target=(0,-.13,.33)),work=('deep abs','low back','glutes'),
 R=arm(.5),L=arm(5.5,0),props=[dict(MAT,at=(0,.45,-.004))],
 body=[(0,(0,0,.52,78.2,0,0))],spine=[(0,(8,0,0))],upper=[(0,(-10,0,0))],head=[(0,(-4,0,0))],
 footL=leg(.5),footR=leg(5.5,0),
 )
