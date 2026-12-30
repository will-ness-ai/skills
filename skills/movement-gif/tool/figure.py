"""Build the library's 3D figure from MakeHuman's CC0 base mesh.  Writes build/figure.blend and rest.npz (rest skeleton).
   python figure.py   (setup.sh runs it)"""
import bpy, bmesh, sys, os, numpy as np, mh
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.environ.get('EXLIB_OUT',os.path.join(HERE,'build')); os.makedirs(OUT,exist_ok=True)
PAL=dict(skin=(.80,.52,.38),shirt=(.075,.33,.245),pants=(.040,.046,.058),shoe=(.78,.75,.69),sole=(.75,.30,.16),hair=(.045,.028,.022),eye=(.9,.9,.88),iris=(.03,.02,.015),band=(.80,.27,.13))
# ---------- base shape
V,F,G=mh.load_obj()
for n,w in [('macrodetails/caucasian-male-young',.5),('macrodetails/asian-male-young',.5),('macrodetails/universal-male-young-averagemuscle-averageweight',1),
            ('macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions',.6)]:
    try: mh.target(V,n,w)
    except FileNotFoundError as e: print('missing',n)
for s in 'lr':
    for n,w in [('hand-scale-incr',.35),('hand-fingers-diameter-incr',.25)]: mh.target(V,f'armslegs/{s}-{n}',w)
for s in 'lr': mh.target(V,f'eyes/{s}-eye-height2-incr',.55); mh.target(V,f'eyes/{s}-eye-scale-incr',.25)
mh.target(V,'mouth/mouth-angles-up',.45); mh.target(V,'mouth/mouth-lowerlip-volume-incr',.3)
V=mh.to_blender(V); SK=mh.skeleton(V); W0=mh.weights()
body=sorted({i for f,g in zip(F,G) if g=='body' for i in f})
floor=V[body][:,2].min(); V[:,2]-=floor
for b in SK.values(): b['head']=b['head']-[0,0,floor]; b['tail']=b['tail']-[0,0,floor]
# ---------- reduced skeleton: merge face, palm, toe and pelvis bones
def keep(b):
    if b in('root','head') or b[:5] in('spine','neck0'): return b
    s=b[-2:]; k=b[:-2] if s in('.L','.R') else b
    if k in('clavicle','shoulder01','upperarm01','upperarm02','lowerarm01','lowerarm02','wrist','upperleg01','upperleg02','lowerleg01','lowerleg02','foot') or k.startswith('finger'): return b
    if k.startswith('toe'): return 'toes'+s
    return keep(SK[b]['parent']) if SK[b]['parent'] else 'root'
BONES={}
for b in SK:
    k=keep(b)
    if k in BONES or k.startswith('toes'): continue
    p=SK[k]['parent']; p=keep(p) if p else None
    BONES[k]=dict(parent=p,head=SK[k]['head'],tail=SK[k]['tail'])
for s in('.L','.R'):
    hs=np.mean([SK[f'toe{i}-1{s}']['head'] for i in range(1,6)],0); ts=np.mean([SK[f'toe{i}-{2 if i==1 else 3}{s}']['tail'] for i in range(1,6)],0)
    BONES['toes'+s]=dict(parent='foot'+s,head=hs,tail=ts)
order=[]; 
def visit(b):
    if b in order: return
    if BONES[b]['parent']: visit(BONES[b]['parent'])
    order.append(b)
for b in BONES: visit(b)
bi={b:i for i,b in enumerate(order)}
W=np.zeros((len(V),len(order)))
for b,l in W0.items():
    j=bi[keep(b)]
    for i,w in l: W[int(i),j]+=w
print('verts without weights',int((W.sum(1)==0).sum()),'bones',len(order))
H=lambda b:np.array(BONES[b]['head'])
# ---------- helpers for garments
def sub(mask_fn,groups):
    fs=[f for f,g in zip(F,G) if g in groups and mask_fn(V[f].mean(0),f,armw[f].mean()>.5)]
    idx=sorted({i for f in fs for i in f}); m={i:k for k,i in enumerate(idx)}
    return V[idx].copy(),[[m[i] for i in f] for f in fs],W[idx].copy(),np.array(idx)
def adj(n,fs):
    A=[set() for _ in range(n)]
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]): A[a].add(b);A[b].add(a)
    return [np.array(sorted(a)) for a in A]
def border(fs):
    from collections import Counter
    c=Counter(tuple(sorted(e)) for f in fs for e in zip(f,f[1:]+f[:1])); return {i for e,k in c.items() if k==1 for i in e}
def smooth(X,A,n,l=.5,fix=()):
    fix=list(fix)
    for _ in range(n):
        Y=np.array([X[a].mean(0) for a in A]); Z=X+l*(Y-X); Z[fix]=X[fix]; X=Z
    return X
def border_smooth(X,fs,n):
    from collections import Counter
    c=Counter(tuple(sorted(e)) for f in fs for e in zip(f,f[1:]+f[:1])); B={}
    for e,k in c.items():
        if k==1: B.setdefault(e[0],[]).append(e[1]); B.setdefault(e[1],[]).append(e[0])
    ks=list(B)
    for _ in range(n):
        N={k:X[B[k]].mean(0) for k in ks}
        for k in ks: X[k]=.5*X[k]+.5*N[k]
    return X
def normals(X,fs):
    N=np.zeros_like(X)
    for f in fs:
        p=X[f]; n=np.zeros(3)
        for i in range(len(f)): n+=np.cross(p[i],p[(i+1)%len(f)])
        N[f]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def side(x): return '.L' if x>0 else '.R'
def armt(p):
    s=side(p[0]); a,b=H('upperarm01'+s),H('lowerarm01'+s); d=b-a; return float(np.dot(p-a,d)/np.dot(d,d))
hipz=H('upperleg01.L')[2]; kneez=H('lowerleg01.L')[2]; ankz=H('foot.L')[2]
crotch=hipz-.10; WAIST=hipz+.10; NECKZ=H('neck01')[2]
torsoX=abs(H('upperarm01.L')[0])-.02
ARMB=[j for b,j in bi.items() if b[:8] in('upperarm','lowerarm') or b[:5]=='wrist' or b[:6]=='finger']
armw=W[:,ARMB].sum(1)/np.maximum(W.sum(1),1e-9)
objs={}
def make(name,X,fs,w,mats,fmat=None,colors=None):
    me=bpy.data.meshes.new(name); me.from_pydata(X.tolist(),[],fs); me.update()
    for m in mats: me.materials.append(m)
    if fmat is not None:
        for p,m in zip(me.polygons,fmat): p.material_index=int(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    w=w/np.maximum(w.sum(1,keepdims=True),1e-9)
    for j,b in enumerate(order):
        k=np.nonzero(w[:,j]>.004)[0]
        if len(k):
            g=o.vertex_groups.new(name=b)
            for i in k: g.add([int(i)],float(w[i,j]),'REPLACE')
    objs[name]=o; return o
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c,rough=.75,sheen=0,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.25
    if sheen: p.inputs['Sheen Weight'].default_value=sheen
    if sss: p.inputs['Subsurface Weight'].default_value=sss; p.inputs['Subsurface Radius'].default_value=(.02,.008,.004); p.inputs['Subsurface Scale'].default_value=1
    m.diffuse_color=(*c,1); return m
M={k:mat(k,PAL[k],{'skin':.55,'shoe':.6,'eye':.2,'iris':.15,'hair':.6}.get(k,.85),sheen=.15 if k in('shirt','pants') else 0) for k in PAL}
def smooth_w(w,A,n):
    for _ in range(n): w=.5*w+.5*np.array([w[a].mean(0) for a in A])
    return w
# ---------- T-shirt: torso + short sleeves from the fitted helper mesh
SLEEVE=.62
def shirt_mask(p,f,ia):
    if ia: return armt(p)<SLEEVE
    return p[2]>hipz+.02 and p[2]<NECKZ-.004+.55*(p[1]-H('neck01')[1])
X,fs,w,ix=sub(shirt_mask,{'helper-tights'}); A=adj(len(X),fs); B=border(fs)
X=border_smooth(X,fs,8)
base=X.copy(); X=smooth(X,A,5,.5,B); N=normals(X,fs)
t=np.array([armt(p) if armw[i]>.5 else -1 for p,i in zip(X,ix)]); z=X[:,2]
off=np.full(len(X),.010); off+=.007*sm(.15,SLEEVE,t)*(t>0)            # sleeves loosen toward the cuff
off+=(t<0)*(.012*sm(NECKZ-.25,hipz+.05,z)+.004*sm(hipz+.12,hipz+.02,z))                            # looser at the waist
off-=.007*sm(NECKZ-.05,NECKZ+.03,z)*(t<0)
X=X+N*off[:,None]; X=smooth(X,A,3,.5,B); w=smooth_w(w,A,3)
for i in range(len(X)):                                                # each ring of a sleeve moves as one, so the cuff stays round
    k=sm(.25,.5,t[i])
    if t[i]>.25:
        r_=[j for j in range(len(X)) if t[j]>.2 and abs(t[j]-t[i])<.07 and X[j][0]*X[i][0]>0]; w[i]=(1-k)*w[i]+k*w[r_].mean(0)
for i in B:                                                            # even hems: cuffs square to the arm, shirt tail level
    p=X[i]
    if t[i]>.3:
        s_=side(p[0]); a,b=H('upperarm01'+s_),H('lowerarm01'+s_); d=b-a; X[i]=p+d*(SLEEVE-np.dot(p-a,d)/np.dot(d,d))
    elif p[2]<hipz+.12: X[i,2]=hipz+.012
for s_ in('.L','.R'):                                                  # the shirt tail hangs from the hips instead of wrapping the thighs
    for b in('upperleg01','upperleg02'): j=bi[b+s_]; mv_=.5*w[:,j]; w[:,j]-=mv_; w[:,bi['root']]+=mv_
shirt=make('shirt',X,fs,w,[M['shirt']])
# ---------- loose trousers
def pants_mask(p,f,ia): return (not ia) and p[2]<WAIST and p[2]>ankz+.012
X,fs,w,_=sub(pants_mask,{'helper-tights'}); A=adj(len(X),fs); B=border(fs)
X=border_smooth(X,fs,8); X=smooth(X,A,4,.5,B); N=normals(X,fs)
for i,p in enumerate(X):
    s=side(p[0]); h,k,a=H('upperleg01'+s),H('lowerleg01'+s),H('foot'+s)
    if p[2]<crotch+.02:
        c=k+(h-k)*(p[2]-k[2])/(h[2]-k[2]) if p[2]>k[2] else a+(k-a)*(p[2]-a[2])/(k[2]-a[2])
        c=c+np.array([0,.012*sm(k[2]+.05,a[2]+.1,p[2]),0])
        r=p[:2]-c[:2]; rl=np.linalg.norm(r); u=r/max(rl,1e-6)
        zt=(p[2]-a[2])/(crotch-a[2]); R=np.interp(zt,[0,.25,.5,.75,1],[.088,.086,.088,.094,.10])
        k2=.85*sm(crotch+.02,crotch-.14,p[2]); tr=max(rl+.008,R*(1.06 if abs(u[1])>.7 else 1)); q=c[:2]+u*(rl*(1-k2)+tr*k2)
        if q[0]*(1 if s=='.L' else -1)<.012: q[0]=.012*(1 if s=='.L' else -1)
        X[i,:2]=q
    if p[2]>=crotch-.05: X[i]+=N[i]*.011*sm(crotch-.05,crotch+.05,p[2])
X=smooth(X,A,3,.5,B)
for i in B: X[i,2]=ankz+.004 if X[i,2]<kneez else WAIST
for s in('.L','.R'):                                                   # hems follow the shin, not the foot
    j=bi['lowerleg02'+s]
    for b in('foot','toes'): w[:,j]+=w[:,bi[b+s]]; w[:,bi[b+s]]=0
w=smooth_w(w,A,4)
pants=make('pants',X,fs,w,[M['pants']])
# ---------- soft shoes
X,fs,w,_=sub(lambda p,f,ia:p[2]<ankz+.030 and not ia,{'helper-tights'}); A=adj(len(X),fs); B=border(fs)
X=border_smooth(X,fs,6); X=smooth(X,A,7,.5,B); X+=normals(X,fs)*.006
X[:,2]-=X[:,2].min(); low=X[:,2]<.018; X[low,2]*=.35; X[:,2]+=.001
fm=[1 if np.mean(X[f][:,2])<.013 else 0 for f in fs]
w=smooth_w(w,A,1); shoes=make('shoes',X,fs,w,[M['shoe']])
# ---------- skin: head, neck, forearms and hands
def skin_mask(p,f,ia):
    if ia: return armt(p)>SLEEVE-.16
    return p[2]>NECKZ-.06 and (p[2]>NECKZ-.025 or abs(p[0])<.05) and abs(p[0])<.085
X,fs,w,_=sub(skin_mask,{'body'}); 
neckonly=(X[:,2]<NECKZ+.02)&(np.abs(X[:,0])<torsoX); A=adj(len(X),fs)
X[neckonly]-=normals(X,fs)[neckonly]*.004
skin=make('skin',X,fs,w,[M['skin']])
# ---------- eyes
EY=[]
for s,g in(('.L','helper-l-eye'),('.R','helper-r-eye')):
    X,fs,w,_=sub(lambda p,f,ia:True,{g}); c=X.mean(0); 
    d=np.array([V_-c for V_ in X]); front=np.array([0,-1,0]); fr=[np.dot(np.mean(d[f],0)/np.linalg.norm(np.mean(d[f],0)),front) for f in fs]
    w[:]=0; w[:,bi['head']]=1; EY.append(make('eye'+s,X,fs,w,[M['eye'],M['iris']],[1 if q>.80 else 0 for q in fr])); print('eye',s,c,len(fs),max(fr),np.linalg.norm(d,axis=1).max()); eyec=c
from mathutils.bvhtree import BVHTree
sv=V; bf=[f for f,g in zip(F,G) if g=='body']; bvh=BVHTree.FromPolygons([Vector(v) for v in V],bf)
# ---------- hair: scalp shell with a tapered hairline
hd=H('head'); top=V[body][:,2].max(); ez=eyec[2]
def hair_mask(p,f,ia):
    x,y,z=p; y=y-hd[1]
    if abs(x)>.0775 and z<ez+.03: return False
    return z>ez+np.interp(y,[-.09,-.055,-.035,-.012,.004,.022,.045,.07],[.066,.056,.022,-.004,-.002,.030,-.015,-.052])
X,fs,w,ix=sub(hair_mask,{'body'}); 
# largest connected part only
A=adj(len(X),fs); seen=np.full(len(X),-1); c=0
for i in range(len(X)):
    if seen[i]<0:
        st=[i]; seen[i]=c
        while st:
            k=st.pop()
            for q in A[k]:
                if seen[q]<0: seen[q]=c; st.append(q)
        c+=1
big=np.bincount(seen).argmax(); mp={o:n for n,o in enumerate(np.nonzero(seen==big)[0])}; fs=[[mp[i] for i in f] for f in fs if seen[f[0]]==big]; X=X[seen==big]; w=w[seen==big]
A=adj(len(X),fs); B=border(fs); X=border_smooth(X,fs,20); D=np.full(len(X),1.0)
for i in B: D[i]=0
for _ in range(4): D=np.array([D[i] if i in B else .4*D[i]+.6*D[a].mean() for i,a in enumerate(A)])
X=smooth(X,A,2,.5,B)
for i in range(len(X)):
    h,n,_,_=bvh.find_nearest(Vector(X[i])); d=np.clip(D[i]*1.5,0,1)
    lift=.0045+.0165*sm(ez+.035,top-.01,X[i,2])*(1.15-.5*sm(hd[1]-.02,hd[1]+.09,X[i,1]))
    X[i]=np.array(h)+np.array(n)*(-.0015+d**.6*lift)
X=smooth(X,A,2,.4,B)
w[:]=0; w[:,bi['head']]=1; hair=make('hair',X,fs,w,[M['hair']])
# ---------- brows (thin strips hugging the brow ridge)
BX=[];BF=[]
for sg in(1,-1):
    n0=len(BX); n=9
    for i in range(n):
        u=i/(n-1); x=sg*(.014+.036*u); zc=ez+.0205+.006*np.sin(u*2.2)-.004*u; hh=.0034*(1-.65*u**2)
        for dz in(-hh,hh):
            hit=bvh.ray_cast(Vector((x,-1,zc+dz)),Vector((0,1,0)))[0]; BX.append([x,hit.y-.0010,zc+dz])
    for i in range(n-1):
        a=n0+2*i; BF.append([a,a+2,a+3,a+1] if sg>0 else [a,a+1,a+3,a+2])
BW=np.zeros((len(BX),len(order))); BW[:,bi['head']]=1; brows=make('brows',np.array(BX),BF,BW,[M['hair']])
# ---------- armature
arm=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',arm); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
for b in order:
    e=arm.edit_bones.new(b); e.head=BONES[b]['head']; e.tail=BONES[b]['tail']; e.roll=0
    if (Vector(BONES[b]['tail'])-Vector(BONES[b]['head'])).length<.004: e.tail=e.head+Vector((0,0,.02))
    if BONES[b]['parent']: e.parent=arm.edit_bones[BONES[b]['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
for n,o in objs.items():
    o.parent=rig; md=o.modifiers.new('rig','ARMATURE'); md.object=rig; md.use_deform_preserve_volume=True
    if n in('shirt','pants'):
        cs=o.modifiers.new('relax','CORRECTIVE_SMOOTH'); cs.iterations=8; cs.factor=.5; cs.smooth_type='SIMPLE'; cs.use_pin_boundary=False
        so=o.modifiers.new('thick','SOLIDIFY'); so.thickness=.004; so.offset=-1
    if n=='skin': cs=o.modifiers.new('relax','CORRECTIVE_SMOOTH'); cs.iterations=4; cs.factor=.35
    sd=o.modifiers.new('sub','SUBSURF'); sd.levels=1; sd.render_levels=1 if n!='skin' else 1
np.savez(os.path.join(HERE,'rest.npz'),names=np.array(order),parent=np.array([bi[BONES[b]['parent']] if BONES[b]['parent'] else -1 for b in order]),
  head=np.array([BONES[b]['head'] for b in order]),tail=np.array([BONES[b]['tail'] for b in order]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'figure.blend')); print('height',top)
