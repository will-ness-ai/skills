"""A hex dumbbell from plain boxes and one roller, so the renderer, the lint and the web viewer all understand it.
   dumbbell(near end's middle: left, fwd) -> list of props, all named 'dumbbell'.  The handle points away from the head."""
import math
def dumbbell(left=0,fwd=.83,half=.062,end=.085,grip=.125):
    s=2*half/math.sqrt(3); P=[]
    for f in(fwd,fwd+end+grip):
        P+=[dict(kind='box',name='dumbbell',size=(s,end-.003*k,2*half-.0004*k),at=(left,f,half),rot=(0,60*k,0),color='#3b3f47') for k in range(3)]
    return P+[dict(kind='roller',name='dumbbell',radius=.016,length=grip+.02,at=(left,fwd+(end+grip)/2,half),rot=(0,0,90),color='#9aa0a8')]
