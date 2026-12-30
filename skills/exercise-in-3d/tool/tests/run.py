"""python tests/run.py   Do the checks still catch every known-bad pose, and do the good ones still pass? Run it after changing lint.py, sense.py, solver.py or cards.py.
tests/expect.json: {"bad/<file>": ["words that must show up in the faults", ...]}. A <file>.json beside a pose is its card. Good poses are examples/ and tests/good/. tests/cards.json: broken cards and the words the card check must say."""
import sys,os,json,copy,importlib.util,glob,subprocess
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); sys.path[:0]=[R,R+'/moves',R+'/examples']; os.chdir(R)
def load(f,card=None):
    import solver as S,cards
    S._FITS={}; c=json.load(open(card)) if card else None; S._CARDS={c['id']:c} if c else {}
    sp=importlib.util.spec_from_file_location('t_'+os.path.basename(f)[:-3],f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.MOVE,c
def one(f):
    import lint; j=f[:-3]+'.json'; m,c=load(f,j if os.path.exists(j) else None); return [f'{a} {b}' for a,b in lint.lint(m,.25,False)]
def bad(k,words):
    F=one(f'{H}/{k}.py'); miss=[w for w in words if not any(w in x for x in F)]; print(f"{'ok  ' if not miss else 'MISS'} {k}: {len(F)} faults"+(f', not caught: {miss}  (found {F})' if miss else f", such as {[x for x in F if words[0] in x][0]}")); return not miss
def good(k): F=one(f'{R}/{k}.py'); print(f"{'ok  ' if not F else 'MISS'} {k}: "+(f'should be clean, found {F}' if F else 'clean')); return not F
def cardtests():
    import cards; ok=True
    for t in json.load(open(H+'/cards.json')):
        m,c=load(f"{R}/examples/{t['base']}.py",f"{R}/examples/{t['base']}.json"); c=copy.deepcopy(c); [c.__setitem__(k,v) for k,v in t['change'].items()]; m.card=c
        P=cards.problems(c,m); hit=any(t['says'] in p for p in P) if t['says'] else not P; ok&=hit; print('ok  ' if hit else 'MISS','card:',t['name'],'' if hit else P)
    return ok
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='-bad': r=[bad(k,json.load(open(H+'/expect.json'))[k]) for k in a[1:]]; sys.stdout.flush(); os._exit(not all(r))
    if a and a[0]=='-good': r=[good(k) for k in a[1:]]; sys.stdout.flush(); os._exit(not all(r))
    if a and a[0]=='-cards': r=cardtests(); sys.stdout.flush(); os._exit(not r)
    E=list(json.load(open(H+'/expect.json'))); G=sorted(f[len(R)+1:-3] for d in('examples','tests/good') for f in glob.glob(f'{R}/{d}/*.py')); run=lambda *x:subprocess.Popen([sys.executable,'-W','ignore',__file__,*x],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    P=[run('-bad',*E[i::2]) for i in(0,1)]+[run('-good',*G),run('-cards')]; out=[p.communicate()[0] for p in P]; print(''.join(out),end=''); good_=not any(p.returncode or 'MISS' in o for p,o in zip(P,out)); print(f'ALL GOOD: {len(E)} bad poses caught, {len(G)} good ones clean' if good_ else 'SOMETHING FAILED'); sys.exit(not good_)
