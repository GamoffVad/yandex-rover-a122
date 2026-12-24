from bake import *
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
lid=set([1,2,3,4,5,256,257])|set(range(243,253))
rear=(set(range(55,77))-{57})|set(range(269,273))
base={0,6,7,8,9,10,11,12,13,57}|set(range(77,129))|set(range(239,243))|set(range(258,266))
if __name__=='__main__':
    log('lid')
    a=collision(lid,base|rear|{253,254,255},[121.5,0,624.8],[0,.25,.5,1,2,3,4,5,6,7,8,9,10,12,15,20,30,40,50,60,70,80,85,88,90])
    log('rear')
    b=collision(rear,base|lid|{266,267,268},[-468,0,252],[0,-1,-3,-5,-10,-20,-30,-40,-50,-65,-75,-80,-83,-85,-90])
    log('tires')
    c=collision(set(k for k,t in enumerate(d) if t['section'][:2]=='11'),{0,12,13,129,130,131,143,144,145,146,147,148,149,150},[0,0,0],[-22,-16,-12,-8,-4,0,2,5,6,7,8,9,10,11,12],True)
    Path('test/collisions.json').write_text(json.dumps([a,b,c],indent=2))
    log('done')
