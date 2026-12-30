"""Where each part of the figure really is (skin and clothes, not joints): python contact.py <stem> t1,t2  -> lowest / rearmost / frontmost point per part, in cm."""
import bpy,sys,os,importlib,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/moves',HERE+'/examples']
import solver as S, rig as R
mv=importlib.import_module(sys.argv[1]).MOVE; bpy.ops.wm.open_mainfile(filepath=HERE+'/build/figure.blend'); rig=bpy.data.objects['rig']
part=lambda n:'head' if n.startswith(('head','neck')) else 'up-back' if n in('spine01','spine02') else 'mid-back' if n.startswith('spine') else 'hips' if n=='root' or n.startswith('upperleg01') else n[:8]+n[-2:] if n.startswith(('upperarm','lowerarm')) else 'hand'+n[-2:] if n.startswith(('finger','wrist')) else n[:4]+n[-2:]
print(sys.argv[1])
for t in map(float,sys.argv[2].split(',')):
    R.apply(rig,*S.solve(mv,t)); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); acc={}
    for nm in('skin','shirt','pants','shoes','hair'):
        o=bpy.data.objects[nm]; gn=[g.name for g in o.vertex_groups]; sd=[m for m in o.modifiers if m.type in('SUBSURF','SOLIDIFY')]
        for m in sd: m.show_viewport=False
        dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh()
        for v,v0 in zip(me.vertices,o.data.vertices):
            if v0.groups: g=max(v0.groups,key=lambda x:x.weight); acc.setdefault(part(gn[g.group]),[]).append(o.matrix_world@v.co)
        e.to_mesh_clear()
    print(' t',t,{k:'low%.1f back%.1f front%.1f'%(a[:,2].min()*100,-a[:,1].max()*100,-a[:,1].min()*100) for k,a in((k,np.array(v)) for k,v in sorted(acc.items())) if k[:4] not in('lowe','clav') or 'arm' in k})
