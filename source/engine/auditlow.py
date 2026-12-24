from forms import *
import zb_audit
os.chdir('lod')
index=json.load(open('index.json'))
detail=[];summary={}
for entry in index:
    m=np.load('mesh/'+entry['src'])
    v=m['v'].astype(float);f=m['f']
    assert f.min()>=0 and f.max()<len(v)
    p=v[f];e=np.roll(p,-1,axis=1)-p
    length=np.linalg.norm(e,axis=2)
    d=e/np.maximum(length[...,None],1e-14)
    up=np.cross(d,np.roll(d,-1,axis=1))
    s=up.sum(axis=1)
    s=s/np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-10)
    ratio=np.sum(up*s[:,None,:],axis=2)
    problems=(ratio.min(1)<=1e-6).sum()
    if problems: print('distorted:',entry['name'],problems,len(f),np.round(ratio.min(),4))
    detail.append([entry['src'],entry['name'],float(np.percentile(ratio,1)),float(length.min()),int(problems),float(np.percentile(length.max(1)/length.min(1),95))])
for key in sorted({x['section'] for x in index}):
    vs=[];fs=[];off=0
    for entry in index:
        if entry['section']!=key:continue
        m=np.load('mesh/'+entry['src'])
        vs.append(m['v']);fs.append(m['f']+off)
        off+=len(m['v'])
    v=np.concatenate(vs);f=np.concatenate(fs)
    mesh=zb_audit.Mesh(v,f.reshape(-1),np.full(len(f),4,'i'))
    rep=zb_audit.audit(mesh)
    summary[key]=rep
    print(key,{k:rep[k] for k in ['faces','quads_pct','non_manifold_edges','inconsistent_edges','boundary_edges','loose_verts','zero_area_faces']},flush=True)
d={k:sum(r[k] for r in summary.values()) for k in ['points','faces','quads','triangles','ngons','non_manifold_edges','inconsistent_edges','boundary_edges','loose_verts','zero_area_faces','shells']}
print(d)
d['concave_or_distorted']=sum(x[4] for x in detail)
Path('audit.json').write_text(json.dumps({'totals':d,'sections':summary,'detail':detail},indent=2))
