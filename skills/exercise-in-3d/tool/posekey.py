"""posekey.py <stem>: a short key for what will be rendered (poses, props, camera, colours). Changing a rule, a cue or a source leaves it alone."""
import sys,os,hashlib,importlib,json,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
def key(m):
    import solver as S
    h=hashlib.md5(json.dumps([m.view,m.props,m.T],sort_keys=True,default=str).encode()); [h.update(open(f'{HERE}/{f}','rb').read()) for f in('stage.py','rig.py','rest.npz')]
    for i in range(40):
        D,P=S.solve(m,m.T*i/40); h.update(np.round(np.concatenate([np.concatenate([D[n].ravel(),P[n]]) for n in S.NAMES]+[[D.get('_breath',0)]]),4).tobytes())
    return h.hexdigest()[:12]
if __name__=='__main__': print(key(importlib.import_module(sys.argv[1]).MOVE))
