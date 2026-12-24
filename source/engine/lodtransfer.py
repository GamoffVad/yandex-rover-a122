from lowdata import *
import zb_goz as gz
centre=(v.max(0)+v.min(0))/2;scale=2./np.ptp(v,axis=0).max()
obj=(v-centre)*scale
obj=np.ascontiguousarray(obj[:,[0,2,1]]*np.array([1.,1.,-1.],'f'))
zg=np.ascontiguousarray(obj*np.array([1.,-1.,-1.],'f'))
uv=np.load('lod/uv.npy')
gc=np.repeat(np.arange(len(d),'i') if False else np.arange(len(d)),[it['nf'] for it in d])
gc=1000+gc*879
im=cv2.imread('lod/Textures/A122_Low_BaseColor_4K.png')
clr=im[np.minimum(4095,((1-uv[:,:,1])*4096).astype(int)),np.minimum(4095,(uv[:,:,0]*4096).astype(int)),::-1]
col=np.zeros_like(v)
np.add.at(col,f.ravel(),clr.reshape(-1,3))
col=np.clip(col/np.bincount(f.ravel())[:,None],0,255).astype('uint8')
if __name__=='__main__':
    dst='zb/A122_Low.GoZ'
    # GoZ stores UVs top-down, OBJ uses the lower left. Raw import is checked in Maxon.
    q=uv.copy();q[:,:,1]=1-q[:,:,1]
    gz.write_goz(dst,'A122_Low',zg,f,polypaint=col,polygroups=gc,uvs=q)
    print(gz.goz_info(dst)['counts'])
