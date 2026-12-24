from pathlib import Path
import numpy as np,json
pool=json.load(open('index.json'))
bound=[]
for x in pool:
    p=np.load('mesh/'+x['src'])['v']
    bound.append([p.min(0).tolist(),p.max(0).tolist()])
b=np.asarray(bound);bottom=b[:,0].min(0);top=b[:,1].max(0)
scale=880/(top[0]-bottom[0])
d=dict(length=880,source='https://autonomy.yandex.ru/products/robot',mm_per_unit=float(scale),bounds=[bottom.tolist(),top.tolist()],whd=((top-bottom)*scale).tolist())
print(d)
Path('units.json').write_text(json.dumps(d,indent=2))
Path('parts-bounds.json').write_text(json.dumps(bound))
