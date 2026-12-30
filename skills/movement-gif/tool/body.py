"""The figure as plain numpy: pose the clothed mesh in milliseconds, no renderer.   python body.py  builds build/body.npz from build/figure.blend (once)."""
import os,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import solver as S
F_=HERE+'/build/body.npz'; MESH=['skin','shirt','pants','shoes','hair']; COL=np.array([(204,160,132),(66,150,122),(62,68,80),(232,228,220),(52,42,38)],float)
PARTS=['head','neck','torso','pelvis','uparm.L','uparm.R','forearm.L','forearm.R','hand.L','hand.R','thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R']; PI={p:i for i,p in enumerate(PARTS)}
def part(n):
    s=n[-2:]
    if n=='head': return 'head'
    if n.startswith('neck'): return 'neck'
    if n.startswith(('spine','clavicle','shoulder')): return 'torso'
    if n=='root': return 'pelvis'
    for a,b in(('upperarm','uparm'),('lowerarm','forearm'),('wrist','hand'),('finger','hand'),('upperleg','thigh'),('lowerleg','shin'),('foot','foot'),('toes','foot')):
        if n.startswith(a): return b+s
def build():
    import bpy
    bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); V=[];T=[];W=[];M=[]; n0=0
    for k,nm in enumerate(MESH):
        o=bpy.data.objects[nm]; me=o.data; gn=[S.IX[g.name] for g in o.vertex_groups]; w=np.zeros((len(me.vertices),len(S.NAMES)),'f4')
        for i,v in enumerate(me.vertices):
            for g in v.groups: w[i,gn[g.group]]+=g.weight
        w/=np.maximum(w.sum(1,keepdims=True),1e-9); V.append(np.array([v.co for v in me.vertices])); W.append(w); M+=[k]*len(w)
        me.calc_loop_triangles(); T.append(np.array([t.vertices for t in me.loop_triangles])+n0); n0+=len(w)
    V,W,T,M=np.concatenate(V),np.concatenate(W),np.concatenate(T),np.array(M); lab=np.array([PI[part(S.NAMES[j])] for j in W.argmax(1)]); np.savez_compressed(F_,V=V,W=W,T=T,M=M,part=lab); print('verts',len(V),'tris',len(T))
if os.path.exists(F_) and __name__!='__main__':
    d=np.load(F_); V,W,T,M,PART=d['V'],d['W'],d['T'],d['M'],d['part']; TP=np.array([np.bincount(PART[t],minlength=len(PARTS)).argmax() for t in T]); TM=M[T[:,0]]
    KB=np.argsort(-W,1)[:,:6]; KW=np.take_along_axis(W,KB,1); KW=KW/KW.sum(1,keepdims=True)
    e=lambda X:np.linalg.norm(X[T]-X[np.roll(T,1,1)],axis=2); EL0=e(V)
def quats(D):
    R=np.stack([D[n] for n in S.NAMES]); K=np.empty((len(R),4,4)); a=R
    K[:,0,0]=a[:,0,0]-a[:,1,1]-a[:,2,2];K[:,1,1]=a[:,1,1]-a[:,0,0]-a[:,2,2];K[:,2,2]=a[:,2,2]-a[:,0,0]-a[:,1,1];K[:,3,3]=a[:,0,0]+a[:,1,1]+a[:,2,2]
    K[:,0,1]=K[:,1,0]=a[:,0,1]+a[:,1,0];K[:,0,2]=K[:,2,0]=a[:,0,2]+a[:,2,0];K[:,1,2]=K[:,2,1]=a[:,1,2]+a[:,2,1];K[:,0,3]=K[:,3,0]=a[:,2,1]-a[:,1,2];K[:,1,3]=K[:,3,1]=a[:,0,2]-a[:,2,0];K[:,2,3]=K[:,3,2]=a[:,1,0]-a[:,0,1]
    return np.linalg.eigh(K)[1][:,[3,0,1,2],-1]
def qm(a,b): aw,ax,ay,az=np.moveaxis(a,-1,0); bw,bx,by,bz=np.moveaxis(b,-1,0); return np.stack([aw*bw-ax*bx-ay*by-az*bz,aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw],-1)
def skin(D,P):
    """Dual-quaternion skinning, same as the renderer's volume-preserving one."""
    q=quats(D); t=np.stack([P[n]-D[n]@S.HEAD[i] for i,n in enumerate(S.NAMES)]); dq=.5*qm(np.concatenate([np.zeros((len(t),1)),t],1),q); X=V
    b=D.get('_breath',0)
    if b:
        X=V.copy()
        for n,k in(('spine05',.02),('spine04',.10),('spine03',.07),('spine02',.05)):
            i=S.IX[n]; w=W[:,i]; r=V-S.HEAD[i]; X[:,0]+=w*r[:,0]*.45*k*b; X[:,1]+=w*r[:,1]*k*b
    Q=q[KB]; sg=np.sign((Q*Q[:,:1]).sum(2,keepdims=True)); sg[sg==0]=1; w=KW[...,None]*sg; r=(Q*w).sum(1); d=(dq[KB]*w).sum(1); L=np.linalg.norm(r,axis=1,keepdims=True); r/=L; d/=L
    u=r[:,1:]; s=r[:,:1]; c=np.cross(u,X); Y=X+2*(s*c+np.cross(u,c)); conj=r*[1,-1,-1,-1]; return Y+2*qm(d,conj)[:,1:]
if __name__=='__main__': build()
