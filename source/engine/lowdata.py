from look import *
import time
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import cv2
root=Path(__file__).resolve().parent
os.chdir(root)
tz=time.time()
def log(*a):print(round(time.time()-tz,1),'s  ',*a,flush=True)
d=json.load(open('lod/index.json'))
v=[];f=[];vertex_section=[];off=0
for i,it in enumerate(d):
    src=np.load('lod/mesh/'+it['src'])
    v.append(src['v'])
    f.append(src['f']+off)
    vertex_section.append(np.full(it['nv'],i,'i'))
    off+=len(src['v'])
v=np.concatenate(v);f=np.concatenate(f)
vertex_section=np.concatenate(vertex_section)
nv=len(v)
def unit(q):
    return q/np.maximum(np.sqrt(np.sum(q*q,axis=1,keepdims=True)),1e-10)
def normals():
    n=np.zeros_like(v)
    for start in range(0,len(f),60000):
        fc=f[start:start+60000]
        t=v[fc]
        for j in range(4):
            a=t[:,(j+1)%4]-t[:,j]
            b=t[:,(j-1)%4]-t[:,j]
            nr=unit(np.cross(unit(a),unit(b)))
            ang=np.arccos(np.clip(np.einsum('ij,ij->i',unit(a),unit(b)),-1,1))
            np.add.at(n,fc[:,j],nr*ang[:,None])
    return unit(n)
