from bake import *
cache=np.load('zb/ao_cache.npz')
occ=cache['ao']
def islands(x,idx,solid_id):
    # Independently choose planes for the quad patches with positive area for all corners.
    q=x[idx]
    e=np.roll(q,-1,axis=1)-q
    a=np.cross(e,np.roll(e,-1,axis=1))
    nn=unit(a.reshape(-1,3)).reshape(*a.shape)
    mean=nn.sum(axis=1)
    sign=np.sign(mean)
    mincomp=np.min(nn*sign[:,None,:],axis=1)
    saxis=np.argmax(mincomp+.2*abs(mean),axis=1)
    fac=np.arange(len(idx))
    vals=mincomp[fac,saxis]
    orient=sign[fac,saxis]
    assert np.min(vals)>0,(solid_id,np.min(vals))
    labels=saxis+3*(orient<0)
    # Half-edge adjacency on same plane only.
    ed=idx.ravel()
    nxt=np.roll(idx,-1,axis=1).ravel()
    key=np.minimum(ed,nxt).astype(np.int64)*len(x)+np.maximum(ed,nxt)
    order=np.argsort(key).reshape(-1,2)
    assert np.all(key[order[:,0]]==key[order[:,1]])
    left,right=order.T//4
    keep=labels[left]==labels[right]
    left=left[keep];right=right[keep]
    p=fac.copy()
    for _ in range(100):
        l=p[left];r=p[right]
        diff=l!=r
        if not diff.any():break
        np.minimum.at(p,np.maximum(l[diff],r[diff]),np.minimum(l[diff],r[diff]))
        p=p[p]
    assert np.all(p[left]==p[right])
    ids,chart=np.unique(p,return_inverse=True)
    s=len(ids)
    u=q[fac,:,(saxis+1)%3]
    v=q[fac,:,(saxis+2)%3]*orient[:,None]
    coord=np.stack([u,v],2)
    lo=np.full((s,2),1e9)
    hi=-lo.copy()
    np.minimum.at(lo,chart,coord.min(1))
    np.maximum.at(hi,chart,coord.max(1))
    ds=hi-lo
    coord=coord-lo[chart,None,:]
    wide=ds[:,0]<ds[:,1]
    sub=wide[chart]
    coord[sub]=np.stack([coord[sub,:,1],ds[chart[sub],0,None]-coord[sub,:,0]],axis=-1)
    ds[wide]=ds[wide,::-1]
    return np.asarray(coord,'f'),np.asarray(ds,'f'),chart
def pack(box,pad,side,scale,final=False):
    sizes=np.maximum(np.ceil(box*scale),1).astype(int)+2*pad
    rev=np.lexsort((-sizes[:,0],-sizes[:,1]))
    xy=np.zeros((len(sizes),2),dtype='i') if final else None
    x=y=h=0
    for i in rev.tolist():
        w=int(sizes[i,0]);v=int(sizes[i,1])
        if w>side:return None,side+1
        if x+w>side:y+=h;x=h=0
        if not x:h=v
        if final:xy[i]=[x+pad,y+pad]
        x+=w
    return xy,y+h
def compute():
    coords=[];dims=[];groups=[];count=0;density=[]; base=0;off=0
    for i,it in enumerate(d):
        nv=it['nv'];nf=it['nf']
        sub=f[off:off+nf]-base
        loc,bb,chart=islands(v[base:base+nv],sub,it['name'])
        part=int(it['section'][:2]);mat=it['mat']
        vc=occ[base:base+nv]
        total=np.bincount(chart)
        oc=np.bincount(chart,weights=np.min(vc[sub],axis=1))/total
        # Hidden inner shells and undertray surfaces get a lower per-texel budget.
        rho=np.clip(1.13-oc*.83,.39,1)
        if part==10:rho*=.653
        if part in [13,14]:rho*=.87
        if mat in ['Shadow','EPDM']:rho*=.72
        if mat in ['LED dots','Light guide','Running light']:rho*=1.25
        if mat in ['Wordmark','Signal red'] or 'Fleet' in it['name'] or 'unit ID' in it['name']:rho*=2.0
        if mat in ['Pupil','Quartz','Lens coating','Blue optics','Glint','Brushed aluminium']:rho*=1.44
        # Small caps, grip blocks and lettering still have interior texels.
        density.append(rho)
        coords.append(loc)
        dims.append(bb)
        groups.append(chart+count)
        count+=len(bb)
        base+=nv;off+=nf
    size=8192;pad=5
    scale=np.concatenate(density).astype('f')[:,None]
    dims=np.concatenate(dims)
    # mild anisotropy for slivers and thin raised letters.
    weights=np.maximum(dims*scale,np.minimum(1.8,dims*4+.51))
    low=0.;high=32.
    log('unwrapped',count,'islands',np.sqrt(np.prod(weights,1).sum()))
    for _ in range(20):
        q=(low+high)*.5
        xy,h=pack(weights,pad,size,q)
        if h>size:high=q
        else:low=q
    xy,h=pack(weights,pad,size,low,True)
    wh=np.maximum(weights*low,1.0)
    scaled=wh/dims
    log('packed height',h,'density',low,'px / 0.9 mm, area of rectangles',round(np.prod(wh,axis=1).sum()/size**2,4))
    uv=np.empty((len(f),4,2),'f')
    tt=0
    for i,loc in enumerate(coords):
        ids=groups[i]
        uv[tt:tt+len(ids)]=(loc*scaled[ids,None,:]+xy[ids,None,:])/float(size)
        tt+=len(ids)
    assert uv.min()>0 and uv.max()<1
    e=np.roll(uv,-1,1)-uv
    a=e[:,:,0]*np.roll(e[:,:,1],-1,1)-e[:,:,1]*np.roll(e[:,:,0],-1,1)
    log('UV',np.round([uv.min(),uv.max()],5),np.sum(a<=0),'non-positive corners')
    assert np.min(a)>0
    np.save('zb/uv.npy',uv)
    uv.astype('<f4').tofile('zb/uv.f32')
    np.save('zb/islands.npy',np.concatenate(groups).astype('i'))
    Path('zb/uv-meta.json').write_text(json.dumps(dict(size=size,count=count,pad=pad,rect_fill=float(np.prod(wh,axis=1).sum()/size**2),scale=low)))
if __name__=='__main__': compute()
