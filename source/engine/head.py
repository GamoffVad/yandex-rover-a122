from body import *

def hexbolt(c,ax,r=4,base='Graphite satin',name='Socket screws',n=20):
    m=mat(ax)
    cyl(name+' | sunk rim',GASKET,c,r*1.29,.34*r,m,.085*r,n=n,k=1)
    cyl(name+' | steel',base,xyz(c,m,[0,0,.2*r]),r,.37*r,m,.108*r,n=n,k=2)
    cyl(name+' | key',DARK,xyz(c,m,[0,0,.32*r]),r*.49,.17*r,m,.046*r,n=6,k=1,ang=.22)

def roof(x):
    return 626-57*np.clip((x-130)/277,0,1)**2.25*((626-445)/180)**1.25
def S(t):
    u=np.clip(t,0,1)
    return u*u*(3-2*u)
def pitch_top(x):
    return 738-(x-278)*np.tan(np.deg2rad(9))
def surfaceZ(x,y):
    # A sweeping split line, dipping into a U around the optical port.
    return 686.7-32.0*S((x-194)/135)-5*S((x-250)/53)-30.7*S((x-277)/62)*(1-S(abs(y)/60))
def yoke():
    group('07 Navigation')
    # Flush flange to the compound slope of the bonnet.
    def conform(v):
        v[:,2]+=roof(v[:,0]);return v
    for name,color,shape,fillet,bevel,offset in [
        ('Cradle | bedding line',GASKET,(201,252,4.2),43,1.52,-1.15),
        ('Cradle | flush flange',BLACK,(196.4,247.8,4.7),41.8,1.52,-.96)]:
        box(name,color,(263,0,offset),shape,fillet,bevel,'Z',k=14,l=3,nx=24,ny=29,deform=conform)
    # Continuous convex casting riding over the transverse axle.
    rows=[]
    for a,b,w,r,t in [(183.6,345,176,57,-.06),(179.2,349,185,61,-.028),
                  (177.2,350,186,61,.005),(177.4,349,183,60,.023),
                  (178,347.5,179.6,58,.045),(179,345.5,176.8,57,.082),
                  (180,344,175,55,.136),(181.5,343,173,54,.21),
                  (184,341,169,53,.32),(188,339,164,50,.46),(192,338,159,47,.60),
                  (197,337,154,44,.73),(201.5,336.5,149,43,.86),(205,336,145,42,.962),
                  (206.5,335.5,143.5,42,.994),(207,335,142,42,1.008),
                  (209,333,138,41.5,1.02),(214,329,131,39,1.026)]:
        edge=rounded(b-a,w,r,k=18,nx=16,ny=18)+[(a+b)/2,0]
        x,y=edge.T
        low=roof(x)
        high=surfaceZ(x,y)-.90
        z=low+t*(high-low)
        rows.append(np.column_stack([x,y,z]))
    loft('Cradle | blended shoulders',BLACK,rows,patch=(34,36,9))
    # Narrow black shadow trapped in the parting line.
    groove=[]
    for outer,off in [(-3,-8),(-1,-6),(0,-3),(0,2),(-2,4),(-4,6)]:
        p=rounded(127+2*outer,139+2*outer,41+outer,18,16,18)+[271,0]
        groove.append(np.column_stack([p,surfaceZ(*p.T)+off]))
    loft('Cradle | service joint',DARK,groove,patch=(34,36,9))
    # Lens cradle band. The backed central recess is an explicit depression in the housing.
    rows=[];nx=16;ny=36;k=20
    params=[(-3.6,.0,1.45),(-1.6,0,.36),(-.72,0,.19),(-.24,.006,.185),(-.04,.012,.26)]
    params.extend([(0.,t,0.) for t in np.linspace(.024,.88,40)])
    params.extend([(-.18,.918,0),(-.48,.943,0),(-1.16,.962,0),(-2.39,.979,0),(-4,.99,0),(-6.14,.997,0),(-8.74,1.,0),(-12,1.,0)])
    for off,t,extra in params:
        a=206.3+13.5*t
        b=339.4
        w=144-9*t
        p=rounded(b-a+2*off,w+2*off,42+off,k=k,nx=nx,ny=ny)+[(a+b)/2,0]
        x,y=p.T
        low=surfaceZ(x,y)+1.08
        high=pitch_top(x)-(2.95*(y/75)**2)
        z=low+t*(high-low)+extra
        dr=np.hypot(y,z-673.6)
        x-=S((x-309)/20)*7.4*S((20-dr)/6)
        rows.append(np.stack([x,y,z],axis=1))
    loft('Vision pod | sweepline housing',BLACK,rows,patch=(k+nx,k+ny,k//2))
    # Rubber sealed camera cassette with a true aperture, softened transition to the inset glass.
    rings=[];rc=17;u=6;v=12;m=4*rc+2*u+2*v
    rct=rounded(45.2,69.2,16.3,k=rc,nx=u,ny=v)
    p1=rounded(40.0,64.0,13.7,k=rc,nx=u,ny=v)
    ray=p1/np.linalg.norm(p1,axis=1,keepdims=True)
    for outline,th in [(rct*.984,-5.45),(rct*.997,-2.5),(rct,.14),(rct*.99,.70),
                       (rct*.964,.85),(p1,.86),(.5*(p1+ray*17.8),.86),(ray*16.95,.8),
                       (ray*16.15,.42),(ray*15.8,-.4),(ray*15.74,-4.3),(ray*16.7,-5.45)]:
        rings.append(fillz(outline,th))
    loft('Front optic | recessed cassette',HARD,rings,(339.04,0,673.6),axis='X',closed=True)
    trim('Front optic | shadow line',DARK,(339.29,0,673.6),(46.3,70.2),16.7,.88,'X',k=15,nx=5,ny=14,dep=.66)
    eye((334.45,0,673.6),'X',14.3,'Front optic')
    # Paired sealed trunnions. Their lowest tangent tracks the bonnet rather than crossing it.
    def pivot(s):
        ax='-Y' if s==-1 else 'Y'
        def post(t):return (226.5,t*s,655.35)
        def cy(name,ma,a,b,r,bev=.5,n=80):cyl('Pivot | '+name,ma,post((a+b)*.5),r,b-a,ax,b=bev,n=n,k=4)
        prof=[(29,38),(42,38),(43,46),(42.7,51),(42.,55),(40.1,58),(38,61),
              (36.65,63),(35.2,66),(34.5,68),(34.14,70.6),(34,75),(34,81),(34,87),
              (33.95,91.3),(33.5,92),(32.4,92.9),(31.1,93.1),(28,93.1)]
        turn('Pivot | swept socket',BLACK,post(0),prof,ax,n=92)
        cy('isolator',GASKET,89.65,96,33.3,1.24)
        cy('outer housing',BLACK,94,122.4,33.88,2.1,n=92)
        cy('end ring',HARD,120.9,126.9,32.4,1.55)
        cy('edge bevel',BLACK,124.8,128.8,31.2,1.44)
        ring('Pivot | dust seal',DARK,post(128.42),25.98,2.14,ax,n=88,m=10)
        turn('Pivot | recessed cap','Graphite satin',post(0),[(16.6,123.5),(21,123.5),(23.4,124.4),(24.4,126.3),(24.4,128.25),(24.15,128.97),(23.1,129.3),(20.3,129.3),(17.2,129.2)],ax,n=84)
        cy('rotor',HARD,128.43,129.75,16.75,.43,n=70)
        cy('center pad',BLACK,129.25,130.3,11.12,.42,n=56)
        for t in np.arange(4)*pi/2+.563:
            def at(u):return (226.5+19*cos(t),s*u,655.35+19*sin(t))
            cyl('Pivot | screw wells',DARK,at(129.31),2.52,.62,ax,.26,n=20,k=2)
            cyl('Pivot | Torx fasteners','Graphite satin',at(129.61),1.85,.56,ax,.19,n=18,k=2)
            cyl('Pivot | keys',DARK,at(129.91),.88,.18,ax,.05,n=6,k=1,ang=.54)
    for s in (-1,1):pivot(s)


    # Silk-screen ID wraps the corner of the newly curved fairing.
    def stamp(v):
        u,h,d=v.T
        arc=u+31.8
        sweep=np.maximum(0,arc)/42
        xx=297.4+np.minimum(0,arc)+42*np.sin(sweep)
        alt=706.8+h-.136*(xx-297.4)
        lower=surfaceZ(xx,-69+42*(1-np.cos(sweep)))+1.08
        t=np.clip((alt-lower)/(pitch_top(xx)-2-lower),0,.87)
        cy=72-4.5*t
        return np.stack([xx+(.52+d)*np.sin(sweep),-cy+42*(1-np.cos(sweep))-(.52+d)*np.cos(sweep),alt],1)
    text('Vision pod | unit ID','Warm white',(0,0,0),'A-122',56,.32,'Z',deform=stamp)
def scanner():
    group('08 Lidar optics')
    frame=R('Y',9)
    origin=V(277,0,pitch_top(277))
    W=lambda v:xyz(origin,frame,v)
    for name,ma,z,r,d,b in [('Mount',GASKET,-1.2,45.8,6.8,1.35),('Base',HARD,1.7,42.6,4,.78),
                            ('Laser sweep','Lidar window',27.3,40.5,50.7,1.06),('Lower seal','Optic rim',4.2,40.74,2.2,.53),
                            ('Cap seal',DARK,52.3,41.1,2.3,.55),('Anodized cap','Brushed aluminium',57.85,42.7,10.3,1.3),
                            ('Crown','Titanium',62.8,40.55,1.1,.42)]:
        cyl('Lidar | '+name,ma,W((0,0,z)),r,d,frame,b,n=112,k=4)
    for z in [6.8,50.1]:
        ring('Window bond','Optic rim',W([0,0,z]),40.3,.4,frame,n=112,m=6)
    for z in [54.6,60.9]:
        ring('Cap | micro bevel','Titanium',W([0,0,z]),42.65,.23,frame,n=116,m=6)
    for a in np.arange(3)*2*pi/3:
        hexbolt(W((33*cos(a),33*sin(a),63.13)),frame,1.35,'Titanium','LiDAR fasteners',n=16)
