#!/usr/bin/env python3
"""
conform_24fps.py — Native 24fps Cinema Conform, Film Curve/Grain Grade & FFT Lip-Sync Lag Calibration
=====================================================================================================
Generalized, cross-platform CLI for the `cinematic-ai-mv` workflow:
  - `clip`:  Conform a single raw AI video shot to exact frame-locked 24fps H.264 High@4.2
             (zero B-frames, GOP=12, BT.709, optional Kodak-style film curve + organic grain,
             optional 4K smooth push-in crop, and optional FFT cross-correlation lip-sync lag
             measurement & auto-trim against a reference dry vocal WAV!).
  - `batch`: Conform all shots listed in a JSON manifest into a target `shots_24fps/` directory.

Required tools: Python 3.9+, ffmpeg, ffprobe.
Optional tools: numpy (required only when `--sync-ref` is used).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

CFLAGS = 0x00004000 if os.name == "nt" else 0
KODAK_FILTER = "curves=all='0/0.022 0.25/0.228 0.75/0.785 1/0.985',noise=alls=4:allf=t+u"


def require_bin(name: str) -> None:
    if not shutil.which(name):
        raise RuntimeError(f"Required binary '{name}' not found in PATH.")


def probe_video_stream(mp4: Path) -> dict:
    raw = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration:format=duration",
            "-of", "json", str(mp4),
        ],
        text=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS,
    )
    data = json.loads(raw)
    st = data["streams"][0]
    dur = float(data.get("format", {}).get("duration") or st.get("duration") or 0.0)
    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "fps": st["r_frame_rate"],
        "nb_frames": int(st["nb_frames"]) if st.get("nb_frames") else int(round(dur * 24)),
        "duration_s": round(dur, 4),
    }


def decode_mono_16k(path: Path, start_s: float = 0.0, dur_s: float | None = None) -> "object":
    import numpy as np
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-threads", "2", "-i", str(path)]
    if start_s > 0.0 or dur_s is not None:
        trim_spec = f"atrim=start={start_s:.4f}" + (f":duration={dur_s:.4f}" if dur_s is not None else "")
        cmd += ["-af", f"{trim_spec},asetpts=PTS-STARTPTS"]
    cmd += ["-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def measure_sync_lag_ms(clip_mp4: Path, ref_wav: Path, start_s: float = 0.0, dur_s: float | None = None, sr: int = 16000) -> float:
    """Measure audio lag (ms) of `clip_mp4` relative to `ref_wav` using FFT cross-correlation.
    Positive lag means `clip_mp4` starts late (has leading padding before matching `ref_wav`).
    """
    import numpy as np
    ka = decode_mono_16k(clip_mp4, start_s=start_s, dur_s=dur_s)
    ra = decode_mono_16k(ref_wav)
    if len(ka) < 160 or len(ra) < 160:
        raise RuntimeError(f"Audio too short for FFT sync check: clip={len(ka)}, ref={len(ra)} samples")
    ka = ka - float(np.mean(ka))
    ra = ra - float(np.mean(ra))
    n = 1 << int(math.ceil(math.log2(len(ka) + len(ra))))
    corr = np.fft.irfft(np.fft.rfft(ka, n) * np.conj(np.fft.rfft(ra, n)), n)
    idx = int(np.argmax(corr))
    lag = idx if idx < n // 2 else idx - n
    return lag * 1000.0 / float(sr)


def parse_size(size_str: str) -> tuple[int, int]:
    parts = size_str.lower().split("x")
    if len(parts) != 2:
        raise ValueError(f"Invalid --size '{size_str}', expected WxH (e.g. 1080x1920 or 1920x1080)")
    return int(parts[0]), int(parts[1])


def conform_one(
    src: Path,
    dst: Path,
    size: str | None = None,
    fps: int = 24,
    start_s: float = 0.0,
    dur_s: float | None = None,
    kodak: bool = False,
    push_in: float = 0.0,
    push_cx: float = 0.50,
    push_cy: float = 0.42,
    extra_vf: str = "",
    sync_ref: Path | None = None,
    auto_trim_lag_ms: float = 15.0,
    keep_audio: bool = False,
    crf: int = 13,
    preset: str = "medium",
) -> dict:
    if not src.exists():
        raise FileNotFoundError(f"Source clip not found: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)

    lag_ms = None
    eff_start = start_s
    if sync_ref is not None:
        if not sync_ref.exists():
            raise FileNotFoundError(f"Sync reference WAV not found: {sync_ref}")
        lag_ms = round(measure_sync_lag_ms(src, sync_ref, start_s=start_s, dur_s=dur_s), 2)
        if lag_ms > auto_trim_lag_ms:
            eff_start += lag_ms / 1000.0

    # Snap duration to exact integer frame count at target fps when provided
    eff_dur = dur_s
    total_frames = None
    if eff_dur is not None:
        total_frames = max(1, int(round(eff_dur * fps)))
        eff_dur = total_frames / float(fps)

    vf_chain: list[str] = []
    if push_in > 0.001:
        if total_frames is None:
            meta_src = probe_video_stream(src)
            span_s = max(0.2, meta_src["duration_s"] - eff_start)
            total_frames = max(2, int(round(span_s * fps)))
        denom = max(1, total_frames - 1)
        vf_chain.append(
            f"crop=w='iw/(1+{push_in:.4f}*n/{denom})':h='ih/(1+{push_in:.4f}*n/{denom})':"
            f"x='(iw-ow)*{push_cx:.3f}':y='(ih-oh)*{push_cy:.3f}'"
        )

    if size:
        w, h = parse_size(size)
        vf_chain.append(f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos")
        vf_chain.append(f"crop={w}:{h}")
        vf_chain.append("unsharp=3:3:0.22:3:3:0.0")

    if extra_vf:
        vf_chain.append(extra_vf)
    if kodak:
        vf_chain.append(KODAK_FILTER)
    vf_chain.append("format=yuv420p")

    cmd = ["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-threads", "2"]
    if eff_start > 0.0:
        cmd += ["-ss", f"{eff_start:.4f}"]
    if eff_dur is not None:
        cmd += ["-t", f"{eff_dur:.4f}"]
    cmd += [
        "-i", str(src),
        "-vf", ",".join(vf_chain),
        "-r", str(fps),
        "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
        "-profile:v", "high", "-level", "4.2",
        "-g", str(max(1, fps // 2)), "-keyint_min", str(max(1, fps // 2)),
        "-sc_threshold", "0", "-bf", "0",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart",
    ]
    if keep_audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    else:
        cmd += ["-an"]
    cmd.append(str(dst))

    subprocess.run(cmd, stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True)
    info = probe_video_stream(dst)
    info["file"] = str(dst)
    if lag_ms is not None:
        info["sync_lag_ms"] = lag_ms
        info["lag_trimmed"] = lag_ms > auto_trim_lag_ms
    return info


def cmd_clip(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    info = conform_one(
        src=Path(args.input).resolve(),
        dst=Path(args.out).resolve(),
        size=args.size,
        fps=args.fps,
        start_s=args.start,
        dur_s=args.duration,
        kodak=args.kodak,
        push_in=args.push_in,
        push_cx=args.push_cx,
        push_cy=args.push_cy,
        extra_vf=args.extra_vf,
        sync_ref=(Path(args.sync_ref).resolve() if args.sync_ref else None),
        auto_trim_lag_ms=args.auto_trim_lag_ms,
        keep_audio=args.keep_audio,
        crf=args.crf,
        preset=args.preset,
    )
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    manifest_p = Path(args.manifest).resolve()
    base_dir = manifest_p.parent
    items = json.loads(manifest_p.read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for it in items:
        src = Path(it["src"])
        if not src.is_absolute():
            src = (base_dir / src).resolve()
        dst = out_dir / f"{it['id']}_{int(it.get('fps', args.fps))}p.mp4"
        sref = None
        if it.get("sync_ref"):
            srp = Path(it["sync_ref"])
            sref = srp if srp.is_absolute() else (base_dir / srp).resolve()
        info = conform_one(
            src=src,
            dst=dst,
            size=it.get("size", args.size),
            fps=int(it.get("fps", args.fps)),
            start_s=float(it.get("start_s", 0.0)),
            dur_s=(float(it["dur_s"]) if it.get("dur_s") is not None else None),
            kodak=bool(it.get("kodak", args.kodak)),
            push_in=float(it.get("push_in", 0.0)),
            push_cx=float(it.get("push_cx", 0.50)),
            push_cy=float(it.get("push_cy", 0.42)),
            extra_vf=str(it.get("extra_vf", "")),
            sync_ref=sref,
            keep_audio=bool(it.get("keep_audio", False)),
            crf=int(it.get("crf", args.crf)),
            preset=args.preset,
        )
        info["id"] = it["id"]
        results.append(info)
        lag_str = f" | lag={info['sync_lag_ms']:+.2f}ms" if "sync_lag_ms" in info else ""
        print(f"[OK] {it['id']} -> {dst.name} ({info['width']}x{info['height']} @ {info['fps']}, {info['duration_s']:.3f}s{lag_str})")

    rep_p = out_dir / "conform_manifest.json"
    rep_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[BATCH OK] {len(results)} clip(s) -> {rep_p}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Native 24fps Cinema Conform & FFT Lip-Sync Lag Calibration CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_c = sub.add_parser("clip", help="Conform a single clip to frame-locked native fps")
    p_c.add_argument("input", help="Input raw video path")
    p_c.add_argument("--out", required=True, help="Output conformed MP4 path")
    p_c.add_argument("--size", default=None, help="Target WxH (e.g. 1080x1920 or 1920x1080)")
    p_c.add_argument("--fps", type=int, default=24, help="Target native FPS (default: 24)")
    p_c.add_argument("--start", type=float, default=0.0, help="Trim start offset in seconds")
    p_c.add_argument("--duration", type=float, default=None, help="Trim duration in seconds (snapped to exact frames)")
    p_c.add_argument("--kodak", action="store_true", help="Apply subtle unified film curve + organic grain")
    p_c.add_argument("--push-in", type=float, default=0.0, help="Smooth 4K zoom-in ratio (e.g. 0.12 for 1.00x->1.12x)")
    p_c.add_argument("--push-cx", type=float, default=0.50, help="Push-in horizontal anchor (0..1)")
    p_c.add_argument("--push-cy", type=float, default=0.42, help="Push-in vertical anchor (0..1)")
    p_c.add_argument("--extra-vf", default="", help="Optional extra ffmpeg filter string before film curve")
    p_c.add_argument("--sync-ref", default="", help="Reference dry vocal WAV for FFT lag measurement & auto-trim")
    p_c.add_argument("--auto-trim-lag-ms", type=float, default=15.0, help="Auto-trim leading audio lag above threshold ms")
    p_c.add_argument("--keep-audio", action="store_true", help="Keep encoded audio instead of stripping (-an)")
    p_c.add_argument("--crf", type=int, default=13, help="High-quality intermediate CRF (default: 13)")
    p_c.add_argument("--preset", default="medium", help="x264 preset (default: medium)")
    p_c.set_defaults(func=cmd_clip)

    p_b = sub.add_parser("batch", help="Batch-conform shots from a JSON manifest")
    p_b.add_argument("manifest", help="JSON list of {id, src, start_s?, dur_s?, size?, kodak?, push_in?, sync_ref?}")
    p_b.add_argument("--out-dir", required=True, help="Output directory for conformed 24fps shots")
    p_b.add_argument("--size", default="1080x1920", help="Default WxH if omitted per item")
    p_b.add_argument("--fps", type=int, default=24, help="Default native FPS")
    p_b.add_argument("--kodak", action="store_true", help="Apply film curve + grain by default")
    p_b.add_argument("--crf", type=int, default=13, help="Default CRF")
    p_b.add_argument("--preset", default="medium", help="x264 preset")
    p_b.set_defaults(func=cmd_batch)

    return ap


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
