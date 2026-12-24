from bake import *
import zb_goz as gz
from collections import defaultdict
flip_uv='flip' in sys.argv
uv=np.load('zb/uv.npy')
col=np.load('zb/colour.npy')
def module(i,it):
    if i==57:return 1
    if 55<=i<=58 or i==76 or i>=269:return 15
    if 59<=i<=75:return 16
    if 31<=i<=34:return 17
    if 35<=i<=54 or 16<=i<=20:return 18
    return int(it['section'][:2])
labels=['Cargo','Lid','LightGuide','Yandex','Nose','Visor','SensorHead','LiDAR','Antenna','Suspension','Tires_R','Tires_L','Drive_R','Drive_L','RearHatch','TailLights','Headlights','Cameras']
def finish(g):
    if g in [3,6,8,16,17,18]:return 'ToyPlastic'
    if g in [11,12]:return 'BasicMaterial'
    if g in [13,14,10]:return 'BasicMaterial2'
    if g in [1,2,4,15]:return 'SkinShade4'
    return 'SoftPlastic'
parts={i+1:dict(id=i+1,name='A122_%02d_%s'%(i+1,word),mat=finish(i+1),nv=0,nf=0) for i,word in enumerate(labels)}
groups=[]
for i,it in enumerate(d):
    g=module(i,it)
    p=parts[g]
    p['nv']+=it['nv'];p['nf']+=it['nf']
    groups.append(np.full(it['nf'],1000+g*1024,'<u2'))
groups=np.concatenate(groups)
centre=(v.max(0)+v.min(0))/2;scale=2./np.ptp(v,axis=0).max()
obj=(v-centre)*scale
obj=np.ascontiguousarray(obj[:,[0,2,1]]*np.array([1.,1.,-1.],'f'))
zg=np.ascontiguousarray(obj*np.array([1.,-1.,-1.],'f'))
assert np.allclose(zg[:10],np.asarray(gz.goz_to_obj_axes(obj[:10])))
if flip_uv:uv[:,:,1]=1-uv[:,:,1]
Path('zb/parts.json').write_text(json.dumps(list(parts.values()),indent=2))
Path('zb/origin.json').write_text(json.dumps(dict(centre=centre.tolist(),scale=float(scale),v_flipped=flip_uv)))
def goz(path,name,p,quads,paint,pg,uvs):
    # Streaming GoZ using the Scenario binary codec, so a million corners stay in flat buffers.
    with open(path,'wb') as fh:
        fh.write(gz.HEADER)
        fh.write(gz._string_block(gz.TAG_OBJECT,'GoZMesh_'+name))
        fh.write(gz._array_block(gz.TAG_FLAGS,1,b'\0'*4))
        for tag,arr in [(gz.TAG_POINTS,p.astype('<f4',copy=False)),(gz.TAG_FACES,quads.astype('<u4',copy=False)),(gz.TAG_UVS,uvs.astype('<f4',copy=False)),
                        (gz.TAG_POLYPAINT,np.column_stack([paint[:,::-1],np.zeros(len(paint),'u1')])),(gz.TAG_GROUPS,pg.astype('<u2',copy=False))]:
            fh.write(gz._array_block(tag,len(arr),arr.tobytes()))
        fh.write(gz._string_block(gz.TAG_MATERIAL,'GoZMat_'+name))
        fh.write(b'\0'*16)
    it=gz.goz_info(str(path))
    assert it['counts']['points']==len(p) and it['counts']['faces']==len(quads)
    return it
def validate():
    # Match the skill's reference encoder byte for byte before writing the full-size mesh.
    nf=48;q=f[:nf];pts,inv=np.unique(q.ravel(),return_inverse=True)
    spec=('A122',zg[pts],inv.reshape(-1,4),col[pts],groups[:nf],uv[:nf])
    goz('zb/chunk.GoZ',*spec)
    gz.write_goz('zb/standard.GoZ',spec[0],spec[1],spec[2],polypaint=spec[3],polygroups=spec[4],uvs=spec[5])
    assert Path('zb/chunk.GoZ').read_bytes()==Path('zb/standard.GoZ').read_bytes()
    print('reference writer agrees')
if __name__=='__main__':
    validate()
    path='zb/A122.GoZ'
    print(goz(path,'A122',zg,f,col,groups,uv))
    print([(p['name'],p['nv']) for p in parts.values()])
