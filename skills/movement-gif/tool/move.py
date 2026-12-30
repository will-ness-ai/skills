"""One command for a movement GIF, from an empty card to the library.   venv/bin/python move.py <command> <file> ...
  new <file> <position> "<Title>" [seconds]   start a move from the closest finished pose: moves/<file>.py and cards/<file>.json. Positions: supine prone side kneeling all-fours standing wall hanging
  next <file>                                 run the next stage. It stops at the first thing to fix, or when it needs your eyes
  yes <file> "<what you compared and saw>"    you looked, and it's right
  no <file> "<what is wrong>"                 you looked, and it isn't. Keeps the pose as a case for a new check
  add <file>                                  put a finished move in the library, and list the files its page needs
  share-tools                                 put improved checks, tests and starting poses back in the skill, once every test passes
  published <file>                            after a published copy of the page was updated
  before-after <file> [old.webp]              the old loop above the new one
  stats <file>                                tries, minutes and faults per stage
Order: card, check (2 s), strip, real frames (40 s), loop (minutes). Each stage runs only when the one before it holds for the pose as it is now.
Two homes: your moves live in the library ($EXERCISE_LIBRARY, or the one setup.sh was given). The scripts, tests and starter moves live in the skill."""
import sys,os,re,json,time,glob,shutil,subprocess,hashlib,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
try: SET=json.load(open('.setup.json'))
except OSError: SET=dict(tool=HERE,library='~/exercise-library',files={})
LIB=os.path.abspath(os.path.expanduser(os.environ.get('EXERCISE_LIBRARY') or SET['library'])); TOOL=SET['tool']; PY=[sys.executable,'-W','ignore']
BASE={'supine':'examples/core_1_dead_bug','prone':'moves/neck_1_chin_to_forehead','side':'moves/posture_4_open_book','kneeling':'examples/kneeling_reach','all-fours':'examples/all_fours','standing':'moves/baduanjin_4_wise_owl_looks_back','wall':'moves/posture_5_wall_angels','hanging':'moves/posture_10_dead_hang'}
LOOK={
 'strip':'''Compare it with your pictures, moment by moment:
  - would someone name this exercise from the strip alone?
  - does the part that matters move the right way and far enough, and does the camera show it best?
  - does a common mistake show?   - do hands, neck and shoulders look at ease?''',
 'frames':'''Last cheap look. Check the hands, the face, the edges and the clothes up close, and whether it still reads as the exercise.''',
 'loop':'''Look at the moments in order, at phone size. The last two are the end and the start.
  - does the movement flow, with the effort where it belongs?   - would you do the exercise right by copying it?'''}
HINT={'arm rolled':'swing the elbow direction (the 4th thing in H) outward, in this key pose or the one before or after it','forearm twist':'turn the palm less, or add a key pose halfway through the turn','not straight':'in the arm space a length of .99 bends 17 degrees; next to world keys in the same hand it takes about 1.13','only partly down':'lower the wrist, tilt the fingers down a little, or use grip rest','toes pointed':'tip toe= down towards the floor','spin':'keep the elbow direction alike in neighbouring key poses','arc':'add a key pose halfway','weight':'move the hips over the feet, hands or knees that carry the body','out of picture':'raise height in view, or move target: it is (left, BACK, up)','hidden':'turn az or raise el in view','small figure':'lower height in view'}
def die(s,c=1): print(s); sys.stdout.flush(); os._exit(c)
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
def new(s,pos,title,sec=None):
    if pos not in BASE: die(f'position: one of {", ".join(BASE)}')
    if not re.match(r'^[a-z]+_\d+_[a-z0-9_]+$',s): die('file: <set>_<number>_<name>, like core_2_glute_bridge')
    for f in(f'moves/{s}.py',f'cards/{s}.json'):
        if os.path.exists(f): die(f'{f} is already there: change that one')
    w=set(s.split('_')[2:])-{'the','and','to'}; tw=[os.path.basename(f)[:-3] for d in('moves','examples',LIB+'/moves') for f in glob.glob(d+'/*.py') if len(w&set(os.path.basename(f)[:-3].split('_')))>=max(1,len(w)-1)]
    if tw: print('Note: a move with a similar name exists:',', '.join(sorted(set(tw))))
    id_='-'.join(s.split('_')[:2]); used={json.load(open(f)).get('id') for f in glob.glob('cards/*.json')}|set(read('moves/info.json'))|set(read(LIB+'/moves/info.json'))
    if id_ in used: n=1+max([int(x.rsplit('-',1)[1]) for x in used if x.startswith(s.split('_')[0]+'-')]); die(f'{id_} is taken: use {s.split("_")[0]}_{n}_{"_".join(s.split("_")[2:])}')
    src=open(BASE[pos]+'.py').read(); m=re.search(r"Move\('([^']*)','([^']*)',\s*([\d.]+)",src); T=float(sec or m[3])
    src=src[:m.start()]+f"Move('{id_}','{title}',{T:g}"+src[m.end():]; src=cut(cut(src,'rules'),'allow'); src='\n'.join(l for l in src.split('\n') if not l.startswith('#')).strip()
    open(f'moves/{s}.py','w').write(f'# {title}. Contacts, clearances and sources are in cards/{s}.json. Poses start from {BASE[pos]}.py: change them, and give each segment boundary a key pose.\n{src}\n')
    import cards
    c=dict(id=id_,title=title,set=s.split('_')[0].capitalize(),position=pos,sides='TODO',reps='TODO',cue='TODO',teacher='TODO',caution='TODO who should skip or ease it, or "none"',
      sources=[dict(url='TODO',by='TODO',kind='TODO clinic|organisation|teacher|study|video',teaches='TODO') for _ in range(3)],version='TODO which version is shown, and why',disagree='TODO what the sources differ on, or "nothing"',pictures=dict(start='TODO',end='TODO'),
      segments=[['set',0,.4,'TODO'],['out',.4,1.9,'TODO'],['hold',1.9,2.6,'TODO'],['back',2.6,T,'TODO']],hold=['hold'],touch=[[p,'mat' if pos in('supine','prone','all-fours') and "'mat'" in src or 'MAT' in src else 'wall' if p=='back' else 'floor','all'] for p in cards.RESTS[pos]],clear=[],straight=[],lifts={},show=['head'],mistakes=[dict(what='TODO',check='touch')],loosen={},reasons={})
    json.dump(c,open(f'cards/{s}.json','w'),indent=1); log(s,'new',True,pos); print(f'moves/{s}.py and cards/{s}.json are ready. Fill the card first (python cards.py explains the fields), then: move.py next {s}')
def load(s):
    try: return importlib.import_module(s).MOVE
    except FileNotFoundError as e: die(str(e))
    except ModuleNotFoundError: die(f'no moves/{s}.py. Start with: move.py new {s} <position> "<Title>"')
    except Exception as e: log(s,'pose',False,repr(e)); die(f'moves/{s}.py does not run: {e!r}')
def moments(m):
    """the moments most worth a real frame: each hold, and the middle of the segment where the hands and feet travel most"""
    import solver as S,numpy as np
    c=m.card; sg=c['segments']; mid=lambda x:(x[1]+x[2])/2; h=[mid(x) for x in sg if x[0] in c['hold']][:2]
    def travel(x): A=[np.stack([S.solve(m,t)[1][k] for k in('wrist.L','wrist.R','foot.L','foot.R','head')]) for t in(x[1],mid(x))]; return np.abs(A[1]-A[0]).max()
    r=sorted((x for x in sg if x[0] not in c['hold']),key=travel,reverse=True); return sorted((h+[mid(x) for x in r])[:3])
def look(s,stage,k,what):
    then=dict(strip='yes renders three real frames (about 40 s)',frames='yes starts the full render (2 to 8 minutes), so run it in the background',loop='yes finishes the move')[stage]
    put(s,wait=stage,key=k); log(s,stage+' ready',True); die(f'\nLOOK: {what}\n{LOOK[stage]}\nThen: move.py yes {s} "<what you compared and saw>"   or   move.py no {s} "<what is wrong>"\n({then})',0)
def nxt(s):
    import cards
    if not os.path.exists(f'cards/{s}.json'): die(f'no cards/{s}.json. Start with move.py new, or look.sh and make.sh for an older move without a card')
    try: c=json.load(open(f'cards/{s}.json'))
    except Exception as e: die(f'cards/{s}.json: {e}')
    P=cards.problems(c)
    if P: log(s,'card',False,f'{len(P)}'); die('CARD, fix these:\n  '+'\n  '.join(P))
    if not any(x['stage']=='card' and x['ok'] for x in logs(s)): log(s,'card',True); print('Card: complete.')
    m=load(s); P=cards.problems(c,m)
    if P: log(s,'pose',False,f'{len(P)}'); die('MOVE FILE AGAINST CARD, fix these:\n  '+'\n  '.join(P))
    import lint,posekey
    F=lint.lint(m,.25)
    if F:
        log(s,'check',False,'; '.join(f'{a} {b}' for a,b in F)); [print('   hint:',h) for w,h in HINT.items() if any(w in f'{a} {b}' for a,b in F)]; subprocess.run(PY+['preview.py',s,'6','260'],capture_output=True); die(f'Fix the biggest number first: hips and torso, then feet, head, hands. The strip so far, faults in red: build/pre_{s}.png\nfit.py <file> <keys> can take off the last centimetre or two.')
    k=posekey.key(m); st=state(s); seen=st.get('yes',{})
    if st.get('wait') and st.get('key')!=k: log(s,st['wait'],False,'pose changed after looking'); put(s,wait=None)
    if not any(x['stage']=='check' and x['ok'] and x['note']==k for x in logs(s)): log(s,'check',True,k)
    if seen.get('strip')!=k: subprocess.run(PY+['preview.py',s,'6','300','75:6,-60:20'],capture_output=True); look(s,'strip',k,f'build/pre_{s}.png'+(', and the words of your sources, since there are no pictures' if 'none' in c['pictures'] else ', and your pictures: '+', '.join(c['pictures'].values())))
    if seen.get('frames')!=k:
        ts=moments(m); pr=[subprocess.Popen(PY+['one.py',s,f'{t:.2f}','640'],env=dict(os.environ,ONE=str(i)),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for i,t in enumerate(ts)]; [p.wait() for p in pr]
        from PIL import Image
        im=[Image.open(f'build/one_{s}_{i}.png') for i in range(len(ts))]; o=Image.new('RGB',(640*len(im),640)); [o.paste(x,(640*i,0)) for i,x in enumerate(im)]; o.save(f'build/one_{s}.png'); look(s,'frames',k,f'build/one_{s}.png, real frames at {", ".join(f"{t:.1f}" for t in ts)} s')
    if seen.get('loop')!=k:
        print('Rendering the loop. Run this in the background if your commands have a time limit; it carries on where it stopped.',flush=True); t=time.time(); r=subprocess.run(['sh','make.sh',s]); 
        if r.returncode or not os.path.exists(f'out/big/{s}.webp'): log(s,'render',False); die('the loop did not finish, see above. Run next again')
        log(s,'render',True,f'{time.time()-t:.0f} s'); mb=os.path.getsize(f'out/big/{s}.webp')/1e6; mb>1.5 and print(f'Note: {mb:.1f} MB is heavy for a phone'); look(s,'loop',k,f'out/big/{s}_strip.png')
    die(f'{s} is finished: out/{s}.webp and out/big/{s}.webp. To put it in the library: move.py add {s}',0)
def answer(s,ok,note):
    import posekey
    st=state(s); w=st.get('wait')
    if not w: die('nothing is waiting for your eyes: run move.py next first')
    if len(note.split())<4: die('say in a few words what you compared and what you saw')
    if posekey.key(load(s))!=st['key']: die('the pose changed after that picture was made: run move.py next again')
    log(s,w,ok,note)
    if ok: y=st.get('yes',{}); y[w]=st['key']; put(s,yes=y,wait=None); print('Noted. '+dict(strip='Next: real frames.',frames='Next: the full loop.',loop='')[w],flush=True); nxt(s)
    os.makedirs('tests/by_eye',exist_ok=True); n=len(glob.glob(f'tests/by_eye/{s}_*.py'))+1; b=f'tests/by_eye/{s}_{n}'; shutil.copy(f'moves/{s}.py',b+'.py'); shutil.copy(f'cards/{s}.json',b+'.json'); open(b+'.txt','w').write(f'{w}: {note}\n'); put(s,wait=None)
    die(f'Kept as {b}.py. Fix the pose, then run next.\nCould a script measure this fault? Then add the measurement to sense.py or lint.py and the case to tests/expect.json, so no later move needs eyes for it.',0)
def read(f):
    try: return json.load(open(f))
    except OSError: return {}
def pull(skip=None,id_=None):
    """bring the library's newest moves into this copy, except the one being worked on"""
    for d in('moves','cards'):
        os.makedirs(d,exist_ok=True)
        for f in glob.glob(f'{LIB}/{d}/*'):
            if os.path.isfile(f) and stem(f) not in(skip,'info','fits','known'): shutil.copy2(f,f'{d}/{os.path.basename(f)}')
    for n in('info','fits'):
        o={**read(f'moves/{n}.json'),**{k:v for k,v in read(f'{LIB}/moves/{n}.json').items() if k!=id_}}; json.dump(o,open(f'moves/{n}.json','w'),indent=1,ensure_ascii=False)
    for f in glob.glob(LIB+'/*.py'):                                      # helpers that a move of yours imports
        if not os.path.exists(os.path.basename(f)): shutil.copy2(f,'.')
def connect(tool,lib):
    """setup.sh calls this once: overlay the library, and remember where things came from and what they looked like"""
    global LIB
    LIB=lib; pull(); fs=[f[2:] for f in glob.glob('./**/*',recursive=True) if f.endswith(('.py','.sh','.json')) and not f.startswith(('./venv','./web','./build'))]
    json.dump(dict(tool=tool,library=lib,files={f:sha(f) for f in sorted(fs)}),open('.setup.json','w'),indent=1)
def sha(f): return hashlib.md5(open(f,'rb').read()).hexdigest() if os.path.exists(f) else None
def add(s):
    import posekey; m=load(s); k=posekey.key(m)
    if state(s).get('yes',{}).get('loop')!=k: die(f'not finished yet: move.py next {s}')
    os.makedirs(LIB,exist_ok=True); lock=LIB+'/.lock'
    try: os.mkdir(lock)
    except FileExistsError:
        if time.time()-os.path.getmtime(lock)<900: die('another session is adding a move: try again in a few minutes')
    try:
        c=json.load(open(f'cards/{s}.json')); id_=c['id']; pull(s,id_)       # everyone else's newest files first
        entry=dict(set=c['set'],reps=c['reps'],cue=c['cue']+('' if c['caution'].strip().lower()=='none' else ' '+c['caution'].strip().rstrip('.')+'.'),teacher=c['teacher']); info=read('moves/info.json'); info[id_]=entry; json.dump(info,open('moves/info.json','w'),indent=1,ensure_ascii=False)
        r=subprocess.run(PY+['export_web.py'],capture_output=True,text=True)
        if r.returncode or 'glb KB' not in r.stdout: die('export failed:\n'+(r.stderr or r.stdout)[-800:])
        os.makedirs('web/loops',exist_ok=True); [shutil.copy(f'out/{s}.{e}',f'web/loops/{s}.{e}') for e in('webp','jpg')]
        old=f'{LIB}/out/{s}.webp'
        if os.path.exists(old): shutil.copy(old,f'out/old/{s}.webp'); before_after(s)
        helpers=[f for f in tools() if '/' not in f and f.endswith('.py') and f not in SET['files']]
        send=[f'moves/{s}.py',f'cards/{s}.json','web/figure.glb','web/moves.json']+[f'web/loops/{s}.{e}' for e in('webp','jpg')]+[f'out/{s}.{e}' for e in('webp','gif','jpg')]+[f'out/big/{s}.{e}' for e in('webp','jpg')]+helpers+([] if os.path.exists(LIB+'/web/index.html') else ['web/index.html'])
        ch=[f for f in send if sha(f)!=sha(f'{LIB}/{f}')]; [os.makedirs(os.path.dirname(f'{LIB}/{f}'),exist_ok=True) or shutil.copy(f,f'{LIB}/{f}') for f in ch]
        for n,v in(('info',entry),('fits',read('moves/fits.json').get(id_))):   # the library keeps the entries of its own moves only
            p=f'{LIB}/moves/{n}.json'; o=read(p)
            if o.get(id_)!=v: o.pop(id_,None); o.update({id_:v} if v else {}); json.dump(o,open(p,'w'),indent=1,ensure_ascii=False)
        p=LIB+'/CREDITS.md'; L=open(p).read().splitlines() if os.path.exists(p) else ['# Credits','','Body, joints and skin weights: MakeHuman base mesh, CC0. No footage of a teacher is included.','']
        L=[x for x in L if not x.startswith(c['title']+': posed from ')]+[f"{c['title']}: posed from {', '.join(x['by'] for x in c['sources'])} (links in `cards/{s}.json`).  "]; open(p,'w').write('\n'.join(L)+'\n')
        q=LIB+'/web/to_publish.json'; todo=read(q); todo[s]=sorted(set(todo.get(s,[]))|{f[4:] for f in ch if f.startswith('web/')}); json.dump(todo,open(q,'w'),indent=1)
    finally:
        try: os.rmdir(lock)
        except OSError: pass
    bad=[f for f in ch if sha(f)!=sha(f'{LIB}/{f}')]; log(s,'add',not bad); t=[f for f in tools() if f not in helpers]
    if t: print('You also improved',', '.join(t)+'. Put them back in the skill with: move.py share-tools')
    print(f'Show the user {LIB}/out/big/{s}.webp')
    print(f'In the library, {LIB}:',', '.join(ch)); bad and print('NOT the same after copying, run add again:',bad)
    print(f'See the whole library: python3 -m http.server -d {LIB}/web')
    print('If the library page is published somewhere, update these files there, as a patch on its live version:\n'+json.dumps([dict(**{'as':f},path=f'{LIB}/web/{f}') for f in sorted({x for v in todo.values() for x in v})])); die(f'Then: move.py published {s}',0)
def tools():
    """tool files changed or added in this copy: scripts, tests, starting poses, known faults"""
    b=SET['files']; fs=glob.glob('*.py')+glob.glob('*.sh')+glob.glob('examples/*.*')+glob.glob('tests/*.*')+glob.glob('tests/bad/*.*')+['moves/known.json']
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
    print(f'Now in {TOOL}:',', '.join(t),'\nCommit them in the skill\'s repo, or the next install of the skill drops them. If a new tool or field needs words, add them to the README there.')
def published(s): q=LIB+'/web/to_publish.json'; json.dump({},open(q,'w')); log(s,'published',True); print('Noted.')
def before_after(s,old=None):
    from PIL import Image,ImageDraw
    old=old or f'out/old/{s}.webp'; r=[]
    for f in(old,f'out/{s}.webp'):
        im=Image.open(f); n=im.n_frames; x=[]
        for i in range(5): im.seek(i*n//5); x.append(im.convert('RGB').resize((300,300)))
        r.append(x)
    o=Image.new('RGB',(1500,660),(250,249,245)); d=ImageDraw.Draw(o)
    for j,x in enumerate(r): d.text((8,j*330+8),('Before','Now')[j],fill=(40,40,40)); [o.paste(y,(300*i,j*330+28)) for i,y in enumerate(x)]
    o.save(f'out/{s}_before_after.png'); print(f'out/{s}_before_after.png')
def stats(s):
    L=logs(s)
    if not L: die('no log')
    f=lambda st,ok:[x for x in L if x['stage']==st and x['ok']==ok]; print(f"{s}: {(L[-1]['t']-L[0]['t'])/60:.0f} min from new to {L[-1]['stage']}")
    for st in('card','pose','check','strip','frames','render','loop'): print(f"  {st:7} {len(f(st,False)):2d} failed, {len(f(st,True)):2d} passed"+(('   '+' | '.join(x['note'] for x in f(st,False))) if st in('strip','frames','loop') else ''))
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['connect'] and len(a)==3: connect(*a[1:]); sys.stdout.flush(); os._exit(0)
    if a==['share-tools']: share(); sys.stdout.flush(); os._exit(0)
    if len(a)<2: die(__doc__,0 if not a or a[0] in('-h','--help','help') else 1)
    s=stem(a[1]); c=a[0]
    if c=='new': len(a)<4 and die('new <file> <position> "<Title>" [seconds]'); new(s,*a[2:5])
    elif c=='next': nxt(s)
    elif c in('yes','no'): answer(s,c=='yes',' '.join(a[2:]))
    elif c=='add': add(s)
    elif c=='published': published(s)
    elif c=='before-after': before_after(s,*a[2:3])
    elif c=='stats': stats(s)
    else: die(__doc__)
    sys.stdout.flush(); os._exit(0)
