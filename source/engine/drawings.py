"""A-122 dimensioned A2 sheets, model-space CAD drawing and metric parts lists."""
import math, sys, os, json, csv, gzip, textwrap
from pathlib import Path
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab import rl_config
rl_config.useA85=0
geo=Path(os.environ.get('A122_GEOMETRY','.'))
views=Path(os.environ.get('A122_VIEWS','views'))
dest=Path(os.environ.get('A122_OUT','../drawings'))
dest.mkdir(exist_ok=True,parents=True)
pictures=Path(os.environ.get('A122_RENDERS','../../renders'))
workshop='https://github.com/GamoffVad/yandex-rover-a122'
manual='https://autonomy.yandex.ru/products/robot'
dim=json.loads((geo/'units.json').read_text())
items=json.loads((geo/'index.json').read_text())
B=(np.array(json.loads((geo/'parts-bounds.json').read_text()))-[0,0,dim['bounds'][0][2]])*dim['mm_per_unit']
s=dim['mm_per_unit']
def ht(z):return s*(z-dim['bounds'][0][2])
def X(i):return B[i,0,0]
def Y(i):return B[i,0,1]
def Z(i):return B[i,0,2]
def x(i):return B[i,1,0]
def y(i):return B[i,1,1]
def z(i):return B[i,1,2]
def cx(i):return (x(i)+X(i))/2
def cy(i):return (y(i)+Y(i))/2
def cz(i):return (z(i)+Z(i))/2
def ls(i):return x(i)-X(i)
def ws(i):return y(i)-Y(i)
def hs(i):return z(i)-Z(i)
def f(value,places=1):
    if abs(value)<.5*10**(-places):value=0
    return (('%.'+str(places)+'f')%value).replace('.',',').replace('-','−')
floor=dim['bounds'][0][2]
L,W,H=dim['whd'];xmin=B[:,0,0].min();xmax=B[:,1,0].max()
a=288*s;track=248.6*s;radius=ht(111.4);swing=144*s
lx,lz=121.5*s,ht(624.8)
hx,hz=-468*s,ht(252)
ox,oz=277*s,ht(738.15838444)
px,pz=226.5*s,ht(655.35)
assert abs(xmax-xmin-880)<1e-4
def fontpair():
    fonts=Path(os.getenv('WINDIR','Windows'))/'Fonts'
    for p,r,b in [(fonts,'arial.ttf','arialbd.ttf'),(Path('/usr/share/fonts/truetype/liberation2'),'LiberationSans-Regular.ttf','LiberationSans-Bold.ttf'),(Path('/usr/share/fonts/truetype/dejavu'),'DejaVuSans.ttf','DejaVuSans-Bold.ttf'),(Path('/System/Library/Fonts/Supplemental'),'Arial.ttf','Arial Bold.ttf')]:
        if (p/r).exists() and (p/b).exists():return p/r,p/b
    raise FileNotFoundError('Arial, Liberation Sans or DejaVu Sans is needed for Cyrillic labels')
for nm,face in zip(['R','B'],fontpair()):pdfmetrics.registerFont(TTFont(nm,str(face)))
ink='#152B3D';dark='#233C52';blue='#165EAD';sky='#367FBD';mute='#4C677A'
ext='#7A9FBF';pale='#CBD7DE';linegrey='#B1C1CC';white='#FFFFFF'
red='#CB3826';warm='#FF5B41';accent='#047A77';bg='#F2F6F8'
total=12
pdf=canvas.Canvas(str(dest/'A122-Drawings.pdf'),pagesize=(594*mm,420*mm),pageCompression=1,invariant=1)
pdf.setTitle('Яндекс Ровер A-122  /  Виды, размеры и оси анимации')
pdf.setAuthor('A-122  /  GamoffVad')
pdf.setSubject('Масштабная реконструкция для визуализации. 12 листов A2')
pdf.setCreator('A-122   /   Vector drawings')
pdf.showOutline()
def text(x,y,value,sz=4,bold=False,col=ink,align='left',maxw=None,angle=0,back=False):
    pdf.saveState()
    pdf.translate(x,y)
    if angle:pdf.rotate(angle)
    face='B' if bold else 'R'
    value=str(value)
    w=pdfmetrics.stringWidth(value,face,sz)
    if maxw and w>maxw:
        sz*=maxw/w
        w=maxw
    start=0 if align=='left' else -w if align=='right' else -.5*w
    if back:
        pdf.setFillColor(HexColor(white))
        pdf.rect(start-1.1,-sz*.24-1.1,w+2.2,sz*1.1+1.6,fill=1,stroke=0)
    pdf.setFillColor(HexColor(col));pdf.setFont(face,sz)
    pdf.drawString(start,0,value)
    pdf.restoreState()
def note(x,y,string,width,size=3.85,leading=6.1,col=mute,bold=False):
    for line in simpleSplit(string,'B' if bold else 'R',size,width):
        text(x,y,line,size,bold,col);y-=leading
    return y
def line(x1,y1,x2,y2,c=pale,w=.26,dash=None):
    pdf.setLineWidth(w);pdf.setStrokeColor(HexColor(c))
    pdf.setDash(dash or [])
    pdf.line(x1,y1,x2,y2)
    if dash:pdf.setDash([])
def rect(x,y,w,h,fill=None,border=None,lw=.2):
    if fill:pdf.setFillColor(HexColor(fill))
    if border:pdf.setStrokeColor(HexColor(border));pdf.setLineWidth(lw)
    pdf.rect(x,y,w,h,fill=int(bool(fill)),stroke=int(bool(border)))
def poly(points,col=blue,stroke=None,lw=.2,close=True):
    p=pdf.beginPath();p.moveTo(*points[0])
    for q in points[1:]:p.lineTo(*q)
    if close:p.close()
    if col:pdf.setFillColor(HexColor(col))
    if stroke:pdf.setLineWidth(lw);pdf.setStrokeColor(HexColor(stroke))
    pdf.drawPath(p,fill=int(bool(col)),stroke=int(bool(stroke)))
def arrow(xx,yy,dx,dy,length=3.3,half=.66,c=blue):
    poly([(xx,yy),(xx+length*dx-half*dy,yy+length*dy+half*dx),(xx+length*dx+half*dy,yy+length*dy-half*dx)],c)
def url(x,y,msg,u,w=145):
    text(x,y,msg,3.8,True,blue,maxw=w)
    pdf.linkURL(u,(x,y-1,x+w,y+5),relative=1,thickness=0)
def section(xa,ya,title,width=127):
    text(xa,ya,title,4.35,True,ink,maxw=width)
    line(xa,ya-3.5,xa+width,ya-3.5,ink,.45)
def rows(xa,ya,ls,w=127,pitch=11.4):
    for title,value in ls:
        text(xa,ya,title,3.87,False,mute,maxw=w*.72)
        text(xa+w,ya,value,4.05,True,ink,'right',maxw=w*.3)
        line(xa,ya-3.65,xa+w,ya-3.65,pale,.17)
        ya-=pitch
    return ya
def page(n,title,category,sc,desc=''):
    global sheet
    sheet=n
    pdf.bookmarkPage('sheet%02d'%n)
    pdf.addOutlineEntry('%02d   %s'%(n,title),'sheet%02d'%n,level=0)
    pdf.scale(mm,mm)
    pdf.setLineCap(1);pdf.setLineJoin(1)
    rect(12,11,570,398,None,linegrey,.23)
    rect(12,385,57,24,ink)
    text(40.5,393,'A-122',8.4,True,white,'center')
    text(79,393,title,8,True,ink,maxw=246)
    text(337,394,category.upper(),3.85,True,mute,maxw=133)
    text(480,394,sc,4.15,True,ink,maxw=51)
    text(570,393,'%02d   /   %02d'%(n,total),5.4,True,ink,'right')
    line(12,385,582,385,ink,.43)
    line(12,31,582,31,ink,.39)
    text(21,19,'A-122    /    3D',4.2,True,ink)
    text(81,19,'Все размеры в мм. Длина 880 мм взята у Яндекса. Остальные значения рассчитаны по модели.',3.74,False,mute,maxw=272)
    text(381,19,'Реконструкция для анимации',3.76,True,mute)
    text(571,19,'A2    /    594 × 420    /    1.0',3.8,True,ink,'right')
    if desc:
        line(434,31,434,385,pale,.34)
        text(447,369,desc,4,True,blue,maxw=124)
def finish():pdf.showPage()
def sidebar(data1,data2,caption,paras,lab1='Габариты',lab2='Привязки',scale=4):
    xx=447;w=122
    section(xx,352,lab1,w)
    yy=rows(xx,340,data1,w,11.4)
    section(xx,yy-7,lab2,w)
    yy=rows(xx,yy-19,data2,w,11.4)
    section(xx,yy-8,caption,w)
    yy-=20
    for p in paras:yy=note(xx,yy,p,w,3.83,6.1)-5
    assert yy>69,(sheet,yy)
    n=200 if scale==4 else 150 if scale==3 else 50
    text(xx,63,'Контроль масштаба при печати 100 %',3.65,False,mute)
    for i in range(5):rect(xx+i*10,50,10,3.2,ink if i%2==0 else white,ink,.18)
    for i in (0,2,5):text(xx+i*10,43,str(i*n//5),3.25,False,mute,'center')
    text(xx+63,49.5,'М  1 : '+str(scale),4.3,True,ink)

withcad='--pdf-only' not in sys.argv
if withcad:
    import ezdxf
    from ezdxf.enums import TextEntityAlignment
    from ezdxf import zoom
    doc=ezdxf.new('R2010',setup=True,units=4)
    ms=doc.modelspace()
    doc.header['$MEASUREMENT']=1;doc.header['$INSUNITS']=4
    doc.header['$LUNITS']=2;doc.header['$LUPREC']=2
    doc.styles.new('A122',dxfattribs={'font':'arial.ttf'})
    for nm,co,weight,style in [('SILHOUETTE',7,40,'Continuous'),('VISIBLE',8,18,'Continuous'),('DIMENSIONS',5,18,'Continuous'),('AXES',4,13,'CENTER'),('NOTES',7,18,'Continuous'),('MOTION',1,25,'DASHED'),('OPTICS',3,20,'Continuous')]:
        doc.layers.new(nm,dxfattribs={'color':co,'lineweight':weight,'linetype':style})
    sty=doc.dimstyles.new('A122mm',dxfattribs={'dimtxt':3.5,'dimasz':3,'dimexe':1.5,'dimexo':1.2,'dimtad':1,'dimdec':1,'dimgap':1,'dimtxsty':'A122','dimdsep':44,'dimzin':0,'dimtih':0,'dimtoh':0,'dimtmove':2,'dimclrd':5,'dimclre':5,'dimclrt':5})
colours={
    'Porcelain ABS':'#F5F7F9','Basalt ABS':'#CBD6DE','Porcelain shadow':'#E3E9ED',
    'Carbon':'#B3C3CD','Hub':'#DFE6EB','Tire':'#D4DEE4','Tread':'#EBF0F3','Sidewall':'#A1B3BF',
    'EPDM':'#A3B4C0','Graphite satin':'#B8C6D0','Powder coat':'#C3D0D9','Titanium':'#EDF1F4',
    'Brushed aluminium':'#E9EFF4','Obsidian glass':'#B4C5D0','Light guide':'#DAF3F4','Running light':'#F3FFFF',
    'Wordmark':'#5A7182','Signal red':'#E15B4B','Liner red':'#F9DED7','Seal red':'#EC8A77',
    'Stop lamp':'#F38878','Beacon':'#F48771','Flag light':'#FFC1B6','Lidar window':'#8BC6D8',
    'Blue optics':'#8AC3D5','Lens coating':'#81B4C5','Pupil':dark,'Glint':white,'IR emitter':'#748C9F',
    'Optic rim':'#BBC7D0','Shadow':'#8C9EAA','LED dots':'#B5D9DF','Grille':'#7A92A2','Warm white':white
}
countdims=0
vnames={'right':'Правый борт','left':'Левый борт','front':'Вид спереди','back':'Вид сзади','top':'Вид сверху','under':'Вид снизу','pod':'Лидар и опора, справа','podfront':'Лидар и опора, спереди','podtop':'Лидар и опора, сверху','wheel':'Колесо снаружи','profile':'Профиль колеса','hub':'Колесо изнутри','raised':'Открытые отсеки, справа','hold':'Грузовой отсек, сверху','service':'Задний отсек, сзади'}
def vdata(name):
    with gzip.open(views/(name+'.json.gz'),'rt') as file:return json.load(file)
def sign(x):return 1 if x>=0 else -1
class View:
    serial=0
    def __init__(self,name,center,sc,Y0=None):
        self.name=name
        self.scale=sc
        dat=vdata(name)
        (left,right),(base,top),_=dat['limits']
        midx=(left+right)*.5
        midy=(base+top)*.5
        self.left=left;self.right=right;self.base=base;self.top=top
        self.x0=center[0]-midx/sc
        self.y0=center[1]-midy/sc if Y0 is None else Y0
        self.X=lambda u:self.x0+u/sc
        self.Y=lambda v:self.y0+v/sc
        self.u=lambda q:(q-self.x0)*sc
        self.v=lambda q:(q-self.y0)*sc
        i=View.serial
        self.dx=(i%3)*1970-midx
        self.dy=-(i//3)*1850-midy
        View.serial+=1
        if withcad:
            origin=(self.dx+midx,self.dy+midy)
            title=f'{sheet:02d}   /   '+vnames[name]+'     •     A-122     /     мм     1:1'
            ms.add_text(title,height=21,dxfattribs={'layer':'NOTES','style':'A122'}).set_placement((origin[0],origin[1]+790),align=TextEntityAlignment.MIDDLE_CENTER)
            ms.add_line((origin[0]-820,origin[1]+743),(origin[0]+820,origin[1]+743),dxfattribs={'layer':'NOTES'})
        for part,loops in dat['visible'].items():
            mat=items[int(part)]['mat']
            tone=colours.get(mat,'#D6E0E7')
            edge=dark if mat not in ('Tread','Sidewall','Grille') else mute
            layer='OPTICS' if mat in ('Lidar window','Lens coating','Blue optics','IR emitter') else 'VISIBLE'
            self.path(loops,tone,edge,.159 if sc>=3 else .235,layer)
        self.path(dat['outline'],None,ink,.44 if sc>=3 else .54,'SILHOUETTE')
    def pair(self,x,y):return (self.dx+x,self.dy+y)
    def path(self,loops,fill,stroke,lw,layer):
        p=pdf.beginPath()
        for points in loops:
            p.moveTo(self.X(points[0][0]),self.Y(points[0][1]))
            for a,b in points[1:]:p.lineTo(self.X(a),self.Y(b))
            p.close()
            if withcad:
                ms.add_lwpolyline([(round(xx+self.dx,4),round(yy+self.dy,4)) for xx,yy in points],format='xy',close=True,dxfattribs={'layer':layer})
        pdf.setStrokeColor(HexColor(stroke));pdf.setLineWidth(lw)
        if fill:pdf.setFillColor(HexColor(fill))
        pdf.drawPath(p,fill=int(bool(fill)),stroke=1,fillMode=0)
    def axis(self,x1,y1,x2,y2,ground=False):
        line(self.X(x1),self.Y(y1),self.X(x2),self.Y(y2),mute if ground else sky,.265 if ground else .22,None if ground else [7,1.3,1.8,1.3])
        if withcad:ms.add_line(self.pair(x1,y1),self.pair(x2,y2),dxfattribs={'layer':'VISIBLE' if ground else 'AXES','ltscale':self.scale*.55})
    def center(self,xx,yy,sz=5,ring=0):
        self.axis(xx-sz*self.scale,yy,xx+sz*self.scale,yy)
        self.axis(xx,yy-sz*self.scale,xx,yy+sz*self.scale)
        if ring:
            pdf.setStrokeColor(HexColor(blue));pdf.setLineWidth(.31)
            pdf.circle(self.X(xx),self.Y(yy),ring)
            if withcad:ms.add_circle(self.pair(xx,yy),ring*self.scale,dxfattribs={'layer':'AXES'})
    def dim(self,x1,y1,x2,y2,offset,vert=False,label=None,key=False):
        global countdims
        countdims+=1
        if vert:
            lo,hi=self.Y(y1),self.Y(y2);u,v=self.X(x1),self.X(x2)
            dist=abs(y2-y1)
        else:
            lo,hi=self.X(x1),self.X(x2);u,v=self.Y(y1),self.Y(y2)
            dist=abs(x2-x1)
        if lo>hi:lo,hi,u,v=hi,lo,v,u
        c=ink if key else blue
        assert hi-lo>.15
        value=label or f(dist)
        extwidth=.2
        if vert:
            loc=lambda a,b:(b,a)
        else:
            loc=lambda a,b:(a,b)
        for t,src in ((lo,u),(hi,v)):
            sg=sign(offset-src)
            if abs(offset-src)>1.5:line(*loc(t,src+sg*1.35),*loc(t,offset+sg*1.9),ext,extwidth)
        size=4.75 if key else 4.12
        shift=0
        dw=pdfmetrics.stringWidth(value,'B',size)
        if (hi-lo)<dw+8.8:shift=dw+6
        line(*loc(lo-(4 if shift else 0),offset),*loc(hi+shift,offset),c,.28 if key else .235)
        sgn=-1 if shift else 1
        arrow(*loc(lo,offset),*loc(sgn,0),c=c)
        arrow(*loc(hi,offset),*loc(-sgn,0),c=c)
        mid=(lo+hi)/2 if not shift else hi+shift*.5+1
        text(*loc(mid,offset+(-1.6 if vert else 1.65)),value,size,True,c,'center',angle=90 if vert else 0,back=True)
        if withcad:
            base=self.pair(self.u(offset),y1) if vert else self.pair(x1,self.v(offset))
            dim=ms.add_linear_dim(base=base,p1=self.pair(x1,y1),p2=self.pair(x2,y2),angle=90 if vert else 0,dimstyle='A122mm',override={'dimscale':self.scale,'dimtad':1},dxfattribs={'layer':'DIMENSIONS'})
            dim.render()
    def h(self,x1,x2,y1,y2,off,label=None,key=False):self.dim(x1,y1,x2,y2,off,False,label,key)
    def vdim(self,y1,y2,x1,x2,off,label=None,key=False):self.dim(x1,y1,x2,y2,off,True,label,key)
    def call(self,x,y,x2,y2,note,align='left',c=ink,sz=3.98,maxw=None):
        x1,y1=self.X(x),self.Y(y);to=1 if align=='left' else -1
        xm=x2-to*6.5;ym=y2-1.6
        pdf.setFillColor(HexColor(c))
        pdf.circle(x1,y1,.87,fill=1,stroke=0)
        line(x1,y1,xm,ym,c,.235)
        width=pdfmetrics.stringWidth(note,'B',sz)
        if maxw:width=min(width,maxw)
        line(xm,ym,x2+to*(width+.5),ym,c,.235)
        text(x2,y2,note,sz,True,c,align,maxw=maxw,back=True)
    def arc(self,x0,y0,r,fromdeg,todeg):
        pts=np.deg2rad(np.linspace(fromdeg,todeg,60))
        q=np.stack([x0+r*np.cos(pts),y0+r*np.sin(pts)],axis=1)
        p=[(self.X(xx),self.Y(yy)) for xx,yy in q]
        poly(p,None,red,.49,False)
        dr=pts[-1];sig=sign(todeg-fromdeg)
        arrow(*p[-1],math.sin(dr)*sig,-math.cos(dr)*sig,4.6,1.0,red)
        if withcad:
            ms.add_arc(self.pair(x0,y0),r,min(fromdeg,todeg),max(fromdeg,todeg),dxfattribs={'layer':'MOTION'})
def compass(x0,y0,u='+X',v='+Z'):
    line(x0,y0,x0+16,y0,ink,.34)
    line(x0,y0,x0,y0+16,ink,.34)
    arrow(x0+16,y0,-1,0,3.8,.85,ink);arrow(x0,y0+16,0,-1,3.8,.85,ink)
    text(x0+18,y0-1.1,u,3.5,True,mute)
    text(x0,y0+19,v,3.5,True,mute,'center')

def actual(i):
    with np.load(geo/'mesh'/items[i]['src']) as m:
        return (m['v'].astype(float)-[0,0,floor])*s
def point(i,ax,direction=1):
    a=actual(i)
    peak=a[:,ax].max() if direction==1 else a[:,ax].min()
    return np.mean(a[abs(a[:,ax]-peak)<.002],0)
def rotated(bounds,xx,zz,angle):
    v=np.concatenate([actual(i) for i in bounds])
    c=math.cos(math.radians(angle));t=math.sin(math.radians(angle))
    pivot=[xx,0,zz]
    v=(v-pivot)@np.array([[c,0,t],[0,1,0],[-t,0,c]]).T+pivot
    return v
lifted=rotated([1,2,3,4,5,256,257]+list(range(243,253)),lx,lz,89)
opened=rotated([i for i in range(55,77) if i!=57]+[269,270,271,272],hx,hz,-86)
lidPeak=lifted[np.argmax(lifted[:,2])]
tail=opened[np.argmin(opened[:,0])]
assert abs(xmin-X(74))<.002 and abs(xmax-x(34))<.002
sheets=['Общие данные','Правый борт','Левый борт','Вид спереди','Вид сзади','Вид сверху','Вид снизу','Лидар и опора','Колесо и ступица','Открывание отсеков','Грузовой и сервисный отсеки','Оси и параметры анимации']
def start(i,category,sc,desc=''):
    page(i,sheets[i-1],category,sc,desc)
def cover():
    start(1,'Модель для визуализации','Состав')
    pdf.drawImage(str(pictures/'A122-Studio.png'),12.3,31.3,width=353.4*1920/2208,height=353.4,preserveAspectRatio=True)
    xx=336
    text(xx,359,'Яндекс Ровер',13.5,True)
    text(xx,338,'A-122',16.5,True,red)
    text(xx,323,'Виды, размеры и оси анимации',6.9,False,dark)
    line(xx,312,568,312,ink,.44)
    for i,(tag,value) in enumerate([('ДЛИНА','880'),('ШИРИНА',f(W)),('ВЫСОТА',f(H))]):
        xx1=xx+78*i
        text(xx1,299,tag,3.8,True,mute)
        text(xx1,283,value,8.6,True)
        text(xx1+42,284,'мм',4,False,mute)
    line(xx,273,568,273,linegrey,.23)
    note(xx,262,'Длина 880 мм задаёт масштаб. Пропорции взяты с четырёх видов A-122. Узлы уточнены по фотографиям. Все остальные значения получены из 3D-модели и округлены до 0,1 мм.',229,4.35,6.6)
    note(xx,232,'Габариты серийных роботов могут отличаться. Размеры предназначены для визуализации и анимации. Производитель не подтверждал эту реконструкцию.',229,4.35,6.6)
    section(xx,201,'Содержание',232)
    for i,title in enumerate(sheets):
        xp=xx+(i//6)*116;yp=185-13.2*(i%6)
        text(xp,yp,'%02d'%(i+1),4.3,True,blue)
        text(xp+13,yp,title,4.25,True,ink,maxw=99)
        pdf.linkRect('', 'sheet%02d'%(i+1),(xp,yp-3,xp+110,yp+6),relative=1,thickness=0)
    section(xx,101,'Как читать чертежи',232)
    note(xx,89,'+X направлена вперёд, +Y влево, +Z вверх. Ноль на дороге под центром средней оси. Синие линии задают размеры и оси. Красные дуги показывают движение. В DXF геометрия размещена в миллиметрах в масштабе 1 : 1.',231,4.1,6.35)
    url(xx,52,'Размеры робота на сайте Яндекса',manual,106)
    url(xx+116,52,'Модели и исходные файлы',workshop,110)
    finish()
def wheel_axis(g):
    g.axis(-a-132,0,a+132,0,True)
    g.axis(-a-128,radius,a+128,radius)
    for q in (-a,0,a):
        g.axis(q,-8,q,2*radius+12)
        g.center(q,radius,3.3,1.4)
def right_view():
    start(2,'Габариты и колёсная база','М  1 : 4','ВЗГЛЯД ВДОЛЬ +Y')
    g=View('right',(213,0),4,72)
    wheel_axis(g)
    g.h(xmin,xmax,cz(74),cz(34),39.6,'880',True)
    g.h(-a,0,radius,radius,59.2)
    g.h(0,a,radius,radius,59.2)
    g.h(-a,a,0,0,49.5,key=True)
    g.vdim(0,H,-a,point(125,2)[0],47,None,True)
    g.vdim(0,z(1),-a,cx(1),69)
    g.vdim(0,radius,-a,-a,88)
    g.vdim(0,2*radius,a,a,337)
    g.vdim(0,z(111),a,point(111,2)[0],363,None,True)
    g.vdim(Z(0),z(0),x(12),x(12),350)
    g.vdim(Z(125),H,x(125),point(125,2)[0],272)
    g.h(X(1),x(1),z(1),z(1),243)
    g.h(X(12),x(12),z(12),ht(570),299)
    g.center(px,pz,5.3,1.5)
    g.call(cx(125),cz(125),166,352,'Сигнальная панель','right')
    g.call(px,pz,324,273,'Опора лидара','left')
    g.call(cx(8)-126,cz(8),81,265,'Световод','right')
    compass(385,339)
    sidebar([('Длина по крайним точкам','880'),('Ширина по ступицам',f(W)),('Высота с мачтой',f(H)),('Верх крышки без кнопки',f(z(1))),('Верх лидара',f(z(111))),('Низ грузового короба',f(Z(0)))],
    [('Крайние оси',f(2*a)),('Шаг между осями',f(a)),('Колея по центрам',f(2*track)),('Диаметр по протектору',f(2*radius)),('Свес спереди от оси',f(xmax-a)),('Свес сзади от оси',f(-xmin-a))],
    'Как задана длина',['Задняя точка находится на ободке камеры. Впереди габарит задают световые элементы оптической панели.','Отметки высот даны от ровной дороги при нулевом ходе подвески. Мачта входит в габарит.'], 'Основные размеры','Ходовая часть')
    finish()
def left_view():
    start(3,'Панели и посадочные места','М  1 : 4','ВЗГЛЯД ВДОЛЬ −Y')
    g=View('left',(216,0),4,72)
    wheel_axis(g)
    g.h(-xmax,-xmin,cz(34),cz(74),40,'880',True)
    for a1,b1 in [(-xmax,-a),(-a,0),(0,a),(a,-xmin)]:g.h(a1,b1,radius if abs(a1)<=a else cz(34),radius if abs(b1)<=a else cz(74),56)
    g.vdim(0,H,a,-point(125,2)[0],393,None,True)
    g.vdim(0,z(1),a,-cx(1),374)
    g.vdim(Z(1),z(1),-X(1),-X(1),350)
    g.vdim(Z(0),z(0),-X(0),-X(0),350)
    g.vdim(0,z(111),-a,-point(111,2)[0],40)
    g.vdim(0,pz,-a,-px,59)
    g.vdim(Z(21),z(21),-x(21),-x(21),87)
    g.h(-x(21),-X(21),z(21),z(21),152)
    g.h(-x(0),-X(0),z(0),z(0),253,key=True)
    g.h(-px,-x(1),pz,z(1),269)
    g.center(-px,pz,5,1.5)
    g.call(-cx(15),cz(15),98,211,'Боковая панель','right')
    g.call(-cx(125),cz(125),271,350,'Мачта на другом борту')
    g.call(-cx(1)+2,z(1),323,284,'Верхняя крышка')
    compass(80,338,'−X')
    sidebar([('Длина грузового короба',f(ls(0))),('Высота короба',f(hs(0))),('Длина крышки',f(ls(1))),('Высота створки',f(hs(1))),('Длина переднего кожуха',f(ls(12))),('Высота кожуха',f(hs(12)))],
    [('Ширина панели по X',f(ls(15))),('Высота панели',f(hs(15))),('Центр объектива по X',f(cx(19))),('Высота объектива',f(cz(19))),('Длина решётки',f(ls(21))),('Высота решётки',f(hs(21)))],
    'Сборка кузова',['Значения относятся к внешним границам каждой панели. Габариты закруглённых деталей могут перекрываться.','Крышка и шарнир открываются со стороны кормы. Направление движения на этом виде — влево.'], 'Наружные панели','Боковая оптика и решётка')
    finish()

def frontbase(g):
    g.axis(-W*.5-29,0,W*.5+29,0,True)
    g.axis(0,-9,0,811)
    g.axis(-W*.5-22,radius,W*.5+22,radius)
    for t in [-track,track]:
        g.axis(t,-15,t,2*radius+14)
    g.h(-W*.5,W*.5,radius,radius,39.5,None,True)
    g.h(-track,track,0,0,55)
def front_view():
    start(4,'Фары, камеры и датчики','М  1 : 4','ВЗГЛЯД ВДОЛЬ −X')
    g=View('front',(220,0),4,72)
    frontbase(g)
    g.vdim(0,H,track,cy(125),378,None,True)
    g.vdim(0,z(111),-track,0,50,None,True)
    g.vdim(0,z(12),-track,Y(12),70)
    g.vdim(0,cz(41),track,0,349)
    g.vdim(0,cz(49),track,0,330)
    g.vdim(Z(25),z(25),Y(25),Y(25),99)
    g.vdim(Z(34),z(34),y(34),y(34),308)
    g.vdim(0,Z(132),-track,Y(132),117)
    g.h(Y(12),y(12),z(12),z(12),291,key=True)
    g.h(Y(25),y(25),z(25),z(25),273)
    g.h(Y(34),y(34),Z(34),Z(34),137)
    g.h(Y(97),y(97),pz,pz,309)
    g.center(0,cz(41),3.7)
    g.center(0,cz(49),3.7)
    g.call(0,cz(49),124,122,'Нижний излучатель','right')
    g.call(0,cz(41),311,218,'Камера')
    g.call((Y(39)+Y(40))*.5,cz(40),111,215,'Дальномер','right')
    g.call(0,cz(88),311,246,'Верхняя оптика')
    compass(86,340,'+Y')
    sidebar([('Ширина по колёсам',f(W)),('Колея по центрам',f(2*track)),('Передний кожух',f(ws(12))),('Панель с окантовкой',f(ws(25))),('Стекло панели',f(ws(27))),('Размах опор лидара',f(ws(97)))],
    [('Высота основной камеры',f(cz(41))),('Диаметр её оправы',f(ws(42))),('Ось дальномеров',f(cz(35))),('Ось нижнего излучателя',f(cz(49))),('Высота световой полосы',f(hs(34))),('Верхний объектив',f(cz(88)))],
    'Передняя панель',['Высоты центров отсчитываются от плоскости дороги. Размах фар измерен по наружным граням двух световых полос.','Детальные размеры навигационного блока приведены на листе 08.'], 'Ширина узлов','Центры и габариты оптики')
    finish()
def back_view():
    start(5,'Задний люк и оптика','М  1 : 4','ВЗГЛЯД ВДОЛЬ +X')
    g=View('back',(213,0),4,72)
    frontbase(g)
    g.h(-y(1),-Y(1),z(1),z(1),330,None,True)
    g.h(-y(56),-Y(56),z(56),z(56),311)
    g.h(-y(59),-Y(59),z(59),z(59),292)
    g.h(-y(268),-Y(268),hz,hz,104)
    g.vdim(0,H,track,-cy(125),383,None,True)
    g.vdim(0,cz(68),-track,0,58)
    g.vdim(0,hz,-track,-y(268),81)
    g.vdim(Z(56),z(56),y(56),y(56),316)
    g.vdim(Z(59),z(59),y(59),y(59),294)
    g.vdim(0,z(1),track,y(1),349)
    g.vdim(0,radius,track,track,315)
    g.center(0,cz(68),3.7)
    g.call(0,cz(68),119,218,'Камера заднего вида','right')
    g.call(-cy(76),cz(76),100,163,'Номер','right')
    g.call(-y(268)+7,hz,104,108,'Ось люка','right')
    g.call(-cy(125),cz(125),333,335,'Маяк')
    compass(88,340,'−Y')
    sidebar([('Ширина створки',f(ws(56))),('Высота створки',f(hs(56))),('Глубина панели',f(ls(56))),('Ширина уплотнителя',f(ws(55))),('Ось петли от дороги',f(hz)),('Размах пальцев петель',f(ws(268)))],
    [('Размах заднего фонаря',f(ws(59))),('Высота фонаря',f(hs(59))),('Высота камеры',f(cz(68))),('Диаметр объектива',f(ws(72))),('Ширина номера',f(ws(76))),('Высота номера',f(hs(76)))],
    'Задняя створка',['Камера и фонарь перемещаются вместе с наружной панелью. Нижний кронштейн и пальцы закреплены на корпусе.','Угол люка управляется свойством Hatch_deg. Координаты петли указаны на листе 12.'],'Створка и петли','Фонарь и маркировка')
    finish()
def flatbase(g):
    g.axis(xmin-26,0,xmax+26,0)
    for q in (-a,0,a):
        g.axis(q,-W*.5-24,q,W*.5+24)
        for t in (-track,track):g.center(q,t,3.8,1.3)
    g.h(xmin,xmax,0,0,57,'880',True)
    g.h(-a,0,-track,-track,95)
    g.h(0,a,-track,-track,95)
    g.h(-a,a,-track,-track,77,key=True)
    g.vdim(-W*.5,W*.5,-a,-a,31,key=True)
    g.vdim(-track,track,a,a,406,key=True)
def roof_view():
    start(6,'План и ширина корпуса','М  1 : 3','ВЗГЛЯД ВДОЛЬ −Z')
    g=View('top',(218,211),3)
    flatbase(g)
    g.h(X(1),x(1),y(1),y(1),323)
    g.h(X(12),x(12),y(12),y(12),323)
    g.h(X(77),x(77),y(77),y(77),342)
    g.h(cx(3),lx,0,0,361)
    g.vdim(Y(1),y(1),X(1),X(1),55)
    g.vdim(Y(12),y(12),x(12),x(12),386)
    g.vdim(Y(77),y(77),x(77),x(77),372)
    g.vdim(Y(3),y(3),cx(3),cx(3),119)
    g.center(cx(3),0,4)
    g.axis(lx,-y(254)-25,lx,y(254)+25)
    g.call(cx(3),0,146,177,'Кнопка замка')
    g.call(lx,112,239,264,'Ось крышки','right')
    g.call(cx(121),cy(121),191,153,'Мачта','right')
    compass(43,340,'+X','+Y')
    sidebar([('Полный габарит по X','880'),('Полный габарит по Y',f(W)),('Длина крышки',f(ls(1))),('Ширина крышки',f(ws(1))),('Ширина грузового короба',f(ws(0))),('Ширина кожуха',f(ws(12)))],
    [('Центр кнопки по X',f(cx(3))),('Кнопка от оси крышки',f(lx-cx(3))),('Размах шарниров',f(ws(255))),('Пятно опоры по X',f(ls(77))),('Пятно опоры по Y',f(ws(77))),('Мачта от продольной оси',f(-cy(121)))],
    'Положение модели',['Нос направлен вправо. Штрихпунктирные линии обозначают середину кузова и поперечные оси всех трёх пар колёс.','Боковые зазоры между кузовом и ступицами рассчитаны на нейтральное положение подвески.'],'Панели в плане','Замок, оптика и мачта',3)
    finish()
def base_view():
    start(7,'Щит, моторы и рычаги','М  1 : 3','ВЗГЛЯД ВДОЛЬ +Z')
    g=View('under',(218,211),3)
    flatbase(g)
    g.h(X(129),x(129),y(129),y(129),352,None,True)
    g.h(X(131),x(131),y(131),y(131),336)
    g.h(-swing,swing,193*s,193*s,320)
    g.vdim(Y(129),y(129),X(129),X(129),54)
    g.vdim(Y(131),y(131),x(131),x(131),386)
    g.vdim(Y(132),y(132),x(132),x(132),368)
    for q in [-swing,swing]:
        for t in [-193*s,193*s]:g.center(q,t,4,1.7)
    g.h(-a,-swing,-track,-193*s,112)
    g.h(swing,a,-193*s,-track,112)
    g.call(cx(131),0,152,232,'Нижняя защита','right')
    g.call(-swing,193*s,192,244,'Шарнир рычага')
    g.call(a,-track,359,146,'Ступица')
    compass(63,341,'+X','−Y')
    sidebar([('Длина кожуха днища',f(ls(129))),('Ширина кожуха',f(ws(129))),('Длина защиты',f(ls(131))),('Ширина защиты',f(ws(131))),('Рёбра от дороги',f(Z(132))),('Низ мотора с рёбрами',f(Z(139)))],
    [('Шаг шарниров по X',f(2*swing)),('Плечо рычага по X',f(swing)),('Разнос опор по Y',f(386*s)),('Высота шарниров',f(ht(164))),('Номинальный радиус',f(radius)),('Ход одной ступицы','−16 … +8')],
    'Ходовая часть',['На виде снизу правый борт находится сверху. По два кронштейна с четырьмя рычагами связывают корпус с тремя ступицами каждого борта.','Отметки низа кожуха и моторов даны отдельно, поскольку детали находятся на разных высотах.'],'Нижние панели','Подвеска',3)
    finish()

def blocknote(x0,y0,title,txt,w):
    section(x0,y0,title,w)
    note(x0,y0-12,txt,w,3.98,6.15)
def lidar_view():
    start(8,'Размеры навигационного блока','М  1 : 1')
    r=View('pod',(148,226),1)
    g=View('podfront',(432,226),1)
    text(28,366,'08.1    ПРАВЫЙ БОРТ',4.2,True,blue)
    text(310,366,'08.2    СПЕРЕДИ',4.2,True,blue)
    r.vdim(r.base,r.top,x(77),point(111,2)[0],271,None,True)
    r.vdim(r.base,pz,x(77),px,255)
    r.h(X(77),x(77),z(77),Z(77),101,None,True)
    r.h(px,ox,pz,oz,350)
    r.vdim(Z(94),z(94),px,px,36)
    r.h(X(100),x(100),pz,pz,r.Y(pz)-21)
    r.center(px,pz,43,2)
    r.center(ox,oz,8.2,2)
    vecx,vecz=math.sin(math.radians(9)),math.cos(math.radians(9))
    r.axis(ox-vecx*15,oz-vecz*15,ox+vecx*89,oz+vecz*89)
    line(r.X(ox),r.Y(oz),r.X(ox),r.Y(oz)+87,blue,.21,[2,1.3])
    r.arc(ox,oz,83,90,81)
    text(r.X(ox)+5,r.Y(oz)+90,'9°',4.5,True,red,'center')
    r.call(px-19,pz+11,80,252,'Опора','right')
    r.call(ox+2,oz+19,99,302,'Окно сканера','right')
    r.call(cx(104),cz(104),232,264,'Корпус')
    g.axis(0,g.base-6,0,g.top+14)
    g.axis(-133,pz,133,pz)
    g.center(0,cz(88),18.6,1.6)
    g.h(Y(97),y(97),pz,pz,92,None,True)
    g.h(Y(77),y(77),Z(77),Z(77),106)
    g.h(Y(81),y(81),cz(81),cz(81),346)
    g.h(Y(107),y(107),cz(107),cz(107),361)
    g.vdim(Z(77),z(81),Y(77),Y(81),292)
    g.vdim(Z(83),z(83),y(83),y(83),562)
    g.h(Y(88),y(88),cz(88),cz(88),g.Y(cz(88))-26)
    g.call(0,cz(88),490,242,'Объектив')
    g.call(0,z(110)-5,496,313,'Крышка')
    g.call(-101,pz,328,267,'Боковая опора')
    blocknote(27,76,'Посадка опоры','Центр круглого узла в боковой проекции находится на X = '+f(px)+' и Z = '+f(pz)+'. Наружный диаметр корпуса опоры '+f(hs(94))+' мм. Опора неподвижна.',164)
    blocknote(210,76,'Ось вращения','Вращается верхняя часть над основанием. Наклон оси 9° от вертикали в направлении +X. Центр задан точкой X = '+f(ox)+', Y = 0, Z = '+f(oz)+' мм.',164)
    blocknote(393,76,'Оптика','Диаметр окна лидара '+f(ws(107))+' мм. Размер по верхнему буртику '+f(ws(113))+' мм. Центр переднего объектива расположен на '+f(cz(88))+' мм над плоскостью дороги.',174)
    finish()
def rim_view():
    start(9,'Заднее правое колесо R1','М  1 : 1')
    r=View('wheel',(141,229),1)
    g=View('profile',(305,229),1)
    h=View('hub',(455,229),1)
    text(30,366,'09.1    НАРУЖНАЯ СТОРОНА',4.2,True,blue)
    text(263,366,'09.2    ПРОФИЛЬ',4.2,True,blue)
    text(366,366,'09.3    ВНУТРЕННЯЯ СТОРОНА',4.2,True,blue)
    for view,at in [(r,-a),(h,a)]:
        view.axis(at-radius-6,radius,at+radius+6,radius)
        view.axis(at,-8,at,2*radius+8)
        view.center(at,radius,6,2.2)
    g.axis(-track,0,-track,2*radius+4)
    g.axis(g.left-5,radius,g.right+5,radius)
    r.h(r.left,r.right,radius,radius,105,'Ø '+f(2*radius),True)
    r.h(X(163),x(163),radius,radius,r.Y(radius)-18,'Ø '+f(ls(163)))
    r.vdim(Z(160),z(160),-a,-a,68,'Ø '+f(hs(160)))
    r.call(-a+46,radius+57,182,339,'Боковина')
    g.h(g.left,g.right,radius,radius,105,None,True)
    g.h(Y(157),y(157),z(157),z(157),350)
    g.vdim(g.base,g.top,g.left,g.left,259,None,True)
    h.h(-x(165),-X(165),radius,radius,h.Y(radius)-20,'Ø '+f(ls(165)))
    h.h(-x(160),-X(160),radius,radius,104,'Ø '+f(ls(160)))
    h.h(-x(155),-X(155),radius,radius,350,'Ø '+f(ls(155)))
    h.call(a+17,radius+19,493,297,'Подшипник')
    h.call(a+73,radius-31,524,163,'Шина')
    blocknote(27,77,'Колесо в сборе','Диаметр по вершинам протектора '+f(2*radius)+' мм. Диаметр основы шины '+f(ls(155))+' мм. Ширина с учётом наружного колпачка '+f(g.right-g.left)+' мм.',165)
    blocknote(210,77,'Вращение','Радиус качения '+f(radius)+' мм. Один оборот соответствует '+f(2*math.pi*radius)+' мм пути. Угол в радианах равен пройденному пути, делённому на радиус.',163)
    blocknote(393,77,'Расположение','R1, R2 и R3 — правый борт от кормы к носу. L1, L2 и L3 — левый. Диаметр всех шести колёс одинаков. Для поворота на месте задайте разный ход бортов.',174)
    finish()
def open_view():
    start(10,'Положение на кадре 167','М  1 : 4','УГЛЫ ОТ ЗАКРЫТОГО ПОЛОЖЕНИЯ')
    g=View('raised',(218,0),4,72)
    wheel_axis(g)
    g.center(lx,lz,7,2.5);g.center(hx,hz,7,2.5)
    g.h(tail[0],xmax,tail[2],cz(34),42,None,True)
    g.h(hx,lx,hz,lz,56)
    g.h(tail[0],hx,tail[2],hz,105)
    g.vdim(0,lidPeak[2],a,lidPeak[0],405,None,True)
    g.vdim(0,lz,a,lx,385)
    g.vdim(0,hz,-a,hx,46)
    g.vdim(lz,lidPeak[2],lx,lidPeak[0],192)
    for x1,y1,x2,y2 in [(lx,lz,X(1),lz),(hx,hz,hx,z(55))]:
        line(g.X(x1),g.Y(y1),g.X(x2),g.Y(y2),red,.28,[4,1.6])
        if withcad:ms.add_line(g.pair(x1,y1),g.pair(x2,y2),dxfattribs={'layer':'MOTION'})
    g.arc(lx,lz,319,180,91);g.arc(hx,hz,228,90,176)
    text(g.X(lx)-66,g.Y(lz)+60,'89°',6,True,red,'center',back=True)
    text(g.X(hx)-48,g.Y(hz)+50,'86°',6,True,red,'center',back=True)
    g.call(lx,lz,338,303,'Ось крышки')
    g.call(hx,hz,129,213,'Ось люка','right')
    g.call(lidPeak[0],lidPeak[2],171,336,'Верх крышки','right')
    g.call(tail[0]+32,tail[2]-7,67,171,'Край люка','right')
    compass(68,329)
    sidebar([('Крышка, поворот по Y','+89°'),('Люк, поворот по Y','−86°'),('Длина с открытым люком',f(xmax-tail[0])),('Увеличение длины',f(xmin-tail[0])),('Верх крышки от дороги',f(lidPeak[2])),('Маяк выше крышки на',f(H-lidPeak[2]))],
    [('Крышка, X',f(lx)),('Крышка, Z',f(lz)),('Люк, X',f(hx)),('Люк, Z',f(hz)),('Между осями по X',f(lx-hx))],
    'Проверка хода',['Обе оси параллельны Y. На этом виде показаны углы демонстрационной позы при нулевом смещении кузова.','В риге каждую створку можно открыть до 90°. Красные дуги показывают направление, а пунктир обозначает исходные направления створок.'],'Контрольная поза','Координаты шарниров')
    finish()

def interior_view():
    start(11,'Размеры внутренних деталей','М  1 : 3    /    1 : 5')
    text(28,366,'11.1    ГРУЗОВОЙ ОТСЕК СВЕРХУ     /     1 : 3',4.2,True,blue)
    text(443,366,'11.2    ЗАДНЯЯ СТЕНКА     /     1 : 5',4.2,True,blue)
    g=View('hold',(230,221),3)
    r=View('service',(503,223),5)
    line(434,97,434,372,pale,.28)
    g.axis(tail[0]-12,0,xmax+8,0)
    g.axis(0,-W*.5-29,0,W*.5+22)
    g.h(X(241),x(241),y(241),y(241),327)
    g.h(X(240),x(240),y(240),y(240),343,None,True)
    g.vdim(Y(240),y(240),X(240),X(240),125,None,True)
    g.vdim(Y(241),y(241),x(241),x(241),302)
    g.vdim(Y(270),y(270),tail[0]+15,tail[0]+15,24)
    g.h(tail[0],xmax,tail[1],0,102,None,True)
    g.h(X(242),x(242),Y(242),Y(242),117)
    g.call(cx(241),cy(241)+33,184,257,'Вкладыш','right')
    g.call(cx(240),Y(240),189,178,'Контур уплотнения')
    g.call(tail[0]+82,114,49,302,'Люк','right')
    r.axis(0,0,0,1192)
    r.h(-y(259),-Y(259),Z(259),Z(259),93)
    r.h(-y(260),-Y(260),z(260),z(260),222)
    r.vdim(Z(259),z(259),-y(259),-y(259),445)
    r.vdim(Z(260),z(260),y(260),y(260),559)
    emblem=rotated([251],lx,lz,89)
    center_z=(emblem[:,2].max()+emblem[:,2].min())*.5
    r.h(Y(251),y(251),center_z,center_z,353)
    r.call(0,cz(262),526,260,'Фиксатор')
    blocknote(27,75,'Дно грузового отсека','Габариты вкладыша '+f(ls(241))+' × '+f(ws(241))+' мм. Длина рифления '+f(ls(242))+' мм. Расстояние от верхней кромки уплотнения до верха рёбер '+f(z(240)-z(242))+' мм.',177)
    blocknote(222,75,'Уплотнение','Наружный контур '+f(ls(240))+' × '+f(ws(240))+' мм. Скругления, уклон стенок и выступы крышки уменьшают доступное пространство. Габариты вкладыша не задают предельный размер посылки.',174)
    blocknote(413,75,'Сервисный узел','Рамка '+f(ws(259))+' × '+f(hs(259))+' мм. Съёмный блок '+f(ws(260))+' × '+f(hs(260))+' мм. На виде справа створки открыты, как на листе 10.',158)
    finish()
def pivots_view():
    start(12,'Система координат Blender','М  1 : 1   /   узел')
    text(30,365,'12.1    ЛИДАР СВЕРХУ     /     1 : 1',4.25,True,blue)
    g=View('podtop',(147,217),1)
    g.axis(g.left-10,0,g.right+8,0)
    g.axis(ox,-134,ox,134)
    g.center(ox,0,7,2.1)
    g.h(g.left,g.right,-y(77),-y(77),71,None,True)
    g.vdim(g.base,g.top,px,px,31,None,True)
    g.vdim(Y(81),y(81),x(81),x(81),261)
    g.h(px,ox,0,0,353)
    g.call(ox,0,92,263,'Центр оси','right')
    g.call(px,-y(97),92,109,'Опора','right')
    line(277,41,277,373,pale,.3)
    section(291,365,'12.2    Координаты центров в исходной позе, мм',277)
    block=[('Задние ступицы  /  R1, L1',-a,track,radius,'Y'),('Средние ступицы  /  R2, L2',0,track,radius,'Y'),('Передние ступицы  /  R3, L3',a,track,radius,'Y'),
           ('Задние рычаги',-swing,193*s,ht(164),'Y'),('Передние рычаги',swing,193*s,ht(164),'Y'),('Крышка',lx,0,lz,'+Y'),('Задний люк',hx,0,hz,'−Y'),('Лидар',ox,0,oz,'Z местная')]
    for j,(label,xx,yy,zz,axis) in enumerate([('Узел','X','Y','Z','Ось')]+block):
        y0=349-j*13.4
        if not j:rect(291,y0-4,277,11,ink)
        elif j%2==0:rect(291,y0-4,277,12.8,bg)
        color=white if not j else ink
        text(295,y0,label,4.35,not j,color)
        for pos,q in [(433,xx),(477,yy),(521,zz)]:
            v=q if not j else ('±' if q==yy and pos==477 and q!=0 else '')+f(q)
            text(pos,y0,v,4.37,True,color,'right')
        text(563,y0,axis,4.17,not j,color,'right')
    note(291,224,'Знак координаты Y у правого борта отрицательный, у левого положительный. В начале координат сходятся продольная ось, плоскость средней пары колёс и уровень дороги.',274,4.1,6.45)
    section(291,197,'12.3    Свойства контроллера HP_CTRL_A122 или LP_CTRL_A122',277)
    defs=[
      ('Travel_mm','Перемещение по X с вращением шести колёс.'),
      ('Roll_mm','Дополнительный путь для вращения без смещения корпуса.'),
      ('Trim_*_deg','Поправка угла отдельного колеса.'),
      ('Lift_*_mm','Ход выбранной ступицы от −16 до +8 мм. Рычаги следуют за ней.'),
      ('Body_mm','Высота кузова относительно начального положения.'),
      ('Lidar_deg','Поворот вокруг оси, наклонённой к носу на 9°.'),
      ('Lid_deg','Крышка от 0 до 90° вокруг положительной Y.'),
      ('Hatch_deg','Задняя створка от 0 до 90° вокруг отрицательной Y.')]
    for j,(lab,desc) in enumerate(defs):
        v=183-j*12.7;text(291,v,lab,4.12,True,blue)
        text(349,v,desc,4.02,False,ink,maxw=217)
        line(291,v-4.3,568,v-4.3,pale,.18)
    note(291,70,'Вместо * подставьте R1, R2, R3, L1, L2 или L3. На кадре 167 сцены 04 MOTION крышка поднята на 89°, задний люк открыт на 86°. FBX Motion содержит запечённые трансформации.',277,4.08,6.3)
    text(28,45,'Вид вдоль −Z. Ось сканера пересекает основание в точке X = '+f(ox)+' мм, Y = 0.',3.7,False,mute,maxw=230)
    finish()
def tables():
    with (dest/'A122-Parts.csv').open('w',newline='',encoding='utf-8-sig') as file:
        w=csv.writer(file,delimiter=';')
        w.writerow(['detail','id','section','group','material','vertices','quads','Xmin_mm','Ymin_mm','Zmin_mm','Xmax_mm','Ymax_mm','Zmax_mm','length_X_mm','width_Y_mm','height_Z_mm','basis'])
        for detail,folder in [('High',geo),('Low',geo/'lod')]:
            for i,it in enumerate(json.loads((folder/'index.json').read_text())):
                with np.load(folder/'mesh'/it['src']) as m:
                    v=(m['v'].astype(float)-[0,0,floor])*s
                b1=v.min(0);b2=v.max(0)
                w.writerow([detail,i,it['section'],it['name'],it['mat'],it['nv'],it['nf']]+[f(q,3).replace('−','-') for q in [*b1,*b2,*(b2-b1)]]+['Расчёт по сетке'])
    with (dest/'A122-Pivots.csv').open('w',newline='',encoding='utf-8-sig') as file:
        w=csv.writer(file,delimiter=';')
        w.writerow(['joint','parent','X_mm','Y_mm','Z_mm','motion_axis','property','unit','min','max','basis'])
        def rec(name,parent,xx,yy,zz,axis,prop='',unit='',limits=('','')):
            w.writerow([name,parent]+[f(q,5).replace('−','-') for q in [xx,yy,zz]]+[axis,prop,unit,*limits,'Расчёт по ригу'])
        rec('CTRL_A122','',0,0,0,'root')
        rec('Hull','CTRL_A122',0,0,0,'X, Z','Travel_mm, Body_mm','mm')
        rec('Lid','Hull',lx,0,lz,'+Y','Lid_deg','deg',(0,90))
        rec('Hatch','Hull',hx,0,hz,'-Y','Hatch_deg','deg',(0,90))
        rec('Lidar_Axis_09deg','Hull',ox,0,oz,'+9 deg Y fixed')
        rec('Scanner','Lidar_Axis_09deg',ox,0,oz,'local Z','Lidar_deg','deg')
        for side,signum in [('R',-1),('L',1)]:
            for j,xx in enumerate((-a,0,a)):
                k=side+str(j+1)
                rec('Lift.'+k,'Hull',xx,signum*track,radius,'Z','Lift_'+k+'_mm','mm',(-16,8))
                rec('Wheel.'+k,'Lift.'+k,xx,signum*track,radius,'Y','Travel_mm, Roll_mm, Trim_'+k+'_deg','mm, mm, deg')
            for j,(xx,dst) in enumerate([(-swing,1),(-swing,2),(swing,2),(swing,3)]):
                rec('Arm.'+side+str(j+1),'Hull',xx,signum*193*s,ht(164),'Y','Lift_'+side+str(dst)+'_mm','mm',(-16,8))
if __name__=='__main__':
    tables()
    for draw in [cover,right_view,left_view,front_view,back_view,roof_view,base_view,lidar_view,rim_view,open_view,interior_view,pivots_view]:
        print(draw.__name__,flush=True)
        draw()
    pdf.save()
    print('views',View.serial,'dimension entities',countdims,flush=True)
    if withcad:
        zoom.extents(ms,factor=1.05)
        doc.saveas(str(dest/'A122-Views.dxf'))
    print('Sheets written to',dest,flush=True)
