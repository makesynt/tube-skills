#!/usr/bin/env python3
"""歌曲倒序剪辑与留白空档助手（仅依赖 Python 标准库与本机 ffmpeg / ffprobe）。

核心思路：
  不改变人声速度，先钉死结尾关键唱句（--anchor-src -> --anchor-dst），
  再向前压缩多余的前奏/间奏以精确贴合短片总长，并按需在指定时间区间
  平滑淡出音乐，为环境声、风声或关键音效让路。

用法示例：
  # 1) 仅打印剪辑方案，不写文件
  python scripts/music_fit.py song.wav --target 100 --anchor-src 110.02 --anchor-dst 86.57 --silence 63.8:67.7

  # 2) 用 FFmpeg 生成 48 kHz 立体声剪辑音轨
  python scripts/music_fit.py song.wav --target 100 --anchor-src 110.02 --anchor-dst 86.57 \\
    --silence 63.8:67.7 --out work/audio/music_edit.wav
"""

import argparse
import json
import re
import subprocess
from pathlib import Path


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def probe_duration(path):
    require(path.is_file(), f"找不到音频文件：{path}")
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path.resolve())]
    data = json.loads(subprocess.check_output(cmd, encoding="utf-8"))
    dur = float(data["format"]["duration"])
    require(dur > 0.1, "音频时长无效。")
    return dur


def parse_silences(specs, target):
    windows = []
    for raw in specs:
        m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[:,-]\s*(\d+(?:\.\d+)?)\s*", raw)
        require(m is not None, f"留白区间格式无效：{raw}（请写作 开始秒:结束秒，例如 63.8:67.7）")
        a, b = float(m.group(1)), float(m.group(2))
        require(0.0 <= a < b <= target, f"留白区间 [{a}, {b}] 超出目标片长 [0, {target}]。")
        windows.append((a, b))
    return sorted(windows)


def plan_edit(src_dur, target, anchor_src, anchor_dst, intro_keep, xfade):
    require(target > 2.0, "目标片长须大于 2 秒。")
    require(0.0 < anchor_src < src_dur, f"源曲尾句锚点 {anchor_src}s 超出音频长度 {src_dur:.2f}s。")
    require(0.0 < anchor_dst < target, f"片中尾句落点 {anchor_dst}s 超出目标片长 {target}s。")

    tail_needed = target - anchor_dst
    tail_avail = src_dur - anchor_src
    if tail_avail < tail_needed - 0.05:
        raise ValueError(
            f"源曲锚点后仅剩 {tail_avail:.2f}s，不足以覆盖片尾所需 {tail_needed:.2f}s；"
            "请后移 --anchor-dst 或缩短 --target。"
        )

    shift = anchor_src - anchor_dst  # 需要从前段裁掉的总秒数
    if shift <= 0.01:
        # 源曲锚点本身就早于或等于片中落点：无需截断前段，只截取 [0, target]（或开头微垫静音）
        pad = max(0.0, -shift)
        seg_end = min(src_dur, target - pad)
        return {
            "mode": "single",
            "pad_front": pad,
            "segments": [(0.0, seg_end)],
            "removed": 0.0,
            "xfade": 0.0,
        }

    # 如果保留少量原前奏，则在 intro_keep 之后跳过多余器乐再接回对齐尾句的起点
    if intro_keep > 0.0 and intro_keep + xfade < anchor_dst and intro_keep + shift + xfade < anchor_src:
        seg1 = (0.0, intro_keep + xfade)
        seg2_start = intro_keep + shift
        seg2_end = min(src_dur, anchor_src + tail_needed)
        return {
            "mode": "two_part",
            "pad_front": 0.0,
            "segments": [seg1, (seg2_start, seg2_end)],
            "removed": shift,
            "xfade": xfade,
        }

    # 否则直接从前奏裁剪 shift 秒，整段无接缝直抵片尾（最干净、绝不截断人声）
    start = shift
    end = min(src_dur, start + target)
    return {
        "mode": "trim_intro",
        "pad_front": 0.0,
        "segments": [(start, end)],
        "removed": shift,
        "xfade": 0.0,
    }


def duck_expr(windows, fade, duck_db):
    if not windows:
        return None
    floor_gain = 0.0 if duck_db <= -80.0 else 10.0 ** (duck_db / 20.0)
    factors = []
    for a, b in windows:
        f = min(fade, (b - a) * 0.4)
        a_in = a + f
        b_out = b - f
        # 分段线性淡出到 floor_gain 再淡入回 1.0
        expr = (
            f"if(lt(t,{a:.4f}),1,"
            f"if(lt(t,{a_in:.4f}),1-(1-{floor_gain:.6f})*(t-{a:.4f})/{f:.4f},"
            f"if(lt(t,{b_out:.4f}),{floor_gain:.6f},"
            f"if(lt(t,{b:.4f}),{floor_gain:.6f}+(1-{floor_gain:.6f})*(t-{b_out:.4f})/{f:.4f},1))))"
        )
        factors.append(expr)
    return "*".join(factors)


def render_audio(src_path, out_path, plan, target, silences, fade, duck_db, out_fade):
    require(not out_path.exists(), f"输出文件已存在：{out_path}，请更换文件名以免覆盖。")
    filters = []
    if plan["mode"] == "two_part":
        (a1, b1), (a2, b2) = plan["segments"]
        filters.append(f"[0:a]atrim=start={a1:.4f}:end={b1:.4f},asetpts=PTS-STARTPTS[s1]")
        filters.append(f"[0:a]atrim=start={a2:.4f}:end={b2:.4f},asetpts=PTS-STARTPTS[s2]")
        filters.append(f"[s1][s2]acrossfade=d={plan['xfade']:.4f}:c1=tri:c2=tri[joined]")
        cur = "joined"
    else:
        a1, b1 = plan["segments"][0]
        chain = f"[0:a]atrim=start={a1:.4f}:end={b1:.4f},asetpts=PTS-STARTPTS"
        if plan["pad_front"] > 0.001:
            ms = int(round(plan["pad_front"] * 1000))
            chain += f",adelay={ms}|{ms}"
        filters.append(chain + "[joined]")
        cur = "joined"

    # 确保精确时长（不足末尾补静音，超出精确截齐），并在片尾留柔和淡出
    post = [f"apad=whole_dur={target:.4f}", f"atrim=0:{target:.4f}"]
    expr = duck_expr(silences, fade, duck_db)
    if expr:
        post.append(f"volume='{expr}':eval=frame")
    if out_fade > 0.0:
        post.append(f"afade=t=out:st={max(0.0, target - out_fade):.4f}:d={out_fade:.4f}")
    filters.append(f"[{cur}]" + ",".join(post) + "[out]")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-n", "-nostdin", "-hide_banner", "-v", "error", "-xerror",
        "-i", str(src_path.resolve()),
        "-filter_complex", ";".join(filters),
        "-map", "[out]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le",
        str(out_path.resolve()),
    ]
    subprocess.run(cmd, check=True)


def main():
    p = argparse.ArgumentParser(description="不改变人声速度的歌曲倒序剪辑与环境留白助手。")
    p.add_argument("source", type=Path, help="完整歌曲音频文件（WAV/MP3/FLAC 等）")
    p.add_argument("--target", type=float, required=True, help="短片目标总时长（秒），例如 100")
    p.add_argument("--anchor-src", type=float, required=True, help="原曲中必须钉死的结尾关键唱句时刻（秒）")
    p.add_argument("--anchor-dst", type=float, required=True, help="该唱句在短片中的目标落点（秒）")
    p.add_argument("--intro-keep", type=float, default=0.0, help="可选：保留开头原前奏秒数（>0 时在间奏处无缝交叉剪短）")
    p.add_argument("--xfade", type=float, default=0.8, help="两段拼接交叉淡化时长（秒），默认 0.8")
    p.add_argument("--silence", action="append", default=[], help="需淡出音乐留给环境/风声的片中区间，如 63.8:67.7（可重复）")
    p.add_argument("--fade", type=float, default=0.45, help="留白区进出淡化时长（秒），默认 0.45")
    p.add_argument("--duck-db", type=float, default=-90.0, help="留白区衰减分贝（默认 -90 即完全退场；可设 -22 保留轻底乐）")
    p.add_argument("--out-fade", type=float, default=0.8, help="全片末尾柔和淡出秒数，默认 0.8")
    p.add_argument("--out", type=Path, help="可选：直接用 FFmpeg 渲染输出 48kHz 24-bit WAV 文件")
    args = p.parse_args()

    try:
        src_dur = probe_duration(args.source)
        silences = parse_silences(args.silence, args.target)
        plan = plan_edit(src_dur, args.target, args.anchor_src, args.anchor_dst, args.intro_keep, args.xfade)

        print(f"源音频：{args.source.name}（{src_dur:.2f} 秒）  →  目标片长：{args.target:.2f} 秒")
        print(f"锚点对齐：源曲 {args.anchor_src:.2f}s  →  片中 {args.anchor_dst:.2f}s（前段净收拢 {plan['removed']:.2f}s）")
        for idx, (a, b) in enumerate(plan["segments"], 1):
            print(f"  片段 {idx}：取源曲 [{a:.2f}s, {b:.2f}s]（长 {b - a:.2f}s）")
        if silences:
            desc = "，".join(f"[{a:.2f}s–{b:.2f}s]" for a, b in silences)
            print(f"  音乐留白：{desc}（淡化 {args.fade:.2f}s，衰减 {args.duck_db:.0f} dB）")

        if args.out:
            render_audio(args.source, args.out, plan, args.target, silences, args.fade, args.duck_db, args.out_fade)
            out_dur = probe_duration(args.out)
            print(f"已导出：{args.out}（实测时长 {out_dur:.3f} 秒 · 48 kHz 立体声 24-bit）")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
