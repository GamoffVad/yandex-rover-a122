"""Animated vector panel driven by frame samples from the A-122 test rig."""
from pathlib import Path
import math, json, os, sys, gzip, csv
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
root=Path(os.environ.get('A122_PREVIEW','preview'))
raw=Path(os.environ.get('A122_FRAMES',str(root/'frames')))
geo=Path(os.environ.get('A122_GEOMETRY','.'))
items=json.loads((geo/'index.json').read_text())
units=json.loads((geo/'units.json').read_text())
s=units['mm_per_unit']
def z(q):return (q-units['bounds'][0][2])*s
def fonts():
    families=[(Path(os.getenv('WINDIR','Windows'))/'Fonts',['segoeui.ttf','seguisb.ttf','segoeuib.ttf','consola.ttf']),
              (Path('/usr/share/fonts/truetype/dejavu'),['DejaVuSans.ttf','DejaVuSans-Bold.ttf','DejaVuSans-Bold.ttf','DejaVuSansMono.ttf'])]
    for folder,files in families:
        if all((folder/n).exists() for n in files):
            for face,n in zip('RSBM',files):
                pdfmetrics.registerFont(TTFont(face,str(folder/n)))
            return
    raise FileNotFoundError('Segoe UI and Consolas or DejaVu Sans and DejaVu Sans Mono')
fonts()
axes=[('Roll_mm','mm'),('Angle_R1','deg'),('Lidar_deg','deg'),('Lid_deg','deg'),('Hatch_deg','deg')]
axes+=[('Lift_'+side+str(i)+'_mm','mm') for side in ['R','L'] for i in [1,2,3]]
data={i:json.loads(p.read_text()) for i in range(1,241) if (p:=raw/('%04d.json'%i)).exists()}
assert 1 in data and 167 in data
proof=len(sys.argv)>1
frames=[int(i) for i in sys.argv[1:]] if proof else list(range(1,241))
if not proof:
    assert len(data)==240
    with (root/'A122-Motion.csv').open('w',newline='',encoding='utf-8-sig') as file:
        w=csv.writer(file,delimiter=';')
        w.writerow(['frame','time_s','camera']+[n for n,_ in axes])
        for no,p in data.items():
            w.writerow([no,('%.6f'%((no-1)/24)).replace('.',','),p['camera'].split('|')[-1].strip()]+[('%.5f'%p[n]).replace('.',',') for n,_ in axes])
pdf=Canvas(str(root/('Proof.pdf' if proof else 'Panel.pdf')),pagesize=(960,1080),invariant=True,pageCompression=1)
pdf.setAuthor('A-122');pdf.setTitle('A-122  /  Кинематика')
bg='#111D29';ink='#F4F7FA';muted='#A9BED0';gray='#7793A8';separator='#354858';ghost='#4F687B';cyan='#50D8D6';orange='#FF744E'
def stroke(c,w):
    pdf.setStrokeColor(HexColor(c))
    pdf.setLineWidth(w)
def fill(c):pdf.setFillColor(HexColor(c))
def txt(x,y,msg,sz=20,face='R',col=ink,align='l'):
    fill(col)
    pdf.setFont(face,sz)
    if align=='l':pdf.drawString(x,y,msg)
    if align=='r':pdf.drawRightString(x,y,msg)
    if align=='c':pdf.drawCentredString(x,y,msg)
def line(a,b,c,d,col=separator,w=1):
    stroke(col,w);pdf.line(a,b,c,d)
def box(a,b,w,h,col):
    fill(col);pdf.rect(a,b,w,h,fill=1,stroke=0)
def dot(a,b,r,col):
    fill(col);pdf.circle(a,b,r,fill=1,stroke=0)
def draw(points,col,w=1):
    p=pdf.beginPath()
    p.moveTo(*points[0])
    for xy in points[1:]:p.lineTo(*xy)
    stroke(col,w);pdf.drawPath(p,fill=0,stroke=1)
def shape(loops,inside,outline,lw):
    p=pdf.beginPath()
    for points in loops:
        p.moveTo(*points[0])
        for xy in points[1:]:p.lineTo(*xy)
        p.close()
    stroke(outline,lw)
    if inside:fill(inside)
    pdf.drawPath(p,fill=int(bool(inside)),stroke=1,fillMode=0)
mats={'Porcelain ABS':'#D2E0E7','Porcelain shadow':'#B7CBD5','Wordmark':'#1F3448','Signal red':orange,'Liner red':'#FB8E6A','Beacon':orange,'Flag light':'#FFA287','Basalt ABS':'#3B566B','Hub':'#395368','Tire':'#182838','Sidewall':'#273C4F','Tread':'#425D73','Running light':cyan,'Warm white':ink,'Light guide':cyan,'Blue optics':cyan,'Lidar window':'#31A6AD','Stop lamp':orange,'EPDM':'#233647','Brushed aluminium':'#D3DFE8','LED dots':'#4EB1B8'}
for name in ['Chassis','Lid','Door','Mast','Tyre']:
    d=json.load(gzip.open(root/'layers'/(name+'.json.gz'),'rt'))
    pdf.beginForm(name,-950,-201,600,1300)
    pdf.setLineJoin(1);pdf.setLineCap(1)
    for k,loops in d['visible'].items():
        mat=items[int(k)]['mat']
        shape(loops,mats.get(mat,'#425F76'),'#162A3C',1.85)
    shape(d['outline'],None,'#B3CBDA',2.45)
    pdf.endForm()
def val(x,n=1):
    if abs(x)<.04:x=0
    return (('%.'+str(n)+'f')%x).replace('.',',')
def pathAt(k):
    if k in data:return data[k]
    if not proof:raise ValueError(k)
    j=min(data,key=lambda q:abs(q-k))
    return data[j]
def sketch(d):
    scale=.404
    xx,yy=372,382
    line(54,yy,565,yy,ghost,1.3)
    for j in range(15):
        for i in range(13):
            dot(64+40*i,409+30*j,.78,separator)
    txt(56,828,'ПРАВЫЙ БОРТ',17,'S',muted)
    line(58,801,103,801,muted,1.4)
    draw([(96,806),(104,801),(96,796)],muted,1.4)
    txt(117,795,'+X',17,'M',muted)
    pdf.saveState();pdf.translate(xx,yy);pdf.scale(scale,scale)
    pdf.doForm('Chassis')
    for name,pivotx,pivotz,ang,color in [('Lid',121.5*s,z(624.8),-d['Lid_deg'],cyan),('Door',-468*s,z(252),d['Hatch_deg'],orange)]:
        pdf.saveState()
        pdf.translate(pivotx,pivotz);pdf.rotate(ang);pdf.translate(-pivotx,-pivotz)
        pdf.doForm(name);pdf.restoreState()
        if d['frame']>=94 and d['frame']<232:
            dot(pivotx,pivotz,11,bg);dot(pivotx,pivotz,7,color)
    pdf.doForm('Mast')
    for i,axis in enumerate((-288,0,288)):
        joint='R'+str(i+1)
        level=d['Lift_'+joint+'_mm']
        x=axis*s;h=z(111.4)+level
        pdf.saveState();pdf.translate(x,h);pdf.rotate(-d['Angle_'+joint])
        pdf.translate(288*s,-z(111.4))
        pdf.doForm('Tyre');pdf.restoreState()
        angle=math.radians(90-d['Angle_'+joint])
        line(x+22*math.cos(angle),h+22*math.sin(angle),x+38*math.cos(angle),h+38*math.sin(angle),cyan,5)
    pdf.restoreState()
    txt(56,321,'ХОД СТУПИЦ',16,'S',muted)
    txt(56,296,'мм',17,'M',gray)
    for i,axis in enumerate((-288,0,288)):
        code='R'+str(i+1);x=xx+axis*s*scale;level=d['Lift_'+code+'_mm']
        txt(x,343,code,17,'M',muted,'c')
        txt(x,309,('+' if level>.049 else '')+val(level),25,'S',cyan if level>.05 else ink,'c')
        box(x-35,295,70,3,separator)
        if level>0:box(x-35,295,70*level/8,3,cyan)
def readouts(d):
    for j,(nm,prop,lim,col) in enumerate([('Поворот колёс','Angle_R1',360,cyan),('Вращение лидара','Lidar_deg',1440,cyan),('Крышка','Lid_deg',90,cyan),('Задний люк','Hatch_deg',90,orange)]):
        y0=825-143*j
        txt(614,y0,nm,23,'R',muted)
        q=d[prop]
        txt(614,y0-59,val(q)+'°',48,'S',ink)
        box(614,y0-85,278,4,separator)
        if q>.01:box(614,y0-85,278*min(1.,q/lim),4,col)
def graph(d):
    df=d['frame']
    txt(56,222,'Открывание',24,'S')
    for i,(tag,c) in enumerate([('Крышка',cyan),('Задний люк',orange)]):
        x0=553+i*163;line(x0,229,x0+24,229,c,3.8)
        txt(x0+34,222,tag,19,'S',muted)
    x0=111;y0=90;sz=785
    for v in [0,45,90]:
        y=y0+v
        line(x0,y,x0+sz,y,separator,1)
        txt(x0-10,y-6,str(v)+'°',17,'M',muted,'r')
    def at(f):return x0+(f-1)*sz/239
    for i in [0,2,4,6,8,10]:
        x=x0+sz*(i/10.)
        line(x,y0-2,x,y0+91,separator,1)
        txt(x,y0-30,str(i)+(' с' if i==10 else ''),17,'M',muted,'c')
    for k,col,trace in [('Lid_deg',cyan,'#355C68'),('Hatch_deg',orange,'#73493C')]:
        pts=[(at(i),y0+pathAt(i)[k]) for i in range(1,241)]
        draw(pts,trace,2.4)
        if df>1:draw(pts[:df],col,3.4)
    line(at(df),y0-5,at(df),y0+99,ink,1.5)
    for k,col in [('Lid_deg',cyan),('Hatch_deg',orange)]:
        dot(at(df),y0+d[k],6.1,bg);dot(at(df),y0+d[k],4.7,col)
for no in frames:
    d=data[no]
    pdf.setLineCap(1);pdf.setLineJoin(1)
    box(0,0,960,1080,bg)
    box(55,1004,7,28,orange)
    txt(80,1005,'A-122',28,'B')
    txt(195,1007,'ПРОВЕРКА МЕХАНИЗМОВ',19,'S',muted)
    txt(896,1006,'КАДР   %03d / 240'%no,21,'M',muted,'r')
    line(56,975,896,975,separator,1.4)
    title='Колёса и подвеска' if no<65 or no>=232 else 'Вращение лидара' if no<94 else 'Крышка и задний люк'
    txt(54,901,title,52,'B')
    txt(896,912,'24 кадра/с',20,'S',muted,'r')
    sketch(d)
    readouts(d)
    line(56,262,896,262,separator,1.3)
    graph(d)
    pdf.showPage()
pdf.save()
print('Panel frames',len(frames))
