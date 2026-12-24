from lowdata import *
def tri_of(ids):
    faces=f[np.isin(vertex_section[f[:,0]],list(ids))]
    return np.vstack([faces[:,[0,1,2]],faces[:,[0,2,3]]])
def collision(moving,stat,pin,angles,translate=False):
    tris=tri_of(stat)
    scene=rtcore_scene.EmbreeScene()
    g=TriangleMesh(scene,np.ascontiguousarray(v,'f'),np.ascontiguousarray(tris,'i'))
    facet=f[np.isin(vertex_section[f[:,0]],list(moving))]
    edges=facet.ravel();right=np.roll(facet,-1,1).ravel()
    take=edges<right
    a=edges[take];b=right[take]
    active=np.unique(facet)
    got=[]
    for angle in angles:
        rad=np.deg2rad(angle);c=np.cos(rad);s=np.sin(rad)
        vv=v.copy()
        if translate:vv[active,2]+=angle
        else:vv[active]=((v[active]-pin)@np.array([[c,0,-s],[0,1,0],[s,0,c]])+pin)
        delta=vv[b]-vv[a];start=vv[a]+delta*.001
        dist=scene.run(start.astype('f'),delta.astype('f'),query='DISTANCE')
        mask=dist<.998
        if mask.any():
            mid=vertex_section[a[mask]]
            prim=scene.run(start[mask].astype('f'),delta[mask].astype('f'),query='INTERSECT')
            hit=vertex_section[tris[prim,0]]
            what,count=np.unique(mid*1000+hit,return_counts=True)
            got.append([angle,[(int(x//1000),int(x%1000),int(n)) for x,n in zip(what,count)]])
            print(angle,got[-1][1][:7],flush=True)
    if not got:print('no cross',len(angles),flush=True)
    return got


def group(q):return {i for i,it in enumerate(d) if it['role'].startswith(q)}
lid=group('Lid');rear=group('Hatch');base=group('Hull')|group('Scanner')
wheel=group('Wheel')
if __name__=='__main__':
    print([(i,d[i]['name']) for i in sorted(lid|rear|base)])
    log('lid')
    a=collision(lid,base|rear,[121.5,0,624.8],[0,.25,.5,1,2,3,4,5,6,7,8,9,10,12,15,20,30,40,50,60,70,80,85,88,90])
    log('rear')
    b=collision(rear,base|lid,[-468,0,252],[0,-1,-3,-5,-10,-20,-30,-40,-50,-65,-75,-80,-83,-85,-90])
    log('tires')
    g=collision(wheel,base|group('Arm'),[0,0,0],[-16.67,-12,-8,-4,0,2,5,6,7,8,8.34],True)
    Path('test/collisions_lod.json').write_text(json.dumps([a,b,g],indent=2))
    log('done')
