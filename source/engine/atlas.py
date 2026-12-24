from surface import *
import gc,zipfile
import zlib,struct
S=8192
info=[('BaseColor',3),('ORM',3),('Emission',3),('Height',1)]
folder=root/'zb'/'Textures'
folder.mkdir(exist_ok=True)
def calc():
    uv=np.load('zb/uv.npy')*S
    ref=np.memmap('zb/uvmap.i32',mode='r',dtype='i',shape=(S,S))
    charts=np.load('zb/islands.npy')
    log('visible islands',len(np.unique(charts[abs(ref[ref!=0])-1])),len(np.unique(charts)))
    del charts
    # Allocate contiguous scratch buffers for 16-line neighbourhood padding.
    with open('zb/texels.raw','wb') as stream:
        for i in range(0,S,48):
            key=ref[i:i+48]
            yy,xx=np.nonzero(key)
            m=key[yy,xx]
            face=np.abs(m)-1
            q=np.stack([np.zeros_like(face),np.where(m>0,1,2),np.where(m>0,2,3)],1)
            t=uv[face[:,None],q]
            pts=f[face[:,None],q]
            a,b,c=t.transpose(1,0,2)
            d1=b-a;d2=c-a
            delta=np.column_stack([xx+.5,S-(i+yy+.5)]).astype('f')-a
            def det(a,b):return a[:,0]*b[:,1]-a[:,1]*b[:,0]
            div=det(d1,d2)
            wb=det(delta,d2)/div;wc=det(d1,delta)/div;wa=1-wb-wc
            w=np.stack([wa,wb,wc],1)
            assert np.min(w,initial=0)>-.005,(i,np.min(w))
            p=np.einsum('ij,ijk->ik',w,v[pts])
            n=unit(np.einsum('ij,ijk->ik',w,norm[pts]))
            oc=np.einsum('ij,ij->i',w,ao[pts])
            mid=mats[pts[:,0]]
            inputs=paint(p,n,oc,mid)
            result=np.zeros((*key.shape,10),np.uint8)
            result[yy,xx]=np.column_stack(inputs)
            stream.write(result)
            if not i%480: log('raster',i,'of',S)
def encode():
    cv2.setNumThreads(3)
    ref=np.memmap('zb/uvmap.i32',mode='r',dtype='i',shape=(S,S))
    tx=np.memmap('zb/texels.raw',mode='r',dtype='uint8',shape=(S,S,10))
    offset=0
    for name,nc in info:
        log('export',name)
        out=np.zeros((S,S,nc),dtype='uint8')
        for i in range(0,S,192):
            j=min(S,i+192)
            st=max(0,i-12)
            end=min(S,j+12)
            blank=(ref[st:end]==0).astype(np.uint8)
            dist,idx=cv2.distanceTransformWithLabels(blank,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
            pix=tx[st:end,:,offset:offset+nc]
            section=out[i:j]
            if name=='Height':section[:]=128
            cmap=pix[blank==0]
            sl=slice(i-st,j-st)
            near=dist[sl]<=6.8
            if len(cmap):section[near]=cmap[idx[sl][near]-1]
        path=str(folder/('A122_'+name+'_8K.png'))
        assert cv2.imwrite(path,out[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,4])
        log('size MB',round(os.stat(path).st_size/1e6,1))
        offset+=nc
        del out,section;gc.collect()
    path=outdir/'A122-Textures-8K.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_STORED) as z:
        for name,nc in info:
            p=folder/('A122_'+name+'_8K.png')
            z.write(p,p.name)
    with zipfile.ZipFile(path,'r') as z:assert z.testzip() is None
    log('wrote',path.name)
if __name__=='__main__':
    if 'encode' not in sys.argv:calc()
    encode()
