"""one.py <stem> <seconds,...> [px] [part] : single real renders, side by side, for a look before the full loop. part, like hand.L or foot.R: a close-up of it"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
import importlib, bpy, solver as S, rig as R, stage
from PIL import Image
st=sys.argv[1]; ts=[float(x) for x in sys.argv[2].split(',')]; px=int(sys.argv[3]) if len(sys.argv)>3 else 420
m=importlib.import_module(st).MOVE; bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); stage.stage(px,8,threads=1); rig=bpy.data.objects['rig']; stage.props(m.props)
part=sys.argv[4] if len(sys.argv)>4 else None
def view(P):
    if not part: return m.view
    k,_,q=part.partition('.'); a,b={'hand':('wrist.','finger3-1.'),'foot':('foot.','toes.')}.get(k,(None,None)); c=(P[a+q]+P[b+q])/2 if a else P['head' if k in('head','neck') else 'spine01']; return {**{x:y for x,y in m.view.items() if x!='lens'},'target':tuple(float(x) for x in c),'height':.42}
o=Image.new('RGB',(px*len(ts),px))
for i,t in enumerate(ts):
    D,P=S.solve(m,t); R.apply(rig,D,P); stage.move_props(m,t); o.paste(stage.shot(view(P),f'{HERE}/build/_one_{st}{os.environ.get('ONE','')}.png').convert('RGB'),(px*i,0))
o.save(f'{HERE}/build/one_{st}'+('_'+os.environ['ONE'] if os.environ.get('ONE') else '')+'.png')
