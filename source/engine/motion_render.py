"""Render the existing 10-second test action using the studio cameras in 04 MOTION."""
from pathlib import Path
import math,sys,os,time
import bpy
if not bpy.app.background:
    raise RuntimeError("Run as a separate background job")
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
frames=[]
for part in args[1].split(','):
    ab=part.split('-')
    frames.extend(range(int(ab[0]),int(ab[-1])+1))
sc=next(s for s in bpy.data.scenes if s.name.startswith("04"))
bpy.context.window.scene=sc
sc.render.engine='BLENDER_EEVEE_NEXT'
sc.render.resolution_percentage=100
sc.render.resolution_x=960
sc.render.resolution_y=1080
sc.eevee.taa_render_samples=int(args[2])
sc.render.use_persistent_data=True
sc.render.threads_mode='FIXED'
sc.render.threads=4
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=22
sc.render.use_stamp=False
# The print-quality scene uses path tracing. For the real-time preview, use a smooth
# contact term on the studio floor. The six weights follow the evaluated suspension.
from mathutils import Vector
floor=next(o for o in sc.objects if o.name=='Studio ground')
nt=floor.active_material.node_tree
link=nt.links.new
def create(kind):
    return nt.nodes.new(kind)
def attach(a,b):
    if isinstance(a,(float,int,tuple)):b.default_value=a
    else:link(a,b)
def scalar(kind,a,b):
    m=create('ShaderNodeMath');m.operation=kind
    attach(a,m.inputs[0]);attach(b,m.inputs[1]);return m.outputs[0]
def vecop(kind,a,b):
    m=create('ShaderNodeVectorMath');m.operation=kind
    attach(a,m.inputs[0]);attach(b,m.inputs[1]);return m.outputs[1 if kind=='DOT_PRODUCT' else 0]
pos=create('ShaderNodeNewGeometry').outputs['Position']
def gaussian(cx,cy,dx,dy):
    rel=vecop('SUBTRACT',pos,(cx,cy,0))
    u=vecop('MULTIPLY',rel,(1./dx,1./dy,2.4))
    return scalar('POWER',math.e,scalar('MULTIPLY',-1.,vecop('DOT_PRODUCT',u,u)))
def wash(center,amount,shadow):
    return scalar('MULTIPLY',center,scalar('SUBTRACT',1.,scalar('MULTIPLY',amount,shadow)))
fac=wash(1.,.64,gaussian(-.022,0.,.498,.307))
fac=wash(fac,.55,gaussian(-.018,0.,.358,.202))
susp=[]
for i,x in enumerate((-.27653302,0.,.27653302)):
    for side,cy in [('R',-.23870177),('L',.23870177)]:
        fac=wash(fac,.52,gaussian(x,cy,.135,.093))
        tight=create('ShaderNodeValue');tight.outputs[0].default_value=.94
        susp.append((side+str(i+1),tight))
        fac=wash(fac,tight.outputs[0],gaussian(x,cy,.058,.033))
bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
mult=create('ShaderNodeMixRGB')
mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1.
mult.inputs[1].default_value=(.51,.53,.58,1.)
link(fac,mult.inputs[2])
bs.inputs['Specular IOR Level'].default_value=.1;link(mult.outputs[0],bs.inputs['Base Color'])
sc.view_settings.exposure=-.08
for object in sc.objects:
    if object.type=='LIGHT':
        object.data.use_shadow=True
        if hasattr(object.data,'use_shadow_jitter'):object.data.use_shadow_jitter=False
cam1=next(o for o in sc.objects if o.type=='CAMERA' and 'Driveline' in o.name)
cam2=next(o for o in sc.objects if o.type=='CAMERA' and 'LiDAR' in o.name)
def reposition(cam,focus,dir,length,lens):
    target=Vector(focus)
    cam.location=target+Vector(dir).normalized()*length
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
reposition(cam1,(.026,-.166,.177),(.63,-1,.216),1.93,79)
reposition(cam2,(.25,-.006,.67),(1,-1.02,.643),.965,87)
for at,cam in [(27,cam1),(65,cam2)]:
    sc.timeline_markers.new('Details '+str(at),frame=at).camera=cam
controller=next(o for o in sc.objects if o.name=='TEST_CTRL_A122')
def lighting():
    for k,node in susp:
        level=float(controller['Lift_'+k+'_mm'])
        node.outputs[0].default_value=.94-.57*min(1.,max(0.,level/8.))


for f in frames:
    assert 1<=f<=240
    dst=out/('%04d.png'%f)
    if dst.exists():
        if not (out/('%04d.json'%f)).is_file():raise ValueError("Frame exists without a measurement file")
        with dst.open("rb") as stream:
            stream.seek(-8,2)
            if stream.read(4)!=b"IEND":raise ValueError("Interrupted PNG render")
        continue
    sc.frame_set(f)
    lighting()
    bpy.context.view_layer.update()
    sc.render.filepath=str(dst)
    import json
    obs=bpy.context.evaluated_depsgraph_get()
    props={key:float(controller.evaluated_get(obs)[key]) for key in controller.keys() if key.endswith(('_mm','_deg'))}
    props['camera']=sc.camera.name
    props['frame']=f
    for side in ['R','L']:
        for j in [1,2,3]:
            code=side+str(j)
            hub=bpy.data.objects['TEST_Wheel.'+code].evaluated_get(obs)
            props['Angle_'+code]=math.degrees(float(hub.rotation_euler[1]))
    (out/('%04d.json'%f)).write_text(json.dumps(props,indent=2))
    stamp=time.time()
    bpy.ops.render.render(write_still=True,scene=sc.name)
    print('FRAME',f,sc.camera.name,'seconds',round(time.time()-stamp,3),flush=True)
