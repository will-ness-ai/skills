"""Write the web viewer's data: web/figure.glb (figure + one animation per move) and web/moves.json."""
import bpy,sys,os,re,json,glob,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves']
import solver as S, rig as R
FPS=12.5; W=HERE+'/web'; os.makedirs(W,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); sc=bpy.context.scene; sc.render.fps=25; sc.render.fps_base=1; rig=bpy.data.objects['rig']; rig.animation_data_create()
info=json.load(open(HERE+'/moves/info.json')); out=[]
for f in sorted(glob.glob(HERE+'/moves/*.py'),key=lambda f:[int(x) if x.isdigit() else x for x in re.split(r'(\d+)',f)]):
    stem=os.path.basename(f)[:-3]; m=importlib.import_module(stem).MOVE; act=bpy.data.actions.new(m.id); rig.animation_data.action=act; R._last.clear(); n=round(m.T*FPS)
    for i in range(n+1): R.apply(rig,*S.solve(m,m.T*i/n),frame=i*2)
    tr=rig.animation_data.nla_tracks.new(); tr.name=m.id; st=tr.strips.new(m.id,0,act); rig.animation_data.action=None; tr.mute=True
    v={k:x for k,x in m.view.items() if k!='lens'}; v['target']=(0,0,v['target'][2]) if 'lens' in m.view else v['target']; out.append(dict(id=m.id,file=stem,title=m.title,seconds=m.T,view=v,work=list(m.work),props=m.props,**info.get(m.id,{})))
for o in bpy.data.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=W+'/figure.glb',export_format='GLB',export_apply=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_step=2,export_optimize_animation_size=True,export_yup=True,export_texcoords=False,export_materials='EXPORT',export_skins=True,export_morph=False,export_cameras=False,export_lights=False)
json.dump(out,open(W+'/moves.json','w'),indent=1,ensure_ascii=False); print('glb KB',os.path.getsize(W+'/figure.glb')//1024,len(out),'moves')
