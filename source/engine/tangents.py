from pathlib import Path
import os,json,numpy as np,bpy
if not bpy.app.background:
    raise RuntimeError("Run this module with Blender in background mode")
os.chdir(Path(__file__).parent)
ld=json.load(open('lod/index.json'))
u=json.load(open('units.json'))
scale=u['mm_per_unit']*.001
uv=np.load('lod/uv.npy')
base=0
ns=[];ts=[];sg=[];rot=[];signs=[]
for i,it in enumerate(ld):
    src=np.load('lod/mesh/'+it['src'])
    v=src['v'].astype('d')
    v[:,2]-=u['bounds'][0][2]
    v=(v*scale).astype('f')
    f=src['f']
    m=bpy.data.meshes.new(it['name'])
    m.from_pydata(v.tolist(),[],f.tolist())
    m.update()
    m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    layer=m.uv_layers.new(name='Atlas')
    layer.uv.foreach_set('vector',uv[base:base+len(f)].ravel())
    m.update()
    m.calc_loop_triangles()
    m.calc_tangents(uvmap='Atlas')
    def prop(name,n=3):
        q=np.zeros(len(f)*4*n,'f')
        m.loops.foreach_get(name,q)
        return q.reshape(-1,4,n)
    ns.append(prop('normal'))
    ts.append(prop('tangent'))
    sg.append(prop('bitangent_sign',1))
    ll=np.empty(len(f)*6,'i')
    m.loop_triangles.foreach_get('loops',ll)
    s=np.min(np.sort(ll.reshape(-1,2,3)%4,axis=2)[:,0,:],axis=1)
    diag=np.sum((ll.reshape(-1,2,3)%4)==0,axis=(1,2))==1
    rot.append(diag)
    base+=len(f)
    bpy.data.meshes.remove(m)
rot=np.concatenate(rot)
ns=np.concatenate(ns);ts=np.concatenate(ts);sg=np.concatenate(sg)
print('diag 1',rot.sum(),'sign',np.unique(sg,return_counts=True),'t length',np.percentile(np.linalg.norm(ts,axis=-1),[0,50,100]))
coords=uv.copy();coords[rot]=np.roll(uv[rot],-1,axis=1)
coords.tofile('lod/uv.f32')
np.savez('lod/mikk.npz',n=ns,t=ts,s=sg,rot=rot)
