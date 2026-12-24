"""Parametric hard-surface construction for A-122. Working units are reference pixels."""
import os, sys, json, math, re, time
from pathlib import Path
import numpy as np
from math import sin,cos,pi,sqrt,radians


os.chdir(Path(__file__).resolve().parent)
P=Path('mesh')
P.mkdir(exist_ok=True)
manifest=[]
active=''
store={}
def group(name):
    global active
    active=name
def V(*x):return np.array(x,dtype=float)
def mat(axis):
    if isinstance(axis,str):
        return {'Z':np.eye(3),'X':np.array([[0,0,1],[1,0,0],[0,1,0]]),
        '-X':np.array([[0,0,-1],[-1,0,0],[0,1,0]]),
        '-Y':np.array([[1,0,0],[0,0,-1],[0,1,0]]),
        'Y':np.array([[-1,0,0],[0,0,1],[0,1,0]]),
        '-Z':np.diag([-1,1,-1])}[axis]
    return np.array(axis)
def R(axis,a):
    a=math.radians(a); c=cos(a);s=sin(a)
    return {'X':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'Y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'Z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis]
def xyz(c,ax,loc):
    return np.array(c)+np.array(loc)@mat(ax).T
def put(name,material,vert,face,axis='Z',c=(0,0,0),deform=None):
    v=np.asarray(vert,dtype='float64').reshape(-1,3)
    v=xyz(c,axis,v)
    if deform is not None:v=deform(v)
    f=np.array(face,dtype=np.int32)
    if f.shape[1]==3:f=np.column_stack([f,np.full(len(f),-1,dtype=np.int32)])
    assert active
    assert np.isfinite(v).all(),name
    store.setdefault((active,name,material),[]).append((v.astype('f'),f))
def merged(parts):
    vs=[];fs=[];off=0
    for v,f in parts:
        vs.append(v)
        fs.append(np.where(f<0,-1,f+off))
        off+=len(v)
    return np.concatenate(vs),np.concatenate(fs)
def save():
    for idx,((section,name,material),parts) in enumerate(store.items()):
        v,f=merged(parts)
        filename=f'{idx:03d}.npz'
        assert (f>=0).all(),name
        np.savez(P/filename,v=v,f=f)
        manifest.append(dict(section=section,name=name,mat=material,src=filename,nv=len(v),nf=len(f)))
    Path('index.json').write_text(json.dumps(manifest,indent=2))
    print('Parts',len(manifest),'Subtools',len(set(x['section'] for x in manifest)),'Points',sum(x['nv'] for x in manifest),'Polys',sum(x['nf'] for x in manifest))
    for section in dict.fromkeys(x['section'] for x in manifest):
        print(section,sum(x['nf'] for x in manifest if x['section']==section))
def bridge(n,m,close=False):
    a=np.arange(n*m).reshape(m,n)
    b=np.roll(a,-1,1)
    f=np.stack([a,b,np.roll(b,-1,0),np.roll(a,-1,0)],axis=2)
    if not close:f=f[:-1]
    return f.reshape(-1,4)
from functools import lru_cache
@lru_cache(None)
def kernel(n,m):
    # Discrete harmonic map from an arbitrary convex ring to a regular quad grid.
    k=np.arange(1,n)
    sine=np.sin(np.pi/n*np.outer(k,k))
    a=np.arccosh(2-np.cos(k*np.pi/n))[:,None]
    t=np.arange(1,m)[None,:]
    basis=np.exp(-a*t)*(1-np.exp(-2*a*(m-t)))/(1-np.exp(-2*a*m))
    return sine, basis.T*2/n
def interp(edge,nh):
    l=edge.shape[0]-1
    s,basis=kernel(l,nh)
    return (s.T@((s@edge[1:-1])[None,:,:]*basis[:,:,None]))
def grid(p,nx,ny,first,newid,border):
    """Four boundary curves; new indices only in the open interior."""
    n=len(p); t=(np.arange(n+1)+first)%n
    b=p[t]
    v=np.zeros((ny+1,nx+1,3))
    idx=np.zeros(v.shape[:2],dtype='i')
    for arr,data in ((v,b),(idx,t+border)):
        arr[0,:]=data[:nx+1]
        arr[:,-1]=data[nx:nx+ny+1]
        arr[-1,::-1]=data[nx+ny:2*nx+ny+1]
        arr[::-1,0]=data[2*nx+ny:]
    if nx>1 and ny>1:
        v[1:-1,1:-1]=interp(v[0],ny)+interp(v[-1],ny)[::-1]+(interp(v[:,0],nx)+interp(v[:,-1],nx)[::-1]).transpose(1,0,2)
        idx[1:-1,1:-1]=np.arange((nx-1)*(ny-1),dtype='i').reshape(ny-1,nx-1)+newid
    faces=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],2).reshape(-1,4)
    return v[1:-1,1:-1].reshape(-1,3),faces
def loft(name,ma,rows,c=(0,0,0),axis='Z',closed=False,cap=True,deform=None,patch=None):
    rows=np.asarray(rows)
    m,n=rows.shape[:2]
    faces=bridge(n,m,closed)
    v=rows.reshape(-1,3)
    if not closed and cap:
        assert n%2==0
        if not patch:patch=(n//4,n//2-n//4,0)
        nx,ny,start=patch
        assert 2*nx+2*ny==n
        bot,lo=grid(rows[0],nx,ny,start,len(v),0)
        top,hi=grid(rows[-1],nx,ny,start,len(v)+len(bot),n*(m-1))
        v=np.vstack([v,bot,top]);faces=np.vstack([faces,lo[:,::-1],hi])
    put(name,ma,v,faces,axis,c,deform)

def turn(name,ma,c,profile,ax='Z',n=64,closed=False,deform=None,ang=0):
    # Section specified bottom to top along outer surface in (r,z).
    if not closed: n=n+n%2
    phi=np.arange(n)*(2*pi/n)+ang
    unit=np.stack([np.cos(phi),np.sin(phi),phi*0],axis=1)
    prof=np.asarray(profile,float)
    vv=prof[:,0,None,None]*unit[None,:,:]
    vv[:,:,2]=prof[:,1,None]
    loft(name,ma,vv,c,ax,closed=closed,deform=deform)
def cyl(name,ma,c,rad,depth,ax='Z',b=0.4,n=48,k=3,deform=None,ang=0):
    z=depth/2; b=min(rad*.42,z*.77,b)
    if b<=0:
        pr=[(rad*.88,-z),(rad,-z),(rad,z),(rad*.88,z)]
    else:
        pr=[(max(.08*rad,rad-1.6*b),-z)]
        for t in np.linspace(-pi/2,0,k+1):pr.append((rad-b+b*cos(t),-z+b+b*sin(t)))
        divs=max(1,int((depth-2*b)/max(.55,rad*2*pi/n*3.5)))
        if divs>1: pr.extend([(rad,z0) for z0 in np.linspace(-z+b,z-b,divs+1)[1:-1]])
        for t in np.linspace(0,pi/2,k+1):pr.append((rad-b+b*cos(t),z-b+b*sin(t)))
        pr.append((max(.08*rad,rad-1.6*b),z))
    turn(name,ma,c,pr,ax,n,deform=deform,ang=ang)
def ring(name,ma,c,r,t,ax='Z',n=56,m=8,depth=None):
    pr=[(r+t*cos(a),(depth if depth else t)*sin(a)) for a in np.arange(m)*2*pi/m]
    turn(name,ma,c,pr,ax,n,closed=True)
def rounded(w,h,r,k=7,nx=1,ny=1):
    if np.isscalar(r):rr=[r]*4
    else:rr=r
    x,y=w/2,h/2; rows=[]
    for i,(dx,dy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        radius=min(x*.9999,y*.9999,rr[i]);theta=np.linspace(i*pi/2,(i+1)*pi/2,k+1)
        rows.append(np.column_stack([dx*(x-radius)+radius*np.cos(theta),dy*(y-radius)+radius*np.sin(theta)]))
    out=[]
    for i,p in enumerate(rows):
        out.append(p)
        n=nx if i%2==0 else ny
        if n>1:out.append(np.linspace(p[-1],rows[(i+1)%4][0],n+1)[1:-1])
    return np.vstack(out)
def fillz(p,z):
    return np.column_stack([p,np.full(len(p),z)])
def box(name,ma,c,dims,r=2,b=0.6,ax='Z',k=7,l=3,nx=1,ny=1,nz=1,deform=None):
    w,h,d=dims;z=d/2
    r=min(r,w*.482,h*.482)
    nx=max(nx,min(30,int(w/(max(3.,r*1.1)))))
    ny=max(ny,min(32,int(h/(max(3.,r*1.1)))))
    b=max(.00001,min(b,z*.91,r*.975))
    rows=[]
    def lay(off,zz):
        rows.append(fillz(rounded(w-2*off,h-2*off,max(r-off,.01),k,nx,ny),zz))
    inner=min(r*.76,min(w,h)*.42,1.8*b)
    if inner>b+.001:lay(inner,-z)
    for t in np.linspace(-pi/2,0,l+1):lay(b*(1-cos(t)),-z+b+b*sin(t))
    for zz in np.linspace(-z+b,z-b,nz+1)[1:-1]:lay(0,zz)
    for t in np.linspace(0,pi/2,l+1):lay(b*(1-cos(t)),z-b+b*sin(t))
    if inner>b+.001:lay(inner,z)
    loft(name,ma,rows,c,ax,deform=deform,patch=(k+nx,k+ny,k//2))
def trim(name,ma,c,wh,r,t,ax='Z',k=10,nx=1,ny=1,dep=None,m=8):
    w,h=wh
    step=(t or 1)*2.85
    nx=max(nx,int(np.ceil((w-r*2)/step)))
    ny=max(ny,int(np.ceil((h-r*2)/step)))
    rows=[]
    for a in np.arange(m)*2*pi/m:
        o=t*cos(a)
        rows.append(fillz(rounded(w+2*o,h+2*o,r+o,k,nx,ny),(dep or t)*sin(a)))
    loft(name,ma,rows,c,ax,True)
def slab(name,ma,c,loops,thick,ax='Z',deform=None):
    """Planar strokes with holes. Refine the lettering in 2D before a quad-only extrusion."""
    import triangle
    import shapely
    co=[];holes=[];cuts=[];offset=0
    for j,p in enumerate(loops):
        if len(p)<3:continue
        x=np.arange(len(p))+offset
        cuts.append(np.stack([x,np.roll(x,-1)],1))
        if j: holes.append(list(shapely.Polygon(p).representative_point().coords[0]))
        co.append(p);offset+=len(p)
    p=np.vstack(co)
    inputs=dict(vertices=p,segments=np.vstack(cuts))
    if holes:inputs['holes']=holes
    spacing=max(.75,np.ptp(p,0).max()/14)
    t=triangle.triangulate(inputs,'pq27a%.6fQ'%(.55*spacing**2))
    p=t['vertices'];tri=t['triangles'].astype('i')
    edges=np.stack((tri,np.roll(tri,-1,axis=1)),2).reshape(-1,2)
    uniq,ind,rev,cnt=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_inverse=True,return_counts=True)
    mid=p[uniq].mean(1)
    cen=p[tri].mean(1)
    ids=np.arange(len(cen))+len(p)+len(mid)
    e=rev.reshape(-1,3)+len(p)
    faces=np.stack([tri,e,np.repeat(ids[:,None],3,1),np.roll(e,1,1)],2).reshape(-1,4)
    layer=np.vstack([p,mid,cen])
    n=len(layer)
    i,j=edges[ind[cnt==1]].T
    m=np.where(cnt==1)[0]+len(p)
    frm=np.concatenate([i,m]);to=np.concatenate([m,j]);k=len(frm)
    q=layer[frm]
    v=np.vstack([fillz(layer,-thick/2),fillz(layer,thick/2)])
    # Keep cap normals flat with a short support edge inside the lettering.
    d=layer[to]-q
    norm=np.column_stack([-d[:,1],d[:,0]])/np.linalg.norm(d,axis=1,keepdims=True)
    old=norm[np.argsort(to)[np.argsort(np.argsort(frm))]]
    inset=(old+norm)/np.maximum(.35,1+(old*norm).sum(axis=1,keepdims=True))
    for off in (0,n):
        v[off+frm,:2]+=inset*np.minimum(.073*np.linalg.norm(d,axis=1,keepdims=True),min(.29,thick*.64))
    v=np.vstack([v,fillz(q,-thick/2),fillz(q,thick/2)])
    b=2*n+np.arange(k)
    nextidx=b[np.argsort(frm)[np.argsort(np.argsort(to))]]
    sides=np.vstack([np.column_stack([frm,to,nextidx,b]),np.column_stack([b,nextidx,nextidx+k,b+k]),np.column_stack([b+k,nextidx+k,to+n,frm+n])])
    put(name,ma,v,np.vstack([faces[:,::-1],faces+n,sides]),ax,c,deform)

def relief(name,ma,c,shapes,width,th,ax='Z',deform=None):
    a=np.vstack([x[0] for x in shapes]);lo=a.min(0);hi=a.max(0)
    for char in shapes:
        glyphs=[(p-(lo+hi)/2)*(width/(hi[0]-lo))*[1,-1] for p in char]
        slab(name,ma,c,glyphs,th,ax,deform)
def text(name,ma,c,string,width,th=.25,ax='Z',deform=None):
    relief(name,ma,c,read_profiles(string),width,th,ax,deform)

def read_profiles(key):
    glyphs = json.loads(Path("lettering.json").read_text(encoding="utf-8"))[key]
    return [[np.array(p, dtype=float) for p in group] for group in glyphs]

def logo(c,ax):
    contours=read_profiles("Yandex")
    assert len(contours)==6,len(contours)
    verts=np.vstack([x[0] for x in contours]);mid=(verts.min(0)+verts.max(0))/2
    for obj in contours:
        glyph=[(p-mid)*[1.02,-1.02] for p in obj]
        ma='Signal red' if obj[0][:,0].mean()<75 else 'Wordmark'
        slab('Yandex | lettering',ma,c,glyph,.40,ax)
