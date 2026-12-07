import bpy,sys
a,b,step=[int(x) for x in sys.argv[sys.argv.index('--')+1:]]
bpy.ops.wm.open_mainfile(filepath='canh-keo-cao-su.blend');sc=bpy.context.scene
for f in range(a,b+1,step):
    sc.frame_set(f);sc.render.filepath=f'//fr/{f:04d}';bpy.ops.render.render(write_still=True);print('F',f,flush=True)
