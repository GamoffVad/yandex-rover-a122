from bake import *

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

if flip_uv:uv[:,:,1]=1-uv[:,:,1]
Path('zb/parts.json').write_text(json.dumps(list(parts.values()),indent=2))
Path('zb/origin.json').write_text(json.dumps(dict(centre=centre.tolist(),scale=float(scale),v_flipped=flip_uv)))
def take(i,loc):
    x,y,z=loc.T
    result=None
    def val(k):return np.full(len(x),k,'i')
    side=(y>0).astype('i')
    if 1<=i<=5:return val(1 if i==1 else 2 if i==2 else 3)
    if 6<=i<=9:return val(i-5)
    if 10<=i<=11:return side*2+(i-9)
    if i==12:return val(1)
    if i==13:return val(2)
    if 14<=i<=15:return side+3
    if 16<=i<=20:return side+1
    if 21<=i<=23:return side+5
    if i==24:return side+7
    if 25<=i<=28:return val(i-24)
    if 29<=i<=30:return val(5)
    if 31<=i<=34:return 1+side+2*(i-31)
    if 35<=i<=40:return 3+side
    if 41<=i<=48:return val(5 if i<45 else 6)
    if 49<=i<=54:return val(7)
    if 55<=i<=58:return val(i-54)
    if 59<=i<=61:return val(i-58)
    if 62<=i<=67:return side+4
    if 68<=i<=75:return val(6 if i<72 else 7)
    if i==76:return val(5)
    if i==57:return val(2)
    if 77<=i<=81:return val(i-76)
    if 82<=i<=83:return val(6)
    if 84<=i<=87:return val(7)
    if 88<=i<=91:return val(8)
    if 92<=i<=97:return side+9
    if 98<=i<=103:return side+11
    if i==104:return val(13)
    if 105<=i<=116:return val(min(10,i-104))
    if i==0:return val(1)
    if i>=239:return val(i-230 if i<269 else i-263)
    i-=7
    if 110<=i<=113:return val(1)
    if 114<=i<=117:return val(i-112)
    if 118<=i<=121:return val(i-112)
    if 122<=i<=128:return val(min(i-121,5))
    if 129<=i<=135:
        return side*3+6+np.round(x/288).astype('i')+1
    if 136<=i<=147:
        return side*2+12+(x>=0).astype('i')+(i>=142)*4
    if i>=148:return val(1+['Rear','Mid','Front'].index(d[i+7]['name'].split()[0]))
    return val(1)
def make():
    start=0;pg=[]
    for i,it in enumerate(d):
        nf=it['nf']
        sub=f[start:start+nf];x=v[sub].mean(axis=1)
        if 136<=i<=154:
            edges=sub.ravel()-sub.min()
            other=np.roll(sub,-1,1).ravel()-sub.min()
            par=np.arange(edges.max()+1)
            while True:
                a=par[edges];b=par[other]
                if (a==b).all():break
                np.minimum.at(par,np.maximum(a,b),np.minimum(a,b))
                par=par[par]
            connected=par[sub[:,0]-sub.min()]
            ct=np.bincount(connected)
            x=np.stack([np.bincount(connected,weights=x[:,k])[connected]/ct[connected] for k in range(3)],axis=1)
        k=take(i,x)
        pg.append(k)
        start+=nf
    pg=np.concatenate(pg)
    report={}
    for i,p in parts.items():
        key=groups==1000+i*1024
        m=pg[key].astype('i')

        si=f[key]
        ids,imap=np.unique(si.reshape(-1),return_inverse=True)
        ff=imap.reshape(-1,4).astype('i')+1
        cr=col[ids]
        vtx=obj[ids]
        tt=uv[key].reshape(-1,2).copy()
        _,ix,iv=np.unique(tt.view(np.uint64).reshape(-1),return_index=True,return_inverse=True)
        uvtx=tt[ix]
        pgid=1000+i*3000+m*79
        lines=np.stack([ff,iv.reshape(-1,4)+1],axis=2).reshape(-1,8)
        knots=np.r_[0,np.flatnonzero(m[1:]!=m[:-1])+1,len(m)]
        dst=Path('zb/'+p['name']+'.obj')
        with dst.open('wb') as stream:
            stream.write(b'# A-122. Quad mesh. Original detached face corner UVs. MRGB per vertex.\n')
            np.savetxt(stream,vtx,fmt='v %.9f %.9f %.9f')
            mrgb=np.column_stack([np.full(len(cr),255,'uint8'),cr])
            for j in range(0,len(ids),64):stream.write(b'#MRGB '+mrgb[j:j+64].tobytes().hex().encode('ascii')+b'\n')
            np.savetxt(stream,uvtx,fmt='vt %.9f %.9f')
            for l,r in zip(knots[:-1],knots[1:]):
                stream.write(('g Group%d\n'%pgid[l]).encode())
                np.savetxt(stream,lines[l:r],fmt='f %d/%d %d/%d %d/%d %d/%d')
        report[p['name']]=dict(groups=int(len(np.unique(m))),nv=len(ids),nf=len(ff),nvt=len(uvtx),bbox=np.concatenate([zg[ids].min(0),zg[ids].max(0)]).tolist())
        log(i,p['name'],len(ids),len(ff),len(np.unique(m)))
    Path('zb/grouping.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':make()
