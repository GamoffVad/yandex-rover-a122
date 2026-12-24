from forms import *
WHITE='Porcelain ABS'
BLACK='Basalt ABS'
GASKET='EPDM'
HARD='Powder coat'
GLASS='Obsidian glass'
DARK='Shadow'
METAL='Titanium'
RGB='Signal red'
GLOW='Running light'
WHEEL='Tire'
TREAD='Tread'
HUB='Hub'
OPTIC='Blue optics'

def housing(name,ma,xmin,xmax,half,low,high,rleft,rright,under,over,nlong,ntrans,k,nheight,shape=None,flat_caps=4):
    rows=[]
    def lay(z,f,shrink=1):
        a=xmin+f*min(1,rleft/max(under,over)); b=xmax-f*min(1,rright/max(under,over))
        if xmax in (129.6,126.6):b=xmax-min(1,2.8/(under if z<high-over else over))*f
        if xmin==129:a=xmin+2.7*f/(under if z<high-over else over)
        w=half-f
        cur=rounded(b-a,2*w,[max(3.25,rright-f),max(3.25,rleft-f),max(3.25,rleft-f),max(3.25,rright-f)],k,nlong,ntrans)
        cur*=shrink
        cur[:,0]+=(a+b)/2
        rows.append(fillz(cur,z))
    for scale in [.985]:lay(low,under,scale)
    for t in np.linspace(-pi/2,0,min(14,max(4,int(under*.38)))):lay(low+under+under*sin(t),under*(1-cos(t)))
    for z in np.linspace(low+under,high-over,nheight+1)[1:-1]:lay(z,0)
    for t in np.linspace(0,pi/2,min(14,max(4,int(over*.38)))):lay(high-over+over*sin(t),over*(1-cos(t)))
    for scale in [.985]:lay(high,over,scale)
    if name.startswith('Cargo tub'):liprows(rows,'base',k,nlong,ntrans)
    if name=='Upper clamshell':liprows(rows,'cap',k,nlong,ntrans)
    loft(name,ma,rows,deform=shape,patch=(k+nlong,k+ntrans,k//2))
def slot(v):
    x,y,z=v.T
    height=192.1+np.sqrt(np.maximum(31**2-np.clip(z-595.5,0,31)**2,0))
    gap=np.clip((61-abs(abs(y)*192.1/height-128))/34,0,1)*np.clip((z-576)/28,0,1)
    v[:,0]-=np.clip((x-75)/52,0,1)*13.8*gap*gap*(3-2*gap)
    return v
def shell():
    group('01 Cargo hull')
    def pocket(v):
        x,y,z=v.T
        qx=np.abs(x+145)-201;qz=np.abs(z-263)-3.4
        sd=np.minimum(np.maximum(qx,qz),0)+np.hypot(np.maximum(qx,0),np.maximum(qz,0))-18.4
        m=np.clip((6-sd)/16,0,1)
        v[:,1]-=np.sign(y)*np.clip((abs(y)-196)/24,0,1)*m*m*(3-2*m)*6.8
        return shrink_rear(v)
    housing('Cargo tub / reinforced side mold',WHITE,-460,129.6,223,208,526.6,52,5,39,3,200,94,18,106,pocket,8)
    group('02 Hatch and lid')
    housing('Upper clamshell',WHITE,-460,126.6,223.1,541.7,626.5,52,5.1,3.8,31,104,72,16,13,shape=slot,flat_caps=46)
    box('Top latch border','Porcelain shadow',(-396,0,626.35),(27,40,1.3),7,.43,k=8)
    box('Lock button','Warm white',(-396,0,627.05),(24.8,37.6,1.2),6,.55,k=8)
    trim('Touch indent','Porcelain shadow',(-396,0,627.7),(12,23),5,.72)
    cyl('Status dot','Track',(-394,0,627.81),2.7,.34,n=28)
    group('03 Lid light guide')
    def band(name,ma,expand,dz):
        profile=[(-4.2,-dz+.3),(-3.85,-dz),(-.86,-dz),(-.28,-dz+.21),(0,-dz+.76),(0,dz-.76),(-.28,dz-.21),(-.86,dz),(-3.85,dz),(-4.2,dz-.3)]
        layers=[]
        for u,h in profile:
            x=u+expand
            layers.append(fillz(rounded(584.3+2*x,440.9+2*x,[6+x,49+x,49+x,6+x],k=12,nx=127,ny=98)+[-164.6,0],534.1+h))
        loft(name,ma,layers,closed=True)
    band('Seal band',GASKET,.95,7.05)
    band('Diffuser bezel','Clear seam',2,6.35)
    band('Opal lightguide','Light guide',2.4,4.95)
    for s in (-1,1):
        for x in np.linspace(-402,119,63):
            box('Emitters / side','LED dots',(x,s*222.91,534),(3.3,5.9,.45),.9,.16,ax='Y',k=2,l=1,nx=1,ny=2)
    group('04 Livery')
    for s in [-1,1]:logo((-132,s*223.10,411),'Y' if s>0 else '-Y')
    group('05 Front fairing')
    def hood(v):
        x,y,z=v.T
        frac=np.clip((x-130)/277,0,1); high=np.clip((z-445)/180,0,1)
        v[:,2]-=57*frac**2.25*high**1.25
        return v
    housing('Front cowling',BLACK,129,407,223.2,208,626,5.2,64,39,31,64,64,18,72,hood,30)
    box('Body interface seam',GASKET,(131.25,0,418),(443.8,414.5,7.3),34,1.35,'X',k=14,l=3,nx=43,ny=48,nz=2)
    for s in (-1,1):
        ax='-Y' if s<0 else 'Y'
        def shape(v):
            x,y,z=v.T
            v[:,0]+=(z-428.5)*.331*np.clip((x-112)/94,0,1)+18.75
            return v
        box('Service panel / seal',GASKET,(159,s*222.85,485),(94,113,1.6),17,.69,'-Y',k=8,nx=12,ny=18,deform=shape)
        box('Service panel / camera',HARD,(159,s*223.7,485),(90,109,1.5),15,.65,'-Y',k=8,nx=12,ny=18,deform=shape)
        cyl('Corner optic bezel',GASKET,(164,s*225,511),15.8,5.8,ax,1.3,n=48)
        cyl('Corner optic lens',GLASS,(164,s*228.2,511),11.5,2.8,ax,1.25)
        cyl('Corner optic glass',OPTIC,(164,s*229.9,511),6.2,1.65,ax,.7,n=36)
        cyl('Corner optic pupil','Pupil',(164,s*230.8,511),3.7,.9,ax,.4,n=28)
        ring('Corner bezel edge','Graphite satin',(164,s*227.7,511),13.1,.65,ax,n=48,m=6)
        box('Air intake / frame','Shadow',(247,s*222.4,266),(189,41,4.1),16,1.5,'-Y',k=12)
        box('Air intake / dark mesh','Grille',(247,s*224.06,266),(184,36,2.5),14,1.1,'-Y',k=9)
        trim('Air intake / lip',HARD,(247,s*225.1,266),(184,36),14,1.3,'-Y',k=10)
        for j in range(-3,4):
            for i in range(-17,18):
                x=i*4.76+(j%2)*2.38;z=j*4.18
                if max(0,abs(x)-74)**2+max(0,abs(z)-4)**2<127:
                    cyl('Air intake / perforations',DARK,(247+x,s*225.30,266+z),1.69,.24,'-Y',.08,8,1)
    group('06 Faceplate')
    box('Camera fascia / rubber border',GASKET,(403,0,423),(354,235,17),30,7,'X',k=13,l=6,nx=26,ny=18)
    box('Camera fascia / satin',HARD,(410,0,423),(343,225,12),24,5.5,'X',k=14,l=5,nx=28,ny=18)
    box('Camera fascia / ceramic glass',GLASS,(415,0,423),(334.5,216.5,4.6),20.5,2,'X',k=16,l=6,nx=40,ny=24)
    trim('Fascia perimeter','Graphite satin',(417.22,0,423),(334.5,216.5),21,1.3,'X',k=12)
    box('Radar door seam',DARK,(417.45,-135,370),(41,60,4.1),10,1.9,'X')
    box('Radar door',BLACK,(419.6,-135,370),(37,55,4.5),8,2.1,'X')
    for s in (-1,1):
        box('Vertical light well',DARK,(417.5,s*94,423),(42,202,7.7),20,3.3,'X',k=10)
        box('Vertical light surround','Graphite satin',(420,s*94,423),(36,196,7.7),17.8,3.3,'X',k=12)
        box('Vertical light border','Frost edge',(422.5,s*94,423),(28,185,6),13.9,2.6,'X',k=12)
        box('White headlamps',GLOW,(424.5,s*94,423),(23.6,180.7,5.3),11.62,2.45,'X',k=12)
        eye((417,s*137,501),'X',14,'ToF rangefinder',True)
    eye((417,0,501),'X',18.7,'Main camera')
    eye((417,0,344),'X',16.5,'Lower illuminator',True)
def eye(c,ax,r,name,ir=False):
    a=mat(ax)
    def cen(z):return xyz(c,a,[0,0,r*z])
    cyl(name+' | seat',GASKET,cen(.036),r*1.12,r*.27,a,r*.11,n=50)
    turn(name+' | bezel','Graphite satin',c,[(r*x,r*z) for x,z in [(1.02,.08),(1.02,.16),(.94,.28),(.86,.34),(.78,.34),(.72,.26),(.72,.10)]],a,48,True)
    cyl(name+' | inner',DARK,cen(.16),r*.78,r*.27,a,r*.09,n=42)
    ring(name+' | edge',METAL if ir else 'Optic rim',cen(.29),r*.67,r*.031,a,n=48,m=6)
    if ir:
        cyl(name+' | diffuser','Quartz',cen(.3),r*.50,r*.2,a,r*.095,n=38)
        cyl(name+' | diode','IR emitter',cen(.399),r*.302,r*.08,a,r*.038,n=28)
    else:
        pr=[(.66,.22),(.65,.31),(.59,.38),(.44,.429),(.28,.448),(.08,.46)]
        turn(name+' | objective','Lens coating',c,[(r*x,r*z) for x,z in pr],a,56)
        cyl(name+' | aperture','Pupil',cen(.459),r*.376,r*.06,a,r*.025,n=40)
        ring(name+' | aperture ring',OPTIC,cen(.484),r*.34,r*.032,a,n=38,m=6)
        cyl(name+' | glint','Glint',xyz(c,a,[r*-.22,r*.21,r*.491]),r*.078,r*.027,a,r*.01,n=18,k=2)
def back():
    group('02 Hatch and lid')
    ax='-X'
    box('Access hatch / seal',GASKET,(-462.0,0,422),(377,324,2.95),51,1.26,ax,k=15,nx=32,ny=30,deform=sweep_tail)
    box('Access hatch',WHITE,(-466,0,422),(372.5,319,9.8),49.5,4.6,ax,k=16,l=8,nx=32,ny=29,deform=sweep_tail)
    box('Rear hinge fairing','Warm white',(-456,0,229.5),(236,29,16),16,6.8,ax,k=10,l=5)
    box('Reverse sensor pocket','Porcelain shadow',(-469,0,483),(306,90,9),41,4,ax,k=14)
    box('Tail lamp outer lens','Signal red',(-472,0,483),(296,78,10),38,4,ax,k=14)
    box('Tail lamp loop','Stop lamp',(-475,0,483),(288,71,7),35,3,ax,k=14)
    box('Tail lamp inlay',GLASS,(-479,0,483),(269,52,5.5),25.5,2.3,ax,k=14)
    for y in (-83,83):eye((-481,y,483),ax,12,'Parking sensor',True)
    eye((-481,0,483),ax,16.3,'Reverse camera')
    group('04 Livery')
    text('Fleet number','Wordmark',(-471.005,0,385),'A-122',143,.42,ax)


def inset(X,Y,r,z,k,nx,ny,cx=-159):
    return fillz(rounded(X,Y,r,k,nx,ny)+[cx,0],z)
def liprows(rows,scope,k,nx,ny):
    def row(a,b,h,r,z):
        return fillz(rounded(b-a,2*h,r,k,nx,ny)+[(a+b)/2,0],z)
    if scope=='base':
        # The load bay is a closed quad shell. Wheel well and rear access recess remain separate.
        for a,b,w,r,z in [(-439,116,213,23,526.6),(-425,106,210,27,526.6),(-422.5,104,209,26.5,525.8),(-421,103,208,26,524.4),(-421,103,208,26,521.5)]:
            rows.append(row(a,b,w,r,z))
        for z in np.linspace(516,260,32 if nx>30 else 3):rows.append(row(-421,103,208,26,z))
        for a in np.linspace(.15,pi/2,9 if nx>30 else 3):
            off=16*(1-cos(a));rows.append(row(-421+off,103-off,208-off,26-off,260-16*sin(a)))
        rows.append(row(-401,83,188,8,244))
    elif scope=='cap':
        before=[]
        for a,b,w,r,z in [(-412,95,190,20,603),(-417,100,195,25,603),(-420,103,198,28,602),(-422,105,200,30,600),(-423.5,106.5,201.5,31.5,597),(-424,107,202,32,593),(-424,107,202,32,581),(-424,107,202,32,567),(-424,107,202,32,550),(-424,107,202,32,546),(-424.6,107.6,202.6,32.6,543.5),(-426,109,204,34,542),(-428,111,206,36,541.5),(-435,115,209,36,541.5)]:
            before.append(row(a,b,w,r,z))
        rows[:0]=before+list(np.linspace(before[-1],rows[0],7)[1:-1])

def shrink_rear(v):
    x,y,z=v.T
    # Molded depression for the service equipment on the tail wall.
    qx=abs(y)-124.5
    qy=abs(z-398)-77
    sd=np.minimum(np.maximum(qx,qy),0)+np.hypot(np.maximum(qx,0),np.maximum(qy,0))-27
    u=np.clip((11-sd)/19,0,1)
    v[:,0]+=24*u*u*(3-2*u)*np.clip((-x-429)/16,0,1)
    return v
def sweep_tail(v):
    v[:,0]-=np.clip((v[:,2]-508)/60,0,1)*9.1
    return v

def shell_details():
    group('01 Cargo hull')
    # Red food-safe removable liner and rim. Visible both under the open lid and above the gasket.
    color='Liner red'
    r=[]
    for a,z in [(17,243),(12,243),(5,247),(1,252),(0,261),(0,293),(0,338),(0,386),(0,430),(0,478),(0,516),(0,524),
                (-.6,526),(-2.2,527),(-10,527.2),(-11.4,528),(-11.9,529.6),(-11.9,532.2),(-11.1,533.5),(-9.5,534.1),
                (5,534.1),(8,533.9),(10.1,533.1),(11,531.4),(11,528.2),(11,514),(11,481),(11,445),(11,402),(11,366),(11,328),(11,290),(11,270),(11,265.4),
                (11.8,261.3),(14.6,257.6),(18.1,255.6),(21.2,255.1),(24.5,255.1)]:
        r.append(inset(525-2*a,416.8-2*a,30.5-a,z,11,40,32))
    loft('Liner | deep tray',color,r,patch=(51,43,5))
    trim('Liner | compression seal',GASKET,(-159,0,534.8),(521.2,413.7),30,2.1,'Z',k=14,nx=47,ny=29,dep=2.35)
    box('Liner | floor insert','Seal red',(-159,0,255.35),(479,374,3),17,1.35,k=8,nx=26,ny=20)
    for y in range(-150,151,30):
        box('Liner | anti-slip ribs',color,(-159,y,256.75),(434,7.8,2.65),3.7,1.29,k=3,l=2,nx=55)
    group('02 Hatch and lid')
    rows=[]
    for a,z in [(26,604),(13,604),(7,602),(3,599),(1,593),(0,588),(0,572),(0,558),(0,550),
                (-1,547),(-6,545),(-10,544),(-11,543.2),(-11,541),(-10,539.8),(-8,539),(3,539),(6,540),
                (7,542),(7,545),(7.2,554),(7.5,568),(8,581),(9.5,586),(12.3,589.4),(16,591),(20,591.5),(24,591.5)]:
        rows.append(inset(531-2*a,404-2*a,32-a,z,10,38,28,-158.5))
    loft('Lid inner | vacuum insert',color,rows[::-1],patch=(48,38,5))
    trim('Lid inner | bulb seal','Seal red',(-158.5,0,538.79),(534,408),34,1.9,'Z',k=13,nx=42,ny=30,dep=1.36)
    # Compartment lamp, closure sensor, recessed handle.
    for s in (-1,1):
        box('Lid inner | corner grip',color,(46,s*149,569),(84,91,47),14,9,ax='-Z',k=8,nx=7,ny=7,nz=5)
        box('Lid inner | grip pad',GASKET,(52,s*149,545.6),(54,42,4.55),8,2.1,ax='-Z',k=6,nx=8,ny=8)
    box('Lid inner | luminaire',color,(-315,0,581.8),(130,60,32),24,9,'-Z',k=10,nx=14,ny=5)
    box('Lid inner | lamp seat','Seal red',(-315,0,565.1),(110,44,3.8),19,1.54,'-Z',k=9)
    box('Lid inner | frosted light','IR emitter',(-303,0,563.2),(55,20,2.74),5,1.18,'-Z',k=6,nx=8)
    cyl('Lid inner | photo switch',GLASS,(-350,0,562.8),6.8,2.8,'-Z',1.22,n=44)
    cyl('Lid inner | inlay','Warm white',(-125,0,591.4),78,1.52,'-Z',.64,n=108)
    # White disc with the two red strokes of the interior sign, read from outside the open bay.
    for pts in [[(-36,46),(-16,46),(8,0),(8,-43),(-9,-43),(-9,-2)],[(19,46),(39,46),(15,1),(15,31)]]:
        slab('Lid inner | monogram','Signal red',(-125,0,590.47),[np.array(pts)],.72,np.array([[0,-1,0],[-1,0,0],[0,0,-1]]))
    # Gooseneck hinges placed in the narrow gap between the cowl and the lid.
    for s in (-1,1):
        group('01 Cargo hull')
        cy=s*138
        for sign in (-1,1):
            box('Lid hinge | static fork',HARD,(128.7,cy+sign*17,611),(10.2,9,28),3,1.9,k=5,nz=7)
            cyl('Lid hinge | journal',HARD,(121.5,cy+sign*17,624.8),5.35,9,'Y',.95,n=40)
        cyl('Lid hinge | pin',METAL,(121.5,cy,624.8),3.25,45,'Y',.68,n=32)
        group('02 Hatch and lid')
        turn('Lid hinge | barrel',WHITE,(121.5,cy,624.8),[(3.52,-11),(3.85,-11.5),(4.9,-11.5),(5.46,-11.1),(5.65,-10.65),(5.65,10.65),(5.46,11.1),(4.9,11.5),(3.85,11.5),(3.52,11)],'Y',n=42,closed=True)
        box('Lid hinge | leaf',WHITE,(109.65,cy,622),(16.25,22,6),2.1,1.6,k=5,nx=6,ny=6)

    group('01 Cargo hull')
    ax='-X'
    # Rear service pocket is independent from the loading cavity. No holes through the tray.
    box('Service | recess',GASKET,(-438,0,398),(296,200,7),27,3,ax,k=11,nx=23,ny=16)
    box('Service | carrier',HARD,(-442.4,0,398),(276,182,6.8),18,2.7,ax,k=10,nx=22,ny=17)
    box('Service | pack',BLACK,(-447,0,400),(225,145,8.4),14,3.8,ax,k=8,nx=20,ny=12)
    box('Service | recessed grip',DARK,(-451.4,0,404),(160,40,4.0),11,1.66,ax,k=7,nx=16)
    box('Service | release',RGB,(-453.9,0,406),(138,17,5.9),4,2.67,ax,k=6,nx=18)
    for s in (-1,1):
        for j in range(7):
            box('Service | vent',HARD,(-451.44,(-3+j)*24,402+s*42),(16,4,1.63),1.65,.78,ax,k=3,l=1,nx=6)
        for t in (-1,1):
            cyl('Service | locator',METAL,(-446.1,t*125,400+s*72),4,3.45,ax,.96,n=24,k=2)
            cyl('Service | socket',DARK,(-447.8,t*125,400+s*72),2.1,.64,ax,.19,n=6,k=1)
    for s in (-1,1):
        cy=s*99
        for t in (-1,1):box('Rear pivot | cleat',WHITE,(-462,cy+t*21,244.5),(12,9.5,17),3,2.1,k=5)
        for t in (-1,1):
            cyl('Rear pivot | clevis',WHITE,(-468,cy+t*21,252),6.2,9,'Y',1.22,n=38)
        cyl('Rear pivot | pin',METAL,(-468,cy,252),3.35,53,'Y',.7,n=36)
        group('02 Hatch and lid')
        turn('Rear door | hinge',WHITE,(-468,cy,252),[(3.58,-14.6),(3.94,-15),(5.46,-15),(5.94,-14.6),(6.2,-14),(6.2,14),(5.94,14.6),(5.46,15),(3.94,15),(3.58,14.6)],'Y',n=42,closed=True)
        box('Rear door | hinge',WHITE,(-467,cy,263),(6.5,26,14.6),2.6,1.3,k=6)
        group('01 Cargo hull')
    group('02 Hatch and lid')
    box('Rear door | inner lining','Warm white',(-461.94,0,390),(330,237,2.6),27,1.1,'X',k=11,nx=24,ny=18)
    trim('Rear door | liner edge','Porcelain shadow',(-460.8,0,390),(315,218),23,1.6,'X',k=10,nx=50,ny=36,dep=.42)
    for s in (-1,1):
        for t in (-1,1):
            cyl('Rear door | captive screws','Titanium',(-460.84,141*s,390+t*91),3.85,1.03,'X',.8,n=28,k=2)
