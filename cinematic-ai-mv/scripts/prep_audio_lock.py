#!/usr/bin/env python3
"""
prep_audio_lock.py — Stage 1 Audio-First Cold-Start Master, Demucs Vocal Isolation & Whisper Timing
===================================================================================================
Generalized, cross-platform CLI for the `cinematic-ai-mv` workflow:
  - `cut`:         Trim a full song into a high-retention climax cold-start master (e.g. 60-80s),
                   apply smooth fade-in/fade-out, and calibrate to exact -14.0 LUFS (48kHz stereo).
  - `vocal-slice`: Slice and loudness-boost (-12.0 LUFS default) pure dry vocal clips for the
                   ~20% close-up singing shots fed into dynamic lip-sync engines.
  - `separate`:    Optional wrapper around `demucs` to isolate `vocals.wav` & `no_vocals.wav`.
  - `transcribe`:  Optional wrapper around `faster-whisper` to export verbatim `lyrics.srt`
                   and millisecond `words.json` directly from the dry vocal track.

Required tools: Python 3.9+, ffmpeg, ffprobe.
Optional tools: demucs (`separate`), faster-whisper (`transcribe`).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CFLAGS = 0x00004000 if os.name == "nt" else 0


def require_bin(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required binary '{name}' not found in PATH.")
    return path


def measure_ebur128(audio_path: Path) -> tuple[float, float]:
    p = subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-threads", "2",
            "-i", str(audio_path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
    )
    txt = p.stderr or ""
    lufs_m = re.findall(r"I:\s*([-\d.]+)\s*LUFS", txt)
    pk_m = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", txt)
    if not lufs_m:
        raise RuntimeError(f"Failed to parse EBU R128 loudness for {audio_path}")
    return float(lufs_m[-1]), (float(pk_m[-1]) if pk_m else -99.0)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", str(path),
        ],
        text=True, stdin=subprocess.DEVNULL, creationflags=CFLAGS,
    ).strip()
    return float(out)


def render_normalized_segment(
    src: Path,
    out_wav: Path,
    start_s: float,
    dur_s: float,
    target_lufs: float,
    fade_in_s: float,
    fade_out_s: float,
    sample_rate: int = 48000,
    limiter_limit: float = 0.84,
) -> dict:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mv_audio_") as td:
        raw_wav = Path(td) / "raw.wav"
        af_parts = [f"atrim=start={start_s:.4f}:duration={dur_s:.4f}", "asetpts=PTS-STARTPTS"]
        if fade_in_s > 0.0:
            af_parts.append(f"afade=t=in:st=0:d={fade_in_s:.3f}:curve=hsin")
        if fade_out_s > 0.0 and dur_s > fade_out_s + 0.05:
            fo_st = max(0.0, dur_s - fade_out_s)
            af_parts.append(f"afade=t=out:st={fo_st:.3f}:d={fade_out_s:.3f}:curve=hsin")

        cmd = [
            "ffmpeg", "-y", "-nostdin", "-hide_banner", "-loglevel", "error", "-threads", "2",
            "-i", str(src), "-vn", "-af", ",".join(af_parts),
            "-ac", "2", "-ar", str(sample_rate), "-c:a", "pcm_s16le", str(raw_wav),
        ]
        subprocess.run(cmd, stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True)

        raw_lufs, _ = measure_ebur128(raw_wav)
        gain_db = max(-18.0, min(18.0, target_lufs - raw_lufs)) if raw_lufs > -60.0 else 0.0

        subprocess.run(
            [
                "ffmpeg", "-y", "-nostdin", "-hide_banner", "-loglevel", "error", "-threads", "2",
                "-i", str(raw_wav),
                "-af", f"volume={gain_db:.2f}dB,alimiter=limit={limiter_limit:.2f}:attack=3:release=40:level=false",
                "-ac", "2", "-ar", str(sample_rate), "-c:a", "pcm_s16le", str(out_wav),
            ],
            stdin=subprocess.DEVNULL, creationflags=CFLAGS, check=True,
        )

    fin_lufs, fin_pk = measure_ebur128(out_wav)
    fin_dur = probe_duration(out_wav)
    return {
        "file": str(out_wav),
        "start_s": round(start_s, 4),
        "duration_s": round(fin_dur, 4),
        "lufs": round(fin_lufs, 2),
        "true_peak_dbfs": round(fin_pk, 2),
        "sample_rate": sample_rate,
    }


def cmd_cut(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    src = Path(args.input).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input audio not found: {src}")
    total_dur = probe_duration(src)
    dur_s = args.duration if args.duration is not None else max(0.5, total_dur - args.start)
    info = render_normalized_segment(
        src=src,
        out_wav=Path(args.out).resolve(),
        start_s=args.start,
        dur_s=dur_s,
        target_lufs=args.target_lufs,
        fade_in_s=args.fade_in,
        fade_out_s=args.fade_out,
        sample_rate=args.sr,
    )
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


def cmd_vocal_slice(args: argparse.Namespace) -> int:
    require_bin("ffmpeg")
    require_bin("ffprobe")
    src = Path(args.input).resolve()
    if not src.exists():
        raise FileNotFoundError(f"Vocal stem not found: {src}")
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    specs: list[tuple[str, float, float]] = []
    if args.spec_json:
        data = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))
        for item in data:
            specs.append((str(item["id"]), float(item["start_s"]), float(item["dur_s"])))
    if args.slices:
        for tok in args.slices.split(","):
            tok = tok.strip()
            if not tok:
                continue
            parts = tok.split(":")
            if len(parts) != 3:
                raise ValueError(f"Invalid slice token '{tok}'. Expected ID:START_S:DUR_S")
            specs.append((parts[0].strip(), float(parts[1]), float(parts[2])))
    if not specs:
        raise ValueError("Provide --slices 'S02:3.0:3.125,...' or --spec-json slices.json")

    results = []
    for sid, st, dur in specs:
        out_wav = out_dir / f"{sid}_vocal_boost.wav"
        info = render_normalized_segment(
            src=src,
            out_wav=out_wav,
            start_s=st,
            dur_s=dur,
            target_lufs=args.target_lufs,
            fade_in_s=0.04,
            fade_out_s=0.06,
            sample_rate=args.sr,
            limiter_limit=0.90,
        )
        info["id"] = sid
        results.append(info)
        print(f"[OK] {sid} [{st:.3f}s +{dur:.3f}s] -> {out_wav.name} | {info['lufs']:.1f} LUFS (TP={info['true_peak_dbfs']:.1f} dBFS)")

    manifest_p = out_dir / "lipsync_slices_manifest.json"
    manifest_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[MANIFEST] {manifest_p} ({len(results)} slice(s))")
    return 0


def cmd_separate(args: argparse.Namespace) -> int:
    if not shutil.which("demucs"):
        print("ERROR: 'demucs' is not installed. Install via: pip install demucs", file=sys.stderr)
        return 2
    src = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["demucs", "--two-stems=vocals", "-n", args.model, "-o", str(out_dir), str(src)]
    print("[DEMUCS]", " ".join(cmd))
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, creationflags=CFLAGS).returncode


def format_srt_tc(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cmd_transcribe(args: argparse.Namespace) -> int:
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("ERROR: 'faster-whisper' is not installed. Install via: pip install faster-whisper", file=sys.stderr)
        return 2

    src = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    device = args.device
    compute_type = "float16" if device == "cuda" else "int8"
    if device == "auto":
        try:
            model = WhisperModel(args.model, device="cuda", compute_type="float16")
        except Exception:
            model = WhisperModel(args.model, device="cpu", compute_type="int8")
    else:
        model = WhisperModel(args.model, device=device, compute_type=compute_type)

    segs_iter, info = model.transcribe(
        str(src),
        language=(None if args.language == "auto" else args.language),
        beam_size=5,
        word_timestamps=True,
    )
    segs = list(segs_iter)
    srt_lines = []
    words_out = []
    for i, s in enumerate(segs, 1):
        txt = s.text.strip()
        srt_lines.append(f"{i}\n{format_srt_tc(s.start)} --> {format_srt_tc(s.end)}\n{txt}\n")
        words_out.append({
            "index": i,
            "start": round(s.start, 3),
            "end": round(s.end, 3),
            "text": txt,
            "words": [
                {"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
                for w in (s.words or [])
            ],
        })

    srt_p = out_dir / "lyrics.srt"
    json_p = out_dir / "words.json"
    srt_p.write_text("\n".join(srt_lines), encoding="utf-8")
    json_p.write_text(json.dumps({"language": info.language, "segments": words_out}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[WHISPER OK] lang={info.language} | segments={len(segs)} -> {srt_p} & {json_p}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Stage 1 MV Audio Cold-Start Master, Vocal Slicer & Alignment CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cut = sub.add_parser("cut", help="Trim climax cold-start master WAV and calibrate loudness")
    p_cut.add_argument("input", help="Source song audio/video file")
    p_cut.add_argument("--start", type=float, default=0.0, help="Start offset in seconds (default: 0.0)")
    p_cut.add_argument("--duration", type=float, default=None, help="Target clip duration in seconds (default: to end)")
    p_cut.add_argument("--fade-in", type=float, default=0.15, help="Fade-in seconds (default: 0.15)")
    p_cut.add_argument("--fade-out", type=float, default=2.0, help="Fade-out seconds (default: 2.0)")
    p_cut.add_argument("--target-lufs", type=float, default=-14.0, help="Target integrated LUFS (default: -14.0)")
    p_cut.add_argument("--sr", type=int, default=48000, help="Output sample rate (default: 48000)")
    p_cut.add_argument("--out", required=True, help="Output master WAV path")
    p_cut.set_defaults(func=cmd_cut)

    p_vs = sub.add_parser("vocal-slice", help="Slice & boost dry vocal clips (-12 LUFS) for lip-sync shots")
    p_vs.add_argument("input", help="Demucs dry vocals WAV path")
    p_vs.add_argument("--slices", default="", help="Comma-separated ID:START_S:DUR_S (e.g. S02:3.0:3.125,S11:31.25:3.5)")
    p_vs.add_argument("--spec-json", default="", help="Optional JSON list of {id, start_s, dur_s}")
    p_vs.add_argument("--target-lufs", type=float, default=-12.0, help="Target vocal boost LUFS (default: -12.0)")
    p_vs.add_argument("--sr", type=int, default=48000, help="Output sample rate (default: 48000)")
    p_vs.add_argument("--out-dir", required=True, help="Output directory for boosted lip-sync WAV slices")
    p_vs.set_defaults(func=cmd_vocal_slice)

    p_sep = sub.add_parser("separate", help="Run Demucs 2-stem vocal separation")
    p_sep.add_argument("input", help="Master song WAV path")
    p_sep.add_argument("--model", default="htdemucs", help="Demucs model name (default: htdemucs)")
    p_sep.add_argument("--out-dir", required=True, help="Output directory for Demucs stems")
    p_sep.set_defaults(func=cmd_separate)

    p_tr = sub.add_parser("transcribe", help="Transcribe dry vocals with faster-whisper into SRT + words.json")
    p_tr.add_argument("input", help="Dry vocals WAV path")
    p_tr.add_argument("--model", default="small", help="Whisper model size (default: small)")
    p_tr.add_argument("--language", default="zh", help="Language code or 'auto' (default: zh)")
    p_tr.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"], help="Inference device")
    p_tr.add_argument("--out-dir", required=True, help="Output directory for lyrics.srt and words.json")
    p_tr.set_defaults(func=cmd_transcribe)

    return ap


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
