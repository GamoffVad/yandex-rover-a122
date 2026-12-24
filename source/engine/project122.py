"""Trace orthographic visibility from the original A-122 quads. Distances in mm."""
from pathlib import Path
import math, os, sys, json, time, gc, gzip
import numpy as np
import cv2
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
cv2.setNumThreads(1)
src=Path(os.environ.get('A122_GEOMETRY','.'))
output=Path(os.environ.get('A122_VIEWS','views'))
output.mkdir(exist_ok=True,parents=True)
dim=json.loads((src/'units.json').read_text())
items=json.loads((src/'index.json').read_text())
k=dim['mm_per_unit']
ground=dim['bounds'][0][2]
rotating_lid={1,2,3,4,5,256,257}|set(range(243,253))
rear_door=(set(range(55,77))-{57})|set(range(269,273))
# Horizontal and vertical basis on the image plane, then the direction towards the observer.
axes={'right':(1,3,-2),'left':(-1,3,2),'front':(2,3,1),'back':(-2,3,-1),'top':(1,2,3),'under':(1,-2,-3)}
def geometry(indices,opened):
    xyz=[];quad=[];ids=[];offset=0
    for i in indices:
        item=items[i]
        with np.load(src/'mesh'/item['src']) as mesh:
            v=mesh['v'].astype('d')
            f=mesh['f']
        if opened and (i in rotating_lid or i in rear_door):
            pivot,angle=([121.5,0,624.8],89.) if i in rotating_lid else ([-468,0,252],-86.)
            a=math.radians(angle)
            c,s=math.cos(a),math.sin(a)
            v=(v-pivot)@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T+pivot
        v[:,2]-=ground
        xyz.append((v*k).astype('f'))
        quad.append(f.astype('i')+offset);offset+=len(v)
        ids.append(np.full(len(f),i+1,'H'))
    v=np.concatenate(xyz)
    f=np.concatenate(quad)
    t=np.concatenate(ids)
    del quad,xyz,ids
    tri=np.empty((2*len(f),3),'i')
    tri[:len(f)]=f[:,0:3]
    tri[len(f):,:2]=f[:,::2]
    tri[len(f):,2]=f[:,3]
    return v,tri,t
def trace(name,view,res,scene,v,t):
    a=axes[view]
    pm=np.sign(a).astype('f')
    u,w,d=(np.abs(a)-1).tolist()
    ox,oy=np.floor([min(v[:,u]*pm[0]),min(v[:,w]*pm[1])]).astype(int)-3
    ex,ey=np.ceil([max(v[:,u]*pm[0]),max(v[:,w]*pm[1])]).astype(int)+3
    W,H=int((ex-ox)*res)+1,int((ey-oy)*res)+1
    buf=np.zeros((H,W),dtype='H')
    face=np.zeros((W*16,3),'f')
    face[:,d]=-pm[2]
    xy=np.zeros((W*16,3),'f')
    xy[:,d]=pm[2]*1800.
    xy[:,u]=np.tile((ox+np.arange(W)/res)*pm[0],16)
    for j in range(0,H,16):
        j2=min(j+16,H);n=(j2-j)*W
        xy[:n,w]=np.repeat((oy+np.arange(j,j2)/res)*pm[1],W)
        p=np.asarray(scene.run(xy[:n],face[:n],query='INTERSECT')).ravel()
        buf[j:j2]=np.where(p>=0,t[p%len(t)],0).reshape(j2-j,W)
    # Continuous paths for shaded fills and visible edges. Store coordinates rightward and upward.
    result={}
    def rings(mask,x0=0,y0=0):
        loops=[]
        for c in cv2.findContours(mask,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)[0]:
            if abs(cv2.contourArea(c))<max(2.5,res*res*.035):continue
            q=cv2.approxPolyDP(c,.80 if res<=5 else 1.05,True)[:,0,:]
            if len(q)<3:continue
            q=(q+[x0,y0])/res+[ox,oy]
            loops.append(np.round(q,3).tolist())
        return loops
    result['outline']=rings((buf>0).astype('B'))
    detail={}
    for i in range(len(items)):
        if not cv2.countNonZero(cv2.inRange(buf,i+1,i+1)):continue
        mask=cv2.inRange(buf,i+1,i+1)
        x,y,wid,hei=cv2.boundingRect(mask)
        loops=rings(mask[y:y+hei,x:x+wid],x,y)
        if loops: detail[i]=loops
        del mask
    result['visible']=detail
    result['limits']=[[round(float(min(v[:,axis]*pol)),4),round(float(max(v[:,axis]*pol)),4)] for axis,pol in zip((u,w,d),pm)]
    result['view']=view
    result['sampling']=res
    path=output/(name+'.json.gz')
    with gzip.open(path,'wt',encoding='utf-8') as fp:
        json.dump(result,fp,separators=(',',':'))
    print(name,len(detail),'parts',result['limits'],'%.1f s'%(time.time()-start),flush=True)
def group(indices,opened,cases):
    targets=[(name,view,res) for name,view,res in cases if not args or name in args]
    if not targets:return
    v,tris,t=geometry(indices,opened)
    scene=rtcore_scene.EmbreeScene()
    accel=TriangleMesh(scene,v,tris)
    del tris
    for name,view,res in targets:trace(name,view,res,scene,v,t)
if __name__=='__main__':
    args=sys.argv[1:]
    start=time.time()
    group(range(77,117),False,[('pod','right',14),('podfront','front',14),('podtop','top',14)])
    group(range(155,169),False,[('wheel','right',14),('hub','left',14),('profile','front',14)])
    group(range(273),False,[(name,name,4) for name in axes])
    gc.collect()
    group(range(273),True,[('raised','right',4),('hold','top',4),('service','back',4)])
