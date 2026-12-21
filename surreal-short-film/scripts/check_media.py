#!/usr/bin/env python3
"""成片封装与硬指标验收工具（仅依赖 Python 标准库与本机 ffmpeg / ffprobe）。

模式一（仅验收已有成片）：
  python scripts/check_media.py --check export/film.mp4 --plan plan.json --require-audio --loudness

模式二（PNG 序列 + 等长分轨音频封装并自动复检）：
  python scripts/check_media.py --frames work/frames/all --plan plan.json \\
    --audio work/audio/env.wav --audio work/audio/music.wav --out export/film.mp4 --loudness
"""

import argparse
from fractions import Fraction
import json
import math
import re
import struct
import subprocess
import sys
from pathlib import Path


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def nearest_frame(val):
    return math.floor(val) + int(val % 1 >= 0.5)


def load_plan(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(data, dict) and data.get("version") == 1, "仅支持工作台版本 1 的 plan.json。")
    fps = float(data["fps"])
    shots = data.get("shots") or []
    require(len(shots) >= 1, "plan.json 中没有镜头。")
    total_frames = sum(int(s["frames"]) for s in shots)
    expected = nearest_frame(float(data["duration"]) * fps)
    require(total_frames == expected, f"plan.json 分镜总帧 ({total_frames}) 与目标 ({expected}) 不一致。")
    parts = re.split(r"[:：]", str(data["aspect"]).strip())
    require(len(parts) == 2, "plan.json 画幅格式无效。")
    aspect = float(parts[0]) / float(parts[1])
    return {
        "fps": fps,
        "frames": total_frames,
        "duration": total_frames / fps,
        "aspect": aspect,
        "aspect_label": str(data["aspect"]).strip(),
    }


def probe(path, count_frames=False):
    require(path.is_file(), f"找不到文件：{path}")
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json"]
    if count_frames:
        cmd.append("-count_frames")
    out = subprocess.check_output(cmd + [str(path.resolve())], encoding="utf-8")
    return json.loads(out)


def measure_loudness(path):
    cmd = [
        "ffmpeg", "-nostdin", "-hide_banner", "-v", "info",
        "-i", str(path.resolve()),
        "-vn", "-af", "ebur128=peak=true", "-f", "null", "-",
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
    log = proc.stderr
    m_i = re.search(r"Integrated loudness:\s*\n\s*I:\s*([-\d.]+)\s*LUFS", log)
    m_lra = re.search(r"Loudness range:\s*\n\s*LRA:\s*([-\d.]+)\s*LU", log)
    m_tp = re.search(r"True peak:\s*\n\s*Peak:\s*([-\d.]+)\s*dBFS", log)
    return {
        "lufs": float(m_i.group(1)) if m_i else None,
        "lra": float(m_lra.group(1)) if m_lra else None,
        "peak": float(m_tp.group(1)) if m_tp else None,
    }


def check_video(path, plan, require_audio, check_loudness):
    info = probe(path, count_frames=True)
    streams = info.get("streams", [])
    vid = next((s for s in streams if s.get("codec_type") == "video"), None)
    audios = [s for s in streams if s.get("codec_type") == "audio"]
    require(vid is not None, "文件中缺少视频流。")
    require(not require_audio or len(audios) > 0, "未检测到音轨（已启用 --require-audio）。")

    w, h = int(vid["width"]), int(vid["height"])
    fps_actual = float(Fraction(vid["avg_frame_rate"]))
    nb_frames = int(vid.get("nb_read_frames") or vid.get("nb_frames") or 0)
    v_dur = float(vid.get("duration") or info["format"].get("duration") or 0)
    v_start = float(vid.get("start_time") or 0)

    warnings = []
    if vid.get("pix_fmt") != "yuv420p":
        warnings.append(f"像素格式为 {vid.get('pix_fmt')}，网页或移动端播放建议转为 yuv420p。")

    if plan is not None:
        tol = 1.05 / plan["fps"]
        require(abs(fps_actual - plan["fps"]) <= 0.02, f"帧率不符：实际 {fps_actual:.3f}，计划 {plan['fps']}。")
        require(nb_frames == plan["frames"], f"解码总帧不符：实际 {nb_frames}，计划 {plan['frames']}。")
        require(abs(v_start) <= tol, f"视频起点偏移超过 1 帧（{v_start:.4f}s）。")
        require(abs(v_dur - plan["duration"]) <= tol, f"视频时长不符：实际 {v_dur:.3f}s，计划 {plan['duration']:.3f}s。")
        actual_aspect = w / max(1, h)
        if abs(actual_aspect - plan["aspect"]) / plan["aspect"] > 0.015:
            raise ValueError(f"画幅比例不符：实际 {w}×{h}，计划 {plan['aspect_label']}。")
        for a in audios:
            a_dur = float(a.get("duration") or v_dur)
            a_start = float(a.get("start_time") or 0)
            require(abs(a_start) <= tol, f"音轨起点偏移超过 1 帧（{a_start:.4f}s）。")
            require(abs(a_dur - plan["duration"]) <= max(tol, 0.05), f"音轨时长 ({a_dur:.3f}s) 与计划 ({plan['duration']:.3f}s) 偏差过大。")
    elif audios:
        a_dur = float(audios[0].get("duration") or v_dur)
        if abs(a_dur - v_dur) > max(0.05, 1.5 / max(1.0, fps_actual)):
            warnings.append(f"音画时长差 {abs(a_dur - v_dur):.3f}s（视频 {v_dur:.3f}s / 音频 {a_dur:.3f}s）。")

    print(f"验收通过  {path.name}")
    print(f"  画面：{w}×{h}  {fps_actual:.3f} fps  {nb_frames} 帧  {v_dur:.3f} 秒  ({vid.get('codec_name')}/{vid.get('pix_fmt')})")
    if audios:
        a_desc = ", ".join(f"{a.get('codec_name')}/{a.get('sample_rate')}Hz/{a.get('channels')}ch" for a in audios)
        print(f"  音频：{a_desc}")
    else:
        print("  音频：无")

    if check_loudness and audios:
        ld = measure_loudness(path)
        print(f"  响度：综合 {ld['lufs']} LUFS  动态范围 {ld['lra']} LU  真峰值 {ld['peak']} dBFS")
        if ld["peak"] is not None and ld["peak"] > -1.0:
            warnings.append(f"真峰值偏高（{ld['peak']} dBFS > -1.0），流媒体转码可能削波。")
        if ld["lufs"] is not None and not (-22.0 <= ld["lufs"] <= -11.0):
            warnings.append(f"综合响度 {ld['lufs']} LUFS 偏离常见平台参考区间（-14 到 -16 LUFS）。")

    for w_msg in warnings:
        print(f"  提示：{w_msg}")


def assemble(frames_dir, pattern, out_path, stems, plan):
    require(out_path.suffix.lower() == ".mp4", "输出路径须为 .mp4 文件。")
    require(not out_path.exists(), f"输出文件已存在：{out_path}，请指定新文件名以免覆盖。")
    n = plan["frames"]
    size = None
    for i in range(1, n + 1):
        fp = frames_dir / (pattern % i)
        require(fp.is_file(), f"缺少第 {i} 帧：{fp.name}")
        with fp.open("rb") as f:
            hdr = f.read(24)
        require(len(hdr) == 24 and hdr.startswith(b"\x89PNG\r\n\x1a\n"), f"{fp.name} 不是有效 PNG。")
        dims = struct.unpack(">II", hdr[16:24])
        if size is None:
            size = dims
        else:
            require(dims == size, f"{fp.name} 尺寸 {dims} 与首帧 {size} 不一致。")
    require(not (frames_dir / (pattern % (n + 1))).exists(), f"检测到超出计划帧数（{n} 帧）的多余图片。")

    cmd = [
        "ffmpeg", "-n", "-nostdin", "-hide_banner", "-v", "error", "-xerror",
        "-framerate", str(plan["fps"]), "-start_number", "1",
        "-i", str((frames_dir / pattern).resolve()),
    ]
    for stem in stems:
        a_info = probe(stem)
        a = next((s for s in a_info["streams"] if s.get("codec_type") == "audio"), None)
        require(a is not None, f"音轨文件不含音频流：{stem}")
        a_dur = float(a.get("duration") or a_info["format"].get("duration") or 0)
        require(abs(a_dur - plan["duration"]) <= max(0.05, 1.05 / plan["fps"]),
                f"音轨 {stem.name} 时长 ({a_dur:.3f}s) 与计划 ({plan['duration']:.3f}s) 不一致。")
        cmd += ["-i", str(stem.resolve())]

    cmd += [
        "-map", "0:v:0", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    ]
    if stems:
        if len(stems) == 1:
            cmd += ["-map", "1:a:0"]
        else:
            ins = "".join(f"[{i}:a:0]" for i in range(1, len(stems) + 1))
            cmd += ["-filter_complex", f"{ins}amix=inputs={len(stems)}:duration=longest:normalize=0[a]", "-map", "[a]"]
        cmd += ["-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "256k"]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd + ["-movflags", "+faststart", str(out_path.resolve())], check=True)


def main():
    p = argparse.ArgumentParser(description="封装逐帧 PNG 与分轨音频，或对既有成片做同步与响度验收。")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", type=Path, help="仅校验既有视频文件")
    mode.add_argument("--frames", type=Path, help="待封装的 PNG 序列目录")
    p.add_argument("--plan", type=Path, help="工作台导出的 plan.json（封装模式必填，验收模式可选）")
    p.add_argument("--pattern", default="frame_%04d.png", help="PNG 序列命名格式，默认 frame_%%04d.png")
    p.add_argument("--audio", action="append", type=Path, default=[], help="等长音轨文件，可重复传入进行无衰减直混")
    p.add_argument("--out", type=Path, help="封装输出路径（.mp4）")
    p.add_argument("--require-audio", action="store_true", help="要求成片必须包含音轨")
    p.add_argument("--loudness", action="store_true", help="使用 EBU R128 测量综合响度（LUFS）与真峰值")
    args = p.parse_args()

    try:
        plan = load_plan(args.plan) if args.plan else None
        if args.frames:
            require(plan is not None, "封装 PNG 序列时必须提供 --plan plan.json。")
            require(args.out is not None, "封装 PNG 序列时必须提供 --out 输出 .mp4 路径。")
            assemble(args.frames, args.pattern, args.out, args.audio, plan)
            check_video(args.out, plan, args.require_audio or bool(args.audio), args.loudness)
        else:
            require(not args.audio and not args.out, "--check 验收模式不接受 --audio 或 --out。")
            check_video(args.check, plan, args.require_audio, args.loudness)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
