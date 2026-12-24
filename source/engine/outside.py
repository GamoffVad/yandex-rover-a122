from pathlib import Path
import math,bpy,numpy as np,os
from mathutils import Vector
base=Path(__file__).parent
def resource(file,noncolor=False):
    im=bpy.data.images.load(str(base/'lighting'/file),check_existing=True)
    if noncolor:im.colorspace_settings.name='Non-Color'
    if not im.packed_file:im.pack()
    return im
def new(nt,t,x,y,label=''):
    q=nt.nodes.new(t);q.label=label;q.location=x,y
    return q
def environment(nt,wind,out,dome=False):
    link=nt.links.new
    def node(t,x,y,label=''):return new(nt,t,x,y,label)
    tex=node('ShaderNodeTexEnvironment',-360,110,'Poly Haven   /   Schadowplatz   /   4K HDRI')
    tex.image=resource('schadowplatz_4k.exr')
    uv=node('ShaderNodeMapping',-640,130,'Azimuth')
    uv.inputs['Rotation'].default_value[2]=math.radians(wind)
    if dome:
        coord=node('ShaderNodeNewGeometry',-1090,120)
        scale=node('ShaderNodeVectorMath',-874,120,'Horizon   /   1.52 m')
        scale.operation='SUBTRACT';scale.inputs[1].default_value=(0,0,1.52)
        link(coord.outputs['Position'],scale.inputs[0]);link(scale.outputs[0],uv.inputs[0])
    else:
        coord=node('ShaderNodeTexCoord',-880,120)
        link(coord.outputs['Generated'],uv.inputs[0])
    link(uv.outputs[0],tex.inputs[0]);link(tex.outputs[0],out)
    return uv
def hdr_world(world,wind,strength):
    world.use_nodes=True
    nt=world.node_tree
    bg=nt.nodes.get('Background');bg.location=(0,100)
    nt.nodes.get('World Output').location=(280,100)
    bg.inputs['Strength'].default_value=strength
    return environment(nt,wind,bg.inputs[0])
def day(scene,assets,wind=28,strength=.261):
    scene.world=bpy.data.worlds.new('Outdoor    /    Schadowplatz   ·   EXR 4K')
    uv1=hdr_world(scene.world,wind,strength)
    # A finite background for physically correct defocus behind the product.
    shell=bpy.data.meshes.new('Distant buildings')
    n=160
    points=[(15*math.cos(2*math.pi*i/n),15*math.sin(2*math.pi*i/n),z) for z in (-1,18) for i in range(n)]
    shell.from_pydata(points,[],[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)])
    city=bpy.data.objects.new('City    /    distant backplate',shell)
    assets.objects.link(city)
    for k in ['diffuse','glossy','shadow','transmission','volume_scatter']:setattr(city,'visible_'+k,False)
    mat=bpy.data.materials.new('Backdrop   /   natural depth of field');mat.use_nodes=True
    shell.materials.append(mat)
    nt=mat.node_tree;nt.nodes.clear()
    sh=new(nt,'ShaderNodeEmission',0,118,'Outdoor plate');sh.inputs['Strength'].default_value=strength*1.22
    out=new(nt,'ShaderNodeOutputMaterial',235,130)
    nt.links.new(sh.outputs[0],out.inputs[0])
    uv2=environment(nt,wind,sh.inputs[0],True)
    # Tiled concrete including normal, relief and roughness scans.
    floor=bpy.data.meshes.new('Outdoor    /    pavement')
    floor.from_pydata([(-24,-24,0),(24,-24,0),(24,24,0),(-24,24,0)],[],[(0,1,2,3)])
    floor.update()
    lay=floor.uv_layers.new(name='Paving / meters')
    size=float(os.environ.get('PAVING','2.1'))
    a=math.radians(8.5);co=math.cos(a);si=math.sin(a)
    for loop in floor.loops:
        x,y,z=floor.vertices[loop.vertex_index].co
        lay.data[loop.index].uv=((co*x-si*y+.285)/size,(si*x+co*y-.405)/size)
    road=bpy.data.objects.new('Concrete paving    /    real scale',floor)
    assets.objects.link(road)
    mm=bpy.data.materials.new('Concrete   /   Poly Haven   ·   scanned 2K');mm.use_nodes=True
    floor.materials.append(mm)
    nt=mm.node_tree;link=nt.links.new
    bs=nt.nodes.get('Principled BSDF');bs.location=(565,100)
    nt.nodes.get('Material Output').location=(910,110)
    coord=new(nt,'ShaderNodeTexCoord',-800,135,'Meters')
    images={}
    for i,k in enumerate(['diff','rough','nor_gl','disp']):
        m=new(nt,'ShaderNodeTexImage',-550,490-i*299,'2K   /   '+k)
        m.image=resource('concrete_pavement_'+k+'_2k.jpg',i>0)
        link(coord.outputs['UV'],m.inputs[0])
        images[k]=m.outputs[0]
    col=new(nt,'ShaderNodeMixRGB',20,368,'Neutral concrete')
    col.blend_type='MULTIPLY';col.inputs[0].default_value=1.
    col.inputs[2].default_value=(.94,.97,.99,1.)
    link(images['diff'],col.inputs[1]);link(col.outputs[0],bs.inputs['Base Color'])
    link(images['rough'],bs.inputs['Roughness'])
    nm=new(nt,'ShaderNodeNormalMap',-180,-95,'Masonry normals')
    nm.inputs['Strength'].default_value=.85
    link(images['nor_gl'],nm.inputs['Color'])
    bump=new(nt,'ShaderNodeBump',180,-118,'Fine relief')
    bump.inputs['Distance'].default_value=.005
    bump.inputs['Strength'].default_value=.47
    link(images['disp'],bump.inputs['Height']);link(nm.outputs[0],bump.inputs['Normal'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])
    return uv1,uv2
def outdoor_camera(label,at,dir,length,focal,viewcollection,ap=6.3,shift=0):
    data=bpy.data.cameras.new(label);ob=bpy.data.objects.new(label,data)
    viewcollection.objects.link(ob)
    ob.location=Vector(at)+Vector(dir).normalized()*length
    ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
    data.lens=focal;data.clip_start=.01;data.clip_end=160
    data.display_size=.16
    data.dof.use_dof=True;data.dof.aperture_fstop=ap
    data.dof.aperture_blades=9;data.dof.focus_distance=length+shift
    return ob
def citycams(views):
    return {'day':outdoor_camera('01   /   At the plaza',(-.015,.00,.55),(.81,-1,.121),2.96,70,views,5.2,-.234),
            'street':outdoor_camera('02   /   Sidewalk',(-.034,.0,.455),(.53,-1,.116),3.476,67,views,6.8,-.19),
            'ground':outdoor_camera('03   /   Kerbside',(-.018,.0,.37),(.97,-1,-.005),2.82,73,views,6.8,-.22),
            'noselight':outdoor_camera('04   /   Optics',(.123,-.033,.463),(.96,-1,.208),1.826,78,views,8,-.18)}


def reflectors(assets):
    def area(name,xyz,target,power,width,height,color,ds=.74,ss=1):
        a=bpy.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=width;a.size_y=height
        a.energy=power;a.color=color
        a.diffuse_factor=ds;a.specular_factor=ss
        ob=bpy.data.objects.new(name,a);assets.objects.link(ob)
        ob.location=xyz;ob.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        return ob
    area('Sky bounce   /   front', (2.31,-.42,1.51),(.11,0,.4),56,1.4,2.4,(.88,.935,1.),.67)
    area('Shop window   /   edge',(.45,1.65,1.01),(.12,0,.54),33,.49,2.12,(1.,.915,.8),.54)
    area('Pavement   /   fill',(-.41,-2.61,1.08),(.01,-.14,.36),37,2.35,1.8,(.93,.978,1.),.57)
