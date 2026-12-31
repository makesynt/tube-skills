#!/usr/bin/env python3
"""
audit_pacing_and_faces.py — Pacing Motion Audit, Multi-Frame Physics Strip & Face Identity Comparator
======================================================================================================
Generalized, cross-platform CLI for the `cinematic-ai-mv` workflow:
  - `pacing`: Scan every MP4 in a directory (or JSON shot list) at 4fps to measure step motion MAE
              and flag overly long / low-motion clips (`SLOW+LONG!!`, `LONG!`, `LOW-CHG!`).
  - `strip`:  Extract N evenly-spaced frames (default 8) from one or more MP4 clips into a clean
              labeled contact strip to inspect walk direction (anti-moonwalking), hands, or transitions.
  - `faces`:  Zoom & compare candidate shots side-by-side against locked master reference shots
              (`path@sec` format) to catch subtle face drift before entering assembly.

Required tools: Python 3.9+, ffmpeg, ffprobe, numpy, pillow.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

CFLAGS = 0x00004000 if os.name == "nt" else 0


def require_bin(name: str) -> None:
    if not shutil.which(name):
        raise RuntimeError(f"Required binary '{name}' not found in PATH.")


def load_label_font(size: int = 16) -> ImageFont.ImageFont:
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


def probe_clip(mp4: Path) -> tuple[int, int, str, float]:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,duration:format=duration",
            "-of", "json", str(mp4),
        ],
        text=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS,
    )
    d = json.loads(raw)
    st = d["streams"][0]
    dur = float(d.get("format", {}).get("duration") or st.get("duration") or 0.0)
    return int(st["width"]), int(st["height"]), st["r_frame_rate"], dur


def measure_motion_4fps(mp4: Path) -> float:
    w, h, _, _ = probe_clip(mp4)
    sw, sh = (135, 240) if h >= w else (240, 135)
    raw = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-threads", "2",
            "-i", str(mp4), "-vf", f"fps=4,scale={sw}:{sh}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
    ).stdout
    fsz = sw * sh * 3
    nf = len(raw) // fsz
    if nf <= 1:
        return 0.0
    arr = np.frombuffer(raw[: nf * fsz], dtype=np.uint8).reshape(nf, sh, sw, 3).astype(np.float32)
    return float(np.mean(np.abs(arr[1:] - arr[:-1])))


def cmd_pacing(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    target = Path(args.target).resolve()
    clips = sorted(target.glob("*.mp4")) if target.is_dir() else [target]
    if not clips:
        raise FileNotFoundError(f"No .mp4 files found under {target}")

    print(f"{'Clip':<28} {'Res':<11} {'FPS':<7} {'Dur':>6} {'Motion':>7}  {'Flag'}")
    print("-" * 76)
    rows = []
    for mp4 in clips:
        w, h, fps, dur = probe_clip(mp4)
        mot = measure_motion_4fps(mp4)
        if dur >= args.max_dur and mot < args.min_motion:
            flag = "SLOW+LONG!!"
        elif dur >= args.max_dur + 0.2:
            flag = "LONG!"
        elif mot < args.low_motion:
            flag = "LOW-CHG!"
        else:
            flag = "OK"
        print(f"{mp4.name:<28} {w}x{h:<6} {fps:<7} {dur:>5.2f}s {mot:>7.2f}  {flag}")
        rows.append({
            "file": mp4.name, "width": w, "height": h, "fps": fps,
            "duration_s": round(dur, 3), "motion_mae_4fps": round(mot, 2), "flag": flag,
        })

    if args.json_out:
        out_p = Path(args.json_out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[JSON] {out_p}")
    return 0


def cmd_strip(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    clips = [Path(p).resolve() for p in args.inputs]
    n_cols = max(2, args.frames)

    first_w, first_h, _, _ = probe_clip(clips[0])
    tw, th = (240, 426) if first_h >= first_w else (384, 216)
    font = load_label_font(15)

    canvas = Image.new("RGB", (tw * n_cols, th * len(clips)), (10, 12, 18))
    draw = ImageDraw.Draw(canvas)

    with tempfile.TemporaryDirectory(prefix="mv_strip_") as td:
        for row, mp4 in enumerate(clips):
            _, _, _, dur = probe_clip(mp4)
            mot = measure_motion_4fps(mp4)
            times = np.linspace(0.08, max(0.10, dur - 0.08), n_cols)
            for col, ts in enumerate(times):
                png = Path(td) / f"r{row}_c{col}.png"
                subprocess.run(
                    [
                        "ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", f"{float(ts):.3f}", "-i", str(mp4), "-frames:v", "1", str(png),
                    ],
                    stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
                )
                im = Image.open(png).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                x0, y0 = col * tw, row * th
                canvas.paste(im, (x0, y0))
                lbl = f"{mp4.stem[:14]} @{float(ts):.2f}s (m={mot:.1f})"
                draw.rectangle([x0 + 3, y0 + 3, x0 + min(tw - 6, 224), y0 + 26], fill=(0, 0, 0))
                draw.text((x0 + 7, y0 + 6), lbl, font=font, fill=(255, 240, 180))

    out_p = Path(args.out).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_p, format="JPEG", quality=92, subsampling=0)
    print(f"[STRIP OK] {out_p} ({len(clips)} clip(s) x {n_cols} frames)")
    return 0


def parse_item_spec(spec: str) -> tuple[Path, float]:
    if "@" in spec:
        p_str, t_str = spec.rsplit("@", 1)
        return Path(p_str).resolve(), float(t_str)
    return Path(spec).resolve(), 0.5


def parse_crop_box(box_str: str) -> tuple[float, float, float, float]:
    vals = [float(v.strip()) for v in box_str.split(",")]
    if len(vals) != 4:
        raise ValueError("Crop box must be 4 normalized floats: x0,y0,x1,y1 (e.g. 0.16,0.06,0.84,0.58)")
    return vals[0], vals[1], vals[2], vals[3]


def cmd_faces(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    refs = [(True, *parse_item_spec(s)) for s in args.refs]
    cands = [(False, *parse_item_spec(s)) for s in args.cands]
    items = refs + cands
    if not items:
        raise ValueError("Provide --refs and --cands in path@sec format.")

    cx0, cy0, cx1, cy1 = parse_crop_box(args.crop)
    fw, fh = 320, 420
    font = load_label_font(16)
    canvas = Image.new("RGB", (fw * len(items), fh), (10, 12, 18))
    draw = ImageDraw.Draw(canvas)

    with tempfile.TemporaryDirectory(prefix="mv_faces_") as td:
        for idx, (is_ref, path, ts) in enumerate(items):
            if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
                im = Image.open(path).convert("RGB")
                lbl = f"{'REF' if is_ref else 'CAND'} {path.stem[:14]}"
            else:
                png = Path(td) / f"f_{idx}.png"
                subprocess.run(
                    [
                        "ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error",
                        "-ss", f"{ts:.3f}", "-i", str(path), "-frames:v", "1", str(png),
                    ],
                    stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
                )
                im = Image.open(png).convert("RGB")
                lbl = f"{'REF' if is_ref else 'CAND'} {path.stem[:12]} @{ts:.1f}s"

            w, h = im.size
            box = (int(w * cx0), int(h * cy0), int(w * cx1), int(h * cy1))
            crop = im.crop(box).resize((fw, fh), Image.Resampling.LANCZOS)
            x0 = idx * fw
            canvas.paste(crop, (x0, 0))
            draw.rectangle([x0 + 4, 4, x0 + fw - 4, 34], fill=(0, 0, 0))
            draw.text((x0 + 10, 9), lbl, font=font, fill=(140, 245, 255) if is_ref else (255, 210, 140))

    out_p = Path(args.out).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_p, format="JPEG", quality=93, subsampling=0)
    print(f"[FACES OK] {out_p} ({len(refs)} ref(s) vs {len(cands)} candidate(s))")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="MV Pacing Motion Audit, Multi-Frame Strip & Face Identity Comparator")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_p = sub.add_parser("pacing", help="Audit shot durations and 4fps motion energy to flag slow/long clips")
    p_p.add_argument("target", help="Directory of .mp4 clips or a single .mp4 file")
    p_p.add_argument("--max-dur", type=float, default=3.8, help="Threshold seconds for long shot warning (default: 3.8)")
    p_p.add_argument("--min-motion", type=float, default=9.0, help="Motion MAE threshold for SLOW+LONG!! (default: 9.0)")
    p_p.add_argument("--low-motion", type=float, default=5.5, help="Motion MAE threshold for LOW-CHG! (default: 5.5)")
    p_p.add_argument("--json-out", default="", help="Optional path to save JSON report")
    p_p.set_defaults(func=cmd_pacing)

    p_s = sub.add_parser("strip", help="Build evenly-spaced contact strip(s) to check walk direction, hands & continuity")
    p_s.add_argument("inputs", nargs="+", help="One or more .mp4 files")
    p_s.add_argument("--frames", type=int, default=8, help="Frames sampled per clip (default: 8)")
    p_s.add_argument("--out", required=True, help="Output JPEG contact sheet path")
    p_s.set_defaults(func=cmd_strip)

    p_f = sub.add_parser("faces", help="Compare zoomed faces of candidate clips against locked master reference shots")
    p_f.add_argument("--refs", nargs="+", required=True, help="Master references: video.mp4@1.0 or image.jpg")
    p_f.add_argument("--cands", nargs="+", required=True, help="Candidate clips/images: new.mp4@0.5 ...")
    p_f.add_argument("--crop", default="0.16,0.06,0.84,0.58", help="Normalized crop box x0,y0,x1,y1 (default: 0.16,0.06,0.84,0.58)")
    p_f.add_argument("--out", required=True, help="Output JPEG side-by-side face audit path")
    p_f.set_defaults(func=cmd_faces)

    return ap


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
