"""Studio: floor, soft light, camera, Cycles settings."""
import bpy, math
from mathutils import Vector
BG=(.905,.885,.845)
def stage(size=360,samples=24,bg=BG,persist=True,threads=0):
    sc=bpy.context.scene
    if threads: sc.render.threads_mode='FIXED'; sc.render.threads=threads
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=samples; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='FAST'
    c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.seed=1
    sc.render.resolution_x=sc.render.resolution_y=size; sc.render.use_persistent_data=persist
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.93,.95,1,1); b.inputs[1].default_value=.42
    # shadow-catching floor: a big disc in the background colour, lit evenly by using emission + shadow only
    me=bpy.data.meshes.new('floor'); r=30; me.from_pydata([(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)],[],[(0,1,2,3)]); f=bpy.data.objects.new('floor',me); sc.collection.objects.link(f); f.is_shadow_catcher=True
    sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    def area(n,loc,tgt,size_,e,col,sh=True):
        l=bpy.data.lights.new(n,'AREA'); l.shape='DISK'; l.size=size_; l.energy=e; l.color=col; l.use_shadow=sh; o=bpy.data.objects.new(n,l); o.location=loc
        o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    area('key',(-1.5,-1.9,5.0),(0,0,.9),2.2,135,(1,.95,.87)); area('rim',(2.4,2.6,2.8),(0,0,1.1),1.2,70,(.85,.93,1),False); area('fill',(3.2,-2.6,1.6),(0,0,1),2.5,22,(.9,.95,1))
def camera(az=0,el=6,dist=7.5,target=(0,0,.95),height=2.3,lens=None):
    """az: degrees around the figure (0 = front, + = toward the figure's left); height: metres of view shown."""
    sc=bpy.context.scene; co=bpy.data.objects.get('cam')
    if not co: cd=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
    a,e=math.radians(az),math.radians(el); t=Vector(target); co.location=t+dist*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler(); co.data.angle=2*math.atan(height/2/dist)

def shot(view,path,bg=(236,231,220)):
    """Render one frame; a view with lens=dict(target,height,at,r) gets a round close-up in the corner."""
    from PIL import Image, ImageDraw
    sc=bpy.context.scene; n=sc.render.resolution_x
    def one(v,p):
        camera(**v); sc.render.filepath=p; bpy.ops.render.render(write_still=True); im=Image.open(p).convert('RGBA'); b=Image.new('RGBA',im.size,(*bg,255)); b.alpha_composite(im); return b.convert('RGB')
    im=one(view,path); L=view.get('lens')
    if L:
        v={k:x for k,x in view.items() if k!='lens'}; v.update(target=L['target'],height=L['height']); d=round(2*L['r']*n); sub=one(v,path).resize((d,d),Image.LANCZOS)
        k=4; m=Image.new('L',(d*k,d*k)); ImageDraw.Draw(m).ellipse((0,0,d*k-1,d*k-1),fill=255); m=m.resize((d,d),Image.LANCZOS)
        e=max(2,round(n*.009)); D=d+2*e; ring=Image.new('L',(D*k,D*k)); ImageDraw.Draw(ring).ellipse((0,0,D*k-1,D*k-1),fill=255); ring=ring.resize((D,D),Image.LANCZOS)
        x,y=round(L['at'][0]*n-d/2),round(L['at'][1]*n-d/2); im.paste((255,255,255),(x-e,y-e),ring); im.paste(sub,(x,y),m)
    return im

def props(items):
    """Simple props from a move: box or roller, placed as (left, fwd, up) in metres."""
    for o in [o for o in bpy.data.objects if o.name.startswith('prop')]: bpy.data.objects.remove(o)
    for i,p in enumerate(items):
        if p['kind']=='box': bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=p['size']; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bw=.012
        else: bpy.ops.mesh.primitive_cylinder_add(radius=p['radius'],depth=p['length'],vertices=64); o=bpy.context.object; o.data.transform(__import__('mathutils').Matrix.Rotation(math.pi/2,4,'Y')); bw=.008
        o.name=f'prop{i}'; x,f,u=p['at']; o.location=(x,-f,u); r=p.get('rot',(0,0,0)); o.rotation_euler=(math.radians(r[0]),-math.radians(r[1]),math.radians(r[2]))
        b=o.modifiers.new('b','BEVEL'); b.width=bw; b.segments=3; b.limit_method='ANGLE'; bpy.ops.object.shade_smooth_by_angle()
        h=p.get('color','#b98d5e').lstrip('#'); c=[(int(h[k:k+2],16)/255)**2.2 for k in(0,2,4)]; m=bpy.data.materials.new(o.name); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(*c,1); q.inputs['Roughness'].default_value=.8; o.data.materials.append(m)

def move_props(items,t,T):
    """Props with move=[(t,(left,fwd,up) offset)] travel along the loop."""
    import solver as S
    for i,p in enumerate(items):
        if p.get('move'):
            x,f,u=S.loop([a for a,_ in p['move']],[b for _,b in p['move']],t%T,T)+__import__('numpy').array(p['at']); bpy.data.objects[f'prop{i}'].location=(x,-f,u)
