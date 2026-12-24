"""Independent, occlusion-correct silhouettes for each rigid body in the animated drawing."""
import time,os
from pathlib import Path
import project122 as p
p.args=[]
p.start=time.time()
p.output=Path(os.environ.get('A122_PREVIEW','preview'))/'layers'
p.output.mkdir(parents=True,exist_ok=True)
mast=set(range(117,129))
wheel=set(range(155,239))
skip=wheel|mast|p.rotating_lid|p.rear_door
for name,ids in [('Chassis',set(range(273))-skip), ('Lid',p.rotating_lid),('Door',p.rear_door),('Mast',mast),('Tyre',set(range(155,169)))]:
    p.group(sorted(ids),False,[(name,'right',2.5)])
