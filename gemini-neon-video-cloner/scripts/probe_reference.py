#!/usr/bin/env python3
"""
Forensic Reference Video Probe for gemini-neon-video-cloner.
Zero third-party pip dependencies required (Python 3.10+ stdlib + ffmpeg/ffprobe).

Extracts:
  1. Exact stream metadata (width, height, fps, duration, audio presence)
  2. Scene-cut & high-motion spike timestamps
  3. 20ms audio RMS energy envelope & transient beat peaks (when audio is present)
  4. Per-second dominant background & accent Hex palette (via raw RGB24 pipe)
  5. Timestamped keyframe contact sheet (probe/contact_sheet.jpg) + individual keyframes
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import subprocess
import sys
import wave
from pathlib import Path


def run_cmd(cmd: list[str], capture_bytes: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=not capture_bytes,
        encoding=None if capture_bytes else "utf-8",
        errors=None if capture_bytes else "replace",
        check=False,
    )


def parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 30.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        den_f = float(den)
        return round(float(num) / den_f, 4) if den_f else 30.0
    return round(float(rate_str), 4)


def probe_streams(video_path: Path) -> dict:
    res = run_cmd([
        "ffprobe", "-v", "error",
        "-show_format", "-show_streams",
        "-of", "json", str(video_path),
    ])
    if res.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {res.stderr}")
    data = json.loads(res.stdout)
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_stream:
        raise RuntimeError("No video stream found in input file.")

    duration = float(v_stream.get("duration") or data.get("format", {}).get("duration") or 0.0)
    fps = parse_fps(v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1")
    width = int(v_stream.get("width", 1920))
    height = int(v_stream.get("height", 1080))
    return {
        "width": width,
        "height": height,
        "fps": fps,
        "duration_sec": round(duration, 3),
        "estimated_frames": int(round(duration * fps)),
        "video_codec": v_stream.get("codec_name", "unknown"),
        "has_audio": a_stream is not None,
        "audio_sample_rate": int(a_stream["sample_rate"]) if a_stream and a_stream.get("sample_rate") else None,
    }


def detect_scene_spikes(video_path: Path, threshold: float = 0.20) -> list[dict]:
    res = run_cmd([
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-vf", f"select='gt(scene,{threshold})',showinfo",
        "-an", "-f", "null", "-",
    ])
    log = (res.stderr or "") + (res.stdout or "")
    pts_re = re.compile(r"pts_time:([0-9.]+)")
    spikes = []
    for m in pts_re.finditer(log):
        t = round(float(m.group(1)), 3)
        if not spikes or abs(t - spikes[-1]["t_sec"]) > 0.12:
            spikes.append({"t_sec": t})
    return spikes


def analyze_audio_transients(video_path: Path, out_dir: Path) -> dict:
    tmp_wav = out_dir / "_probe_16k_mono.wav"
    res = run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-v", "error",
        "-i", str(video_path),
        "-vn", "-ac", "1", "-ar", "16000", "-acodec", "pcm_s16le",
        str(tmp_wav),
    ])
    if res.returncode != 0 or not tmp_wav.exists():
        return {"present": False, "transients_sec": []}

    try:
        with wave.open(str(tmp_wav), "rb") as wf:
            sr = wf.getframerate()
            win = max(1, int(sr * 0.02))  # 20ms window
            rms_vals: list[float] = []
            while True:
                raw = wf.readframes(win)
                if not raw:
                    break
                n = len(raw) // 2
                if n == 0:
                    break
                samples = struct.unpack(f"<{n}h", raw[: n * 2])
                sq = sum((s / 32768.0) ** 2 for s in samples) / n
                rms_vals.append(math.sqrt(sq))
    finally:
        tmp_wav.unlink(missing_ok=True)

    if not rms_vals:
        return {"present": True, "transients_sec": []}

    mean_rms = sum(rms_vals) / len(rms_vals)
    peaks: list[float] = []
    for i in range(1, len(rms_vals) - 1):
        cur = rms_vals[i]
        onset_jump = cur - rms_vals[i - 1]
        if cur > max(mean_rms * 1.45, 0.03) and cur >= rms_vals[i + 1] and onset_jump > mean_rms * 0.35:
            t_sec = round(i * 0.02, 3)
            if not peaks or (t_sec - peaks[-1]) >= 0.18:
                peaks.append(t_sec)

    return {
        "present": True,
        "mean_rms": round(mean_rms, 4),
        "peak_count": len(peaks),
        "transients_sec": peaks[:120],
    }


def sample_palette_per_second(video_path: Path, duration: float) -> list[dict]:
    res = run_cmd([
        "ffmpeg", "-hide_banner", "-v", "error",
        "-i", str(video_path),
        "-vf", "fps=1,scale=16:9",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ], capture_bytes=True)
    raw = res.stdout or b""
    frame_bytes = 16 * 9 * 3
    n_frames = len(raw) // frame_bytes
    timeline_colors = []

    for idx in range(min(n_frames, 90)):
        chunk = raw[idx * frame_bytes : (idx + 1) * frame_bytes]
        buckets: dict[tuple[int, int, int], int] = {}
        accent_best = (0, 0, 0)
        accent_sat = -1.0
        for p in range(0, len(chunk), 3):
            r, g, b = chunk[p], chunk[p + 1], chunk[p + 2]
            qr, qg, qb = (r // 24) * 24, (g // 24) * 24, (b // 24) * 24
            buckets[(qr, qg, qb)] = buckets.get((qr, qg, qb), 0) + 1
            mx, mn = max(r, g, b), min(r, g, b)
            sat = (mx - mn) / (mx + 1.0) * (mx / 255.0)
            if sat > accent_sat:
                accent_sat = sat
                accent_best = (r, g, b)
        dom = max(buckets.items(), key=lambda kv: kv[1])[0]
        timeline_colors.append({
            "t_sec": idx,
            "dominant_bg_hex": f"#{dom[0]:02X}{dom[1]:02X}{dom[2]:02X}",
            "peak_accent_hex": f"#{accent_best[0]:02X}{accent_best[1]:02X}{accent_best[2]:02X}",
        })
    return timeline_colors


def build_contact_sheet_and_keyframes(
    video_path: Path,
    out_dir: Path,
    duration: float,
    fps: float,
    cols: int = 4,
    target_tiles: int = 24,
) -> dict:
    kf_dir = out_dir / "keyframes"
    kf_dir.mkdir(parents=True, exist_ok=True)

    sample_fps = max(0.5, min(6.0, round(target_tiles / max(duration, 0.5), 2)))
    actual_tiles = max(cols, min(40, int(math.floor(duration * sample_fps))))
    rows = max(1, math.ceil(actual_tiles / cols))
    sheet_path = out_dir / "contact_sheet.jpg"

    vf_with_text = (
        f"fps={sample_fps},scale=480:270:force_original_aspect_ratio=decrease,"
        f"pad=480:270:(ow-iw)/2:(oh-ih)/2:black,"
        f"drawtext=text='t=%{{pts\\:hms}}':x=12:y=12:fontsize=18:fontcolor=white:"
        f"box=1:boxcolor=black@0.68:boxborderw=5,"
        f"tile={cols}x{rows}:padding=6:margin=8:color=0x10141C"
    )
    res = run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-v", "error",
        "-i", str(video_path),
        "-vf", vf_with_text,
        "-frames:v", "1", "-q:v", "3",
        str(sheet_path),
    ])
    if res.returncode != 0 or not sheet_path.exists():
        # Fallback without drawtext if libfreetype is unavailable in minimal ffmpeg builds
        vf_plain = (
            f"fps={sample_fps},scale=480:270:force_original_aspect_ratio=decrease,"
            f"pad=480:270:(ow-iw)/2:(oh-ih)/2:black,"
            f"tile={cols}x{rows}:padding=6:margin=8:color=0x10141C"
        )
        run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-v", "error",
            "-i", str(video_path),
            "-vf", vf_plain,
            "-frames:v", "1", "-q:v", "3",
            str(sheet_path),
        ])

    # Export 8 crisp full-HD anchor keyframes for direct spatial measurement
    anchor_count = min(12, max(4, int(round(duration / 2.0))))
    anchors = []
    for i in range(anchor_count):
        t = round((duration * (i + 0.5)) / anchor_count, 3)
        frame_no = int(round(t * fps))
        out_jpg = kf_dir / f"kf_{i + 1:02d}_t{t:06.2f}s_f{frame_no:05d}.jpg"
        run_cmd([
            "ffmpeg", "-y", "-hide_banner", "-v", "error",
            "-ss", f"{t:.3f}", "-i", str(video_path),
            "-frames:v", "1", "-q:v", "2",
            str(out_jpg),
        ])
        if out_jpg.exists():
            anchors.append({"t_sec": t, "frame": frame_no, "file": out_jpg.name})

    return {
        "contact_sheet": sheet_path.name if sheet_path.exists() else None,
        "grid": f"{cols}x{rows}",
        "sample_fps": sample_fps,
        "anchor_keyframes": anchors,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Forensic spatiotemporal probe for reference videos.")
    parser.add_argument("--input", "-i", required=True, help="Path to reference video (.mp4/.mov/.webm)")
    parser.add_argument("--out", "-o", default="./probe", help="Output directory for forensic artifacts")
    parser.add_argument("--tiles", type=int, default=24, help="Target tile count on contact sheet (default: 24)")
    args = parser.parse_args()

    video_path = Path(args.input).resolve()
    if not video_path.exists():
        print(f"ERROR: Input video not found: {video_path}", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = probe_streams(video_path)
    spikes = detect_scene_spikes(video_path)
    audio_info = analyze_audio_transients(video_path, out_dir) if meta["has_audio"] else {"present": False, "transients_sec": []}
    palette = sample_palette_per_second(video_path, meta["duration_sec"])
    visuals = build_contact_sheet_and_keyframes(
        video_path, out_dir, meta["duration_sec"], meta["fps"], target_tiles=args.tiles
    )

    report = {
        "source_video": str(video_path),
        "stream": meta,
        "scene_spikes": spikes,
        "audio_transients": audio_info,
        "palette_timeline": palette,
        "visual_artifacts": visuals,
    }
    report_path = out_dir / "metadata.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "ok": True,
        "metadata_json": str(report_path),
        "contact_sheet": str(out_dir / visuals["contact_sheet"]) if visuals["contact_sheet"] else None,
        "duration_sec": meta["duration_sec"],
        "fps": meta["fps"],
        "scene_spikes": len(spikes),
        "audio_peaks": len(audio_info.get("transients_sec", [])),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
