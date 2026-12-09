#!/usr/bin/env python3
"""
Side-by-Side Frame-Diff & Motion Liveness Inspector for gemini-neon-video-cloner.
Drives the mandatory V1 -> V2 -> V3 visual self-correction loop.

Zero external pip dependencies (Python 3.10+ stdlib + ffmpeg/ffprobe).
Outputs:
  - diff_sheet.jpg: Stacked 3-panel strips [ORIGINAL | CANDIDATE | AMPLIFIED DIFF HEATMAP]
  - diff_report.json: Per-timestamp similarity %, p95 error, 3x3 spatial quadrant deltas,
    and candidate 2.0s static-window check (`static_2s_windows == 0`).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


QUADRANTS = [
    "top-left", "top-center", "top-right",
    "mid-left", "center", "mid-right",
    "bot-left", "bot-center", "bot-right",
]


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


def get_duration(path: Path) -> float:
    res = run_cmd([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ])
    try:
        return float((res.stdout or "0").strip())
    except ValueError:
        return 0.0


def decode_rgb_frame(video_path: Path, t_sec: float, w: int = 360, h: int = 202) -> bytes:
    res = run_cmd([
        "ffmpeg", "-hide_banner", "-v", "error",
        "-ss", f"{t_sec:.3f}", "-i", str(video_path),
        "-frames:v", "1",
        "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ], capture_bytes=True)
    return res.stdout or b""


def compute_frame_metrics(ref_rgb: bytes, cand_rgb: bytes, w: int = 360, h: int = 202) -> dict:
    expected = w * h * 3
    if len(ref_rgb) < expected or len(cand_rgb) < expected:
        return {"similarity_pct": 0.0, "mae": 255.0, "p95_delta": 255.0, "worst_quadrant": "unknown", "quadrant_mae": {}}

    quad_sum = [0.0] * 9
    quad_cnt = [0] * 9
    pixel_deltas: list[float] = []
    qw, qh = w / 3.0, h / 3.0

    idx = 0
    for y in range(h):
        qy = min(2, int(y / qh))
        for x in range(w):
            qx = min(2, int(x / qw))
            d = (
                abs(ref_rgb[idx] - cand_rgb[idx])
                + abs(ref_rgb[idx + 1] - cand_rgb[idx + 1])
                + abs(ref_rgb[idx + 2] - cand_rgb[idx + 2])
            ) / 3.0
            pixel_deltas.append(d)
            q_idx = qy * 3 + qx
            quad_sum[q_idx] += d
            quad_cnt[q_idx] += 1
            idx += 3

    mae = sum(pixel_deltas) / len(pixel_deltas)
    pixel_deltas.sort()
    p95 = pixel_deltas[int(len(pixel_deltas) * 0.95)]
    q_map = {
        QUADRANTS[i]: round(quad_sum[i] / max(1, quad_cnt[i]), 2)
        for i in range(9)
    }
    worst_q = max(q_map.items(), key=lambda kv: kv[1])[0]
    similarity = round(max(0.0, 100.0 * (1.0 - mae / 255.0)), 2)

    return {
        "similarity_pct": similarity,
        "mae": round(mae, 2),
        "p95_delta": round(p95, 2),
        "worst_quadrant": worst_q,
        "quadrant_mae": q_map,
    }


def check_static_2s_windows(cand_path: Path, duration: float) -> dict:
    """Scan at 2fps across consecutive 2.0s windows (5 samples per 2s window)."""
    w, h = 160, 90
    res = run_cmd([
        "ffmpeg", "-hide_banner", "-v", "error",
        "-i", str(cand_path),
        "-vf", f"fps=2,scale={w}:{h}",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ], capture_bytes=True)
    raw = res.stdout or b""
    fb = w * h * 3
    n = len(raw) // fb
    if n < 5:
        return {"static_2s_windows": 0, "windows_checked": 0, "flagged_ranges": []}

    step_diffs = []
    for i in range(n - 1):
        a = raw[i * fb : (i + 1) * fb]
        b = raw[(i + 1) * fb : (i + 2) * fb]
        # Subsample every 4th byte for speed
        s = sum(abs(a[k] - b[k]) for k in range(0, fb, 4)) / (fb // 4)
        step_diffs.append(s)

    flagged = []
    # 4 consecutive 0.5s intervals = 2.0s window
    for start_i in range(len(step_diffs) - 3):
        win_max = max(step_diffs[start_i : start_i + 4])
        if win_max < 0.35:
            flagged.append({"start_sec": round(start_i * 0.5, 2), "end_sec": round((start_i + 4) * 0.5, 2)})

    return {
        "static_2s_windows": len(flagged),
        "windows_checked": max(0, len(step_diffs) - 3),
        "flagged_ranges": flagged,
    }


def render_strip(ref_path: Path, cand_path: Path, t_sec: float, out_strip: Path) -> bool:
    fc = (
        "[0:v]scale=560:315:force_original_aspect_ratio=decrease,"
        "pad=560:315:(ow-iw)/2:(oh-ih)/2:black,format=rgb24,split=2[ref1][ref2];"
        "[1:v]scale=560:315:force_original_aspect_ratio=decrease,"
        "pad=560:315:(ow-iw)/2:(oh-ih)/2:black,format=rgb24,split=2[cand1][cand2];"
        "[ref1][cand1]blend=all_mode=difference,curves=all='0/0 0.18/0.85 1/1'[diff];"
        "[ref2][cand2][diff]hstack=inputs=3"
    )
    res = run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-v", "error",
        "-ss", f"{t_sec:.3f}", "-i", str(ref_path),
        "-ss", f"{t_sec:.3f}", "-i", str(cand_path),
        "-frames:v", "1",
        "-filter_complex", fc,
        "-q:v", "3", str(out_strip),
    ])
    return res.returncode == 0 and out_strip.exists()


def main() -> None:
    parser = argparse.ArgumentParser(description="Side-by-side frame-diff heatmap & motion liveness gate.")
    parser.add_argument("--ref", required=True, help="Original reference video path")
    parser.add_argument("--cand", required=True, help="Candidate rendered video path")
    parser.add_argument("--out", default="./qc/diff", help="Output directory for diff sheet & report")
    parser.add_argument("--timestamps", default="", help="Optional comma-separated timestamps in seconds")
    parser.add_argument("--samples", type=int, default=8, help="Number of auto-sampled timestamps (default: 8)")
    args = parser.parse_args()

    ref_path = Path(args.ref).resolve()
    cand_path = Path(args.cand).resolve()
    if not ref_path.exists() or not cand_path.exists():
        print("ERROR: Both --ref and --cand video files must exist.", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out).resolve()
    strips_dir = out_dir / "strips"
    strips_dir.mkdir(parents=True, exist_ok=True)

    dur = min(get_duration(ref_path), get_duration(cand_path))
    if dur <= 0.05:
        print("ERROR: Could not read valid positive duration from inputs.", file=sys.stderr)
        sys.exit(1)

    if args.timestamps.strip():
        ts_list = [round(float(x.strip()), 3) for x in args.timestamps.split(",") if x.strip()]
    else:
        n = max(3, min(16, args.samples))
        ts_list = [round(dur * (i + 0.5) / n, 3) for i in range(n)]

    rows = []
    strip_files: list[Path] = []
    for idx, t in enumerate(ts_list):
        t_clamped = min(max(0.0, t), max(0.0, dur - 0.05))
        ref_rgb = decode_rgb_frame(ref_path, t_clamped)
        cand_rgb = decode_rgb_frame(cand_path, t_clamped)
        metrics = compute_frame_metrics(ref_rgb, cand_rgb)

        strip_path = strips_dir / f"strip_{idx + 1:02d}_t{t_clamped:06.2f}s.jpg"
        if render_strip(ref_path, cand_path, t_clamped, strip_path):
            strip_files.append(strip_path)

        rows.append({"t_sec": t_clamped, "strip": strip_path.name, **metrics})

    diff_sheet = out_dir / "diff_sheet.jpg"
    if len(strip_files) == 1:
        diff_sheet.write_bytes(strip_files[0].read_bytes())
    elif len(strip_files) > 1:
        inputs = []
        for sf in strip_files:
            inputs.extend(["-i", str(sf)])
        fc_v = "".join(f"[{i}:v]" for i in range(len(strip_files))) + f"vstack=inputs={len(strip_files)}"
        run_cmd(["ffmpeg", "-y", "-hide_banner", "-v", "error", *inputs, "-filter_complex", fc_v, "-q:v", "3", str(diff_sheet)])

    liveness = check_static_2s_windows(cand_path, get_duration(cand_path))
    mean_sim = round(sum(r["similarity_pct"] for r in rows) / max(1, len(rows)), 2)

    if mean_sim >= 94.0 and liveness["static_2s_windows"] == 0:
        verdict = "PASS_V3_LOCK"
    elif mean_sim >= 84.0:
        verdict = "READY_FOR_V3_OPTICAL_AND_FOLEY_PASS"
    else:
        verdict = "NEEDS_V2_PHYSICS_AND_GEOMETRY_CALIBRATION"

    report = {
        "verdict": verdict,
        "mean_similarity_pct": mean_sim,
        "duration_compared_sec": round(dur, 3),
        "liveness_gate": liveness,
        "diff_sheet": str(diff_sheet) if diff_sheet.exists() else None,
        "samples": rows,
    }
    report_path = out_dir / "diff_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "ok": True,
        "verdict": verdict,
        "mean_similarity_pct": mean_sim,
        "static_2s_windows": liveness["static_2s_windows"],
        "diff_sheet": str(diff_sheet),
        "diff_report": str(report_path),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
