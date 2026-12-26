"""Verify the delivered bitstream frame by frame and generate the edit contact sheets."""
import numpy as np
import subprocess as sp,json
from pathlib import Path
video='Rain-Crossing-V2.mp4'
data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',video]))
v=data['streams'][0]
assert v['codec_name']=='h264' and (v['width'],v['height'])==(1920,1080) and v['r_frame_rate']=='24/1'
assert int(v['nb_frames'])==240 and abs(float(v['duration'])-10.0)<.0001
b=sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-threads','5','-i',video,'-filter_threads','4','-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-'])
im=np.frombuffer(b,dtype=np.uint8).reshape(-1,180,320).astype(np.float32)
diff=np.abs(np.diff(im,axis=0)).mean((1,2))
stdev=im.std((1,2))
cuts=[36,68,118,158]
assert len(im)==240 and stdev.min()>12 and diff.min()>.42
checks={'device':Path('render.log').read_text().splitlines()[0],'frames':len(im),'duration':float(v['duration']),'resolution':[1920,1080],'cuts':cuts,'delta_smallest':round(float(diff.min()),2),'biggest_changes':[(int(i+1),round(float(diff[i]),2)) for i in np.argsort(-diff)[:10]],'mean_range':[float(f(im.mean((1,2)))) for f in [min,max]],'std_min':float(stdev.min())}
print(checks)
Path('quality.json').write_text(json.dumps(checks,indent=2))
def grid(frames,layout,w,target):
 sel='+'.join('eq(n,%d)'%n for n in frames)
 sp.run(['ffmpeg','-v','error','-y','-nostdin','-threads','4','-i',video,'-filter_threads','3','-vf',f"select='{sel}',scale={w}:-2:flags=lanczos,tile={layout}:padding=3:color=0x081425",'-frames:v','1','-q:v','1',target],check=True)
grid([0,16,34,35,36,46,59,67,68,84,102,117,118,129,148,157,158,161,168,176,188,207,222,239],'4x6',400,'cuts.jpg')
grid([16,52,99,129,182,233],'2x3',706,'Rain-Preview-V2.jpg')
grid(list(range(36,68,2)),'4x4',350,'feet.jpg')
grid([68,74,79,81,82,83,84,85,86,87,88,89,94,102,108,117],'4x4',352,'eyes.jpg')
print('OK')
