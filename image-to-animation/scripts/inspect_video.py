"""Decode locally with FFmpeg, flag candidates for visual review, and check delivery settings."""
import argparse, json, subprocess as sp, shutil, sys, math
from fractions import Fraction
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description="检查本地成片的解码、帧数、尺寸和音轨，标出疑似黑场与长静帧。")
    p.add_argument('video',type=Path)
    p.add_argument('--plan',type=Path,help='可选的 plan.json。对照帧数与帧率。')
    p.add_argument('--size',help='如 1920x1080')
    p.add_argument('--audio',action='store_true',help='要求有音轨')
    p.add_argument('--hold',type=float,default=.55,help='标注持续低变化的秒数')
    p.add_argument('--out',type=Path,help='可选的报告路径。不会覆盖旧文件。')
    a=p.parse_args()
    if not a.video.is_file():p.error("找不到视频")
    if not all(shutil.which(k) for k in ('ffprobe','ffmpeg')):p.error("需要 FFmpeg 和 ffprobe")
    if a.out and a.out.exists():p.error("请指定新的报告路径")
    if not math.isfinite(a.hold) or a.hold<=0:p.error("检查时长必须大于零")
    path=str(a.video.resolve())
    try:
        streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
        v=next(s for s in streams if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic'))
        rate=float(Fraction(v['avg_frame_rate']))
        if rate<=0:raise ValueError
        plan=json.loads(a.plan.read_text(encoding="utf-8")) if a.plan else None
    except (KeyError, ValueError, OSError, ZeroDivisionError, StopIteration,sp.CalledProcessError):
        p.error("无法读取有效的视频轨、帧率或计划文件")
    audio=any(s['codec_type']=='audio' for s in streams)
    size=f"{v['width']}x{v['height']}"
    notes=[];errors=[]
    if a.audio and not audio:errors.append("缺少音轨")
    if a.size and a.size.lower()!=size:errors.append("尺寸不符")
    if v['avg_frame_rate']!=v.get('r_frame_rate'):notes.append("可能是可变帧率，时间按平均帧率估算")
    # Count decoded frames without duplicating or dropping them on older FFmpeg builds.
    help_text=sp.check_output(['ffmpeg','-hide_banner','-h','full'],stderr=sp.STDOUT)
    sync=['-fps_mode','passthrough'] if b'-fps_mode' in help_text else ['-vsync','0']
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',path,
         '-map','0:'+str(v['index']),'-filter_threads','2','-vf','scale=80:45:flags=area,format=gray',
         *sync,'-f','rawvideo','pipe:1']
    n=0;last=None;hold=None;black=None;ranges=[]
    def finish(kind,start,stop):
        if start is not None and (kind=='near_black' or stop-start>=max(2,round(a.hold*rate))):
            ranges.append(dict(kind=kind,first=start,last=stop-1,seconds=round(start/rate,3)))
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        while True:
            img=proc.stdout.read(3600)
            if not img:break
            if len(img)!=3600:
                errors.append("不完整的解码帧")
                break
            if sum(img)/3600<6:
                if black is None:black=n
            else:
                finish("near_black",black,n);black=None
            if last is not None and sum(abs(x-y) for x,y in zip(img,last))/3600<.18:
                if hold is None:hold=n-1
            else:
                finish("low_change",hold,n);hold=None
            last=img;n+=1
        if proc.wait() or not n:errors.append("解码失败")
    finish("near_black",black,n);finish("low_change",hold,n)
    if plan:
        if n!=plan.get('frames'):errors.append("帧数与计划不符")
        if abs(rate-float(plan.get('fps',0)))>.001:errors.append("帧率与计划不符")
    if str(v.get("nb_frames","")).isdigit() and int(v["nb_frames"])!=n:errors.append("容器和实际解码帧数不符")
    if ranges:notes.append("逐段确认是否为有意停留、暗场或淡出。")
    report=dict(file=a.video.name,frames=n,size=size,fps=round(rate,5),duration_estimate=round(n/rate,3),
                audio_present=audio,review=ranges,notes=notes,errors=errors)
    out=json.dumps(report,ensure_ascii=False,indent=2)
    if a.out:
        with a.out.open('x',encoding='utf-8') as f:f.write(out+'\n')
    print(out)
    return 1 if errors else 0
if __name__=='__main__':
    sys.exit(main())
