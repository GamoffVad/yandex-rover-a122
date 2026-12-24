import bpy,json,math,numpy as np
from pathlib import Path
C=bpy.context.scene
print('Startup',C.name,C.camera.name,'scenes',len(bpy.data.scenes))
assert C.name.startswith('01') and C.camera
assert len([o for o in C.objects if o.instance_type=='COLLECTION'])==2
for i in bpy.data.images:
    if i.source=='FILE' and i.name!='Render Result':
        print(i.name,i.packed_file.size if i.packed_file else 'not packed')
        assert i.packed_file and i.packed_file.size
for r,stage,total in [('HP','02',1230678),('LP','03',24954),('TEST','04',24954)]:
    scene=next(s for s in bpy.data.scenes if s.name.startswith(stage))
    bpy.context.window.scene=scene;scene.frame_set(1);bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get();dg.update()
    entries=[ob for ob in scene.objects if ob.type=='MESH' and ob.name.startswith(r+'_')]
    assert sum(len(ob.data.polygons) for ob in entries)==total
    assert all(len(ob.data.uv_layers)>0 and 4*len(ob.data.polygons)==len(ob.data.loops) for ob in entries)
    bounds=[]
    for o in entries:
        v=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',v)
        m=np.array(o.evaluated_get(dg).matrix_world)
        q=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        bounds.extend([q.min(0),q.max(0)])
    dims=np.ptp(bounds,axis=0)*1000
    print(r,len(entries),total,'quads, mm',dims)
    assert np.max(abs(dims-[880,549.99344,1168.24589]))<.02
    drivers=[f for o in scene.objects if o.animation_data for f in o.animation_data.drivers]
    assert len(drivers)==25 and all(f.driver.is_valid and f.driver.is_simple_expression for f in drivers)
    if stage=='04':
        scene.frame_set(167);bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get();dg.update()
        print('demo',scene.camera.name,bpy.data.objects['TEST_Lid'].evaluated_get(dg).rotation_euler[1],bpy.data.objects['TEST_Hatch'].evaluated_get(dg).rotation_euler[1])
        assert abs(bpy.data.objects['TEST_Lid'].evaluated_get(dg).rotation_euler[1]-math.radians(89))<.001
        assert abs(bpy.data.objects['TEST_Hatch'].evaluated_get(dg).rotation_euler[1]-math.radians(-86))<.001
        scene.frame_set(1);bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get();dg.update()
bpy.context.window.scene=C
print('CHECK OK')
