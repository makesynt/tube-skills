"""Validate every film and write inspection grids from the actual encoded stream."""
import numpy as np
import json, subprocess as sp, sys
from pathlib import Path
name=sys.argv[1]
n=int(sys.argv[2])
f=name+'.mp4'
run=lambda *arg:sp.check_output(list(arg))
probe=json.loads(run('ffprobe','-hide_banner','-v','error','-show_streams','-of','json',f))
video=probe['streams'][0]
assert len(probe["streams"])==1 and video['codec_name']=='h264' and video['color_space']=='bt709'
assert (video['width'],video['height'],video['r_frame_rate'])==(1920,1080,'24/1')
assert int(video['nb_frames'])==n and abs(float(video['duration'])-n/24)<.0001
raw=run('ffmpeg','-nostdin','-v','error','-threads','6','-xerror','-i',f,'-filter_threads','4','-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-')
x=np.frombuffer(raw,dtype=np.uint8).reshape(n,180,320).astype('float32')
mean=x.mean((1,2))
diff=np.abs(np.diff(x,axis=0)).mean((1,2))
d={'video':f,'seconds':n/24,'size':[1920,1080],'frame_rate':24,'frames':n,'darkest':float(mean.min()),'brightest':float(mean.max()),'min_change':float(diff.min()),'largest_changes':[int(k+1) for k in np.argsort(-diff)[:14]],'gpu':Path('render.log').read_text().splitlines()[0]}
print(d,flush=True)
Path(name+'.json').write_text(json.dumps(d,indent=2))
assert mean.min()>19 and mean.max()<229 and x.std((1,2)).min()>10 and diff.min()>.17
def sheet(seq,layout,w,out):
 what='+'.join('eq(n,%d)'%k for k in seq)
 run('ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-y','-threads','6','-i',f,'-filter_threads','4','-vf',f"select='{what}',scale={w}:-2:flags=lanczos,tile={layout}:padding=3:color=0x161426",'-frames:v','1','-q:v','1',out+'.jpg')
if n==696:
 sheet([21,97,210,274,323,410,497,595,678],'3x3',568,'Preview')
 sheet([225,228,230,232,234,236,239,241,454,456,458,460,462,464,467,469],'4x4',375,'Transitions')
else:
 station=name=='Dusk-Station'
 points=[7,49,55,56,69,70,85,103,104,137,150,151,175,190,207,239] if station else [0,29,57,58,85,103,104,117,130,151,152,170,199,200,216,239]
 sheet(points,'4x4',410,name+'-Shots')
 sheet([45,93,132,194] if station else [42,96,137,222],'2x2',740,name+'-Preview')
