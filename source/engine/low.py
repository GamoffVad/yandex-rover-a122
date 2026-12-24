from head import *
import forms as F
LO=Path('lod'); (LO/'mesh').mkdir(parents=True,exist_ok=True)
hi=json.load(open('index.json'))
assign={}
def apply(idx,dist,role='Hull',density=1.,label='',mat=None):
    if np.isscalar(idx):idx=[idx]
    key=list(F.store)[-1]
    assert key not in assign,key
    assign[key]=dict(target=list(idx),cage=dist,role=role,density=density,label=label or key[1])
def block(name,ma,c,dims,r,b=.5,ax='Z',k=2,nx=1,ny=1,deform=None):
    w,h,d=dims;z=d/2
    r=min(r,w*.48,h*.48); b=min(r*.87,b,z*.88)
    rows=[fillz(rounded(w-2*t,h-2*t,r-t,k,nx,ny),zz) for t,zz in ((b,-z),(0,-z+b),(0,z-b),(b,z))]
    loft(name,ma,rows,c,ax,deform=deform,patch=(k+nx,k+ny,k//2))
def drum(name,ma,center,r,d,ax,n=12,b=1):
    b=min(r*.42,d*.4,b);h=d/2
    turn(name,ma,center,[(r-b,-h),(r,-h+b),(r,h-b),(r-b,h)],ax,n=n)
def hull():
    group('01 Cargo hull')
    def form(xa,xb,w,ra,rb,zs,k,nx,ny):
        rr=[]
        for z,off,ca,cb in zs:
            a,b=xa+ca,xb-cb
            edge=rounded(b-a,2*(w-off),[max(3.2,rb-off),max(3.2,ra-off),max(3.2,ra-off),max(3.2,rb-off)],k,nx,ny)+[(a+b)/2,0]
            rr.append(fillz(edge,z))
        return rr
    def transition(a,b,w,r,z,k,nx,ny):
        return fillz(rounded(b-a,2*w,r,k,nx,ny)+[(a+b)/2,0],z)
    k=4;nx=8;ny=10
    ext=form(-460,129.6,223,52,5,[(208,39,39,2.8),(212,22,22,1.58),(224,7.3,7.3,.52),(241,.46,.46,.04)]+[(z,0,0,0) for z in (247,288,306,368,438,486,505,523.6)]+[(526.6,3,3,2.8)],k,nx,ny)
    # Concentrate the side loops at the service depression, retaining the inside wall thickness.
    for a in ext:
        ids=np.where(a[:,0]<-459.9)[0]
        if len(ids)==11:
            a[ids,1]=np.array([171,161,142,100,50,0,-50,-100,-142,-161,-171])
        a[:]=shrink_rear(a)
    for a,b,w,r,z in [(-437,114,213,22,526.6),(-421,103,208,26,524),(-421,103,208,26,260),(-411,93,198,16,245),(-405,87,192,10,244)]:
        ext.append(transition(a,b,w,r,z,k,nx,ny))
    loft('Molded housing',WHITE,ext,patch=(k+nx,k+ny,k//2))
    apply([0,10,11],11,density=1.28)
    k,nx,ny=4,6,6
    rows=[inset(525-2*a,416.8-2*a,30.5-a,z,k,nx,ny) for a,z in [(17,243),(0,261),(0,524),(-11.9,528),(-11.9,532),(-9.5,534.1),(8,534.1),(11,531.4),(11,265.4),(14.6,258),(20,256.7)]]
    loft('Thermal liner','Liner red',rows,patch=(k+nx,k+ny,k//2))
    apply([239,240,241,242],6,density=.86)
    group('02 Hatch and lid')
    k,nx,ny=4,9,16
    ext=form(-460,126.6,223.1,52,5.1,[(541.7,3.8,3.8,2.8),(545.5,0,0,0),(574,0,0,0),(595.5,0,0,0),(607,2.25,2.25,.21),(617.4,9.1,9.1,.82),(624.1,19.1,19.1,1.73),(626.5,31,31,2.8)],k,nx,ny)
    base=[transition(a,b,w,r,z,k,nx,ny) for a,b,w,r,z in [(-417,100,195,25,603),(-424,107,202,32,597),(-424,107,202,32,546),(-426,109,204,34,542),(-435,115,209,36,541.5)]]
    loft('Cargo lid',WHITE,base+ext,deform=slot,patch=(k+nx,k+ny,k//2))
    apply([1,2,3,4,5],7,'Lid')
    k,nx,ny=4,7,5
    rr=[inset(531-2*a,404-2*a,32-a,z,k,nx,ny,-158.5) for a,z in [(13,604),(0,593),(0,550),(-11,543.2),(-10,539.8),(3,539),(7,542),(8,581),(12.3,589.4),(18,591.5)]]
    loft('Inner lid','Liner red',rr[::-1],patch=(k+nx,k+ny,k//2))
    apply([243,244,251,252],6,'Lid',1.)
    for s in (-1,1):block('Grip pads','Liner red',(46,149*s,569),(84,91,47),14,9,'-Z')
    apply([245,246],6,'Lid',.86)
    block('Interior lamp','Liner red',(-315,0,580),(130,60,34),24,8,'-Z',k=4,nx=3)
    apply([247,248,249,250],6,'Lid')
    group('03 Lid light guide')
    rr=[]
    for a,z in [(-2,-6.8),(1.2,-6.8),(2.5,-4.95),(2.5,4.95),(1.2,6.8),(-2,6.8)]:
        rr.append(fillz(rounded(584.3+2*a,440.9+2*a,[6+a,49+a,49+a,6+a],k=5,nx=12,ny=7)+[-164.6,0],534.1+z))
    loft('Side lightguide','Light guide',rr,closed=True)
    apply([6,7,8,9],3,density=1.3)
    group('05 Front fairing')
    def hood(v):
        x,y,z=v.T
        v[:,2]-=57*np.clip((x-130)/277,0,1)**2.25*np.clip((z-445)/180,0,1)**1.25
        return v
    k,nx,ny=6,8,7
    rr=form(129,407,223.2,5.2,64,[(208,39,2.7,39),(213,20,1.39,20),(225,7,.48,7),(240,.7,.05,.7)]+[(z,0,0,0) for z in (247,316,422,485,545,595)]+[(607,2.4,.21,2.4),(617,9,.78,9),(624,20,1.74,20),(626,31,2.7,31)],k,nx,ny)
    loft('Front fairing',BLACK,rr,deform=hood,patch=(k+nx,k+ny,k//2))
    apply([12,13,14,15,21,22,23,24],8,density=1.17)
    for s in (-1,1):
        turn('Corner camera',GLASS,(164,0,511),[(14,221),(16,224),(14,227.7),(10,229.9),(5,231.2)],'Y' if s>0 else '-Y',16)
    apply(range(16,21),5,density=1.45)
    group('06 Faceplate')
    k,nx,ny=5,6,4
    rr=[fillz(rounded(w,h,r,k,nx,ny),x) for w,h,r,x in [(341,222,24,394.5),(354,235,30,401.5),(354,235,30,405.6),(349,230,27,410),(339,220,23,415),(333,216,20,417.3)]]
    loft('Sensor glass',GLASS,rr,c=(0,0,423),axis='X',patch=(k+nx,k+ny,k//2))
    apply(range(25,31),7,density=1.24)
    for s in (-1,1):
        k=4;nx=1;ny=4
        rr=[fillz(rounded(w,h,r,k,nx,ny),x) for w,h,r,x in [(40,200,19,415),(42,202,20,418),(35,195,17,423),(24,181,11.6,425.6),(20,177,9.5,427.15)]]
        loft('Daylight strip',GLOW,rr,c=(0,94*s,423),axis='X',patch=(k+nx,k+ny,k//2))
    apply(range(31,35),4,density=1.5)
    for y,z,r in [(137,501,14),(-137,501,14),(0,501,18.7),(0,344,16.5)]:
        turn('Vision ports',GLASS,(417,y,z),[(r*a,r*b) for a,b in [(1.08,-.1),(1.12,.10),(.94,.28),(.78,.34),(.51,.44),(.26,.46)]],'X',16)
    apply(range(35,55),5,density=1.8)

def hatch():
    group('02 Hatch and lid')
    k=6;nx=7;ny=7
    rows=[fillz(rounded(w,h,r,k,nx,ny),z) for w,h,r,z in [(365,313,45,460.7),(377,324,51,462),(372.5,319,49.5,465),(371.5,318,49,468),(363,310,45,470.9)]]
    loft('Rear access panel',WHITE,rows,(0,0,422),'-X',deform=sweep_tail,patch=(k+nx,k+ny,k//2))
    apply([55,56,76,270,271,272],8,'Hatch',1.22)
    block('Rear apron','Warm white',(-456,0,229.5),(236,29,16),13.5,6.8,'-X',k=3,nx=4)
    apply(57,5,density=.8)
    k=5;nx=7;ny=1
    rows=[fillz(rounded(w,h,r,k,nx,ny),x) for w,h,r,x in [(302,86,40,468),(306,90,41,471),(296,78,38,476),(286,70,34,478.5),(269,52,25.5,480),(264,47,23,481.75)]]
    loft('Stoplight','Stop lamp',rows,(0,0,483),'-X',patch=(k+nx,k+ny,k//2))
    apply(range(58,62),5,'Hatch',1.3)
    for y,r,t in [(-83,12,486.2),(83,12,486.2),(0,16.3,489.34091)]:
        turn('Rear parking optics',GLASS,(0,y,483),[(r*1.1,480),(r*1.05,483),(r*.8,485),(r*.46,t)],'-X',14)
    apply(range(62,76),5,'Hatch',1.6)
    group('01 Cargo hull')
    for s in (-1,1):
        for d in (-17,17):block('Lid mounts',HARD,(128.7,s*138+d,611),(10.2,9,28),3,1.9,k=1)
        turn('Lid axle',METAL,(121.5,s*138,624.8),[(4.7,-21.5),(5.35,-20.5),(5.35,-12.5),(3.25,-12.5),(3.25,12.5),(5.35,12.5),(5.35,20.5),(4.7,21.5)],'Y',n=10)
    apply([253],2,density=1.)
    # Attach data to the fork separately from the hinge axle.
    prev=list(F.store)
    assign[prev[-2]]=dict(target=[253],cage=2,role='Hull',density=.9,label='Lid mounts')
    assign[prev[-1]]['target']=[254,255]
    group('02 Hatch and lid')
    for s in (-1,1):
        turn('Lid bush',WHITE,(121.5,s*138,624.8),[(3.52,-11.5),(5.1,-11.5),(5.65,-10.65),(5.65,10.65),(5.1,11.5),(3.52,11.5)],'Y',n=12,closed=True)
        block('Lid hinge leaf',WHITE,(109.65,s*138,622),(16.25,22,6),2.1,1.6,k=1)
    prev=list(F.store)
    assign[prev[-2]]=dict(target=[256],cage=1.5,role='Lid',density=1.,label='Lid bush')
    apply([257],2,'Lid')
    group('01 Cargo hull')
    block('Battery bay',GASKET,(-440,0,398),(296,200,11.6),27,4,'-X',k=4,nx=4,ny=3)
    apply([258,259,264,265],7,density=.8)
    block('Battery module',BLACK,(-447,0,400),(225,145,8.4),14,3.8,'-X',k=3,nx=4,ny=3)
    apply(range(260,264),9,density=.87)
    for s in (-1,1):
        for d in (-21,21):block('Hatch anchor',WHITE,(-462,s*99+d,244.5),(12,9.5,17),3,2.1,k=1)
        turn('Hatch axle',METAL,(-468,s*99,252),[(5.1,-25.5),(6.2,-24.5),(6.2,-16.5),(3.35,-16.5),(3.35,16.5),(6.2,16.5),(6.2,24.5),(5.1,25.5)],'Y',n=10)
    assign[list(F.store)[-2]]=dict(target=[266],cage=2,role='Hull',density=.8,label='Hatch anchor')
    apply([267,268],3,density=.8)
    group('02 Hatch and lid')
    for s in (-1,1):
        turn('Hatch bush',WHITE,(-468,s*99,252),[(3.58,-15),(5.46,-15),(6.2,-14),(6.2,14),(5.46,15),(3.58,15)],'Y',n=12,closed=True)
        block('Hatch bush',WHITE,(-467,s*99,263),(6.5,26,14.6),2.6,1.3,k=1)
    apply(269,2,'Hatch',.9)

def navigation():
    group('07 Navigation')
    def conform(v):
        v[:,2]+=roof(v[:,0]);return v
    block('Flush flange',BLACK,(263,0,-1),(199,250,4.7),42,1.4,'Z',k=4,nx=5,ny=3,deform=conform)
    apply([77,78],4)
    rows=[];k=6;nx=5;ny=7
    for a,b,w,r,t in [(183.6,345,176,57,-.06),(177.2,350,186,61,.005),(180,344,175,55,.136),(188,339,164,50,.46),(197,337,154,44,.73),(205,336,145,42,.962),(207,335,142,42,1.008),(211,332,135,41.5,1.02)]:
        edge=rounded(b-a,w,r,k=k,nx=nx,ny=ny)+[(a+b)/2,0]
        x,y=edge.T
        low=roof(x)
        high=surfaceZ(x,y)-.90
        z=low+t*(high-low)
        rows.append(np.column_stack([x,y,z]))
    loft('Contoured saddle',BLACK,rows,patch=(k+nx,k+ny,k//2))
    apply([79,80],5,density=1.15)
    rows=[]
    for off,t in [(-1.4,0),(0,.018),(0,.28),(0,.60),(0,.88),(-1.16,.962),(-4,.99),(-8.74,1.),(-12,1.)]:
        a=206.3+13.5*t
        b=339.4
        w=144-9*t
        p=rounded(b-a+2*off,w+2*off,42+off,k=k,nx=nx,ny=ny)+[(a+b)/2,0]
        x,y=p.T
        low=surfaceZ(x,y)+.42
        high=pitch_top(x)-(2.95*(y/75)**2)
        z=low+t*(high-low)
        rows.append(np.stack([x,y,z],axis=1))
    loft('Vision housing',BLACK,rows,patch=(k+nx,k+ny,k//2))
    apply([81,104],6,density=1.85)
    block('Front lens',HARD,(338,0,673.6),(46,70,4.2),16.7,.9,'X',k=4,nx=2,ny=4)
    apply(range(82,92),8,density=1.75)
    for s in (-1,1):
        ax='-Y' if s==-1 else 'Y'
        prof=[(41,40),(43,46),(42,55),(36.65,63),(34,75),(34,91.3),(33.2,94),(33.88,96),(33.88,120),(31.2,126.9),(29,128.8),(24,129.3),(12,130.3)]
        turn('Side trunnions',BLACK,(226.5,0,655.35),prof,ax,n=24)
    apply(range(92,104),6,density=1.53)
    group('08 Lidar optics')
    frame=R('Y',9)
    origin=V(277,0,pitch_top(277))
    turn('Lidar seat',GASKET,origin,[(44,-4.6),(45.8,-3.3),(45.8,1.1),(43,2.3),(42,3.7)],frame,n=28)
    apply([105,106],3,density=1.35)
    turn('Rotating scanner','Lidar window',origin,[(40,3.2),(40.75,4.5),(40.5,7.1),(40.5,50),(41.1,52.3),(42.7,54.1),(42.7,61.7),(41.4,63),(39.8,63.4)],frame,n=32)
    apply(range(107,117),4,'Scanner',1.67)
    group('09 Safety mast')
    turn('Antenna mount',BLACK,(36,0,480),[(29,219.5),(31,224),(30,233),(26,239.5),(22,239.5)],'-Y',n=20)
    apply(range(117,121),5,density=1.1)
    turn('Mast and ferrules','Carbon',(36,-235.1,0),[(10,497),(12.3,509),(12.3,533),(7.7,563),(5.5,581),(3.55,589),(3.55,1034),(5.25,1036),(5.25,1074),(3.55,1130)],'Z',n=10)
    apply([121,122,123,124,128],2.65,density=1.3)
    def shape(v):
        v[:,2]-=(v[:,0]-6)*.60
        v[:,2]+=(v[:,2]-1035)*np.clip((v[:,2]-1050)/50,0,1)*((1216.087646-1035)/(v[:,2].max()-1035)-1)
        return v
    block('Beacon paddle','Flag light',(6,-235.1,1130),(61,146,12),12,4.1,'-Y',k=5,nx=2,ny=5,deform=shape)
    apply(range(125,128),4,density=1.4)

def chassis():
    group('10 Underside')
    rr=[];k=5;nx=8;ny=3
    for z,o in [(146,53),(151,31),(161.5,15.5),(179,4),(199,0),(204,-3),(216,-3),(228,0),(246,18)]:
        rr.append(fillz(rounded(806-o*2,360-o*2,[73-o,61-o,61-o,73-o],k,nx,ny)+[-11,0],z))
    loft('Aerodynamic undertray',HARD,rr,patch=(k+nx,k+ny,k//2));apply([129,130],11,density=.61)
    block('Skid guard','Graphite satin',(-36,0,148),(549,281,24),23,8,k=4,nx=7,ny=4)
    apply(range(131,136),7,density=.73)
    for s,side in [(-1,'R'),(1,'L')]:
        ax='-Y' if s<0 else 'Y'
        for j,x in enumerate((-288,0,288)):
            wh=side+str(j+1)
            turn('Motor '+wh,HARD,(x,0,111.4),[(40,143),(48,148),(49.2,162),(49.2,182),(47,199),(41.5,209.5),(20,209.5),(20,234.5)],ax,n=20)
            apply(range(136,143),7,'Lift.'+wh,.68)
        for i,xpos in enumerate([-144,144]):
            def arch(v):
                dz=np.maximum(v[:,2]-124,0)
                reach=144-np.sqrt(np.maximum(115.8**2-dz*dz,1))
                v[:,0]=xpos+(v[:,0]-xpos)*np.minimum(.995,reach/55.5)
                return v
            k=4;nx=2;ny=6
            rr=[fillz(rounded(w,h,r,k,nx,ny),z) for w,h,r,z in [(99,127,45,166),(107,139,51,176),(107,139,51,208),(111,129,53,213),(111,129,53,223),(102,120,50,227)]]
            name='Bogie block '+side+str(i+1)
            loft(name,BLACK,rr,(xpos,0,172),ax,patch=(k+nx,k+ny,k//2),deform=arch)
            apply(range(143,149),11,density=.89)
            for sign in (-1,1):
                frame=R('Y',sign*20)@mat(ax)
                lab=side+str(i*2+(sign+3)//2)
                block('Swing arm '+lab,HARD,(xpos+sign*72,186*s,137.7),(228,68,31),31,9,frame,k=3,nx=4)
                apply(range(149,155),11,'Arm.'+lab,.72)
def wheels_low():
    radial=[(58,-26),(66,-32),(88,-35.8),(99,-33.5),(105,-29),(109,-24),(111,-14),(112.001823,0),(111,14),(109,24),(105,29),(99,33.5),(88,35.8),(66,32),(58,26)]
    hub=[(34,-34.5),(53,-32),(61,-27),(61,28),(58,33),(54,33),(48,31),(46,33),(43.5,36.8),(39,37.5),(24,37.8)]
    for s,side in [(-1,'R'),(1,'L')]:
        ax='-Y' if s<0 else 'Y'
        for j,x in enumerate((-288,0,288)):
            wh=side+str(j+1)
            i=155+(0 if s<0 else 42)+j*14
            group(('11 Tires right' if s<0 else '12 Tires left'))
            turn('Tire '+wh,WHEEL,(x,s*248.6,111.4),radial,ax,n=60,closed=True)
            apply(range(i,i+5),7,'Wheel.'+wh,1.14)
            group('13 Hubs right' if s<0 else '14 Hubs left')
            turn('Hub '+wh,HUB,(x,s*248.6,111.4),hub,ax,n=32)
            apply(range(i+5,i+14),6,'Wheel.'+wh,.96)
def finish_low():
    out=[];bounds=[]
    assert len(F.store)==len(assign)
    for i,(key,data) in enumerate(F.store.items()):
        sec,name,ma=key
        v,f=merged(data)
        bounds.append([v.min(0),v.max(0)])
        filename=f'{i:03d}.npz'
        assert (f>=0).all(),key
        np.savez(LO/'mesh'/filename,v=v,f=f)
        out.append(dict(section=sec,name=name,mat=ma,src=filename,nv=len(v),nf=len(f),**assign[key]))
    (LO/'index.json').write_text(json.dumps(out,indent=2))
    bounds=np.array(bounds)
    print('bounds',bounds[:,0].min(0),bounds[:,1].max(0))
    print('low',len(out),sum(x['nv'] for x in out),sum(x['nf'] for x in out))
    for section in dict.fromkeys(x['section'] for x in out):
        print(section,sum(x['nf'] for x in out if x['section']==section))
    print('omitted',set(range(len(hi)))-{j for x in out for j in x['target']})
if __name__=='__main__':
    hull();hatch();navigation();chassis();wheels_low();finish_low()
