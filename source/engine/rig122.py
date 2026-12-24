from pathlib import Path
import math,sys,os,json,bpy,numpy as np
from mathutils import Vector, Matrix
folder=Path(__file__).parent
dim=json.load(open(folder/'units.json'))
mm=dim['mm_per_unit']
s=mm*.001
base=dim['bounds'][0][2]
radius=(111.4-base)*mm
def loc(x,y,z):
    return Vector((x*s,y*s,(z-base)*s))
def col(name,owner):
    c=bpy.data.collections.new(name);owner.children.link(c);return c
def simple_driver(ob,field,index,panel,links,expr):
    f=ob.driver_add(field,index);d=f.driver;d.type='SCRIPTED'
    for k,p in links.items():
        v=d.variables.new();v.name=k;v.type='SINGLE_PROP'
        v.targets[0].id=panel;v.targets[0].data_path='["'+p+'"]'
    d.expression=expr
    return f
class Mechanical:
    def __init__(self,id,owner,isLow=False):
        self.id=id
        self.low=isLow
        self.nodes={}
        self.groups={}
        self.moving=[]
        self.collections=col(id+'    /    A-122    '+('LOW' if isLow else 'HIGH'),owner)
        self.controls=col(id+'  00     Animation controls',self.collections)
        self.rigroot=self.empty('CTRL_A122',Vector((0,0,0)),None,.158)
        self.rigroot.empty_display_type='CIRCLE'
        self.rigroot.show_name=True
        self.rigroot.show_in_front=True
        self.rigroot.color=(.98,.20,.045,1.)
        self.rigroot['Model']='A-122   /   '+('LOW' if isLow else 'HIGH')
        self.rigroot['Wheel radius (mm)']=round(radius,6)
        self.rigroot['Axle pitch (mm)']=round(288*mm,6)
        def prop(k,description,vmin,vmax,lo=None,hi=None):
            p=self.rigroot;p[k]=0.0
            p.id_properties_ui(k).update(description=description,min=vmin,max=vmax,soft_min=vmin if lo==None else lo,soft_max=vmax if hi==None else hi,precision=2,default=0.)
            p.property_overridable_library_set('["'+k+'"]', True)
        prop('Lid_deg','Верхняя крышка, угол от закрытого положения',0.,90.)
        prop('Hatch_deg','Задний люк, наружу и вниз',0.,90.)
        prop('Lidar_deg','Поворот сканера вокруг локальной оси Z с наклоном 9°',-360000.,360000.,0.,720.)
        prop('Travel_mm','Пробег вдоль локальной X. Вращение колёс связано с перемещением',-50000000.,50000000.,-1200.,1200.)
        prop('Roll_mm','Вращение колёс на месте. Для движения вдоль кривой задайте длину пути',-50000000.,50000000.,-1000.,1000.)
        prop('Body_mm','Высота кузова над исходной отметкой. Для хода отбоя приподнимите весь ровер',-32.,250.,0.,24.)
        self.body=self.empty('Hull',Vector((0,0,0)),self.rigroot,.061)
        self.drive(self.body,0,{'v':'Travel_mm'},'v * 0.001',field='location')
        self.drive(self.body,2,{'v':'Body_mm'},'v * 0.001',field='location')
        lid=self.empty('Lid',loc(121.5,0,624.8),self.body,.044)
        hatch=self.empty('Hatch',loc(-468,0,252),self.body,.044)
        self.drive(lid,1,{'v':'Lid_deg'},'min(max(v,0),90) * 0.017453292519943295')
        self.drive(hatch,1,{'v':'Hatch_deg'},'-min(max(v,0),90) * 0.017453292519943295')
        carrier=self.empty('Lidar_Axis_09deg',loc(277,0,738.15838444),self.body,.06)
        carrier.rotation_euler[1]=math.radians(9.)
        scanner=self.empty('Scanner',Vector((0,0,0)),carrier,.052)
        self.drive(scanner,2,{'v':'Lidar_deg'},'v * 0.017453292519943295')
        for side,sign in [('R',-1),('L',1)]:
            for j,x in enumerate((-288,0,288)):
                k=side+str(j+1)
                prop('Lift_'+k+'_mm','Ход подвески. Положительное значение поднимает ступицу относительно корпуса',-16.,8.)
                prop('Trim_'+k+'_deg','Добавочное вращение конкретного колеса, например в повороте',-360000.,360000.,-180.,180.)
                motor=self.empty('Lift.'+k,loc(x,248.6*sign,111.4),self.body,.051)
                wheel=self.empty('Wheel.'+k,Vector((0,0,0)),motor,.102)
                self.drive(motor,2,{'v':'Lift_'+k+'_mm'},'%.12f+min(max(v,-16),8)*0.001'%(radius*.001),field='location')
                self.drive(wheel,1,{'q':'Roll_mm','a':'Travel_mm','b':'Trim_'+k+'_deg'},'(a + q) / %.10f + b * 0.017453292519943295'%radius)
            for j,(pivot,sgn,dest) in enumerate([(-144,-1,1),(-144,1,2),(144,-1,2),(144,1,3)]):
                arm=self.empty('Arm.'+side+str(j+1),loc(pivot,193*sign,164),self.body,.052)
                self.drive(arm,1,{'v':'Lift_'+side+str(dest)+'_mm'},'%d * (atan2(%.10f - min(max(v,-16),8),%.10f) - %.14f)'%(sgn,52.6*mm,144*mm,math.atan2(52.6,144)))
        self.polys=0;self.verts=0
        self.origins={}
        for name,obj in self.nodes.items():
            local=Matrix.Translation(obj.location)@obj.rotation_euler.to_matrix().to_4x4()
            self.origins[name]=(self.origins[obj.parent['Joint']]@local if obj.parent else local)
    def empty(self,k,position,parent,r):
        ob=bpy.data.objects.new(self.id+'_'+k,None)
        self.controls.objects.link(ob)
        ob.parent=parent
        ob.location=position
        ob['Joint']=k
        ob.empty_display_size=r
        ob.empty_display_type='PLAIN_AXES'
        ob.hide_render=True
        self.nodes[k]=ob
        return ob
    def drive(self,ob,index,refs,expr,field='rotation_euler'):
        self.moving.append((ob,field,index,simple_driver(ob,field,index,self.rigroot,refs,expr)))
    def attach(self,me,k,section,name,ma):
        if section not in self.groups:self.groups[section]=col(self.id+'  '+section,self.collections)
        ob=bpy.data.objects.new(self.id+'_'+name,me)
        self.groups[section].objects.link(ob)
        ob.parent=self.nodes[k]
        ob['Mechanism']=k;ob['Finish']=ma
        self.polys+=len(me.polygons);self.verts+=len(me.vertices)
        return ob
    def build(self,mats,uv=True):
        source=folder/'lod' if self.low else folder
        mlist=json.load(open(source/'index.json'))
        U=np.load((folder/('lod' if self.low else 'zb'))/'uv.npy',mmap_mode='r')
        total=0
        for i,q in enumerate(mlist):
            raw=np.load(source/'mesh'/q['src']);v=raw['v'];f=raw['f']
            if self.low:roles=[(q['role'],None)]
            else: roles=classify(i,q,v,f)
            layout=U[total:total+len(f)]
            total+=len(f)
            for role,ix in roles:
                if ix is not None:
                    active,tmp=np.unique(f[ix].ravel(),return_inverse=True)
                    vf=v[active].astype('d')
                    ff=tmp.reshape(-1,4).astype('i');uvs=layout[ix]
                else:
                    vf=v.astype('d')
                    ff=f;uvs=layout
                vf[:,2]-=base;vf*=s
                inv=np.array(self.origins[role].inverted(),dtype='d')
                vf=vf@inv[:3,:3].T+inv[:3,3]
                label=('%03d '%i)+q['name'].replace(' | ',' - ').replace(' / ',' - ')+(' '+role if ix is not None else '')
                m=bpy.data.meshes.new(self.id+'_'+label)
                m.vertices.add(len(vf));m.vertices.foreach_set('co',vf.astype('f').ravel())
                m.loops.add(4*len(ff));m.loops.foreach_set('vertex_index',ff.ravel())
                m.polygons.add(len(ff));m.polygons.foreach_set('loop_start',np.arange(0,4*len(ff),4,dtype=np.int32))
                m.polygons.foreach_set('use_smooth',np.ones(len(ff),bool))
                m.update(calc_edges=True)
                if uv or self.low:
                    layer=m.uv_layers.new(name='A122_4K' if self.low else 'A122_8K',do_init=False)
                    layer.uv.foreach_set("vector",uvs.ravel())
                m.materials.append(mats if self.low else mats[q['mat']])
                ob=self.attach(m,role,q['section'],label,q['mat'])
                ob['Part_id']=i
        assert total==self.polys==len(U)
        assert self.verts==sum(q['nv'] for q in mlist)
        print('RIG',self.id,self.polys,self.verts,len(self.nodes),len(self.moving),flush=True)
        return self
    def set(self,**params):
        for k,v in params.items():
            if k not in self.rigroot:raise KeyError(k)
            self.rigroot[k]=float(v)
        self.rigroot.update_tag()
        bpy.context.view_layer.update()
    def clone_pose_rig(self,src):
        for ob in src.collections.all_objects:
            if ob.type=='MESH':
                q=self.attach(ob.data,ob['Mechanism'],ob.users_collection[0].name[len(src.id)+2:],ob.name[len(src.id)+1:],ob['Finish'])
                q['Part_id']=ob['Part_id']
def classify(i,q,v,f):
    if i in (1,2,3,4,5,256,257) or 243<=i<=252:return [('Lid',None)]
    if (55<=i<=76 and i!=57) or i>=269:return [('Hatch',None)]
    if 107<=i<=116:return [('Scanner',None)]
    if 155<=i<=238:
        side='R' if i<197 else 'L'
        j=((i-155)%42)//14+1
        assert q['name'].startswith(['Rear','Mid','Front'][j-1])
        assert (v[:,1].mean()<0)==(side=='R')
        return [('Wheel.'+side+str(j),None)]
    if 136<=i<=142 or 149<=i<=154:
        v0=f.ravel();v1=np.roll(f,-1,1).ravel()
        p=np.arange(len(v))
        while True:
            a=p[v0];b=p[v1]
            if (a==b).all():break
            np.minimum.at(p,np.maximum(a,b),np.minimum(a,b))
            p=p[p]
        count=np.bincount(p)
        centroids=np.column_stack([np.bincount(p,weights=v[:,k])/np.maximum(1,count) for k in range(2)])
        x,y=centroids[p[f[:,0]]].T
        if i<=142:
            key=np.rint(x/288).astype(int)+1
            g='Lift.';n=3
        else:
            key=np.argmin(abs(x[:,None]-np.array([[-216,-72,72,216]])),axis=1)
            g='Arm.';n=4
        ans=[]
        for side,sign in [('R',-1),('L',1)]:
            for j in range(n):
                ids=np.nonzero((sign*y>0)&(key==j))[0]
                assert ids.size,(i,g,j,side)
                ans.append((g+side+str(j+1),ids))
        return ans
    return [('Hull',None)]


def mapped_shader(isLow=True,export=False):
    atlas=folder/('lod' if isLow else 'zb')/'Textures'
    size='4K' if isLow else '8K'
    m=bpy.data.materials.new(('A122_LOW_' if isLow else 'A122_HIGH_')+size+('_FBX' if export else '_PBR'))
    m.use_nodes=True;m.diffuse_color=(.4,.42,.45,1.)
    nt=m.node_tree;link=nt.links.new
    def node(t,x,y,label):
        n=nt.nodes.new(t);n.location=(x,y);n.label=label
        return n
    bs=nt.nodes.get('Principled BSDF');bs.location=(530,155)
    nt.nodes.get('Material Output').location=(870,130)
    def image(k,h,dataset):
        path=atlas/(('A122_Low_' if isLow else 'A122_')+k+'_'+size+'.png')
        im=bpy.data.images.load(str(path),check_existing=True)
        im.colorspace_settings.name=dataset
        if not export and not im.packed_file:im.pack()
        t=node('ShaderNodeTexImage',-840,h,k+'   /   '+size)
        t.image=im
        return t
    base=image('BaseColor',502,'sRGB')
    orm=image('ORM',204,'Non-Color')
    normal=image('NormalGL' if isLow else 'Height',-105,'Non-Color')
    glow=image('Emission',-409,'sRGB')
    link(glow.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=5.7
    if not export:
        ch=node('ShaderNodeSeparateColor',-441,158,'R · AO       G · Roughness       B · Metallic')
        link(orm.outputs[0],ch.inputs[0])
        occ=node('ShaderNodeMixRGB',20,368,'Contact shading')
        occ.blend_type='MULTIPLY';occ.inputs[0].default_value=.21
        link(base.outputs[0],occ.inputs[1]);link(ch.outputs[0],occ.inputs[2])
        link(occ.outputs[0],bs.inputs['Base Color'])
        link(ch.outputs[1],bs.inputs['Roughness']);link(ch.outputs[2],bs.inputs['Metallic'])
        bs.inputs['Coat Weight'].default_value=.091
        bs.inputs['Coat Roughness'].default_value=.215
        bs.inputs['Specular IOR Level'].default_value=.35
    else:
        link(base.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.38
    if isLow:
        nm=node('ShaderNodeNormalMap',15,-100,'MikkTSpace   /   Y+')
        nm.inputs['Strength'].default_value=1.
        link(normal.outputs[0],nm.inputs['Color']);link(nm.outputs[0],bs.inputs['Normal'])
    else:
        nm=node('ShaderNodeBump',15,-100,'Micro-relief')
        nm.inputs['Strength'].default_value=.4;nm.inputs['Distance'].default_value=.00012
        link(normal.outputs[0],nm.inputs['Height']);link(nm.outputs[0],bs.inputs['Normal'])
    for n in nt.nodes:n.select=False
    base.select=True;nt.nodes.active=base
    return m
def set_demo(scene,rig):
    def keys(k,points):
        for f,v in points:
            rig.rigroot[k]=float(v)
            rig.rigroot.keyframe_insert('["'+k+'"]',frame=f,group='A-122   /   Controls')
    scene.render.fps=24;scene.frame_start=1;scene.frame_end=240
    for f,t in [(1,'Roll'),(52,'Suspension'),(100,'Lid'),(132,'Rear hatch'),(168,'Open'),(198,'Close'),(240,'Neutral')]:
        scene.timeline_markers.new(t,frame=f)
    keys('Roll_mm',[(1,0),(95,2*math.pi*radius),(240,2*math.pi*radius)])
    keys('Lidar_deg',[(1,0),(95,720),(166,1080),(240,1440)])
    for side in ['L','R']:
        for j in range(3):
            off=9*(2-j)+(3 if side=='L' else 0)
            keys('Lift_'+side+str(1+j)+'_mm',[(1,0),(25+off,0),(38+off,7.8),(52+off,0),(240,0)])
    keys('Lid_deg',[(1,0),(94,0),(132,89),(194,89),(232,0),(240,0)])
    keys('Hatch_deg',[(1,0),(132,0),(160,86),(181,86),(210,0),(240,0)])
    rig.rigroot.animation_data.action.name='A-122    /    10s    ·    Mechanical check'
    scene.frame_set(1)
