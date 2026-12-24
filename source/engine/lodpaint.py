from surface import *
import gc,zipfile
import lowdata as lo
cv2.setNumThreads(3)
S=4096
folder=root/'lod'/'Textures'
folder.mkdir(exist_ok=True)
uv=np.load('lod/uv.npy')*S
ref=np.memmap('lod/uvmap.i32',mode='r',dtype='i',shape=(S,S))
mikk=np.load('lod/mikk.npz')
ns=mikk['n'];ts=mikk['t'];sg=mikk['s'];rot=mikk['rot']
fv=vertex_section[f[:,0]]
def det(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
def dot(a,b):return (a*b).sum(1)
def blend(w,s):return np.einsum('ij,ijk->ik',w,s)
def seed(i):
    it=lo.d[i]
    subset=f[np.isin(fv,it['target'])]
    tr=np.vstack([subset[:,[0,1,2]],subset[:,[0,2,3]]])
    # Compact Embree buffers ensure that a ray never samples an unrelated part.
    pt,index=np.unique(tr.ravel(),return_inverse=True)
    scene=rtcore_scene.EmbreeScene()
    g=TriangleMesh(scene,np.ascontiguousarray(v[pt],'f'),np.ascontiguousarray(index.reshape(tr.shape),'i'))
    return (scene,tr,g)
def project(acc,i,p,n):
    scene,tr,mesh=acc
    it=lo.d[i]
    cage=it['cage']
    pos=p.copy(); normal=n.copy();a=np.full(len(p),.072,dtype='f')
    mat=np.full(len(p),pal.index(it['mat']),'i')
    # Matched high to low projection along interpolated low normals.
    records=scene.run((p+n*cage).astype('f'),-n,output=1)
    good=(records['primID']>=0)&(records['tfar']<cage*2.7+.05)&(dot(n,records['Ng'])>1e-8)
    def accept(hits,ix,mask):
        indices=tr[hits['primID'][mask]]
        w1=hits['u'][mask];w2=hits['v'][mask]
        local=np.column_stack([1-w1-w2,w1,w2])
        pos[ix]=blend(local,v[indices])
        normal[ix]=unit(blend(local,norm[indices]))
        a[ix]=np.einsum('ij,ij->i',local,ao[indices])
        mat[ix]=mats[indices[:,0]]
    accept(records,good,good)
    if not good.all():
        rest=np.nonzero(~good)[0]
        g=scene.run((p[rest]+n[rest]*(cage*.35)).astype('f'),-n[rest],output=1)
        use=(g['primID']>=0)&(g['tfar']<cage*1.95)&(dot(n[rest],g['Ng'])>=0)
        if use.any():
            accept(g,rest[use],use)
            good[rest[use]]=True
    return pos,normal,a,mat,good
def trace(i,acc,ids):
    y=ids//S;x=ids%S
    val=ref[y,x];face=np.abs(val)-1
    corners=(np.stack([np.zeros_like(face),np.where(val>0,1,2),np.where(val>0,2,3)],1)+rot[face,None])%4
    idx=(face[:,None],corners)
    t=uv[idx]
    pts=lo.f[idx]
    a,b,c=t.transpose(1,0,2)
    d1=b-a;d2=c-a
    delta=np.column_stack([x+.5,S-(y+.5)]).astype('f')-a
    div=det(d1,d2)
    # Subpixel sampling recovers the small lettering, LEDs and tread edges.
    shifts=[(-.25,.125),(.25,-.125),(-.125,-.3125),(.125,.3125)] if i in (0,2,3,6,7,9,10,11,12,14,15,27,28,29,31) or i>=55 else [(0,0)]
    buffer=np.zeros((len(ids),12),'f');valids=0
    for ox,oy in shifts:
        dd=delta+np.array([ox,oy],'f')
        wb=det(dd,d2)/div;wc=det(d1,dd)/div
        w=np.maximum(np.stack([1-wb-wc,wb,wc],1),0)
        w/=w.sum(axis=1,keepdims=True)
        p=blend(w,lo.v[pts]);n=unit(blend(w,ns[idx]))
        ta=blend(w,ts[idx]);ta=unit(ta-dot(ta,n)[:,None]*n)
        bi=np.cross(n,ta)
        hp,hn,oc,mid,ok=project(acc,i,p,n)
        valids+=ok.sum()
        base,orm,glow,bump=paint(hp,hn,oc,mid)
        # Keep a bright, consistent glancing normal at silhouettes.
        tang=unit(np.column_stack([dot(hn,ta),dot(hn,bi),np.maximum(.05,dot(hn,n))]))
        buffer[:,:3]+=base.astype('f')**2.2
        buffer[:,3:6]+=orm
        buffer[:,6:9]+=glow.astype('f')**2.2
        buffer[:,9:]+=tang
    buffer/=len(shifts)
    buffer[:,:3]=np.maximum(buffer[:,:3],0)**(1/2.2)
    buffer[:,6:9]=np.maximum(buffer[:,6:9],0)**(1/2.2)
    buffer[:,9:]=127.5*unit(buffer[:,9:])+127.5
    return u8(buffer),float(valids/len(shifts))
info=[('BaseColor',0),('ORM',3),('Emission',6),('NormalGL',9)]
def calc():
    q=ref.ravel()
    tx=np.memmap('lod/texels.raw',mode='w+',dtype='uint8',shape=(S*S,12))
    sections=lo.vertex_section[lo.f[:,0]]
    obj=np.full(len(q),-1,dtype='i1')
    valid=q!=0
    obj[valid]=sections[abs(q[valid])-1]
    charts=np.load('lod/islands.npy')
    log('visible islands',len(np.unique(charts[abs(q[valid])-1])),len(np.unique(charts)))
    report=[]
    for i,it in enumerate(lo.d):
        ids=np.nonzero(obj==i)[0]
        acc=seed(i)
        hits=0.
        for first in range(0,len(ids),52000):
            sub=ids[first:first+52000]
            buf,h=trace(i,acc,sub)
            tx[sub]=buf
            hits+=h
        del acc
        report.append([i,it['name'],len(ids),round(hits/max(1,len(ids)),6)])
        log(*report[-1])
    tx.flush()
    Path('lod/bake-stats.json').write_text(json.dumps(report,indent=2))
    log('coverage',sum(line[2]*line[3] for line in report)/valid.sum())
def encode():
    tx=np.memmap('lod/texels.raw',mode='r',dtype='uint8',shape=(S,S,12))
    for name,k in info:
        out=np.zeros((S,S,3),'uint8')
        if name=='NormalGL':out[:]=[128,128,255]
        if name=='ORM':out[:]=[255,164,0]
        for i in range(0,S,224):
            j=min(S,i+224)
            st=max(0,i-15);end=min(S,j+15)
            blank=(ref[st:end]==0).astype(np.uint8)
            dist,idx=cv2.distanceTransformWithLabels(blank,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
            pix=tx[st:end,:,k:k+3]
            section=out[i:j]
            cmap=pix[blank==0]
            sl=slice(i-st,j-st)
            near=dist[sl]<=9.5
            if len(cmap):section[near]=cmap[idx[sl][near]-1]
        path=str(folder/('A122_Low_'+name+'_4K.png'))
        assert cv2.imwrite(path,out[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,5])
        log('export',name,'MB',round(os.stat(path).st_size/1e6,1))
        del out,section;gc.collect()
    path=outdir/'A122-Low-Textures-4K.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_STORED) as z:
        for name,nc in info:
            p=folder/('A122_Low_'+name+'_4K.png')
            z.write(p,p.name)
    with zipfile.ZipFile(path,'r') as z:assert z.testzip() is None
    log('wrote',path.name)
if __name__=='__main__':
    if 'encode' not in sys.argv:calc()
    encode()
