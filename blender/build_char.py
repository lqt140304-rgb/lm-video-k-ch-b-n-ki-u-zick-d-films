import bpy,bmesh,math,sys
from mathutils import Vector,Matrix
OUT=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=''+__import__('os').environ.get('UAL','UAL1.glb')+'')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; arm.name='Rig'
for o in list(arm.children): bpy.data.objects.remove(o,do_unlink=True)
KEEP={'Idle_Loop','Idle_Talking_Loop','Drink','Walk_Loop','Celebration','Crying','Hit_Stomach','Sitting_Idle_Loop','Idle_LookAround_Loop','Idle_Tired_Loop','Interact','Death01','Jog_Fwd_Loop','A_TPose'}
for a in list(bpy.data.actions):
    if a.name not in KEEP: bpy.data.actions.remove(a)
col=bpy.context.collection
def mat(name,c,rough=.6,sss=0,coat=0,emit=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.4,.25)
    if coat:b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=(*emit,1);b.inputs['Emission Strength'].default_value=1
    return m
def srgb(h):
    h=h.lstrip('#');return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))
M={'skin':mat('Skin',srgb('f6c39f'),.5,.15),'shirt':mat('Shirt',srgb('ff7b6b'),.75),'pants':mat('Pants',srgb('3d5a99'),.85),
'shoe':mat('Shoe',srgb('f4f4f4'),.45),'hair':mat('Hair',srgb('3a2418'),.45,coat=.3),'white':mat('EyeWhite',srgb('fbfbf8'),.1,coat=1),
'iris':mat('Iris',srgb('5a3826'),.15,coat=1),'pupil':mat('Pupil',srgb('0d0805'),.05,coat=1),'hl':mat('Highlight',(1,1,1),.1,emit=(1,1,1)),
'lip':mat('Lip',srgb('e08a7e'),.35,coat=.4),'cav':mat('MouthIn',srgb('5e1620'),.7),'teeth':mat('Teeth',srgb('fffdf5'),.2,coat=.6),
'tongue':mat('Tongue',srgb('e0606a'),.4,coat=.4),'blush':mat('Blush',srgb('ff8f8f'),.6),'brow':mat('Brow',srgb('4a2c1c'),.6)}
# ---------- BODY: skin modifier skeleton ----------
V=[];E=[];R=[]
def v(p,r):V.append(p);R.append(r);return len(V)-1
pel=v((0,.0,.93),(.15,.11));sp=v((0,0,1.15),(.14,.1));ch=v((0,0,1.36),(.16,.11));nk=v((0,0,1.52),(.055,.055));nk2=v((0,0,1.6),(.05,.05))
E+= [(pel,sp),(sp,ch),(ch,nk),(nk,nk2)]
for s in(1,-1):
    sh=v((.17*s,.0,1.43),(.07,.07));el=v((.466*s,.06,1.441),(.05,.05));wr=v((.72*s,.06,1.441),(.04,.04));hd=v((.8*s,.06,1.441),(.05,.03))
    E+=[(ch,sh),(sh,el),(el,wr),(wr,hd)]
    hp=v((.09*s,0,.88),(.085,.085));kn=v((.089*s,0,.532),(.065,.065));an=v((.089*s,.03,.11),(.05,.05));to=v((.089*s,-.16,.045),(.055,.04))
    E+=[(pel,hp),(hp,kn),(kn,an),(an,to)]
me=bpy.data.meshes.new('Body');me.from_pydata(V,E,[]);body=bpy.data.objects.new('Body',me);col.objects.link(body)
sk=body.modifiers.new('skin','SKIN');sk.use_smooth_shade=False
for i,r in enumerate(R):me.skin_vertices[0].data[i].radius=r
me.skin_vertices[0].data[pel].use_root=True
ss=body.modifiers.new('sub','SUBSURF');ss.levels=1;ss.render_levels=1
bpy.context.view_layer.objects.active=body;body.select_set(True)
bpy.ops.object.modifier_apply(modifier='skin');bpy.ops.object.modifier_apply(modifier='sub')
for k in('skin','shirt','pants','shoe'):me.materials.append(M[k])
idx={'skin':0,'shirt':1,'pants':2,'shoe':3}
for p in me.polygons:
    c=p.center;ax=abs(c.x)
    if c.z<.15: k='shoe'
    elif c.z<.86: k='pants'
    elif ax>.5: k='skin'
    elif c.z>1.49 and ax<.1: k='skin'
    elif c.z<1.0 and ax<.3: k='pants'
    else: k='shirt'
    p.material_index=idx[k];p.use_smooth=False
# parent with automatic weights
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print('BODY verts',len(me.vertices),'groups',len(body.vertex_groups))
# ---------- HEAD ----------
HB=arm.data.bones['Head'];HC=Vector((0,-.01,1.76))
def obj(name,mesh_fn,m,loc,scale=(1,1,1),rot=(0,0,0)):
    bm=bmesh.new();mesh_fn(bm);mm=bpy.data.meshes.new(name);bm.to_mesh(mm);bm.free()
    o=bpy.data.objects.new(name,mm);col.objects.link(o);mm.materials.append(m)
    for p in mm.polygons:p.use_smooth=False
    o.location=loc;o.scale=scale;o.rotation_euler=rot;return o
ico=lambda r,s=2:(lambda bm:bmesh.ops.create_icosphere(bm,subdivisions=s,radius=r))
uv=lambda r,u,vv:(lambda bm:bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=vv,radius=r))
parts=[]
def P(o):parts.append(o);return o
head=P(obj('Head',ico(.21,2),M['skin'],HC,(1,.95,1.04)))
for s in(1,-1):P(obj('Ear',ico(.05,1),M['skin'],HC+Vector((.205*s,.0,-.01)),(.5,.8,1)))
P(obj('Nose',ico(.028,1),M['skin'],HC+Vector((0,-.2,-.02)),(1.1,1,.9)))
for s in(1,-1):
    P(obj('Cheek',ico(.035,1),M['blush'],HC+Vector((.11*s,-.163,-.055)),(1.3,.25,.8)))
    e=HC+Vector((.075*s,-.165,.03))
    P(obj('EyeWhite',ico(.04,2),M['white'],e))
    P(obj('Iris',ico(.026,2),M['iris'],e+Vector((0,-.03,0)),(1,.45,1)))
    P(obj('Pupil',ico(.015,1),M['pupil'],e+Vector((0,-.037,0)),(1,.35,1)))
    P(obj('Glint',ico(.006,1),M['hl'],e+Vector((.01*s,-.043,.011))))
    def brow(bm):
        bmesh.ops.create_cube(bm,size=1)
    P(obj('Brow',brow,M['brow'],HC+Vector((.075*s,-.19,.095)),(.065,.012,.014),(0,-.15*s,0)))
# mouth controller (empty) - scale Z opens mouth
mc=bpy.data.objects.new('MouthCtl',None);col.objects.link(mc);mc.scale=(1,1,.35);mc.location=HC+Vector((0,-.178,-.105));parts.append(mc)
def kid(o):o.location=o.location-mc.location;o.parent=mc;return o
kid(obj('MouthIn',ico(.045,2),M['cav'],mc.location+Vector((0,.012,0)),(1,.45,.3)))
kid(obj('Teeth',lambda bm:bmesh.ops.create_cube(bm,size=1),M['teeth'],mc.location+Vector((0,.0,.008)),(.05,.012,.012)))
kid(obj('Tongue',ico(.025,1),M['tongue'],mc.location+Vector((0,.0,-.01)),(1.2,.8,.35)))
def lip(bm):
    bmesh.ops.create_cone(bm,cap_ends=False,segments=12,radius1=.04,radius2=.04,depth=.012)
lipo=kid(obj('Lips',lip,M['lip'],mc.location+Vector((0,-.003,0)),(1,1,.3),(math.pi/2,0,0)))
sol=lipo.modifiers.new('sol','SOLIDIFY');sol.thickness=.012
# hair
cap=P(obj('HairCap',uv(.225,14,9),M['hair'],HC+Vector((0,.012,.025)),(1.02,1.0,1.04)))
bm=bmesh.new();bm.from_mesh(cap.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z< -.02 + (0.06 if v.co.y<0 else -.12)],context='VERTS');bm.to_mesh(cap.data);bm.free()
sol=cap.modifiers.new('sol','SOLIDIFY');sol.thickness=.02
import random;random.seed(3)
for i in range(9):
    a=-1.0+i*.25
    P(obj('Bang',ico(.05,1),M['hair'],HC+Vector((math.sin(a)*.17,-math.cos(a)*.16,.13-abs(a)*.03)),(1,.6,.75),(.4,a*.3,a*.5)))
for i in range(8):
    a=i/8*math.tau
    P(obj('Tuft',ico(.07,1),M['hair'],HC+Vector((math.cos(a)*.1,math.sin(a)*.1+.02,.19+random.random()*.02)),(1,1,.7),(random.random(),random.random(),0)))
# parent head parts to Head bone
bpy.context.view_layer.update()
for o in parts+[]:
    if o.parent: continue
    mw=o.matrix_world.copy();o.parent=arm;o.parent_type='BONE';o.parent_bone='Head';o.matrix_world=mw
bpy.context.view_layer.update()
for o in parts:
    if o.parent==arm: o.matrix_world=o.matrix_world  # keep
# ensure world transform preserved after bone parenting
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/nhan-vat.blend',compress=True)
print('SAVED')
