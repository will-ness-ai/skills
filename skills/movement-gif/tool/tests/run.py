"""python tests/run.py   Do the checks still catch every known-bad pose, and do all finished moves still pass? Run it after changing lint.py, sense.py, solver.py or cards.py.
tests/expect.json: {"bad/<file>": ["words that must show up in the faults", ...]}. A <file>.json beside a pose is its card. tests/cards.json: broken cards and the words the card check must say."""
import sys,os,json,copy,importlib.util,glob,subprocess
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); sys.path[:0]=[R,R+'/moves',R+'/examples']; os.chdir(R)
def load(f,card=None):
    import solver as S,cards
    S._FITS={}; c=json.load(open(card)) if card else None; S._CARDS={c['id']:c} if c else {}
    sp=importlib.util.spec_from_file_location('t_'+os.path.basename(f)[:-3],f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.MOVE,c
def one(f):
    import lint; lint.KNOWN={}; j=f[:-3]+'.json'; m,c=load(f,j if os.path.exists(j) else None); return [f'{a} {b}' for a,b in lint.lint(m,.25,False)]
def bad(k,words):
    F=one(f'{H}/{k}.py'); miss=[w for w in words if not any(w in x for x in F)]; print(f"{'ok  ' if not miss else 'MISS'} {k}: {len(F)} faults"+(f', not caught: {miss}  (found {F})' if miss else f", such as {[x for x in F if words[0] in x][0]}")); return not miss
def cardtests():
    import cards; ok=True
    for t in json.load(open(H+'/cards.json')):
        m,c=load(f"{R}/examples/{t['base']}.py",f"{R}/examples/{t['base']}.json"); c=copy.deepcopy(c); [c.__setitem__(k,v) for k,v in t['change'].items()]; m.card=c
        P=cards.problems(c,m); hit=any(t['says'] in p for p in P) if t['says'] else not P; ok&=hit; print('ok  ' if hit else 'MISS','card:',t['name'],'' if hit else P)
    return ok
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='-bad': r=[bad(k,json.load(open(H+'/expect.json'))[k]) for k in a[1:]]; sys.stdout.flush(); os._exit(not all(r))
    if a and a[0]=='-cards': r=cardtests(); sys.stdout.flush(); os._exit(not r)
    E=list(json.load(open(H+'/expect.json'))); P=[subprocess.Popen([sys.executable,'-W','ignore',__file__,'-bad']+E[i::3],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True) for i in range(3) if E[i::3]]+[subprocess.Popen([sys.executable,'-W','ignore',__file__,'-cards'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)]
    out=[p.communicate()[0] for p in P]; print(''.join(out),end=''); L=subprocess.run(['sh','lint_all.sh'],capture_output=True,text=True,env=dict(os.environ,PY=sys.executable)); print(L.stdout if L.returncode else f"ok   all {L.stdout.count(': clean')} finished moves are clean")
    n=sum(o.count('MISS') for o in out); good=not n and not L.returncode and not any(p.returncode for p in P); print('ALL GOOD' if good else 'SOMETHING FAILED'); sys.exit(not good)
