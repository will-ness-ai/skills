"""Find frames that look the same, so each picture is rendered once.
   A move that goes out and comes back the same way, or holds still, needs far fewer renders.
   python twins.py [stem prefix]   shows frames needed / frames in the loop"""
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves']
import solver as S, body as B
def twins(m,n,px=640,tol=.45):
    """for each frame the index of the frame to render; tol is in pixels"""
    lim=tol*m.view['height']/px; V=[]
    for i in range(n):
        t=m.T*i/n; X=B.skin(*S.solve(m,t))[::11].reshape(-1)
        pr=[S.loop([a for a,_ in p['move']],[b for _,b in p['move']],t%m.T,m.T) for p in m.props if p.get('move')]
        V.append((X,np.concatenate(pr) if pr else np.zeros(1)))
    rep=[]; keep=[]
    for i,(x,p) in enumerate(V):
        best=min(((np.abs(x-V[j][0]).max(),j) for j in keep if np.abs(p-V[j][1]).max()<lim),default=(9,0))
        if best[0]<lim: rep.append(best[1])
        else: keep.append(i); rep.append(i)
    return rep
if __name__=='__main__':
    import glob,importlib
    for f in sorted(glob.glob(f'{HERE}/moves/{sys.argv[1] if len(sys.argv)>1 else ""}*.py')):
        m=importlib.import_module(os.path.basename(f)[:-3]).MOVE; n=round(m.T*12.5); print(f'{len(set(twins(m,n))):4d} of {n:3d}  {m.title}',flush=True)
