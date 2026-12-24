"""Compare every mechanical controller's world-space matrix against the FBX animation."""
from pathlib import Path
import math,sys,os,json
import bpy
import numpy as np
if not bpy.app.background:
    raise RuntimeError('This check runs in a separate Blender process')
fbx,target=[Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]]
assert fbx.exists() and bpy.data.filepath
scene=next(s for s in bpy.data.scenes if s.name.startswith('04'))
bpy.context.window.scene=scene
keys=sorted(o.name[5:] for o in scene.objects if o.type=='EMPTY' and o.name.startswith('TEST_'))
print('Joints',len(keys),keys,flush=True)
assert len(keys)==26
def sample(sc,prefix,frame):
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    graph.update()
    return np.array([bpy.data.objects[prefix+k].evaluated_get(graph).matrix_world.copy() for k in keys],dtype='d')
source=np.stack([sample(scene,'TEST_',f) for f in range(1,241)])
print('Captured Blender transforms',source.shape,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
r=bpy.ops.import_scene.fbx(filepath=str(fbx),use_image_search=False,use_custom_normals=True,use_anim=True,anim_offset=0.)
assert 'FINISHED' in r
def collect(delta):
    return np.stack([sample(sc,'CLIP_',f+delta) for f in range(1,241)])
def errors(dest):
    d=np.linalg.norm(source[:,:,:3,3]-dest[:,:,:3,3],axis=-1)*1000
    q=source[:,:,:3,:3]
    b=dest[:,:,:3,:3]
    c=q@b.transpose(0,1,3,2)
    sin2=np.sqrt((c[:,:,2,1]-c[:,:,1,2])**2+(c[:,:,0,2]-c[:,:,2,0])**2+(c[:,:,1,0]-c[:,:,0,1])**2)
    cos2=np.trace(c,axis1=-2,axis2=-1)-1
    ang=np.degrees(np.arctan2(sin2,cos2))
    return d,ang
matrices=collect(0)
a,b=errors(matrices)
print('Errors',float(a.max()),'mm',float(b.max()),'degrees',flush=True)
if a.max()>.01 or b.max()>.01:
    for delta in (-1,1):
        m,n=errors(collect(delta))
        print('Offset',delta,m.max(),n.max(),flush=True)
    for k,i in zip(keys,range(len(keys))):
        print(k,a[:,i].max(),b[:,i].max())
    raise ValueError('Controller data mismatch')
assert a.shape==b.shape==(240,26)
report=dict(source='04 MOTION',fbx=fbx.name,blender=bpy.app.version_string,frames=240,fps=24,joints=len(keys),world_poses=a.size,anim_offset=0,maximum_mm=float(a.max()),maximum_degrees=float(b.max()),per_joint={k:{'max_mm':float(a[:,i].max()),'max_deg':float(b[:,i].max())} for i,k in enumerate(keys)})
target.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
print('Animation check passed',flush=True)
