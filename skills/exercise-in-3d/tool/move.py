"""One command for a 3D exercise GIF, from an empty card to a finished loop.   venv/bin/python move.py <command> <name> ...
  new <name> <position> "<Title>" [seconds] [example]   start a move from that position's finished pose, or from an example you name: moves/<name>.py and cards/<name>.json. Positions: supine prone side kneeling all-fours standing wall hanging sitting
  next <name>                                 run the next stage. It stops at the first thing to fix, or when it needs your eyes
  yes <name> "<what you compared and saw>"    you looked, and it's right
  no <name> "<what is wrong>"                 you looked, and it isn't. Keeps the pose as a case for a new check
  save <name> <folder>                        put the finished GIF and WebP in that folder
  before-after <name> [old.webp]              the old loop above the new one
  stats <name>                                tries, minutes and faults per stage
  share-tools                                 put improved checks, tests and starting poses back in the skill, once every test passes
Order: card, check (2 s), strip, real frames (40 s), loop (minutes). Each stage runs only when the one before it holds for the pose as it is now.
Weights and gym machines: equipment.py makes them. Start from the example that uses the one you need: dumbbell_curl, kettlebell_deadlift, goblet_squat, lat_pulldown, seated_cable_row, leg_press, chest_press or leg_extension."""
import sys,os,re,json,time,glob,shutil,subprocess,hashlib,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); START=os.getcwd(); os.chdir(HERE); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
try: SET=json.load(open('.setup.json'))
except OSError: SET=dict(tool=HERE,files={})
TOOL=SET['tool']; PY=[sys.executable,'-W','ignore']
BASE={'supine':'dead_bug','prone':'chin_to_forehead','side':'open_book','kneeling':'kneeling_reach','all-fours':'all_fours','standing':'owl_looks_back','wall':'wall_angels','hanging':'dead_hang','sitting':'sitting'}
LOOK={
 'strip':'''Compare it with {ref}, moment by moment:
  - would someone name this exercise from the strip alone?
  - does the part that matters move the right way and far enough, and does the camera show it best?
  - does a common mistake show?   - do hands, neck and shoulders look at ease?''',
 'frames':'''Last cheap look. Do hands and feet meet the floor, handle or plate the way a person's would? Check the face, the edges and the clothes, and whether it still reads as the exercise. For a closer look anywhere: one.py <name> <seconds> 640 <part>''',
 'loop':'''Look at the moments in order, at phone size. The last two are the end and the start.
  - does the movement flow, with the effort where it belongs?   - would you do the exercise right by copying it?'''}
HINT={'arm rolled':'swing the elbow direction (the 4th thing in H) outward, in this key pose or the one before or after it','forearm twist':'turn the palm less, or add a key pose halfway through the turn','not straight':'in the arm space a length of .99 bends 17 degrees; next to world keys in the same hand it takes about 1.13; with holding(), move the handle a centimetre or two further from the shoulder','only partly down':'lower the wrist, tilt the fingers down a little, or use grip rest','toes pointed':'make the third number of toe= more negative, like -.6 to -.8, and turn sole= to match','hit hand':'move the handle away from the body, or turn the palm','hit forearm':'raise the hand or move it forward before you change the elbow direction','low back hollow':'tip the hips back in body= and bend spine= the other way','spin':'keep the elbow direction alike in neighbouring key poses','arc':'add a key pose halfway','weight':'move the hips over the feet, hands or knees that carry the body','out of picture':'raise height in view, or move target: it is (left, BACK, up)','hidden':'turn az or raise el in view','small figure':'lower height in view'}
def die(s,c=1): print(s); sys.stdout.flush(); os._exit(c)
def where(s,ext):
    """a move's file: yours, or a finished example's"""
    f=[f'{d}/{s}.{ext}' for d in(dict(py='moves',json='cards')[ext],'examples')]; return f[0] if os.path.exists(f[0]) or not os.path.exists(f[1]) else f[1]
def stem(a): return re.sub(r'\.(py|json)$','',os.path.basename(a))
def log(s,stage,ok,note=''):
    os.makedirs('build/log',exist_ok=True); open(f'build/log/{s}.jsonl','a').write(json.dumps(dict(t=round(time.time()),stage=stage,ok=ok,note=note))+'\n')
def logs(s):
    try: return [json.loads(x) for x in open(f'build/log/{s}.jsonl')]
    except OSError: return []
def state(s):
    try: return json.load(open(f'build/log/{s}.state'))
    except Exception: return {}
def put(s,**k): os.makedirs('build/log',exist_ok=True); d=state(s); d.update(k); json.dump(d,open(f'build/log/{s}.state','w'))
def cut(src,name):
    """drop a keyword argument from the Move(...) call"""
    i=re.search(r'(?<=[,\s])'+name+r'\s*=(?!=)',src)
    if not i: return src
    j=i.end(); d=0; q=None
    while j<len(src):
        c=src[j]
        if q: q=None if c==q else q
        elif c in '\'"': q=c
        elif c in '([{': d+=1
        elif c in ')]}':
            if d==0: break
            d-=1
        elif c==',' and d==0: break
        j+=1
    return src[:i.start()]+src[j+(src[j]==','):]
def new(s,pos,title,sec=None,like=None):
    if pos not in BASE: die(f'position: one of {", ".join(BASE)}')
    if sec and not re.match(r'^[\d.]+$',sec): sec,like=None,sec
    like=stem(like or BASE[pos])
    if not os.path.exists(f'examples/{like}.py'): die(f'no examples/{like}.py. There are: '+', '.join(sorted(stem(f) for f in glob.glob('examples/*.py'))))
    if not re.match(r'^[a-z][a-z0-9_]+$',s): die('name: small letters, numbers and _, like glute_bridge')
    if os.path.exists(f'examples/{s}.json'): die(f'examples/{s}.py is a finished one: move.py next {s} takes it straight to the loop')
    for f in(f'moves/{s}.py',f'cards/{s}.json',f'examples/{s}.py'):
        if os.path.exists(f): die(f'{f} is already there: change that one, or use another name')
    src=open(f'examples/{like}.py').read(); m=re.search(r"Move\('([^']*)','([^']*)',\s*([\d.]+)",src); T=float(sec or m[3]); id_=s.replace('_','-')
    src=src[:m.start()]+f"Move('{id_}',{title!r},{T:g}"+src[m.end():]; src=cut(cut(src,'rules'),'allow'); src='\n'.join(l for l in src.split('\n') if not l.startswith('#')).strip()
    os.makedirs('moves',exist_ok=True); os.makedirs('cards',exist_ok=True)
    open(f'moves/{s}.py','w').write(f'# {title}. Contacts, clearances and sources are in cards/{s}.json. Poses start from examples/{like}.py: change them, and give each segment boundary a key pose.\n{src}\n')
    import cards
    c=dict(id=id_,title=title,position=pos,sides='TODO',cue='TODO',caution='TODO who should skip or ease it, or "none"',
      sources=[dict(url='TODO',by='TODO',kind='TODO clinic|organisation|teacher|study|video',teaches='TODO') for _ in range(3)],version='TODO which version is shown, and why',disagree='TODO what the sources differ on, or "nothing"',pictures=dict(start='TODO',end='TODO'),
      segments=[['set',0,.4,'TODO'],['out',.4,1.9,'TODO'],['hold',1.9,2.6,'TODO'],['back',2.6,T,'TODO']],hold=['hold'],touch=[[p,'mat' if pos in('supine','prone','all-fours') and "'mat'" in src or 'MAT' in src else 'wall' if p=='back' else 'seat' if pos=='sitting' else 'floor','all'] for p in cards.RESTS[pos]],clear=[],straight=[],lifts={},show=['head'],mistakes=[dict(what='TODO',check='touch')],loosen={},reasons={})
    if os.path.exists(f'examples/{like}.json'):
        e=json.load(open(f'examples/{like}.json')); have={x[0] for x in c['touch']}; c['touch']+=[x for x in e['touch'] if x[0] not in have and x[2:] in([],['all'])]; c['show']=e['show']
    json.dump(c,open(f'cards/{s}.json','w'),indent=1); log(s,'new',True,pos); print(f'moves/{s}.py and cards/{s}.json are ready. Fill the card first (cards.py explains the fields), then: move.py next {s}')
def load(s):
    try: return importlib.import_module(s).MOVE
    except FileNotFoundError as e: die(str(e))
    except ModuleNotFoundError: die(f'no moves/{s}.py. Start with: move.py new {s} <position> "<Title>"')
    except Exception as e: log(s,'pose',False,repr(e)); die(f'moves/{s}.py does not run: {e!r}')
def moments(m):
    """the moments most worth a real frame: the start, each hold, and the middle of the segments where the body travels most. Never the same pose twice"""
    import solver as S,numpy as np
    c=m.card; sg=c['segments']; mid=lambda x:(x[1]+x[2])/2; at=lambda t:np.stack([S.solve(m,t)[1][k] for k in('wrist.L','wrist.R','foot.L','foot.R','head','root','spine03')]); travel=lambda x:np.abs(at(mid(x))-at(x[1])).max()
    o=[]
    for t in [0.]+[mid(x) for x in sg if x[0] in c['hold']]+[mid(x) for x in sorted((x for x in sg if x[0] not in c['hold']),key=travel,reverse=True)]:
        if len(o)<4 and all(np.linalg.norm(at(t)-at(u),axis=1).max()>.03 for u in o): o.append(t)
    return sorted(o)
def closeups(m):
    """(moment, part) for the places where hands and feet meet something, at the first hold"""
    c=m.card; sg=c['segments']; h=[(x[1]+x[2])/2 for x in sg if x[0] in c['hold']] or [0.]; near='LR' if m.view.get('az',0)%360<180 else 'RL'      # the side that faces the camera first
    return [(h[0],p) for p in [k+q for q in near for k in('hand.','foot.')]]
def look(s,stage,k,what):
    then=dict(strip='yes renders real frames and close-ups (about a minute)',frames='yes starts the full render (2 to 8 minutes), so run it in the background',loop='yes finishes the move')[stage]
    put(s,wait=stage,key=k); log(s,stage+' ready',True); ref='your pictures' if not json.load(open(where(s,'json'))).get('pictures',{}).get('none') else 'the steps your sources describe'; die(f'\nLOOK: {what}\n{LOOK[stage].replace("{ref}",ref)}\nThen: move.py yes {s} "<what you compared and saw>"   or   move.py no {s} "<what is wrong>"\n({then})',0)
def nxt(s):
    import cards
    f=where(s,'json')
    if not os.path.exists(f): die(f'no {f}. Start with move.py new')
    try: c=json.load(open(f))
    except Exception as e: die(f'{f}: {e}')
    P=cards.problems(c)
    if P: log(s,'card',False,f'{len(P)}'); die('CARD, fix these:\n  '+'\n  '.join(P))
    if not any(x['stage']=='card' and x['ok'] for x in logs(s)): log(s,'card',True); print('Card: complete.')
    m=load(s); P=cards.problems(c,m)
    if P: log(s,'pose',False,f'{len(P)}'); die('MOVE FILE AGAINST CARD, fix these:\n  '+'\n  '.join(P))
    import lint,posekey
    F=lint.lint(m,.25)
    if F:
        log(s,'check',False,'; '.join(f'{a} {b}' for a,b in F)); [print('   hint:',h) for w,h in HINT.items() if any(w in f'{a} {b}' for a,b in F)]; subprocess.run(PY+['preview.py',s,'6','260'],capture_output=True); die(f'Fix hips and torso first, then feet, head, hands. The strip so far, faults in red: build/pre_{s}.png\nfit.py <name> <keys> can take off the last centimetre or two, except for keys made by swing(): change the numbers in their pose function instead.')
    k=posekey.key(m); st=state(s); seen=st.get('yes',{})
    if st.get('wait') and st.get('key')!=k: log(s,st['wait'],False,'pose changed after looking'); put(s,wait=None)
    if not any(x['stage']=='check' and x['ok'] and x['note']==k for x in logs(s)): log(s,'check',True,k)
    if seen.get('strip')!=k: subprocess.run(PY+['preview.py',s,'6','300','75:6,-60:20'],capture_output=True); look(s,'strip',k,f'build/pre_{s}.png'+('' if 'none' in c['pictures'] else ', and your pictures: '+', '.join(c['pictures'].values())))
    if seen.get('frames')!=k:
        ts=moments(m); jobs=[(t,None) for t in ts]+closeups(m); px=480; run=lambda i,t,p:subprocess.Popen(PY+['one.py',s,f'{t:.2f}',str(px)]+([p] if p else []),env=dict(os.environ,ONE=str(i)),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for a in range(0,len(jobs),4): [p.wait() for p in [run(a+i,*x) for i,x in enumerate(jobs[a:a+4])]]
        from PIL import Image
        o=Image.new('RGB',(px*4,px*2),(236,231,220))
        for i in range(len(jobs)): f=f'build/one_{s}_{i}.png'; o.paste(Image.open(f),(px*(i if i<len(ts) else i-len(ts)),px*(i>=len(ts)))); os.remove(f)
        o.save(f'build/one_{s}.png'); look(s,'frames',k,f'build/one_{s}.png, real frames at {", ".join(f"{t:.1f}" for t in ts)} s, and under them close-ups of '+', '.join(p for _,p in closeups(m))+f' at {closeups(m)[0][0]:.1f} s')
    if seen.get('loop')!=k:
        print('Rendering the loop. Run this in the background if your commands have a time limit; it carries on where it stopped.',flush=True); t=time.time(); r=subprocess.run(['sh','make.sh',s]); 
        if r.returncode or not os.path.exists(f'out/{s}.webp'): log(s,'render',False); die('the loop did not finish, see above. Run next again')
        log(s,'render',True,f'{time.time()-t:.0f} s'); look(s,'loop',k,f'build/strip_{s}.png')
    die(f'{s} is finished. Put it where the user wants it: move.py save {s} <folder>',0)
def answer(s,ok,note):
    import posekey
    st=state(s); w=st.get('wait')
    if not w: die('nothing is waiting for your eyes: run move.py next first')
    if len(note.split())<4: die('say in a few words what you compared and what you saw')
    if posekey.key(load(s))!=st['key']: die('the pose changed after that picture was made: run move.py next again')
    log(s,w,ok,note)
    if ok: y=st.get('yes',{}); y[w]=st['key']; put(s,yes=y,wait=None); print('Noted. '+dict(strip='Next: real frames.',frames='Next: the full loop.',loop='')[w],flush=True); nxt(s)
    os.makedirs('tests/by_eye',exist_ok=True); n=len(glob.glob(f'tests/by_eye/{s}_*.py'))+1; b=f'tests/by_eye/{s}_{n}'; shutil.copy(where(s,'py'),b+'.py'); shutil.copy(where(s,'json'),b+'.json'); open(b+'.txt','w').write(f'{w}: {note}\n'); put(s,wait=None)
    die(f'Kept as {b}.py. Fix the pose, then run next.\nCould a script measure this fault? Then add the measurement to sense.py or lint.py and the case to tests/expect.json, so no later move needs eyes for it.',0)
def sha(f): return hashlib.md5(open(f,'rb').read()).hexdigest() if os.path.exists(f) else None
def save(s,folder):
    import posekey; m=load(s)
    if state(s).get('yes',{}).get('loop')!=posekey.key(m): die(f'not finished yet: move.py next {s}')
    d=os.path.abspath(os.path.join(START,os.path.expanduser(folder))); os.makedirs(d,exist_ok=True); c=m.card
    for e in('gif','webp'): t=f"{d}/{s.replace('_','-')}.{e}"; old=os.path.exists(t); shutil.copyfile(f'out/{s}.{e}',t); print(t,'(replaced the one that was there)' if old else '')
    log(s,'save',True,d); print(f"Cue: {c['cue']}\nCaution: {c['caution']}\nPosed from: "+', '.join(f"{x['by']} ({x['url']})" for x in c['sources']))
def remember(tool):
    """setup.sh calls this once: where this copy came from, and what its files looked like"""
    fs=[f[2:] for f in glob.glob('./**/*',recursive=True) if f.endswith(('.py','.sh','.json')) and not f.startswith('./venv')]; json.dump(dict(tool=tool,files={f:sha(f) for f in sorted(fs)}),open('.setup.json','w'),indent=1)
def tools():
    """tool files changed or added in this copy: scripts, tests, starting poses"""
    b=SET['files']; fs=glob.glob('*.py')+glob.glob('*.sh')+glob.glob('examples/*.*')+glob.glob('tests/*.*')+glob.glob('tests/bad/*.*')+glob.glob('tests/good/*.*')
    return sorted(f for f in fs if b and not f.startswith('_') and sha(f)!=b.get(f) and sha(f)!=sha(f'{TOOL}/{f}'))
def share():
    t=tools()
    if not t: die('no tool files changed in this copy',0)
    b=SET['files']; clash=[f for f in t if os.path.exists(f'{TOOL}/{f}') and sha(f'{TOOL}/{f}')!=b.get(f)]
    if clash: die('the skill has newer versions of these than your copy started from. Merge them into yours, and put the md5 of the skill\'s version in .setup.json: '+', '.join(clash))
    print('Running the tests first...',flush=True)
    if subprocess.run([sys.executable,'tests/run.py']).returncode: die('not shared: the tests must pass')
    try: [os.makedirs(os.path.dirname(f'{TOOL}/{f}') or '.',exist_ok=True) or shutil.copy(f,f'{TOOL}/{f}') for f in t]
    except OSError as e: die(f'the skill folder can\'t be written ({e}). Send these to the skill\'s repo as a pull request: '+', '.join(t))
    print(f'Now in {TOOL}:',', '.join(t),'\nCommit them in the skill\'s repo, or the next install of the skill drops them. If a new tool or field needs words, add them to its README.')
def before_after(s,old=None):
    from PIL import Image,ImageDraw
    old=os.path.join(START,old) if old else f'out/old/{s}.webp'; r=[]
    for f in(old,f'out/{s}.webp'):
        im=Image.open(f); n=im.n_frames; x=[]
        for i in range(5): im.seek(i*n//5); y=im.convert('RGB'); y.thumbnail((300,300)); x.append(y)
        r.append(x)
    o=Image.new('RGB',(1500,660),(250,249,245)); d=ImageDraw.Draw(o)
    for j,x in enumerate(r): d.text((8,j*330+8),('Before','Now')[j],fill=(40,40,40)); [o.paste(y,(300*i,j*330+28)) for i,y in enumerate(x)]
    o.save(f'build/before_after_{s}.png'); print(f'{HERE}/build/before_after_{s}.png')
def stats(s):
    L=logs(s)
    if not L: die('no log')
    f=lambda st,ok:[x for x in L if x['stage']==st and x['ok']==ok]; print(f"{s}: {(L[-1]['t']-L[0]['t'])/60:.0f} min from new to {L[-1]['stage']}")
    for st in('card','pose','check','strip','frames','render','loop'): r=[x for x in f(st,False) if x['note'].startswith('pose changed')]; print(f"  {st:7} {len(f(st,False))-len(r):2d} failed, {len(f(st,True)):2d} passed"+(f', {len(r)} redone after a change' if r else '')+(('   '+' | '.join(x['note'] for x in f(st,False) if x not in r)) if st in('strip','frames','loop') and len(f(st,False))>len(r) else ''))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['remember'] and len(a)==2: remember(a[1]); sys.stdout.flush(); os._exit(0)
    if a==['share-tools']: share(); sys.stdout.flush(); os._exit(0)
    if len(a)<2: die(__doc__,0 if not a or a[0] in('-h','--help','help') else 1)
    s=stem(a[1]); c=a[0]
    if c=='new': len(a)<4 and die('new <name> <position> "<Title>" [seconds] [example]'); new(s,*a[2:6])
    elif c=='next': nxt(s)
    elif c in('yes','no'): answer(s,c=='yes',' '.join(a[2:]))
    elif c=='save': len(a)<3 and die('save <name> <folder>'); save(s,a[2])
    elif c=='before-after': before_after(s,*a[2:3])
    elif c=='stats': stats(s)
    else: die(__doc__)
    sys.stdout.flush(); os._exit(0)
