"""one.py <stem> <seconds,...> [px] : single real renders, side by side, for a look before the full loop"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
import importlib, bpy, solver as S, rig as R, stage
from PIL import Image
st=sys.argv[1]; ts=[float(x) for x in sys.argv[2].split(',')]; px=int(sys.argv[3]) if len(sys.argv)>3 else 420
m=importlib.import_module(st).MOVE; bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); stage.stage(px,8,threads=1); rig=bpy.data.objects['rig']; stage.props(m.props)
o=Image.new('RGB',(px*len(ts),px))
for i,t in enumerate(ts):
    R.apply(rig,*S.solve(m,t)); stage.move_props(m.props,t,m.T); o.paste(stage.shot(m.view,f'{HERE}/build/_one_{st}{os.environ.get('ONE','')}.png').convert('RGB'),(px*i,0))
o.save(f'{HERE}/build/one_{st}'+('_'+os.environ['ONE'] if os.environ.get('ONE') else '')+'.png')
