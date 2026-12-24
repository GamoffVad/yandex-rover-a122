from pathlib import Path
import os,json,sys
folder=Path(__file__).parent
os.chdir(folder)
sys.path.insert(0,str(folder))
from pathlib import Path
import sys,os,json,time,math,mathutils,bpy,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
from look import *
dimensions=json.load(open("units.json"))
M=dimensions['mm_per_unit']*.001
rescale=M/.0009
bottom=dimensions['bounds'][0][2]

if not bpy.app.background:
    raise RuntimeError("Use a new Blender process in background mode, with --factory-startup")
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
S.name='A-122   /   Yandex delivery rover'
S.render.engine='CYCLES'
S.cycles.samples=88; S.cycles.use_denoising=True
S.cycles.max_bounces=5;S.cycles.diffuse_bounces=3;S.cycles.glossy_bounces=4
S.cycles.transparent_max_bounces=4;S.cycles.sample_clamp_indirect=4.5
S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.016
S.render.resolution_percentage=100
S.render.resolution_x=1800;S.render.resolution_y=2060
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.render.threads_mode='FIXED';S.render.threads=5
S.render.use_persistent_data=False
S.render.film_transparent=False
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure=-.25
S.unit_settings.system='METRIC';S.unit_settings.length_unit='MILLIMETERS'
S.world=bpy.data.worlds.new('Studio | skylight')
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.82,.886,1,1);bg.inputs['Strength'].default_value=.235
def collection(name,parent=S.collection):
    coll=bpy.data.collections.new(name)
    parent.children.link(coll)
    return coll
from rig122 import Mechanical, mapped_shader, set_demo, col, radius
from outside import day,reflectors,citycams,hdr_world
out=folder.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args not in ([],['check'],['fbx'],['low'],['high']):
    raise ValueError("Optional argument after -- must be check, fbx, low or high")
isTest=False
makeExport=bool(args and args[0]!='check')
targets=['Rover-A122-PBR.blend'] if not args else []
if makeExport:
    if args[0] in ('fbx','high'):targets.append('A122-High.fbx')
    if args[0] in ('fbx','low'):targets.extend(['A122-Low.fbx','A122-Low-Motion.fbx'])
for filename in targets:
    if (out/filename).exists():raise FileExistsError(out/filename)
S.name='02   HIGH   /   Studio'
studio=collection('Light   /   Studio')
views=collection('Cameras   /   Studio')
def linear(code):
    v=rgb(code)/255
    return tuple(np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).tolist())+(1.,)
images={}
for label in ['mold','metal','rubber']:
    p=root/'maps'/(label+'_surface.png')
    im=bpy.data.images.load(str(p));im.colorspace_settings.name='Non-Color'
    im.name='A122 - '+label+' | wear, roughness, grain  2048'
    im.pack();images[label]=im
def shader(key,props):
    hx,rough,metal,grain,coat,emit=props
    ma=bpy.data.materials.new(key)
    ma.use_nodes=True
    ma.diffuse_color=linear(hx)
    ma.metallic=metal;ma.roughness=rough
    nt=ma.node_tree
    bs=nt.nodes.get('Principled BSDF');bs.location=(500,180)
    nt.nodes.get('Material Output').location=(850,160)
    def val(pin,x):
        if pin in bs.inputs:bs.inputs[pin].default_value=x
    def node(t,x,y,label):
        n=nt.nodes.new(t);n.location=(x,y);n.label=label
        return n
    def link(a,b):nt.links.new(a,b)
    val('Base Color',linear(hx));val('Metallic',metal);val('Roughness',rough)
    val('Coat Weight',coat);val('Coat Roughness',min(.28,max(.065,rough*.78)))
    val('IOR',1.485)
    if emit>0:
        val('Emission Color',linear(hx));val('Emission Strength',emit)
    if grain:
        tex=node('ShaderNodeTexCoord',-1100,190,'Local position')
        size=node('ShaderNodeVectorMath',-890,180,'Physical scale')
        size.operation='SCALE';size.inputs['Scale'].default_value={'mold':5.7,'rubber':8.9,'ink':8.,'metal':10.2}[grain]
        link(tex.outputs['Object'],size.inputs[0])
        im=node('ShaderNodeTexImage',-660,180,'2048 | surface texture')
        im.image=images[grain if grain!='ink' else 'mold'];im.projection='BOX';im.projection_blend=.26
        link(size.outputs[0],im.inputs['Vector'])
        channels=node('ShaderNodeSeparateColor',-310,180,'R wear   G rough   B height')
        link(im.outputs['Color'],channels.inputs[0])
        bump=node('ShaderNodeBump',155,-208,'Moulding / microrelief')
        bump.inputs['Strength'].default_value={'rubber':.43,'metal':.19,'mold':.389,'ink':.135}[grain]
        bump.inputs['Distance'].default_value={'rubber':.00021,'metal':.000056,'mold':.000105,'ink':.00006}[grain]
        link(channels.outputs[2],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        calc=node('ShaderNodeMath',118,80,'Fine finish variation')
        calc.operation='MULTIPLY_ADD'
        amp={'mold':.217,'rubber':.264,'ink':.094,'metal':.23}[grain]
        calc.inputs[1].default_value=amp;calc.inputs[2].default_value=rough-.5*amp
        link(channels.outputs[1],calc.inputs[0]);link(calc.outputs[0],bs.inputs['Roughness'])
        tint=node('ShaderNodeMixRGB',106,398,'Handling and road film')
        tint.inputs[1].default_value=linear(hx)
        tint.inputs[2].default_value=linear({'Porcelain ABS':'d3d5d8','Warm white':'d5d0ca','Sidewall':'47433e','Tire':'3d3c3b','Tread':'5b5652','EPDM':'242427','Basalt ABS':'333236','Hub':'3a3b3e'}.get(key,hx))
        link(channels.outputs[0],tint.inputs[0]);link(tint.outputs[0],bs.inputs['Base Color'])
    if key=='Lidar window':
        n=node('ShaderNodeTexCoord',-680,260,'Laser barrel coordinates')
        sep=node('ShaderNodeSeparateXYZ',-440,250,'Optics')
        link(n.outputs['Generated'],sep.inputs[0])
        ramp=node('ShaderNodeValToRGB',-120,260,'Polarising filter')
        ramp.color_ramp.elements[0].color=linear('05172b');ramp.color_ramp.elements[1].color=linear('051021')
        for p,h in [(.22,'102840'),(.48,'064c6c'),(.53,'0b4263'),(.66,'072f52'),(.8,'082038')]:
            ramp.color_ramp.elements.new(p).color=linear(h)
        link(sep.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],bs.inputs['Base Color'])
    if key in ['Powder coat','Basalt ABS']:val('Specular IOR Level',.374)
    if key in ['Wordmark','Shadow','EPDM','Tread','Tire','Sidewall']:val('Specular IOR Level',.25)
    return ma
materials={key:shader(key,props) for key,props in palette.items()}

def profile(scene,w,h):
    scene.render.engine='CYCLES'
    scene.cycles.samples=64;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=3;scene.cycles.glossy_bounces=4
    scene.cycles.transparent_max_bounces=4;scene.cycles.sample_clamp_indirect=4.5
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.015
    scene.cycles.use_auto_tile=True;scene.cycles.tile_size=512
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
    scene.render.threads_mode='FIXED';scene.render.threads=5
    scene.render.use_persistent_data=False
    scene.render.film_transparent=False
    scene.render.fps=24;scene.frame_start=1;scene.frame_end=240
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.25
    scene.unit_settings.system='METRIC';scene.unit_settings.length_unit='MILLIMETERS'
    scene.render.filepath='//A122-Render.png'
    scene.render.image_settings.compression=28
    return scene
def activate(scene):
    bpy.context.window.scene=scene
    bpy.context.view_layer.update()
profile(S,1920,2208)
def create_scene(name,w,h,addStudio=True):
    scene=profile(bpy.data.scenes.new(name),w,h)
    if addStudio:
        scene.world=S.world
        scene.collection.children.link(studio)
        scene.collection.children.link(views)
        scene.camera=S.camera
    return scene
def camera(label,at,direction,distance,lens,ortho=None):
    data=bpy.data.cameras.new(label);ob=bpy.data.objects.new(label,data)
    views.objects.link(ob)
    at=Vector(at)*rescale;distance*=rescale
    ob.location=Vector(at)+Vector(direction).normalized()*distance
    ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
    data.lens=lens;data.clip_start=.01;data.clip_end=140
    data.display_size=.16
    if ortho:data.type='ORTHO';data.ortho_scale=ortho*rescale
    return ob
cams={}
cams['hero']=camera('01  |  Hero',(-.009,.0,.494),(.856,-1,.211),3.22,81)
cams['rear']=camera('02  |  Rear',(-.028,0,.485),(-1,.886,.322),3.28,80)
cams['macro']=camera('03  |  Sensors',(.185,-.049,.534),(.968,-.79,.356),1.625,83)
cams['profile']=camera('04  |  Elevation',(-.018,0,.537),(0,-1,.055),1.7,98,1.25)
cams['drive']=camera('05  |  Driveline',(.005,-.081,.175),(.592,-1,.093),2.26,81)
cams['cover']=camera('06  |  Body',(-.025,0,.36),(.833,-1,.344),2.88,78)
cams['orthoFront']=camera('07  |  Front',(0,0,.537),(1,0,.055),1.7,82,1.25)
cams['orthoBack']=camera('08  |  Back',(0,0,.537),(-1,0,.055),1.7,82,1.25)
cams['backtrim']=camera('09  |  Rear assembly',(-.038,0,.35),(-1,.93,.35),2.85,82)
cams['pod']=camera('10  |  LiDAR',(.237,-.019,.614),(.823,-1,.295),.933,84)
cams['pfront']=camera('11  |  Pod front',(.239,0,.62),(1,0,.07),1,105,.351)
cams['pside']=camera('12  |  Pod side',(.239,0,.62),(0,-1,.045),1,105,.336)
cams['cargo']=camera('13  |  Loading bay',(-.075,.008,.521),(-.887,-1,.785),3.49,79)
cams['service']=camera('14  |  Rear service',(-.392,.015,.351),(-.98,.49,.535),2.02,83)
cams['inside']=camera('15  |  Cargo capacity',(-.163,0,.525),(-.95,-.37,1.15),1.96,80)
def softbox(name,loc,at,w,h,power,kelvin):
    lamp=bpy.data.lights.new(name,'AREA');lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h
    lamp.energy=power;lamp.color=kelvin
    ob=bpy.data.objects.new(name,lamp);studio.objects.link(ob)
    ob.location=loc
    ob.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return ob
softbox('01   Large satin key',(-.45,-1.7,2.25),(0,0,.24),2.2,1.2,77,(1,.957,.92))
softbox('02   Cool strip',(.38,1.67,1.68),(.11,0,.54),.5,2.75,103,(.785,.89,1.0))
softbox('03   Edge kicker',(-1.6,.34,1.72),(0,0,.57),1.43,.58,75,(1,.975,.94))
softbox('04   Fill card',(2.35,-.65,1.28),(0,0,.45),.44,1.94,58,(1,1,1))
softbox('05   Crown',(0,-.08,2.54),(-.2,.22,.35),1.7,.45,35,(1,1,1))
softbox('06   Tall diffuser',(-1.7,-.81,.94),(0,0,.3),.39,1.6,22,(.85,.89,1))
floor=bpy.data.meshes.new('Cyclorama | ground')
arc=[(.15,0),(.9,0),(1.6,0),(2.3,0)]+[(2.3+2.35*math.sin(math.pi*i/64),2.35*(1-math.cos(math.pi*i/64))) for i in range(1,33)]+[(4.65,7)]
fv=[(r*math.cos(2*math.pi*i/144),r*math.sin(2*math.pi*i/144),h) for r,h in arc for i in range(144)]
def kernel(n,m):
    # Discrete harmonic map from an arbitrary convex ring to a regular quad grid.
    k=np.arange(1,n)
    sine=np.sin(np.pi/n*np.outer(k,k))
    a=np.arccosh(2-np.cos(k*np.pi/n))[:,None]
    t=np.arange(1,m)[None,:]
    basis=np.exp(-a*t)*(1-np.exp(-2*a*(m-t)))/(1-np.exp(-2*a*m))
    return sine, basis.T*2/n
def interp(edge,nh):
    l=edge.shape[0]-1
    s,basis=kernel(l,nh)
    return (s.T@((s@edge[1:-1])[None,:,:]*basis[:,:,None]))
def grid(p,nx,ny,first,newid,border):
    """Four boundary curves; new indices only in the open interior."""
    n=len(p); t=(np.arange(n+1)+first)%n
    b=p[t]
    v=np.zeros((ny+1,nx+1,3))
    idx=np.zeros(v.shape[:2],dtype='i')
    for arr,data in ((v,b),(idx,t+border)):
        arr[0,:]=data[:nx+1]
        arr[:,-1]=data[nx:nx+ny+1]
        arr[-1,::-1]=data[nx+ny:2*nx+ny+1]
        arr[::-1,0]=data[2*nx+ny:]
    if nx>1 and ny>1:
        v[1:-1,1:-1]=interp(v[0],ny)+interp(v[-1],ny)[::-1]+(interp(v[:,0],nx)+interp(v[:,-1],nx)[::-1]).transpose(1,0,2)
        idx[1:-1,1:-1]=np.arange((nx-1)*(ny-1),dtype='i').reshape(ny-1,nx-1)+newid
    faces=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],2).reshape(-1,4)
    return v[1:-1,1:-1].reshape(-1,3),faces

inside,fill=grid(np.array(fv[:144]),36,36,18,len(fv),0)
fv.extend(inside.tolist())
ff=fill.tolist()+[(144*j+i,144*(j+1)+i,144*(j+1)+(i+1)%144,144*j+(i+1)%144) for j in range(len(arc)-1) for i in range(144)]
floor.from_pydata(fv,[],ff)
for face in floor.polygons:face.use_smooth=True
plane=bpy.data.objects.new('Studio ground',floor)
studio.objects.link(plane)
mat=shader('Soft gray concrete',('b0b4ba',.78,0,None,0,0));floor.materials.append(mat)
S.camera=cams['hero']

hdr_world(S.world,234,.048)
cams['rear'].data.lens=77
cams['cargo']=camera('16   /   Both doors',(-.082,.008,.521),(-.887,-1,.785),3.49,79)
cams['tire']=camera('17   /   Front hub',(.224,-.194,.153),(.665,-1,.21),1.24,87)
cams['sensor']=camera('18   /   Optical chassis',(.225,-.13,.436),(.82,-1,.25),1.59,83)
S.camera=cams['hero']
H=Mechanical('HP',S.collection).build(materials,uv=not isTest or makeExport)
LScene=create_scene('03   LOW   /   Studio',1920,2208)
lm=mapped_shader(True)
L=Mechanical('LP',LScene.collection,True).build(lm)
def presence(rig,scene):
    activate(scene)
    for o in bpy.context.view_layer.objects:
        if o.select_get():o.select_set(False)
        if o.type in {'CAMERA','LIGHT'} or o.name=='Studio ground':o.hide_set(True)
    rig.rigroot.select_set(True);bpy.context.view_layer.objects.active=rig.rigroot
    scene.frame_set(1)
    n=0
    before=rig.nodes['Wheel.R3'].matrix_world.to_translation()
    rig.set(Travel_mm=50.,Lift_R3_mm=4.,Lid_deg=49.,Hatch_deg=62.,Lidar_deg=90.)
    after=rig.nodes['Wheel.R3'].matrix_world.to_translation()
    assert abs(after.x-before.x-.05)<2e-6 and abs(after.z-before.z-.004)<2e-6,(after,before)
    assert abs(rig.nodes['Wheel.R3'].rotation_euler[1]-50/radius)<.00001
    assert abs(rig.nodes['Scanner'].rotation_euler[2]-math.pi/2)<.00001
    assert abs(rig.nodes['Lid'].rotation_euler[1]-math.radians(49))<.00001
    assert abs(rig.nodes['Hatch'].rotation_euler[1]+math.radians(62))<.00001
    for ob,field,index,drv in rig.moving:
        assert drv.driver.is_valid and drv.driver.is_simple_expression,(ob.name,drv.driver.expression)
    rig.set(Travel_mm=0.,Lift_R3_mm=0.,Lid_deg=0.,Hatch_deg=0.,Lidar_deg=0.)
    print('PASS   drivers:',rig.id,tuple(round(q,6) for q in after-before),len(rig.moving),flush=True)
presence(H,S);presence(L,LScene)
if makeExport:
    from pathlib import Path
    import math
    # Rigid hierarchy with the physical centers as local origins. Each object is a single
    # constant mesh. FBX uses Y-up and Blender converts the Z-up world at the root.
    def export(rig,scene,basename,bake=False):
        activate(scene);scene.frame_set(1)
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active=rig.rigroot
        shade=mapped_shader(rig.low,True)
        obs=[]
        for o in rig.collections.all_objects:
            if o.type not in {'EMPTY','MESH'}:raise TypeError(o.name)
            if o.type=='MESH':o.data.materials[0]=shade
            o.hide_set(False);o.select_set(True);obs.append(o)
        bpy.context.view_layer.update()
        assert len(bpy.context.selected_objects)==len(obs)
        opts=dict(filepath=str(out/basename),use_selection=True,use_visible=False,
            use_mesh_modifiers=False,use_triangles=False,use_tspace=True,
            global_scale=1.0,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',
            use_space_transform=True,bake_space_transform=False,axis_forward='-Z',axis_up='Y',
            object_types={'EMPTY','MESH'},mesh_smooth_type='OFF',
            use_custom_props=False,add_leaf_bones=False,bake_anim=bake,
            bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,
            bake_anim_force_startend_keying=True,bake_anim_step=1.0,bake_anim_simplify_factor=0.0,
            path_mode='COPY',embed_textures=True,batch_mode='OFF',colors_type='NONE')
        ok=bpy.ops.export_scene.fbx(**opts)
        print('FBX',basename,ok,len(obs),rig.polys,(out/basename).stat().st_size,flush=True)
        assert 'FINISHED' in ok
    key='all' if args[0]=='fbx' else args[0]
    if key in ('low','all'):
        export(L,LScene,'A122-Low.fbx')
        anim_scene=create_scene('FBX Motion',1440,1656)
        action=Mechanical('CLIP',anim_scene.collection,True)
        action.clone_pose_rig(L);presence(action,anim_scene)
        set_demo(anim_scene,action)
        export(action,anim_scene,'A122-Low-Motion.fbx',True)
    if key in ('high','all'):export(H,S,'A122-High.fbx')

    sys.exit(0)
SceneMap={'high':S,'low':LScene}
Motion=create_scene('04   MOTION   /   10 s',1440,1656)
Demo=Mechanical('TEST',Motion.collection,True)
Demo.clone_pose_rig(L);presence(Demo,Motion);set_demo(Motion,Demo)
SceneMap['demo']=Motion
Motion.camera=cams['hero']
for mark,which in [(1,'hero'),(94,'cargo'),(232,'hero')]:Motion.timeline_markers.new('View '+which,frame=mark).camera=cams[which]
Motion.frame_set(1)
# Collection instances leave the two full editable rigs at exactly the same origin.
C=create_scene('01   HIGH + LOW   /   A-122',2160,1440,False)
C.world=S.world
cv=col('Compare   /   Photo studio',C.collection)
cc=col('Compare   /   A-122',C.collection)
ct=col('Compare   /   Captions',C.collection)
def compare_camera(scene,owner):
    cam=bpy.data.cameras.new('A-122   /   Orthographic comparison')
    ob=bpy.data.objects.new(cam.name,cam);owner.objects.link(ob)
    ob.rotation_euler=Vector((-.786,1,-.274)).to_track_quat('-Z','Y').to_euler()
    rot=ob.rotation_euler.to_matrix()
    target=Vector((-.025,0,.464))
    ob.location=target+rot@Vector((0,0,1.81))
    cam.type='ORTHO';cam.ortho_scale=2.39
    cam.display_size=.16;cam.clip_start=.01;cam.clip_end=90
    scene.camera=ob
    return ob,rot,target
cam,rot,target=compare_camera(C,cv)
delta=rot@Vector((.556,0,0))
for obj in studio.objects:
    if obj.type=='MESH':
        cv.objects.link(obj)
    else:
        copy=obj.copy()
        copy.data=obj.data.copy()
        copy.data.size*=1.24
        copy.data.size_y*=1.16
        copy.data.energy*=1.48
        copy.location.x*=1.18
        copy.location.y*=1.23
        copy.location.z*=1.1
        copy.rotation_euler=(Vector((0,0,.45))-copy.location).to_track_quat('-Z','Y').to_euler()
        cv.objects.link(copy)
def inst(name,parent,src,off):
    o=bpy.data.objects.new(name,None)
    o.instance_type='COLLECTION';o.instance_collection=src
    o.empty_display_size=.075
    parent.objects.link(o);o.location=off
    return o
def flat(name,hx,energy=1.):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=linear(hx)
    nt=m.node_tree;nt.nodes.clear()
    sh=nt.nodes.new('ShaderNodeEmission')
    sh.inputs[0].default_value=linear(hx);sh.inputs[1].default_value=energy
    outnd=nt.nodes.new('ShaderNodeOutputMaterial');outnd.location=(245,5)
    nt.links.new(sh.outputs[0],outnd.inputs['Surface'])
    return m
ink=flat('Compare   /   Ink','1b242e')
accent=flat('Compare   /   Signal','e13022',1.1)
def text3d(owner,name,body,x,y,sz,material):
    c=bpy.data.curves.new(name,'FONT')
    c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=sz
    c.space_character=1.035
    ob=bpy.data.objects.new(name,c);owner.objects.link(ob)
    ob.location=target+rot@Vector((x,y,1.63))
    ob.rotation_euler=cam.rotation_euler;ob.data.materials.append(material)
    ob.hide_select=True
    for k in ['diffuse','glossy','shadow','transmission','volume_scatter']:setattr(ob,'visible_'+k,False)
    return ob
for j,rig in enumerate([H,L]):
    sign=2*j-1
    name='HIGH POLY' if j==0 else 'LOW POLY'
    inst(name,cc,rig.collections,sign*delta)
    text3d(ct,name+'   /   caption',name,sign*.556,-.636,.061,ink)
    text3d(ct,name+'   /   count',f'{rig.polys:,}'.replace(',',' ')+'  QUADS',sign*.556,-.699,.039,ink)
    text3d(ct,name+'   /   marker','—',sign*.556,-.570,.067,accent)
SceneMap['compare']=C
C.render.filepath='//A122-Compare.png'
activate(C)
for o in cv.objects:o.hide_set(True)


def wiremat(short,basehex,linehex):
    m=bpy.data.materials.new('Quad flow   /   '+short)
    m.use_nodes=True;m.diffuse_color=linear(basehex)
    nt=m.node_tree;link=nt.links.new
    def add(typ,x,y,name):
        node=nt.nodes.new(typ);node.label=name;node.location=(x,y);return node
    bs=nt.nodes.get('Principled BSDF');bs.location=(600,50);bs.inputs['Roughness'].default_value=.67
    nt.nodes.get('Material Output').location=(915,55)
    data=add('ShaderNodeAttribute',-800,50,'Four distances to the quad boundary')
    data.attribute_name='A122_QuadDistance'
    ch=add('ShaderNodeSeparateColor',-600,80,'Edges 1–3');link(data.outputs['Color'],ch.inputs[0])
    def minimum(a,b,x,y):
        n=add('ShaderNodeMath',x,y,'Near edge');n.operation='MINIMUM';link(a,n.inputs[0]);link(b,n.inputs[1]);return n.outputs[0]
    a=minimum(ch.outputs[0],ch.outputs[1],-345,142)
    b=minimum(ch.outputs[2],data.outputs['Alpha'],-345,-26)
    mn=minimum(a,b,-142,110)
    line=add('ShaderNodeMath',60,110,'Ink width')
    line.operation='LESS_THAN';link(mn,line.inputs[0]);line.inputs[1].default_value=1.
    mix=add('ShaderNodeMixRGB',327,140,'Clay with visible quad edges')
    link(line.outputs[0],mix.inputs[0]);mix.inputs[1].default_value=linear(basehex);mix.inputs[2].default_value=linear(linehex)
    link(mix.outputs[0],bs.inputs['Base Color'])
    return m
def edge_attribute(m,width):
    if 'A122_QuadDistance' in m.attributes:return
    v=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',v)
    f=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',f)
    p=v.reshape(-1,3)[f].reshape(-1,4,3)
    result=np.zeros((*p.shape[:2],4),'f')
    for j in range(4):
        a=p[:,j];edge=p[:,(j+1)%4]-a
        e=edge/np.maximum(np.linalg.norm(edge,axis=1,keepdims=True),1e-12)
        for k in [(j+2)%4,(j+3)%4]:
            result[:,k,j]=np.linalg.norm(np.cross(e,p[:,k]-a),axis=1)
        size=np.maximum(np.minimum(width,.156*np.maximum(result[:,:,j].max(axis=1),.0000001)),1e-10)
        result[:,:,j]/=size[:,None]
    # The extra corner values affect only the separate wireframe material, never FBX or UVs.
    a=m.attributes.new('A122_QuadDistance','FLOAT_COLOR','CORNER')
    a.data.foreach_set('color',result.ravel())
    m.update()
def wire_scene():
    ws=create_scene('05   QUADS   /   Topology',2400,1600,False)
    ws.world=C.world;ws.cycles.use_denoising=False;ws.cycles.max_bounces=3;ws.cycles.diffuse_bounces=2;ws.cycles.adaptive_threshold=.012
    ws.collection.children.link(cv);ws.collection.children.link(ct)
    ws.camera=cam
    for j,r in enumerate([H,L]):
        w=wiremat(r.id,'d2e0e9' if not j else 'b9dbe5','142338' if not j else '082333')
        group=col('Edges    /    '+r.id,ws.collection)
        offset=mathutils.Matrix.Translation(delta*(2*j-1))
        for ob in r.collections.all_objects:
            if ob.type!='MESH':continue
            edge_attribute(ob.data,.000335 if not j else .000605)
            dup=bpy.data.objects.new('Q_'+ob.name,ob.data)
            group.objects.link(dup)
            dup.matrix_world=offset@r.origins[ob['Mechanism']]
            dup.show_wire=True;dup.show_all_edges=True
            dup.material_slots[0].link='OBJECT';dup.material_slots[0].material=w
    activate(ws)
    for o in cv.objects:o.hide_set(True)
    ws.render.filepath='//A122-Quads.png'
    SceneMap['wire']=ws
    return ws
if not isTest or 'wire' in os.environ.get('SHOTS',''):
    wire=wire_scene()
if not isTest:
    Street=create_scene('06   HDRI   /   Schadowplatz',2048,2560,False)
    Street.cycles.samples=80;Street.cycles.adaptive_threshold=.016
    Street.view_settings.exposure=.32
    Street.collection.children.link(H.collections)
    streetLight=col('Environment    /    Schadowplatz',Street.collection)
    streetCams=col('Cameras    /    Schadowplatz',Street.collection)
    day(Street,streetLight,234,.29)
    reflectors(streetLight)
    stcams=citycams(streetCams)
    Street.camera=stcams['day'];Street.render.filepath='//A122-City-HDRI.png'
    activate(Street)
    for o in list(streetCams.objects)+list(streetLight.objects):o.hide_set(True)
    SceneMap['city']=Street
    # A display-only diffuse map keeps the original triplanar shaders for Cycles.
    preview=bpy.data.images.load(str(folder/'zb/Textures/A122_BaseColor_8K.png'),check_existing=True)
    preview.pack()
    for ma in materials.values():
        nt=ma.node_tree
        q=nt.nodes.new('ShaderNodeTexImage');q.image=preview;q.label='Solid viewport   ·   UV preview'
        q.location=(-980,665)
        for node in nt.nodes:node.select=False
        q.select=True;nt.nodes.active=q
    for im in bpy.data.images:
        if im.source=='FILE' and im.packed_file:
            im.filepath_raw='//Textures/'+Path(im.filepath).name
    note=bpy.data.texts.new('A122   ·   С чего начать')
    note.write((folder/'guide.txt').read_text(encoding='utf-8-sig'))
def frame(scene,camobj,kind):
    activate(scene)
    for screen in bpy.data.screens:
        if screen.name!='Layout':continue
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;ol=sp.overlay
                ol.show_overlays=True
                for flag in ['show_floor','show_axis_x','show_axis_y','show_axis_z','show_ortho_grid','show_text','show_cursor','show_relationship_lines','show_extras','show_object_origins','show_annotation','show_outline_selected']:
                    if hasattr(ol,flag):setattr(ol,flag,False)
                sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='STUDIO'
                sp.shading.studio_light='paint.sl';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
                sp.shading.curvature_ridge_factor=1.15
                sp.shading.studiolight_rotate_z=math.radians(15)
                sp.shading.background_type='WORLD'
                sp.shading.show_object_outline=False
                sp.shading.show_shadows=False
                sp.shading.show_specular_highlight=True
                sp.clip_start=.001;sp.clip_end=160
                sp.region_3d.view_distance=2.25
                sp.region_3d.view_location=target
                sp.region_3d.view_rotation=camobj.rotation_euler.to_quaternion()
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12.
                sp.region_3d.view_camera_offset=(0.,0.)
                sp.camera=camobj
            if a.type=='PROPERTIES':
                try:a.spaces.active.context='OBJECT'
                except:pass
    for sc in SceneMap.values():
        sc.world.color=linear('d1d6dc')[:3]
        if sc.camera:sc.camera.data.passepartout_alpha=.94
    bpy.context.view_layer.update()
frame(C,cam,'compare')
if not args:
    bpy.context.preferences.filepaths.save_version=0
    res=bpy.ops.wm.save_as_mainfile(filepath=str(out/'Rover-A122-PBR.blend'),compress=True)
    assert 'FINISHED' in res
if args==['check']:
    import runpy
    runpy.run_path(str(folder/'verify122.py'),run_name='__main__')
