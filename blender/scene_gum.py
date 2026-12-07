import bpy,bmesh,math,random,sys
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.open_mainfile(filepath='nhan-vat.blend')
sc=bpy.context.scene;arm=bpy.data.objects['Rig'];col=sc.collection
FPS=24;sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=158
S1,S2,S3=1,53,82
sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=720;sc.render.resolution_y=1280
sc.eevee.taa_render_samples=int(args[0]) if args else 16
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.8,.85,.88,1);bg.inputs[1].default_value=.7
def srgb(h):h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))
def mat(name,c,rough=.6,coat=0,emit=0,ecol=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*srgb(c),1);b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=(*srgb(ecol or c),1);b.inputs['Emission Strength'].default_value=emit
    return m
def light(t,loc,e,c=(1,1,1),size=2,tgt=(0,0,1.1)):
    l=bpy.data.lights.new(t,'AREA');l.energy=e;l.color=c;l.size=size;o=bpy.data.objects.new(t,l);col.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
light('Key',(2.5,-3,3.2),650,(1,.95,.88),2.5);light('Rim',(-2.5,2.2,2.8),600,(.75,.88,1),2);light('Fill',(-3,-2.5,1.3),150,(1,1,1),4)
# ROOM
def plane(loc,rot,size,m):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc,rotation=rot);o=bpy.context.object;o.data.materials.append(m);return o
plane((0,0,0),(0,0,0),30,mat('Floor','#c99a6e',.7))
plane((0,2.6,3),(math.pi/2,0,0),30,mat('Wall','#9fc7c2',.9))
bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=1.6,depth=.02,location=(0,0,.01));bpy.context.object.data.materials.append(mat('Rug','#efe6d2',1))
Q='/tmp/claude-0/s/518311247018/scratchpad/v2/q/'
def furn(n,c,loc,h,rz=0):
    bpy.ops.wm.obj_import(filepath=Q+n+'.obj');objs=list(bpy.context.selected_objects)
    zmax=max((o.matrix_world@Vector(b)).z for o in objs for b in o.bound_box);zmin=min((o.matrix_world@Vector(b)).z for o in objs for b in o.bound_box)
    k=h/(zmax-zmin);m=mat(n,c,.7)
    for o in objs:
        o.scale=[x*k for x in o.scale];o.location=Vector(loc);o.rotation_euler.z+=rz;o.data.materials.clear();o.data.materials.append(m)
furn('Sofa','#e0874f',(0,1.7,0),.85,math.pi);furn('Lamp','#f3e9d2',(-1.4,1.9,0),1.75);furn('Plant','#5f9e5a',(1.45,1.8,0),1.1)
furn('BookCaseBooks','#b07a4f',(-2.4,2.2,0),2.0,math.pi);furn('CoffeeTable','#8a5a3c',(1.2,-.3,0),.42,math.pi/2)
# CHARACTER animation via NLA (loop)
arm.animation_data_create();arm.animation_data.action=None
tr=arm.animation_data.nla_tracks.new();st=tr.strips.new('idle',1,bpy.data.actions['Idle_Loop']);st.repeat=4
# chewing / swallow on mouth
mc=bpy.data.objects['MouthCtl']
def kf(o,path,f,val,idx=None,interp='BEZIER'):
    if idx is None: setattr(o,path,val);o.keyframe_insert(path,frame=f)
    else: getattr(o,path)[idx]=val;o.keyframe_insert(path,index=idx,frame=f)
for f in range(S1,S2+10,3):
    open_=.35+ (.75 if ((f-S1)//3)%2==0 and f<S2 else 0)
    kf(mc,'scale',f,open_,2)
kf(mc,'scale',S2+8,.35,2);kf(mc,'scale',S3,.35,2)
# GUM
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.022)
for v in bm.verts:v.co*=1+.15*math.sin(v.co.x*300)*math.sin(v.co.z*260)
gm=bpy.data.meshes.new('Gum');bm.to_mesh(gm);gum=bpy.data.objects.new('Gum',gm);col.objects.link(gum);gm.materials.append(mat('Gum','#ff5fb8',.35,.7,.3))
for p in gm.polygons:p.use_smooth=False
# ORGANS (rest-pose coords), parented to spine_03 bone
def skin_mesh(name,pts,rads,m_out,m_in,thick=.006):
    me=bpy.data.meshes.new(name);me.from_pydata(pts,[(i,i+1) for i in range(len(pts)-1)],[]);o=bpy.data.objects.new(name,me);col.objects.link(o)
    mod=o.modifiers.new('skin','SKIN')
    for i,r in enumerate(rads):me.skin_vertices[0].data[i].radius=r
    o.modifiers.new('sub','SUBSURF').levels=1
    so=o.modifiers.new('sol','SOLIDIFY');so.thickness=thick;so.material_offset=1;so.use_rim=True;so.material_offset_rim=1
    me.materials.append(m_out);me.materials.append(m_in);return o
fo=mat('Flesh','#f2858f',.25,.9);fi=mat('FleshIn','#b8323f',.35,.6)
eso_pts=[(0,-.13,1.64),(0,-.06,1.57),(0,-.02,1.45),(.01,-.02,1.3),(.04,-.03,1.18)]
eso=skin_mesh('Esophagus',eso_pts,[(.014,.014)]*5,fo,fi,.004)
st_pts=[(.04,-.03,1.18),(.10,-.04,1.13),(.13,-.04,1.04),(.08,-.04,.97),(-.02,-.04,.955),(-.07,-.04,.99)]
stom=skin_mesh('Stomach',st_pts,[(.025,.025),(.065,.05),(.08,.06),(.068,.055),(.04,.035),(.022,.022)],fo,fi,.008)
acid=bpy.data.objects.new('Acid',bpy.data.meshes.new('Acid'));col.objects.link(acid)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.to_mesh(acid.data)
acid.location=(.075,-.04,.99);acid.scale=(.085,.05,.035);acid.data.materials.append(mat('Acid','#9be33a',.05,.5,.6,'#5cc200'))
cutter=bpy.data.objects.new('Cut',bpy.data.meshes.new('Cut'));col.objects.link(cutter)
bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bm.to_mesh(cutter.data);cutter.location=(0,-.04-.5,1.3);cutter.scale=(2,1,2);cutter.hide_render=True;cutter.display_type='WIRE'
for o in(eso,stom,acid):
    b=o.modifiers.new('cut','BOOLEAN');b.operation='DIFFERENCE';b.object=cutter;b.solver='EXACT' if 'EXACT' in [i.identifier for i in b.bl_rna.properties['solver'].enum_items] else b.solver
bubbles=[]
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.006);bme=bpy.data.meshes.new('Bub');bm.to_mesh(bme);bme.materials.append(mat('Bub','#d9ff9c',0,0,.4))
random.seed(2)
for i in range(18):
    b=bpy.data.objects.new('Bub',bme);col.objects.link(b);bubbles.append((b,random.uniform(-.06,.07),random.uniform(-.045,-.03),random.random(),random.uniform(.5,1)))
organs=[eso,stom,acid,cutter]+[b[0] for b in bubbles]
bpy.context.view_layer.update()
pb=arm.pose.bones['spine_03'];sc.frame_set(S3)
for o in organs+[gum]:
    mw=o.matrix_world.copy()
    if o is gum: continue
    o.parent=arm;o.parent_type='BONE';o.parent_bone='spine_03';bpy.context.view_layer.update();o.matrix_world=mw
# organ visibility: only shot 3
for o in organs:
    if o is cutter: continue
    o.hide_render=True;o.keyframe_insert('hide_render',frame=S1);o.hide_render=False;o.keyframe_insert('hide_render',frame=S3)
# bubbles anim (only after splash)
SPL=S3+52
for b,x,y,ph,sp in bubbles:
    for f in range(S3,159):
        t=(f-SPL)/FPS;u=(ph+t*sp*1.3)%1
        b.location=(x+.075 - .0, y, .985+u*.07) if f>=SPL else (x+.075,y,.97)
        # location is in bone space after parenting -> convert via world
    b.hide_render=True;b.keyframe_insert('hide_render',frame=S3);b.hide_render=False;b.keyframe_insert('hide_render',frame=SPL)
# simpler: animate bubbles in world space by unparenting
for b,x,y,ph,sp in bubbles:
    mw=b.matrix_world.copy();b.parent=None
    for f in range(SPL,159):
        t=(f-SPL)/FPS;u=(ph+t*sp*1.3)%1
        b.location=(x+.075,y,.985+u*.075);b.scale=[1-u*.6]*3;b.keyframe_insert('location',frame=f);b.keyframe_insert('scale',frame=f)
# gum path: world-space keyframes
def mouth_w(f):
    sc.frame_set(f);return bpy.data.objects['MouthCtl'].matrix_world.translation.copy()
gum.hide_render=False
for f in range(S1,S2+1):
    p=mouth_w(f)+Vector((0,.004,-.002+.003*math.sin(f)));gum.location=p;gum.rotation_euler=(f*.5,f*.3,0);gum.keyframe_insert('location',frame=f);gum.keyframe_insert('rotation_euler',frame=f)
gum.keyframe_insert('hide_render',frame=S1);gum.hide_render=True;gum.keyframe_insert('hide_render',frame=S2+4);gum.hide_render=False;gum.keyframe_insert('hide_render',frame=S3)
sc.frame_set(S3);sp3=arm.matrix_world@arm.pose.bones['spine_03'].matrix
def bone_to_world(p): # organs follow bone; approximate with frame S3 pose
    return Vector(p)
path=[Vector(p) for p in eso_pts]+[Vector((.08,-.045,1.0))]
import itertools
def along(u):
    n=len(path)-1;x=u*n;i=min(int(x),n-1);return path[i].lerp(path[i+1],x-i)
ease=lambda x:x*x*(3-2*x)
for f in range(S3,159):
    a=min(1,max(0,(f-(S3+8))/40))
    sc.frame_set(f)
    if a<1: p=along(ease(a))
    else:
        d=min(1,(f-(S3+48))/8);p=path[-1]+Vector((0,0,.012*math.sin(d*math.pi)*(1-d)))
    # follow bone motion relative to S3
    cur=arm.matrix_world@arm.pose.bones['spine_03'].matrix
    p=cur@(sp3.inverted()@p)
    gum.location=p;gum.rotation_euler=(f*.4,f*.2,0);gum.keyframe_insert('location',frame=f);gum.keyframe_insert('rotation_euler',frame=f)
# X-RAY: fade character materials
fade=['Skin','Shirt','Pants','Shoe','Hair','EyeWhite','Iris','Pupil','Highlight','Lip','MouthIn','Teeth','Tongue','Blush','Brow']
for n in fade:
    m=bpy.data.materials[n];m.surface_render_method='BLENDED' if hasattr(m,'surface_render_method') else None
    a=m.node_tree.nodes['Principled BSDF'].inputs['Alpha']
    a.default_value=1;a.keyframe_insert('default_value',frame=S3)
    a.default_value=.28 if n in('Skin','Shirt','Pants','Hair') else 0;a.keyframe_insert('default_value',frame=S3+10)
# CAMERAS with markers
def cam(name,keys,lens):
    c=bpy.data.objects.new(name,bpy.data.cameras.new(name));col.objects.link(c);c.data.lens=lens
    c.data.dof.use_dof=True;c.data.dof.aperture_fstop=2.2
    t=bpy.data.objects.new(name+'_t',None);col.objects.link(t)
    k=c.constraints.new('TRACK_TO');k.target=t;k.track_axis='TRACK_NEGATIVE_Z';k.up_axis='UP_Y';c.data.dof.focus_object=t
    for f,pos,tg in keys:
        c.location=pos;c.keyframe_insert('location',frame=f);t.location=tg;t.keyframe_insert('location',frame=f)
    return c
c1=cam('C1',[(S1,(.7,-4.6,1.2),(0,0,1.0)),(S2,(.12,-1.55,1.72),(0,-.1,1.68))],45)
c2=cam('C2',[(S2,(1.25,-1.45,1.75),(0,-.08,1.66)),(S3,(1.05,-1.25,1.72),(0,-.08,1.62))],55)
c3=cam('C3',[(S3,(.75,-2.4,1.5),(0,-.05,1.45)),(S3+30,(.55,-1.6,1.32),(.03,-.05,1.2)),(158,(.32,-1.05,1.1),(.06,-.04,1.0))],45)
for o in(c1,c2,c3):
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action,'fcurves') else []):
        for kp in fc.keyframe_points:kp.interpolation='BEZIER'
for f,c in((S1,c1),(S2,c2),(S3,c3)):
    m=sc.timeline_markers.new('m%d'%f,frame=f);m.camera=c
sc.camera=c1
sc.render.filepath='//fr/'
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
bpy.ops.wm.save_as_mainfile(filepath='canh-keo-cao-su.blend',compress=True)
print('SCENE OK')
