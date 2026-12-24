from pathlib import Path
import csv,math,json,sys,os
import ezdxf
from pypdf import PdfReader
folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../drawings')
p=PdfReader(folder/'A122-Drawings.pdf')
assert len(p.pages)==12 and len(p.outline)==12
for i,page in enumerate(p.pages,1):
    assert abs(float(page.mediabox.width)*25.4/72-594)<.02
    assert abs(float(page.mediabox.height)*25.4/72-420)<.02
    t=page.extract_text()
    assert 'рассчитаны по модели' in t and 'A-122' in t and len(t)>390,(i,len(t))
    assert '\ufffd' not in t
assert len(p.pages[0]['/Annots'])==14
print("PDF OK - A2, 12 pages and bookmarks, all links, text",flush=True)
d=ezdxf.readfile(folder/'A122-Views.dxf')
assert d.units==4
m=d.modelspace()
dims=m.query('DIMENSION')
print('DXF',d.dxfversion,len(dims),'linear dimensions',len(m.query('LWPOLYLINE')),'polylines',flush=True)
assert len(dims)>=120
mm=[q.get_measurement() for q in dims]
for size in (880,549.99344,1168.24589,1177.7354,553.066,276.533,477.4035,215.0847,250.5222,149.7887):
    error=min(abs(v-size) for v in mm)
    assert error<.02,(size,error)
for q in dims:
    assert q.dxf.layer=='DIMENSIONS'
    assert q.dxf.geometry in d.blocks
    assert any(e.dxftype() in ('MTEXT','TEXT') for e in d.blocks[q.dxf.geometry])
assert len(m.query('TEXT'))==15
audit=d.audit()
print('DXF audit',len(audit.errors),'errors',len(audit.fixes),'fixes')
if audit.fixes:print([(e.code,e.message) for e in audit.fixes[:5]])
assert not audit.errors
with (folder/'A122-Parts.csv').open(encoding='utf-8-sig',newline='') as h:
    parts=list(csv.DictReader(h,delimiter=';'))
    assert len(parts)==340
    for level,count in [('High',1230678),('Low',24954)]:
        group=[q for q in parts if q['detail']==level]
        assert sum(int(q['quads']) for q in group)==count
        for axis,w in zip('XYZ',[880,549.9934,1168.2459]):
            dim=max(float(q[axis+'max_mm'].replace(',','.')) for q in group)-min(float(q[axis+'min_mm'].replace(',','.')) for q in group)
            assert abs(dim-w)<.002
with (folder/'A122-Pivots.csv').open(encoding='utf-8-sig',newline='') as h:
    joints=list(csv.DictReader(h,delimiter=';'))
    assert len(joints)==26 and len(set(q['joint'] for q in joints))==26
    assert all(not q['parent'] or q['parent'] in set(j['joint'] for j in joints) for q in joints)
print("Tables OK - 340 part groups, 26 nodes")
