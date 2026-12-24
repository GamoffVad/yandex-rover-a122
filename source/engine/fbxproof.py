from pathlib import Path
import math,sys,os,json,bpy,numpy as np
if not bpy.app.background:
    raise RuntimeError("Use a new Blender process in background mode, with --factory-startup")
root=Path(__file__).parent
out=root.parent
os.chdir(root)
isHigh=os.getenv('KIND')=='high'
isDemo=os.getenv('KIND')=='demo'
prefix='HP' if isHigh else ('CLIP' if isDemo else 'LP')
fname='A122-'+('High' if isHigh else 'Low')+('-Motion' if isDemo else '')+'.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
res=bpy.ops.import_scene.fbx(filepath=str(out/fname),use_image_search=False,use_custom_normals=True,use_anim=True,anim_offset=0.)
assert 'FINISHED' in res
def at(f):
    sc.frame_set(f);bpy.context.view_layer.update()
    g=bpy.context.evaluated_depsgraph_get();g.update()
    return g
g=at(1 if not isDemo else 0)
obs=list(sc.objects)
mesh=[o for o in obs if o.type=='MESH']
p=sum(len(o.data.polygons) for o in mesh)
print('FBX reload',fname,len(obs),len(mesh),p,flush=True)
assert p==(1230678 if isHigh else 24954)
assert all(4*len(o.data.polygons)==len(o.data.loops) for o in mesh)
assert all(len(o.data.uv_layers)==1 for o in mesh)
boxes=[]
for o in mesh:
    vs=np.empty(3*len(o.data.vertices),'f');o.data.vertices.foreach_get('co',vs)
    mw=np.array(o.evaluated_get(g).matrix_world)
    world=vs.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]
    boxes.extend([world.min(0),world.max(0)])
mm=np.ptp(boxes,axis=0)*1e3
print('Bounds (mm)',mm,np.min(boxes,axis=0)*1e3)
print('Images',[(i.name,bool(i.packed_file),i.size[:]) for i in bpy.data.images])
print('roots',[o.name for o in sc.objects if o.parent==None])
expected={'Lid':[121.5,0,624.8],'Hatch':[-468,0,252],'Scanner':[277,0,738.15838444]}
for j,x in enumerate([-288,0,288]):
    for k,y in [('R',-248.6),('L',248.6)]:
        expected['Wheel.'+k+str(j+1)]=[x,y,111.4]
u=json.load(open('units.json'))
errors=[]
for k,v in expected.items():
    ob=bpy.data.objects[prefix+'_'+k]
    pt=np.array(ob.evaluated_get(g).matrix_world.to_translation())*1000
    z=(np.array(v)-[0,0,u['bounds'][0][2]])*u['mm_per_unit']
    err=abs(pt-z).max()
    errors.append(err)
    if err>.05:print(k,'error',pt,z)
print('Maximum pivot error mm',max(errors),flush=True)
if isDemo:
    print('Actions',len(bpy.data.actions))
    for f in [0,36,95,167,240]:
        g=at(f)
        print('POSE',f,np.round([bpy.data.objects[prefix+'_'+k].evaluated_get(g).rotation_euler[a] for k,a in [('Lid',1),('Hatch',1),('Wheel.R1',1),('Scanner',2)]],4))
        if f==167:
            for k,ang in [('Lid',89),('Hatch',-86)]:
                q=bpy.data.objects[prefix+'_'+k].evaluated_get(g).rotation_euler[1]
                assert abs(math.degrees(q)-ang)<.02
assert np.max(abs(mm-[880,549.99344,1168.24589]))<.02
assert max(errors)<.01
print('FBX PASS',fname)
