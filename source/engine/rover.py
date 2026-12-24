from head import *

def sensors():
    yoke();scanner()
def flag():
    group('09 Safety mast')
    ax='-Y'
    for name,ma,off,r,d in [('Anchorage',GASKET,1,31,9),('Bayonet',BLACK,7,30,11),('Knob',HARD,13,28,5),('Spring cover',BLACK,15,26,3)]:
        cyl('Mast | '+name,ma,(36,-223-off,480),r,d,ax,min(3,d*.4),64)
    def rod(ma,z1,z2,r,name,b):
        cyl(name,ma,(36,-235.1,(z1+z2)/2),r,z2-z1,'Z',b,n=34,k=2)
    rod('Carbon',537,1131,3.55,'Whip antenna',1.25)
    turn('Mast strain relief',GASKET,(36,-235.1,0),[(10,497),(11,502),(12.3,509),(12.3,533),(11.8,541),(7.7,563),(7.7,576),(5.5,581),(4.5,589)],'Z',n=44)
    for z,r in [(519,12.4),(524,12.4),(533,12.4),(542,11.4),(562,8.15),(570,8),(582,5.6),(587,5.2),(1042,5.5)]:
        rod('Graphite satin',z,z+2,r,'Mast ferrules',.43)
    rod(GASKET,1034,1074,5.25,'Marker base',.86)
    # Rounded translucent red safety flag paddle, with curved lower and upper leading edges
    def shape(v):
        v[:,2]-=(v[:,0]-6)*.60
        return v
    for name,ma,w,h,d,r,y in [('Mast beacon rim','Signal red',61,146,11,12,-235.1),('Mast beacon lens','Beacon',54,139,11.8,10,-235.10),('Mast LED panel','Flag light',45,128,12,8,-235.1)]:
        box(name,ma,(6,y,1130),(w,h,d),r,min(d*.465,4.1),ax,k=11,l=5,nx=5,ny=12,deform=shape)
    rod('Signal red',1042,1082,4.2,'Paddle root',1.3)
def undercarriage():
    group('10 Underside')
    housing('Carbon composite undertray',HARD,-414,392,180,146,246,61,73,53,18,16,14,10,5)
    housing('Undertray waist',GASKET,-419,388,185,201,222,70,72,8,7,50,27,10,3)
    box('Battery skid plate','Graphite satin',(-36,0,148),(549,281,24),23,8,k=10,l=4,nx=12,ny=6)
    for y in range(-95,96,38):
        box('Underbody stiffeners',GASKET,(-39,y,136),(474,14,7),6.6,3,k=5)
    for x in (-274,-103,93,207):
        for s in (-1,1):
            hexbolt((x,122*s,135),'-Z',4,'Titanium','Skid screws')
    for s in (-1,1):
        ax='-Y' if s<0 else 'Y'
        # Three individual motor drives and their articulated arms.
        for x in (-288,0,288):
            cyl('Motor / carrier',HARD,(x,174*s,111.4),48,62,ax,6,n=60,k=4)
            cyl('Motor / dust cover',GASKET,(x,183*s,111.4),42,53,ax,4,n=54)
            cyl('Motor / spindle',METAL,(x,207*s,111.4),21,55,ax,2,n=36)
            for i in range(-2,3):
                cyl('Motor / cooling ribs','Graphite satin',(x,s*(172+5*i),112),50,2.6,ax,.66,n=44,k=2)
            for a in np.arange(6)*2*pi/6:
                hexbolt((x+30*cos(a),s*142,112+30*sin(a)),'Y' if s<0 else '-Y',3.65,'Graphite satin','Axle bolts',n=12)
        for xpos in [-144,144]:
            def arch(v):
                dz=np.maximum(v[:,2]-124,0)
                reach=144-np.sqrt(np.maximum(115.8**2-dz*dz,1))
                v[:,0]=xpos+(v[:,0]-xpos)*np.minimum(.995,reach/55.5)
                return v
            cyl('Bogie pivot' ,BLACK,(xpos,187*s,164),60.7,40,ax,5,n=68)
            cyl('Flexure bush',GASKET,(xpos,205*s,164),53,10,ax,4,n=68)
            box('Bogie link / shroud',HARD,(xpos,190*s,170),(107,139,42),51,8,ax,k=14,l=4)
            box('Bogie link / cover',BLACK,(xpos,218*s,172),(111,129,18),55,5,ax,k=14,l=4,deform=arch)
            box('Bogie lower seam',GASKET,(xpos,226*s,152),(58,2.8,3),1.17,.71,ax,k=4,nx=48)
            cyl('Bogie lower boss',BLACK,(xpos,226*s,151),9,4,ax,1,n=36)
            for sign in (-1,1):
                frame=R('Y',sign*20)@mat(ax)
                box('Bogie / arms',HARD,(xpos+sign*72,186*s,137.7),(228,68,31),31,9,frame,k=10,l=4,nx=5)
                box('Bogie / arm rib','Graphite satin',(xpos+sign*72,204*s,141),(182,20,10),9,4,frame,k=7)
                cyl('Bogie / pivot inset',GASKET,(xpos+sign*100,208*s,128),8.6,2,ax,.68,n=20)
                hexbolt((xpos+sign*100,209*s,128),ax,4.6,'Graphite satin','Swing arm bolt',n=18)


def wheels():
    # Build one local Y-axis drive module. All tread blocks are true rounded geometry.
    group('Tire template')
    section=[(59,-27),(61,-30),(65,-32),(77,-34.2),(87,-35.8),(91,-35.55),
             (94,-34.9),(98,-33.5),(101,-31.6),(104,-28.3),(106,-24.4),
             (107.55,-19.5),(108.55,-12),(108.90,-6),(109,0)]
    profile=section+[(r,-z) for r,z in section[-2::-1]]+[(58,26),(56,21),(56,-21),(58,-26)]
    turn('Radial tire',WHEEL,(0,0,0),profile,'Z',n=188,closed=True)
    for r,t,z in [(62.5,.87,30.4),(66,.4,32.4),(79,.38,34.8),(80.1,.33,34.9),(90.3,.51,35.65),(92.3,.34,35.4),(95.6,.36,34.8)]:
        ring('Mold beads','Sidewall',(0,0,z),r,t,'Z',n=136,m=6)
    count=44
    pitch=2*pi*109/count
    # Return true tread bed radius for this distance from centreline
    zarr=np.array([p[1] for p in section[4:]]);rarr=np.array([p[0] for p in section[4:]])
    def tread(sign,kind,ofs):
        # Structured quad patches on the wrapped blocks; swept chevron across half the width.
        width,depth,rad,nx,ny = ((10.55,13.7,2.1,3,4) if kind==0 else (11.4,16.3,2.2,3,4))
        rows=[]
        for inset,height in ((1.24,-1.12),(.04,-1.12),(0,1.95),(.39,2.7),(1,3.015),(1.38,3.04)):
            rows.append(fillz(rounded(width-2*inset,depth-2*inset,rad-inset,k=2,nx=nx,ny=ny),height))
        coords=np.array(rows)
        nr,nseg=coords.shape[:2]
        v=coords.reshape(-1,3)
        f=bridge(nseg,nr)
        bot,lo=grid(coords[0],nx+2,ny+2,1,len(v),0)
        top,hi=grid(coords[-1],nx+2,ny+2,1,len(v)+len(bot),(nr-1)*nseg)
        v=np.vstack([v,bot,top]);f=np.vstack([f,lo[:,::-1],hi])
        u,y,h=v.T
        w=y*sign
        if kind==0:
            t=7.65+w
            u=u+ofs+3.1+w*.52+np.sin(.41*w)*.43
        else:
            t=24+w
            u=u+ofs+5.9-w*.36-np.maximum(w,0)*.20
        r=np.interp(-abs(t),zarr,rarr)+h
        pose=np.stack([r*np.cos(u/109),r*np.sin(u/109),t*sign],1)
        verts=[];faces=[]
        for i in range(count):
            rot=R('Z',i*360/count)
            verts.append(pose@rot.T)
            faces.append(f+i*len(pose))
        put('Herringbone tread',TREAD,np.concatenate(verts),np.concatenate(faces))
    for sign in (-1,1):
        for kind in (0,1):tread(sign,kind,1.55 if sign<0 else 0)

    # Rolling direction marks, texture ribs in the rubber sidewall.
    for i in range(44):
        a=2*pi*i/44
        if (i%22) in (0,1,2,3,4,5,16,17,18,19,20,21):
            box('Sidewall / molded ticks','Sidewall',(85.2*cos(a),85.2*sin(a),35.6),(4.7,.88,.67),.4,.2,R('Z',math.degrees(a)+19),k=2,l=1,nx=5)
    def tireletters(s,a):
        def arc(v):
            # Curved recessed specification text on the side wall
            p=a-v[:,0]/85
            rad=85.0+v[:,1]
            return np.stack([rad*np.cos(p),rad*np.sin(p),35.34+(rad-85)*.139+v[:,2]],1)
        text('Sidewall / embossed','Sidewall',(0,0,0),s,86,.88,'Z',deform=arc)
    tireletters('ALL WEATHER',pi/2)
    tireletters('R  /  200   65',-pi/2)
    group('Hub template')
    turn('Drive hub barrel',HARD,(0,0,0),[(46,-32),(53,-32),(57,-31),(61,-27),(61,-22),(61,28),(60,31),(58,33),(56,34),(55,34),(53,33),(50,32),(48,32),(47,30),(45,28),(40,28),(34,28)],n=89)
    ring('Rim | inner bevel','Graphite satin',(0,0,32.6),59,1.34,'Z',n=86,m=7)
    ring('Rim | dust seal',GASKET,(0,0,30.2),48.6,2.53,'Z',n=92,m=7)
    turn('Hub | cap','Hub',(0,0,0),[(37,27),(44,27),(45,28),(45.6,31.7),(45.4,34.3),(44.8,35.8),(43.5,36.8),(41.1,37.25),(39,37.5),(30,37.7),(23,37.8),(12,37.8)],n=96)
    ring('Hub | molded lip','Hub',(0,0,34.4),45.2,.35,'Z',n=90,m=6)
    cyl('Hub | bearing','Graphite satin',(0,0,-29),36,11,'Z',1.2,n=70)
    for i in range(6):
        a=2*pi*i/6
        hexbolt((44*cos(a),44*sin(a),-32),'-Z',3.3,'Titanium','Hub nuts',n=12)
    tmp=[]
    for key in list(store):
        if 'template' in key[0]:
            v,f=merged(store.pop(key))
            tmp.append((key,v,f))
    for s in (-1,1):
        ax='-Y' if s<0 else 'Y'
        for i,x in enumerate((-288,0,288)):
            for (templ,nam,ma),v,f in tmp:
                group(('11 Tires right' if s<0 else '12 Tires left') if 'Tire' in templ else ('13 Hubs right' if s<0 else '14 Hubs left'))
                d=mat(ax)@R('Z',(-1,3,-4)[i])
                put(('Rear','Mid','Front')[i]+' | '+nam,ma,v,f,d,(x,s*248.6,111.4))
def construction():
    shell();back();sensors();flag();undercarriage();wheels()
    shell_details();save()
if __name__=='__main__':construction()
