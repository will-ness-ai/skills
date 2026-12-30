"""Apply solved poses to the Blender rig."""
import numpy as np, solver as S
from mathutils import Matrix
def apply(rig,D,P,frame=None):
    pb=rig.pose.bones; PM={}
    for i,n in enumerate(S.NAMES):
        rb=rig.data.bones[n].matrix_local; M=(Matrix.Translation(P[n])@Matrix(D[n]).to_4x4()@rb.to_3x3().to_4x4()); PM[n]=M; p=S.PAR[i]
        if p<0: B=rb.inverted()@M
        else: pn=S.NAMES[p]; B=(PM[pn]@rig.data.bones[pn].matrix_local.inverted()@rb).inverted()@M
        b=pb[n]; b.rotation_mode='QUATERNION'; q=B.to_quaternion()
        if frame is not None and n in _last and _last[n].dot(q)<0: q.negate()
        _last[n]=q.copy(); b.rotation_quaternion=q
        if p<0: b.location=B.to_translation()
        if frame is not None:
            b.keyframe_insert('rotation_quaternion',frame=frame)
            if p<0: b.keyframe_insert('location',frame=frame)
    if frame is None: breathe(rig,D.get('_breath',0))
_last={}
BREATH={'spine05':.02,'spine04':.10,'spine03':.07,'spine02':.05}
def breathe(rig,v):
    for n in S.NAMES: rig.data.bones[n].inherit_scale='NONE'
    for n,k in BREATH.items(): rig.pose.bones[n].scale=(1+.45*k*v,1,1+k*v)
