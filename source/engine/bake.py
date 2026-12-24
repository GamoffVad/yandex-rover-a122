from look import *
import time
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import cv2
root=Path(__file__).resolve().parent
os.chdir(root)
tz=time.time()
def log(*a):print(round(time.time()-tz,1),'s  ',*a,flush=True)
d=json.load(open('index.json'))
v=[];f=[];vertex_section=[];off=0
for i,it in enumerate(d):
    src=np.load('mesh/'+it['src'])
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
def smooth(a,w=.45):
    # each half edge is visited once, direction follows the consistent quad winding
    ids=f.ravel()
    ct=np.bincount(ids)
    return (a*(1-w)+w*np.bincount(ids,weights=a[np.roll(f,-1,axis=1).ravel()])/np.maximum(ct,1)).astype('f')
def bake(ns=48):
    n=normals()
    scene=rtcore_scene.EmbreeScene()
    # Temporary ray acceleration data. Mesh buffers are never replaced.
    geom=TriangleMesh(scene,np.ascontiguousarray(v,'f'),np.ascontiguousarray(np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]]),'i'))
    rng=np.random.default_rng(117)
    log('built',nv,len(f))
    out=[]
    k=np.arange(ns,dtype='f')[None,:]
    for base in range(0,nv,14000):
        q=v[base:base+14000];z=n[base:base+14000];m=len(q)
        y=unit(np.cross(z,np.where(abs(z[:,1:2])>.83,np.array([[1,0,0]],'f'),np.array([[0,1,0]],'f'))))
        x=np.cross(y,z)
        ang=(k*np.float32(2.39996323)+rng.random((m,1),dtype='f')*(2*np.pi)).astype('f')
        h=(k+.5)/np.float32(ns)
        scale=np.sqrt(h)
        b=np.sqrt(1-h)
        dirs=(x[:,None,:]*(np.cos(ang)*scale)[:,:,None]+y[:,None,:]*(np.sin(ang)*scale)[:,:,None]+z[:,None,:]*b[:,:,None])
        org=np.repeat(q+z*.74,ns,axis=0)
        hits=np.asarray(scene.run(np.ascontiguousarray(org,'f'),np.ascontiguousarray(dirs.reshape(-1,3),'f'),query='DISTANCE')).reshape(m,ns)
        hits=np.clip(hits,0,330)
        a=np.mean(.78*np.exp(-hits/22)+.22*np.exp(-hits/78),1)
        out.append(a.astype('f'))
        if base%140000==0:log('ambient occlusion',round(100*base/nv),'%')
    ao=smooth(smooth(np.concatenate(out),.52),.28)
    log('occlusion percentiles',np.percentile(ao,[0,20,50,80,100]))
    np.savez('zb/ao_cache.npz',n=n,ao=ao)
    return n,ao
if __name__=='__main__':bake()
