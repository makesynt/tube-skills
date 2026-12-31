#!/usr/bin/env python3
"""
preview_art_fonts.py — Lyric Glyph Coverage Audit, Safe-Zone Multi-Font Compare & Font Subsetting
==================================================================================================
Generalized, cross-platform CLI for the `cinematic-ai-mv` workflow:
  - `check`:   Audit candidate TTF/OTF font files against every unique character in a lyrics file
               so open-source calligraphy fonts NEVER silently fall back to ugly system glyphs.
  - `compare`: Render a 2x2 (up to 4 fonts) real-frame preview sheet with optional TikTok/Douyin
               bottom-35% safe-zone guide so creators can pick the strongest cinema calligraphy look.
  - `subset`:  Subset a chosen font strictly to the unique characters in a lyrics file (+ ASCII)
               via `fontTools.subset` to shrink web/HyperFrames bundles from MBs to KBs.

Required tools: Python 3.9+, pillow.
Optional tools: fonttools (`check` / glyph verification / `subset`).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_EXTS = {".ttf", ".otf", ".ttc"}


def load_ui_font(size: int = 22) -> ImageFont.ImageFont:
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


def extract_unique_chars(lyrics_path: Path) -> set[str]:
    txt = lyrics_path.read_text(encoding="utf-8")
    # Strip SRT sequence numbers & timestamps automatically if given an .srt file
    txt = re.sub(r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[,.]\d{3}", "", txt)
    txt = re.sub(r"(?m)^\s*\d+\s*$", "", txt)
    return {ch for ch in txt if not ch.isspace()}


def check_font_coverage(font_path: Path, chars: set[str]) -> list[str]:
    try:
        from fontTools.ttLib import TTFont
    except ImportError as exc:
        raise RuntimeError("Missing 'fonttools'. Install via: pip install fonttools") from exc
    tt = TTFont(str(font_path), fontNumber=0)
    cmap = tt.getBestCmap() or {}
    return sorted(ch for ch in chars if ord(ch) not in cmap)


def collect_fonts(fonts_arg: list[str]) -> list[Path]:
    found: list[Path] = []
    for item in fonts_arg:
        p = Path(item).resolve()
        if p.is_dir():
            for fp in sorted(p.iterdir()):
                if fp.is_file() and fp.suffix.lower() in FONT_EXTS:
                    found.append(fp)
        elif p.is_file():
            found.append(p)
    if not found:
        raise FileNotFoundError(f"No TTF/OTF font files found in: {fonts_arg}")
    return found


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    center: tuple[float, float],
    text: str,
    font: ImageFont.ImageFont,
    fill: tuple[int, int, int, int],
    tracking: int,
) -> None:
    widths = []
    for ch in text:
        bb = draw.textbbox((0, 0), ch, font=font)
        widths.append(max(4, bb[2] - bb[0]))
    total_w = sum(widths) + tracking * max(0, len(text) - 1)
    cx, cy = center
    x = cx - total_w / 2.0
    for dx, dy, alpha in [(0, 3, 220), (0, 6, 150), (0, 1, 245)]:
        tx = x
        for ch, w in zip(text, widths):
            draw.text((tx + dx, cy + dy), ch, font=font, fill=(4, 7, 14, alpha), anchor="lm")
            tx += w + tracking
    tx = x
    for ch, w in zip(text, widths):
        draw.text((tx, cy), ch, font=font, fill=fill, anchor="lm")
        tx += w + tracking


def cmd_check(args: argparse.Namespace) -> int:
    chars = extract_unique_chars(Path(args.lyrics).resolve())
    fonts = collect_fonts(args.fonts)
    results = []
    for fp in fonts:
        missing = check_font_coverage(fp, chars)
        ok = len(missing) == 0
        status = "PASS (0 missing)" if ok else f"FAIL ({len(missing)} missing: {''.join(missing[:12])})"
        print(f"  {fp.name:<34} {fp.stat().st_size//1024:>5} KB | {status}")
        results.append({
            "font": fp.name,
            "path": str(fp),
            "unique_chars_checked": len(chars),
            "missing_count": len(missing),
            "missing_chars": "".join(missing),
            "pass": ok,
        })
    if args.json_out:
        out_p = Path(args.json_out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if any(r["pass"] for r in results) else 2


def cmd_compare(args: argparse.Namespace) -> int:
    bg_p = Path(args.bg).resolve()
    if not bg_p.exists():
        raise FileNotFoundError(f"Background frame not found: {bg_p}")

    fonts = collect_fonts(args.fonts)
    chars: set[str] | None = extract_unique_chars(Path(args.lyrics).resolve()) if args.lyrics else None

    checked: list[tuple[Path, int]] = []
    has_ft = True
    try:
        import fontTools  # noqa: F401
    except ImportError:
        has_ft = False

    for fp in fonts:
        miss_n = 0
        if chars is not None and has_ft:
            miss = check_font_coverage(fp, chars)
            miss_n = len(miss)
            if args.only_complete and miss_n > 0:
                print(f"  [SKIP] {fp.name} ({miss_n} missing glyphs)")
                continue
        checked.append((fp, miss_n))

    if not checked:
        raise RuntimeError("No candidate fonts passed glyph completeness filter.")
    checked = checked[:4]

    base = Image.open(bg_p).convert("RGBA")
    portrait = base.height >= base.width
    full_w, full_h = (1080, 1920) if portrait else (1920, 1080)
    base = base.resize((full_w, full_h), Image.Resampling.LANCZOS)

    tw, th = (540, 960) if portrait else (960, 540)
    cols = 2 if len(checked) > 1 else 1
    rows = math.ceil(len(checked) / cols)
    grid = Image.new("RGB", (tw * cols, th * rows), (8, 11, 18))

    ui_hdr = load_ui_font(30 if portrait else 28)
    ui_sub = load_ui_font(22)
    en_font = ImageFont.truetype(args.en_font, 26) if args.en_font else load_ui_font(24)

    for idx, (fp, miss_n) in enumerate(checked):
        frame = base.copy()
        ov = Image.new("RGBA", (full_w, full_h), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)

        sz = args.font_size
        f_title = ImageFont.truetype(str(fp), int(sz * 1.32))
        f_line = ImageFont.truetype(str(fp), sz)
        f_line2 = ImageFont.truetype(str(fp), int(sz * 0.88))

        od.rectangle([0, 0, full_w, 122], fill=(6, 9, 16, 215))
        miss_tag = f"missing={miss_n}" if (chars is not None and has_ft) else "glyphs=unchecked"
        od.text((34, 22), f"Option {idx + 1}: {fp.stem}", font=ui_hdr, fill=(252, 232, 186, 255))
        od.text((34, 68), f"{fp.name}  ({fp.stat().st_size//1024} KB | {miss_tag})", font=ui_sub, fill=(210, 226, 245, 240))

        if portrait:
            draw_tracked_text(od, (full_w / 2, 270), args.sample_title, f_title, (255, 251, 242, 255), 16)
            # Bottom 35% TikTok/Douyin safe-zone line (y = 1920 * 0.65 = 1248)
            safe_y = int(full_h * 0.68)
            if args.show_safe_zone:
                od.rectangle([0, safe_y, full_w, full_h], fill=(220, 38, 38, 56))
                od.line([(0, safe_y), (full_w, safe_y)], fill=(255, 196, 54, 220), width=4)
                od.text((30, safe_y + 14), "BOTTOM 32% PLATFORM UI DANGER ZONE (AVOID SUBTITLES HERE)", font=ui_sub, fill=(255, 220, 120, 235))
            draw_tracked_text(od, (full_w / 2, 1140), args.sample_line1, f_line, (251, 244, 230, 255), 10)
            od.text((full_w / 2, 1200), args.sample_en, font=en_font, fill=(248, 238, 218, 220), anchor="mm")
            draw_tracked_text(od, (full_w / 2, 1268), args.sample_line2, f_line2, (248, 226, 182, 255), 8)
        else:
            draw_tracked_text(od, (full_w / 2, 230), args.sample_title, f_title, (255, 251, 242, 255), 16)
            draw_tracked_text(od, (full_w / 2, 860), args.sample_line1, f_line, (251, 244, 230, 255), 10)
            od.text((full_w / 2, 922), args.sample_en, font=en_font, fill=(248, 238, 218, 220), anchor="mm")

        comp = Image.alpha_composite(frame, ov).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        grid.paste(comp, (c * tw, r * th))

    out_p = Path(args.out).resolve()
    out_p.parent.mkdir(parents=True, exist_ok=True)
    grid.save(out_p, format="JPEG", quality=94, subsampling=0)
    print(f"[COMPARE OK] {out_p} ({len(checked)} font(s))")
    return 0


def cmd_subset(args: argparse.Namespace) -> int:
    try:
        from fontTools import subset as ft_subset
    except ImportError:
        print("ERROR: 'fonttools' is required for subsetting. Install via: pip install fonttools", file=sys.stderr)
        return 2

    src = Path(args.font).resolve()
    dst = Path(args.out).resolve()
    dst.parent.mkdir(parents=True, exist_ok=True)
    chars = extract_unique_chars(Path(args.lyrics).resolve())
    ascii_extras = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,'-·—◇ "
    text = "".join(sorted(chars)) + ascii_extras

    opts = ft_subset.Options()
    font = ft_subset.load_font(str(src), opts)
    subsetter = ft_subset.Subsetter(options=opts)
    subsetter.populate(text=text)
    subsetter.subset(font)
    ft_subset.save_font(font, str(dst), opts)
    print(f"[SUBSET OK] {src.name} ({src.stat().st_size//1024} KB) -> {dst.name} ({dst.stat().st_size//1024} KB | {len(chars)} lyric chars)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="MV Open-Source Art Font Glyph Check, Safe-Zone Comparison & Subsetting CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ck = sub.add_parser("check", help="Check candidate TTF/OTF fonts for zero missing lyric glyphs")
    p_ck.add_argument("--lyrics", required=True, help="Lyrics .txt or .srt file")
    p_ck.add_argument("--fonts", nargs="+", required=True, help="Font file(s) or directory of TTF/OTF fonts")
    p_ck.add_argument("--json-out", default="", help="Optional JSON report path")
    p_ck.set_defaults(func=cmd_check)

    p_cm = sub.add_parser("compare", help="Generate multi-font real-frame comparison sheet with bottom-35%% safe zone")
    p_cm.add_argument("--bg", required=True, help="Background hero still image (9:16 or 16:9)")
    p_cm.add_argument("--fonts", nargs="+", required=True, help="Up to 4 candidate font files or a font directory")
    p_cm.add_argument("--lyrics", default="", help="Optional lyrics .txt/.srt for live missing-glyph count")
    p_cm.add_argument("--only-complete", action="store_true", help="Skip fonts that have any missing lyric glyph")
    p_cm.add_argument("--sample-title", default="月落满城雪", help="Sample MV title text")
    p_cm.add_argument("--sample-line1", default="我借漫天的雪", help="Sample primary lyric line")
    p_cm.add_argument("--sample-line2", default="可惜有些人  只在梦里出现", help="Sample secondary lyric line")
    p_cm.add_argument("--sample-en", default="Borrowing all the falling snow", help="Sample English subtitle line")
    p_cm.add_argument("--en-font", default="", help="Optional italic serif TTF/OTF for English subtitle")
    p_cm.add_argument("--font-size", type=int, default=68, help="Primary lyric font size on 1080px base (default: 68)")
    p_cm.add_argument("--show-safe-zone", action="store_true", default=True, help="Overlay bottom-32%% short-video danger zone")
    p_cm.add_argument("--out", required=True, help="Output comparison JPEG path")
    p_cm.set_defaults(func=cmd_compare)

    p_sb = sub.add_parser("subset", help="Subset a chosen font strictly to unique lyric glyphs + ASCII")
    p_sb.add_argument("--font", required=True, help="Source TTF/OTF font path")
    p_sb.add_argument("--lyrics", required=True, help="Lyrics .txt or .srt file")
    p_sb.add_argument("--out", required=True, help="Output subsetted font path")
    p_sb.set_defaults(func=cmd_subset)

    return ap


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
