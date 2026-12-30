"""The move card: one JSON file per move, cards/<file>.json. It is the only place where contacts, clearances, straight limbs, sources and cue are written.
lint.py gets its rules from here, and the finished GIF gets its credits from here. `move.py new` writes an empty one. examples/dead_bug.json is a finished one, examples/leg_press.json one with a machine.
Fields
  position   supine prone side kneeling all-fours standing wall hanging sitting        sides  "each side" | "alternates" | "both together"
  sources    3 or more, from different sites: {"url","by","kind": clinic|organisation|teacher|study|video,"teaches": one line in your own words}
  caution    who should skip or ease it, 15 words at most; or "none"
  cue        the one thing that makes the move work, 30 words at most, for whoever follows it
  version    which version is shown and why, one line. disagree: what the sources differ on, or "nothing"
  pictures   {"start": file or link you looked at, "end": ...} or {"none": why}
  segments   [["name", from, to, "the one thing that happens"], ...] back to back over the whole loop. hold: names of the held ones
  touch      [["part","floor or prop name","all" or [segment names]], ...]       clear [["part","target",cm, when], ...]       straight [["elbow.L", when], ...]
             touch passes within 1 cm (hips, thighs 1.5, lowback 2.5), straight within a 20 degree bend for elbows and 10 for knees. A prop's target is its name, a body part works too: ["hand.L","torso"].
             clear also keeps parts apart: ["shin.L","shin.R",25,"bottom"] catches knees that fall inward
  level      [["leg.L", when], ...] a limb or the back that should be flat to the floor: arm.L arm.R leg.L leg.R back
  tucked     [when, ...] the tailbone is tucked under and the low back flat, with nothing behind it to touch: "all" or a segment name
  lifts      {"part": why} for a part that this position normally rests on but this move takes off. Half kneeling: position kneeling, and the front leg's shin goes here
  show       parts that must be seen in the holds: ["head","hand.L", ...]             mistakes [{"what","check": name of the field that catches it, or "eye"}]
  loosen     {"head in pillow": [2.8, "why"]} a higher limit, with a reason. The key is the check's own words between the kind and the colon          reasons {"length"|"hold"|"small motion"|"flat hands"|"close-up"|"sources": why} for an unusual choice
Parts: """
import os,json,glob,re
from urllib.parse import urlparse
HERE=os.path.dirname(os.path.abspath(__file__)); BODY='head neck torso pelvis uparm.L uparm.R forearm.L forearm.R hand.L hand.R thigh.L thigh.R shin.L shin.R foot.L foot.R'.split(); PSEUDO=['lowback','back','seat','arms']; __doc__+=' '.join(BODY+PSEUDO)+'. Straight: elbow.L elbow.R knee.L knee.R'
RESTS={'supine':['lowback','pelvis','head'],'prone':['pelvis'],'side':['pelvis','head'],'kneeling':['shin.L','shin.R'],'all-fours':['hand.L','hand.R','shin.L','shin.R'],'standing':['foot.L','foot.R'],'wall':['foot.L','foot.R'],'hanging':['hand.L','hand.R'],'sitting':['pelvis']}
TOL={'lowback':2.5,'pelvis':1.5,'back':.8,'torso':1.,'seat':1.,'head':1.,'thigh.L':1.5,'thigh.R':1.5}; BENT={'elbow':20,'knee':10}
KINDS=('clinic','organisation','teacher','study','video')
def load_all():
    o={}
    for f in glob.glob(HERE+'/examples/*.json')+glob.glob(HERE+'/cards/*.json'):
        try: c=json.load(open(f)); o[c['id']]=c
        except Exception as e: print(f'{f}: not valid JSON ({e})')
    return o
def when(c,w):
    """seconds covered by "all", a segment name or a list of them, as [(from,to)] with touching ones joined"""
    s=c['segments']
    if w in('all',None): return [(0,s[-1][2])]
    w=[w] if isinstance(w,str) else w; o=[]
    for n,a,b,*_ in s:
        if n in w: o.append([a,b]) if not o or abs(o[-1][1]-a)>.01 else o[-1].__setitem__(1,b)
    return [tuple(x) for x in o]
def rules(c):
    r=[]
    for p,on,*w in c.get('touch',[]): r+=[(p,on,TOL.get(p,1.),a,b) for a,b in when(c,w[0] if w else 'all')]
    for p,on,cm,*w in c.get('clear',[]): r+=[(p,'clear '+on,cm,a,b) for a,b in when(c,w[0] if w else 'all')]
    for p,*w in c.get('straight',[]): r+=[(p,'bend',BENT[p.split('.')[0]],a,b) for a,b in when(c,w[0] if w else 'all')]
    for p,*w in c.get('level',[]): r+=[(p,'level',10,a,b) for a,b in when(c,w[0] if w else 'all')]
    for w in c.get('tucked',[]): r+=[('lowback','tucked',1.7,a,b) for a,b in when(c,w)]
    return r
def allow(c): return {k:v[0] for k,v in c.get('loosen',{}).items()}
NEED='id title position sides cue sources version disagree pictures segments hold touch show mistakes caution'.split()
def problems(c,m=None):
    """everything about the card that a script can judge. m, the Move, adds the checks that compare the two"""
    P=[]; no=P.append; R=c.get('reasons',{}); fill=lambda v:isinstance(v,str) and (not v.strip() or v.strip().startswith('TODO'))
    for k in NEED:
        v=c.get(k)
        if v is None or v=='' or v==[] and k!='hold' or fill(v): no(f'{k}: missing')
    if P: return P
    for k,v in list(R.items())+list(c.get('lifts',{}).items()): 
        if fill(v) or len(v.split())<3: no(f'{k}: give the reason in a few words')
    if c['position'] not in RESTS: no(f"position: use one of {', '.join(RESTS)}")
    if c['sides'] not in('each side','alternates','both together'): no('sides: "each side", "alternates" or "both together"')
    n=len(c['cue'].split()); n>30 and no(f'cue: {n} words, keep it to 30'); re.search(r'https?:',c['cue']) and no('cue: no links')
    if len(c['caution'].split())>15: no('caution: keep it to 15 words')
    S=c['sources']; sites={'.'.join(urlparse(s.get('url','')).netloc.split('.')[-2:]) for s in S}
    for s in S:
        if not re.match(r'https?://[^ ]+\.[^ ]+',s.get('url','')): no(f"sources: {s.get('by','?')} needs its https address")
        if s.get('kind') not in KINDS: no(f"sources: {s.get('url','?')} kind must be one of {', '.join(KINDS)}")
        if not s.get('by') or fill(s.get('teaches','')): no(f"sources: {s.get('url','?')} needs by and teaches")
    if len(sites)<3 and not R.get('sources'): no(f'sources: {len(sites)} different sites, need 3')
    if not {'clinic','organisation','study'}&{s.get('kind') for s in S}: no('sources: at least one clinic, organisation or study')
    pc=c['pictures']
    if not (pc.get('start') and pc.get('end')) and len(str(pc.get('none','')).split())<4: no('pictures: a start and an end you looked at, or {"none": why}')
    for k in('start','end'):
        f=pc.get(k,'')
        if f and not f.startswith('http') and not os.path.exists(f): no(f'pictures: {f} is not there')
    sg=c['segments']; names=[x[0] for x in sg]; T=sg[-1][2]
    if len(set(names))<len(names): no('segments: give each its own name')
    if abs(sg[0][1])>1e-6: no('segments: start at 0')
    for a,b in zip(sg,sg[1:]):
        if abs(a[2]-b[1])>1e-6: no(f'segments: {a[0]} ends at {a[2]} but {b[0]} starts at {b[1]}')
    for s in sg:
        if s[2]-s[1]<.25: no(f'segments: {s[0]} is shorter than 0.25 s')
        if len(s)<4 or fill(s[3]): no(f'segments: say what happens in {s[0]}')
        elif re.search(r'\b(and then|, then)\b',s[3]): no(f'segments: {s[0]} does two things, split it')
    hi=10 if c['sides']=='alternates' else 8
    if not 5<=T<=hi and not R.get('length'): no(f'segments: the loop is {T:g} s, keep it between 5 and {hi} or give reasons.length')
    for h in c['hold']:
        if h not in names: no(f'hold: no segment called {h}')
        elif [s[2]-s[1] for s in sg if s[0]==h][0]<.5: no(f'hold: {h} is shorter than 0.5 s')
    if not c['hold'] and not R.get('hold'): no('hold: name the held segments, or give reasons.hold')
    props={p.get('name') for p in m.props} if m else None
    def ref(field,p,on=None,w='all',ok=BODY+PSEUDO):
        if p not in ok: no(f'{field}: no part called {p}')
        if on is not None and props is not None and on!='floor' and on not in props and on not in BODY+['torso','arm.L','arm.R']: no(f'{field}: no prop called {on} (props: {", ".join(sorted(x for x in props if x)) or "none"})')
        if w!='all' and not when(c,w): no(f'{field}: no segment called {w}')
    for x in c['touch']: ref('touch',x[0],x[1],x[2] if len(x)>2 else 'all')
    for x in c.get('clear',[]): ref('clear',x[0],x[1],x[3] if len(x)>3 else 'all')
    for x in c.get('straight',[]): ref('straight',x[0],None,x[1] if len(x)>1 else 'all',['elbow.L','elbow.R','knee.L','knee.R'])
    for x in c.get('level',[]): ref('level',x[0],None,x[1] if len(x)>1 else 'all',['arm.L','arm.R','leg.L','leg.R','back'])
    for w in c.get('tucked',[]):
        if w!='all' and not when(c,w): no(f'tucked: no segment called {w}')
    for p in c['show']: ref('show',p,ok=BODY)
    tp={x[0] for x in c['touch']}
    for p in RESTS.get(c['position'],[]):
        if p not in tp and p not in c.get('lifts',{}): no(f"touch: a {c['position']} move rests on its {p}. Add it, or say under lifts why it comes up")
    for x in c['mistakes']:
        if not x.get('what') or x.get('check') not in('touch','clear','straight','level','tucked','show','eye'): no('mistakes: each needs what, and check = touch, clear, straight, level, tucked, show or eye')
        elif x['check']!='eye' and not c.get(x['check']): no(f"mistakes: \"{x['what']}\" points to {x['check']}, which is empty")
    for k,v in c.get('loosen',{}).items():
        if not isinstance(v,list) or len(v)<2 or len(str(v[1]).split())<3: no(f'loosen: {k} needs [limit, reason]')
    if m:
        if m.id!=c['id'] or m.title!=c['title']: no(f'id and title: the card says {c["id"]} {c["title"]}, the move file {m.id} {m.title}')
        if abs(m.T-T)>1e-6: no(f'segments: they end at {T:g} s, the move file says {m.T:g}')
        if m.own_rules or m.own_allow: no('move file: rules= and allow= belong in the card')
        if any(not p.get('name') for p in m.props): no('move file: give every prop a name')
        ks=sorted({t for ch in m.ch.values() if ch and len(ch)>1 for t,_ in ch}); miss=[f'{b:g}' for b in {s[1] for s in sg} if not any(min(abs(b-k),abs(b-k-T),abs(b-k+T))<.13 for k in ks)]
        if miss: no(f"move file: no key pose at the segment boundary {', '.join(sorted(miss,key=float))} s")
    return P
if __name__=='__main__': print(__doc__)
