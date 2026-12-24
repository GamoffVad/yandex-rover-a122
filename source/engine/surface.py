from bake import *
outdir=root.parent
cache=np.load('zb/ao_cache.npz')
norm=cache['n'];ao=cache['ao']
pal=list(palette)
mats=np.asarray([pal.index(it['mat']) for it in d],dtype='i')[vertex_section]
smap={g:cv2.imread('maps/'+g+'_surface.png') for g in ['mold','metal','rubber']}
def u8(c):return np.clip(np.round(c),0,255).astype(np.uint8)
def textures(g,p,normal):
    frequency={'mold':5.7,'rubber':8.9,'ink':8.,'metal':10.2}[g]*.0009
    grid=2048
    st=(p*(frequency*grid)).astype('f')
    directions=abs(normal)**5
    directions/=np.maximum(directions.sum(1,keepdims=True),1e-8)
    tex=smap['mold' if g=='ink' else g]
    result=np.zeros_like(p)
    for k in range(3):
        pure=directions[:,k]>.0001
        if not pure.any():continue
        pos=st[pure]
        x=pos[:,(k+1)%3]
        y=-pos[:,(k+2)%3]
        fx=np.floor(x);fy=np.floor(y)
        rx=(x-fx)[:,None];ry=(y-fy)[:,None]
        j=fx.astype('i')%grid;i=fy.astype('i')%grid
        j2=(j+1)%grid;i2=(i+1)%grid
        val=(1-ry)*((1-rx)*tex[i,j]+rx*tex[i,j2])+ry*((1-rx)*tex[i2,j]+rx*tex[i2,j2])
        result[pure]+=directions[pure,k,None]*val
    return result/255
def paint(pos,n,occ,matidx,poly=False):
    col=np.empty_like(pos)
    orm=np.empty_like(pos)
    glow=np.zeros_like(pos)
    bump=np.full(len(pos),128.,'f')
    for mid in np.unique(matidx):
        key=pal[mid]
        mask=matidx==mid
        pts=pos[mask];normal=n[mask];a=occ[mask,None]
        base,r,m,g,co,intensity=palette[key]
        c=np.broadcast_to(rgb(base),pts.shape).copy()
        if g is not None:
            grain,wear,dust=map(lambda k:k[:,None],textures(g,pts,normal).T)
            tint={'Porcelain ABS':'d3d5d8','Warm white':'d5d0ca','Sidewall':'47433e','Tire':'3d3c3b','Tread':'5b5652',
                'EPDM':'242427','Basalt ABS':'333236','Hub':'3a3b3e','Titanium':'70777c','Powder coat':'323235','Carbon':'333538',
                'Brushed aluminium':'8a8e93','Graphite satin':'616164','Grille':'464541'}.get(key,base)
            kk=.17 if g in ['rubber','metal'] else .066
            c=(c*(1-dust)+rgb(tint)*dust)*(1+kk*(wear-.5))
            r=r+{'mold':.186,'rubber':.264,'ink':.094,'metal':.23}[g]*(wear[:,0]-.5)
            bump[mask]=128+(grain[:,0]-.5)*{'rubber':240,'metal':64,'mold':101,'ink':48}[g]
        if key=='Lidar window':
            # Tint by the optical sleeve azimuth on its tilted sensor carrier.
            xx=.987688*(pts[:,0]-270)-.156434*(pts[:,2]-699)
            angle=np.arctan2(pts[:,1],xx)
            stripe=np.maximum(np.cos(angle*8+.4),0)**10
            gloss=.75+.21*np.sin(angle*5.2+.65)+.19*stripe
            c=gloss[:,None]*([10,65,101] if not poly else [14,94,146])
        if intensity:
            lin=(np.clip(c,0,255)/255.)**2.2
            glow[mask]=255.*(lin*(intensity/5.7))**(1/2.2)
        if poly:
            # ZBrush diffuse values include soft contact irradiance, without a directional key.
            k=.37 if g=='mold' else (.52 if g=='rubber' else .41)
            if intensity or key in ['Wordmark','Signal red','Lidar window']:k=.14
            c*=np.maximum(.42,1-k*a)
            if key=='Running light':c[:]=[236,249,255]
            if key=='LED dots':c[:]=[210,245,255]
            if key=='Flag light':c[:]=[255,35,18]
            if key=='Stop lamp':c[:]=[255,28,12]
            if key=='Pupil':c*=.75
            if key=='Lens coating':c=c*1.6
            if key=='Blue optics':c=c*1.45
            if key=='Glint':c[:]=[195,227,255]
            if key=='Obsidian glass':c=c*1.14
            if key in ['Titanium','Graphite satin','Brushed aluminium']:c=c*1.055
            if key in ['Basalt ABS','Powder coat','Hub','EPDM','Tire','Sidewall','Tread','Carbon','Grille']:c=c*1.16+[2,2,2]
        col[mask]=c
        orm[mask,0]=255-162*a[:,0]
        orm[mask,1]=r*255
        orm[mask,2]=m*255
    return u8(col),u8(orm),u8(glow),u8(bump)
if __name__=='__main__':
    c=[]
    for i in range(0,nv,100000):
        stop=i+100000
        c.append(paint(v[i:stop],norm[i:stop],ao[i:stop],mats[i:stop],poly=True)[0])
    c=np.vstack(c)
    log('painted',len(c),'vertices',len(np.unique(mats)),'materials','range',c.min(),c.max())
    np.save('zb/colour.npy',c)
