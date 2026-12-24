"""Compose 240 frames and write a silent 1080p H.264 reel. Needs FFmpeg and Poppler."""
import math,sys,subprocess as sp,os,json
from pathlib import Path
out=Path(os.environ.get('A122_PREVIEW','preview')).resolve()
raw=Path(os.environ.get('A122_FRAMES',str(out/'frames'))).resolve()
stills=out/'panel'
stills.mkdir(exist_ok=True)
movie=out/'A122-Motion.mp4'
if movie.exists():raise FileExistsError(movie)
for i in range(1,241):
    n=f'{i:04d}'
    png=raw/(n+'.png')
    with png.open('rb') as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n'
        f.seek(-8,2)
        assert f.read(4)==b'IEND'
    sample=json.loads((raw/(n+'.json')).read_text())
    assert sample['frame']==i
    assert all(-.02<=sample[k]<=90.02 for k in ['Lid_deg','Hatch_deg'])
    assert all(-16.01<=sample['Lift_'+c+'_mm']<=8.01 for c in ('R1','R2','R3','L1','L2','L3'))
    assert abs(sample['Angle_R1']-math.degrees(sample['Roll_mm']/107.54236))<.01
    if i==167:assert abs(sample['Lid_deg']-89)<.01 and abs(sample['Hatch_deg']-86)<.01
    if i==240:assert abs(sample['Angle_R1']-360)<.01 and abs(sample['Lidar_deg']-1440)<.01
print('Frame data and poses verified',flush=True)
sp.run([sys.executable,str(Path(__file__).with_name('motion_panel.py'))],check=True)
sp.run(['pdftoppm','-r','72','-png',str(out/'Panel.pdf'),str(stills/'view')],check=True)
assert all((stills/('view-%03d.png'%i)).exists() for i in range(1,241))
print('Panel rasterization complete',flush=True)
sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n',
    '-framerate','24','-start_number','1','-i',str(raw/'%04d.png'),
    '-framerate','24','-start_number','1','-i',str(stills/'view-%03d.png'),
    '-filter_complex','[0:v]format=rgb24[real];[1:v]format=rgb24[panel];[real][panel]hstack=inputs=2:shortest=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[out]',
    '-map','[out]','-an','-vcodec','libx264','-threads','4','-preset','medium','-profile:v','high','-crf','15',
    '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-movflags','+faststart','-frames:v','240','-metadata','title=A-122 | Проверка механизмов',str(movie)],check=True)
meta=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(movie)]))
assert len(meta['streams'])==1
stream=meta['streams'][0]
assert (stream['width'],stream['height'])==(1920,1080)
assert stream['codec_name']=='h264' and int(stream['nb_frames'])==240 and stream['avg_frame_rate']=='24/1' and abs(float(stream['duration'])-10)<.0001
sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
print('Verified',movie.name,movie.stat().st_size)
