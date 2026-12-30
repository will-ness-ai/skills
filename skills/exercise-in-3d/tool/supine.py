"""Shared start for lying flat on the back on a mat, no pillow: low back, pelvis, shoulders and head all down.
   MOVE=Move(..., **SUPINE, props=[MAT]). On the bare floor use body up .104. Arms and feet are yours to key."""
MAT=dict(kind='box',name='mat',size=(.66,1.95,.02),at=(0,-.10,-.004),color='#a9b8b0')   # its top is 6 mm up
SUPINE=dict(body=[(0,(0,0,.110,-97,0,0))],spine=[(0,(10,0,0))],upper=[(0,(-6,0,0))],glide=[(0,-8)])
