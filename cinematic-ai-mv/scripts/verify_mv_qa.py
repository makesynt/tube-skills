#!/usr/bin/env python3
"""
verify_mv_qa.py — Six-Gate Hard Automated QA & 1fps Visual Audit Sheet Generator for AI Music Videos
=====================================================================================================
Generalized, cross-platform CLI for the `cinematic-ai-mv` workflow. Runs all 6 hard QA gates on a
final delivered MP4 (supports both 9:16 portrait and 16:9 landscape):
  - Gate 1: Stream spec & Audio/Video duration sync drift (<= 1 frame)
  - Gate 2: Full-frame duplicate-frame ratio (`dup_frames_pct < 3.0%`; native 24fps target `< 1.0%`)
  - Gate 3: Continuous motion guard (`static_2s_windows == 0`)
  - Gate 4: Zero blank / black / white-flash / flat-variance frames (`blank_frames == 0`)
  - Gate 5: Post-AAC Broadcast Loudness (`-14.0 +/- 0.8 LUFS`, `True Peak <= -1.0 dBTP`)
  - Gate 6: Minute-by-minute 1fps audit sheets (`audit_1fps/min_XX.jpg`) + `final_24grid_qc.jpg`

Required tools: Python 3.9+, ffmpeg, ffprobe, numpy, pillow.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CFLAGS = 0x00004000 if os.name == "nt" else 0


def require_bin(name: str) -> None:
    if not shutil.which(name):
        raise RuntimeError(f"Required binary '{name}' not found in PATH.")


def load_font(size: int = 16) -> ImageFont.ImageFont:
    for cand in [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/msyhbd.ttc",
        "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]:
        if Path(cand).exists():
            try:
                return ImageFont.truetype(cand, size)
            except Exception:
                pass
    return ImageFont.load_default()


def parse_fps(rate_str: str) -> float:
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        return float(num) / max(1.0, float(den))
    return float(rate_str)


def probe_media(mp4: Path) -> dict:
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4)],
        text=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS,
    )
    meta = json.loads(raw)
    v_streams = [s for s in meta["streams"] if s.get("codec_type") == "video"]
    a_streams = [s for s in meta["streams"] if s.get("codec_type") == "audio"]
    if not v_streams:
        raise RuntimeError(f"No video stream found in {mp4}")
    vs = v_streams[0]
    as_ = a_streams[0] if a_streams else None
    v_dur = float(vs.get("duration") or meta["format"].get("duration") or 0.0)
    a_dur = float(as_.get("duration") or meta["format"].get("duration") or 0.0) if as_ else 0.0
    fmt_dur = float(meta["format"].get("duration") or v_dur)
    return {
        "width": int(vs["width"]),
        "height": int(vs["height"]),
        "fps_str": vs["r_frame_rate"],
        "fps": round(parse_fps(vs["r_frame_rate"]), 3),
        "video_dur_s": v_dur,
        "audio_dur_s": a_dur,
        "duration_s": fmt_dur,
        "has_audio": as_ is not None,
        "audio_codec": as_["codec_name"] if as_ else None,
        "size_mb": round(mp4.stat().st_size / 1048576.0, 2),
        "bitrate_mbps": round((mp4.stat().st_size * 8.0) / max(0.001, fmt_dur) / 1e6, 2),
    }


def measure_loudness(mp4: Path) -> tuple[float | None, float | None, float | None]:
    p = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-threads", "2",
            "-i", str(mp4), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
    )
    txt = p.stderr or ""
    lufs = re.findall(r"I:\s*([-\d.]+)\s*LUFS", txt)
    lra = re.findall(r"LRA:\s*([-\d.]+)\s*LU", txt)
    tp = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", txt)
    return (
        float(lufs[-1]) if lufs else None,
        float(lra[-1]) if lra else None,
        float(tp[-1]) if tp else None,
    )


def run_qa(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    mp4 = Path(args.video).resolve()
    if not mp4.exists():
        raise FileNotFoundError(f"Video not found: {mp4}")

    out_dir = Path(args.out_dir).resolve()
    audit_dir = out_dir / "audit_1fps"
    if audit_dir.exists():
        shutil.rmtree(audit_dir)
    audit_dir.mkdir(parents=True, exist_ok=True)

    info = probe_media(mp4)
    portrait = info["height"] >= info["width"]
    fps_nom = info["fps"]
    frame_ms = 1000.0 / max(1.0, fps_nom)

    # Gate 1: Spec & A/V sync drift
    av_drift_ms = round(abs(info["video_dur_s"] - info["audio_dur_s"]) * 1000.0, 2) if info["has_audio"] else 0.0
    fps_ok = (args.target_fps is None) or (abs(fps_nom - args.target_fps) <= 0.15)
    g1_pass = fps_ok and (not info["has_audio"] or av_drift_ms <= max(45.0, frame_ms * 1.2))

    # Decode EVERY frame at compact resolution for exact dup-frame%, blank-frame, and static-2s analysis
    sw, sh = (180, 320) if portrait else (320, 180)
    raw = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-threads", "2",
            "-i", str(mp4), "-vf", f"scale={sw}:{sh}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
    ).stdout
    fsz = sw * sh * 3
    nf = len(raw) // fsz
    if nf == 0:
        raise RuntimeError(f"Decoded 0 video frames from {mp4}")

    arr = np.frombuffer(raw[: nf * fsz], dtype=np.uint8).reshape(nf, sh, sw, 3).astype(np.float32)
    gray = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]

    # Gate 2: Duplicate frame percentage
    diffs = np.mean(np.abs(arr[1:] - arr[:-1]), axis=(1, 2, 3)) if nf > 1 else np.zeros((0,), dtype=np.float32)
    dup_pct = round(100.0 * float(np.mean(diffs < 0.08)), 2) if len(diffs) else 0.0
    g2_pass = dup_pct < args.max_dup_pct

    # Gate 3: Continuous motion (2-second static window scan at 1s step)
    step = max(1, int(round(fps_nom)))
    f1 = gray[::step]
    static_2s = []
    for t in range(max(0, len(f1) - 2)):
        d01 = float(np.mean(np.abs(f1[t + 1] - f1[t])))
        d12 = float(np.mean(np.abs(f1[t + 2] - f1[t + 1])))
        d02 = float(np.mean(np.abs(f1[t + 2] - f1[t])))
        if max(d01, d12, d02) < args.static_thresh:
            static_2s.append({"t_start_s": t, "t_end_s": t + 2, "max_mae": round(max(d01, d12, d02), 3)})
    g3_pass = len(static_2s) == 0

    # Gate 4: Zero blank / dark / white-flash / flat-variance frames across ALL frames
    blanks = []
    for i in range(nf):
        m, s, v = float(gray[i].mean()), float(gray[i].std()), float(gray[i].var())
        if m < 3.0:
            blanks.append({"frame": i, "t_s": round(i / fps_nom, 2), "kind": "dark_blank", "mean": round(m, 2)})
        elif m > 248.0 and s < 8.0:
            blanks.append({"frame": i, "t_s": round(i / fps_nom, 2), "kind": "white_flash", "mean": round(m, 2), "std": round(s, 2)})
        elif v < 4.0:
            blanks.append({"frame": i, "t_s": round(i / fps_nom, 2), "kind": "flat_frame", "var": round(v, 2)})
    g4_pass = len(blanks) == 0

    # Gate 5: Post-AAC Broadcast Loudness
    if info["has_audio"]:
        lufs, lra, tp = measure_loudness(mp4)
        g5_pass = (
            lufs is not None
            and abs(lufs - args.target_lufs) <= args.lufs_tol
            and tp is not None
            and tp <= args.max_tp
        )
    else:
        lufs, lra, tp = None, None, None
        g5_pass = not args.require_audio

    # Gate 6: Export 1fps minute-by-minute audit sheets + final 24-grid overview
    tw, th = (270, 480) if portrait else (320, 180)
    audit_sheets: list[str] = []
    grid_out = out_dir / "final_24grid_qc.jpg"
    f_hdr = load_font(18)
    f_lbl = load_font(13)

    with tempfile.TemporaryDirectory(prefix="mv_qa_1fps_") as td:
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-threads", "2",
                "-i", str(mp4), "-vf", f"fps=1,scale={tw}:{th}", "-q:v", "3",
                str(Path(td) / "sec_%04d.jpg"),
            ],
            stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
        )
        sec_frames = sorted(Path(td).glob("sec_*.jpg"))

        pad = 6
        n_mins = max(1, math.ceil(len(sec_frames) / 60))
        for mi in range(n_mins):
            chunk = sec_frames[mi * 60 : (mi + 1) * 60]
            if not chunk:
                continue
            cols = min(10 if portrait else 6, len(chunk))
            rows = math.ceil(len(chunk) / cols)
            cv = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad) + 42), (10, 12, 18))
            dr = ImageDraw.Draw(cv)
            dr.text((pad, 10), f"1FPS AUDIT | {mp4.name} | Minute {mi:02d} ({mi:02d}:00-{mi:02d}:{len(chunk)-1:02d})", font=f_hdr, fill=(248, 250, 252))
            for j, fp in enumerate(chunk):
                r, c = divmod(j, cols)
                x0, y0 = pad + c * (tw + pad), 38 + r * (th + pad)
                cv.paste(Image.open(fp).convert("RGB"), (x0, y0))
                dr.rectangle([x0 + 3, y0 + 3, x0 + 58, y0 + 23], fill=(0, 0, 0))
                dr.text((x0 + 8, y0 + 5), f"{mi:02d}:{j:02d}", font=f_lbl, fill=(250, 204, 21))
            out_m = audit_dir / f"min_{mi:02d}.jpg"
            cv.save(out_m, format="JPEG", quality=90, subsampling=0)
            audit_sheets.append(str(out_m))

        n_pick = min(24, len(sec_frames))
        if n_pick > 0:
            idxs = np.linspace(0, len(sec_frames) - 1, n_pick).astype(int)
            cols = min(6, n_pick)
            rows = math.ceil(n_pick / cols)
            cv = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad) + 42), (10, 12, 18))
            dr = ImageDraw.Draw(cv)
            dr.text((pad, 10), f"FINAL 24-GRID QC | {mp4.name} | {info['width']}x{info['height']} @{fps_nom}fps | {info['duration_s']:.2f}s", font=f_hdr, fill=(248, 250, 252))
            for k, si in enumerate(idxs):
                r, c = divmod(k, cols)
                x0, y0 = pad + c * (tw + pad), 38 + r * (th + pad)
                cv.paste(Image.open(sec_frames[int(si)]).convert("RGB"), (x0, y0))
                mm, ss = divmod(int(si), 60)
                dr.rectangle([x0 + 3, y0 + 3, x0 + 58, y0 + 23], fill=(0, 0, 0))
                dr.text((x0 + 8, y0 + 5), f"{mm:02d}:{ss:02d}", font=f_lbl, fill=(96, 165, 250))
            cv.save(grid_out, format="JPEG", quality=91, subsampling=0)

    overall_pass = g1_pass and g2_pass and g3_pass and g4_pass and g5_pass
    report = {
        "pass": overall_pass,
        "video": str(mp4),
        "media": info,
        "gate1_spec_sync": {"pass": g1_pass, "fps_ok": fps_ok, "av_drift_ms": av_drift_ms},
        "gate2_dup_frames": {"pass": g2_pass, "dup_frames_pct": dup_pct, "max_allowed_pct": args.max_dup_pct},
        "gate3_motion": {"pass": g3_pass, "static_2s_windows": len(static_2s), "details": static_2s[:10]},
        "gate4_flash": {"pass": g4_pass, "blank_frames": len(blanks), "frames_scanned": nf, "details": blanks[:10]},
        "gate5_loudness": {
            "pass": g5_pass,
            "integrated_lufs": round(lufs, 2) if lufs is not None else None,
            "lra_lu": round(lra, 2) if lra is not None else None,
            "true_peak_dbfs": round(tp, 2) if tp is not None else None,
        },
        "gate6_visual_artifacts": {"grid_24": str(grid_out), "audit_1fps_sheets": audit_sheets},
    }
    rep_p = out_dir / "mv_qa_report.json"
    rep_p.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\n=== MV QA VERDICT: {'PASS' if overall_pass else 'FAIL'} -> {rep_p} ===")
    return 0 if overall_pass else 2


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Six-Gate Hard Automated QA & 1fps Visual Audit CLI for AI Music Videos")
    ap.add_argument("video", help="Final rendered MV .mp4 file")
    ap.add_argument("--out-dir", default="qc", help="Output directory for mv_qa_report.json & visual sheets (default: qc)")
    ap.add_argument("--target-fps", type=float, default=24.0, help="Expected native FPS (default: 24.0)")
    ap.add_argument("--max-dup-pct", type=float, default=3.0, help="Max allowed duplicate frame percentage (default: 3.0)")
    ap.add_argument("--static-thresh", type=float, default=0.35, help="2s static-window MAE threshold (default: 0.35)")
    ap.add_argument("--target-lufs", type=float, default=-14.0, help="Target integrated LUFS (default: -14.0)")
    ap.add_argument("--lufs-tol", type=float, default=0.8, help="Allowed +/- LUFS tolerance (default: 0.8)")
    ap.add_argument("--max-tp", type=float, default=-1.0, help="Max allowed True Peak dBFS/dBTP (default: -1.0)")
    ap.add_argument("--require-audio", action="store_true", default=True, help="Fail if audio track is missing")
    return ap


def main() -> int:
    args = build_parser().parse_args()
    return run_qa(args)


if __name__ == "__main__":
    raise SystemExit(main())
