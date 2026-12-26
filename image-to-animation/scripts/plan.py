"""Build a first-pass edit and a list of check frames from the director's observations."""
import argparse, json, hashlib, math
from pathlib import Path

def ratio_list(x):
    try:
        a,b,c=map(float,x.split(','))
        if all(math.isfinite(v) and v>0 for v in (a,b,c)):
            return (a,b,c)
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("请给三个大于零的镜头权重，例如 3,4,3")

def main():
    parser=argparse.ArgumentParser(description='从观察记录生成三镜草案和逐帧检查清单。脚本不负责图像识别或生成。')
    parser.add_argument('--image',required=True,type=Path,help='原始图像文件')
    for key,desc in [('subject','主体'),('action','主要动作'),('anchor','保持不变的特征'),('reveal','动作结束时要看到的结果')]:
        parser.add_argument('--'+key,required=True,help=desc)
    parser.add_argument('--missing',default='检查遮挡背后与取景范围外的缺口',help='需要依据参考补齐的内容')
    parser.add_argument('--duration',type=float,default=10)
    parser.add_argument('--fps',type=int,default=24)
    parser.add_argument('--weights',type=ratio_list,default='3,4,3',help='三镜相对时长，例如 2,5,3')
    parser.add_argument('--out',type=Path,required=True,help='新目录，拒绝覆盖原有目录')
    p=parser.parse_args()
    if not p.image.is_file() or not p.image.stat().st_size:
        parser.error("找不到原图，或文件为空")
    if not 1<=p.duration<=3600 or not 6<=p.fps<=240:
        parser.error("时长需在 1 到 3600 秒之间，帧率为 6 到 240 的整数")
    if any(not s.strip() for s in (p.subject,p.action,p.anchor,p.reveal)):
        parser.error("主体、动作、特征和结果不能为空")
    sha=hashlib.sha256()
    with p.image.open('rb') as h:
        for part in iter(lambda:h.read(1024*128),b''):
            sha.update(part)
    count=round(p.duration*p.fps)
    ticks=[0]+[round(count*sum(p.weights[:i])/sum(p.weights)) for i in (1,2)]+[count]
    if any(b-a<2 for a,b in zip(ticks,ticks[1:])):
        parser.error("镜头过短，请重新分配时长")
    span=min(count,p.fps*2)
    first=max(0,min(ticks[2]-round(span*.60),count-span))
    details=[
        (f'交代{p.subject}和周围的位置关系','广角或中景，保留画面中的方向线索','明确动作开始前的状态，避免提前露出结果'),
        (p.action,'让动作先开始，相机再跟随，检查主体与背景的相对位移','检查接触、重心、影子和遮挡关系'),
        (p.reveal,'视线落到动作的结果，减速或停留','主动作结束后只保留有因果关系的余动')]
    shots=[]
    checkpoints={0,count-1}
    md=['# '+p.subject+' · 分镜草案','',f'{p.image.name}　{count} 帧　{p.fps} fps　{count/p.fps:.3f} 秒',
        '',f'保持特征　{p.anchor}',f'待确认或补画　{p.missing}','','帧号从 0 起算，以下区间含首尾。镜头时长为初始建议。','']
    for i,(focus,cam,check) in enumerate(details):
        a,b=ticks[i],ticks[i+1]-1
        shots.append(dict(id=i+1,first=a,last=b,frames=b-a+1,focus=focus,camera=cam,check=check))
        checkpoints.update([a,(a+b)//2,b])
        if i:checkpoints.add(a+1)
        md.extend([f'## {i+1}　F{a}–F{b}　{focus}','',cam+'。'+check+'。',''])
    md.extend(['## 先做小样','',f'先检查 F{first}–F{first+span-1}，把试拍范围移到实际最困难的动作处。','',
        'A 组保留原设置。B 组只改一个参数，固定其余轨道。对齐关键帧观察差异，再以原速连看。',
        '','建议检查帧　'+'、'.join(map(str,sorted(checkpoints))),''])
    result=dict(source=p.image.name,source_sha256=sha.hexdigest(),fps=p.fps,frames=count,seconds=count/p.fps,subject=p.subject,
                anchor=p.anchor,missing=p.missing,shots=shots,test_range=[first,first+span-1],check_frames=sorted(checkpoints))
    if p.out.exists():parser.error('输出目录已存在，请使用另一个目录')
    p.out.mkdir(parents=True)
    (p.out/'plan.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (p.out/'shots.md').write_text('\n'.join(md),encoding='utf-8')
    print(p.out/'shots.md',p.out/'plan.json')
if __name__=='__main__':
    main()
