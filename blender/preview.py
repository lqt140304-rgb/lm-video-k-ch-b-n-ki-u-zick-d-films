import bpy,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='nhan-vat.blend')
sc=bpy.context.scene;arm=bpy.data.objects['Rig']
sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x=540;sc.render.resolution_y=960
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
def light(t,loc,e,c=(1,1,1),size=2):
    l=bpy.data.lights.new(t,'AREA');l.energy=e;l.color=c;l.size=size;o=bpy.data.objects.new(t,l);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector((0,0,1.1))-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
light('Key',(2.5,-3,3),600,(1,.95,.9),2.5);light('Rim',(-2.5,2.5,2.8),500,(.75,.88,1),2);light('Fill',(-3,-2,1.2),120,(1,1,1),4)
bpy.ops.mesh.primitive_plane_add(size=30);fl=bpy.context.object;m=bpy.data.materials.new('F');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.6,.45,.32,1);fl.data.materials.append(m)
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'));sc.collection.objects.link(cam);sc.camera=cam
sc.eevee.use_shadows=True if hasattr(sc.eevee,'use_shadows') else None
def shot(name,action,frame,loc,target,lens):
    arm.animation_data_create();act=bpy.data.actions[action];arm.animation_data.action=act
    if hasattr(arm.animation_data,'action_slot') and act.slots: arm.animation_data.action_slot=act.slots[0]
    sc.frame_set(frame)
    cam.location=loc;cam.data.lens=lens;cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'//pv_{name}.png';bpy.ops.render.render(write_still=True)
shot('a_front','Idle_Loop',1,(0,-4.2,1.1),(0,0,.95),50)
shot('b_34','Idle_Talking_Loop',20,(2.2,-3.2,1.4),(0,0,1.0),50)
shot('c_face','Idle_Loop',1,(.35,-1.4,1.75),(0,0,1.7),60)
shot('d_side','Walk_Loop',10,(4,-.3,1.1),(0,0,.95),50)
