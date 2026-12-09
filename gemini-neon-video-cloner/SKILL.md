---
name: gemini-neon-video-cloner
description: Reverse-engineer, clone, and brand-remix high-craft motion graphics & product launch videos (optimized for Apple / Linear / Stripe dark sleek tech promos) using Gemini 4 Neon in Google Antigravity. 100% deterministic code-driven reconstruction (HyperFrames / HTML5 + CSS 3D + SVG + GSAP, zero text-to-video diffusion), powered by FFmpeg timestamped forensic probing and an automated V1->V2->V3 side-by-side frame-diff heatmap verification loop.
---

# Gemini Neon Video Cloner (`gemini-neon-video-cloner`)

Reverse-engineer any motion-graphics or product-launch reference video into a **100% deterministic, editable code project** — and optionally swap in a new brand identity in seconds — powered by **Gemini 4 Neon** (`high` / `xhigh` thinking) inside **Google Antigravity** (or Claude Code / Codex / Cursor).

> **Deterministic Code-Only Law**: This skill **never** calls text-to-video or image-diffusion generators. Every frame is rendered deterministically from HTML, CSS `preserve-3d`, SVG vector paths, Canvas 2D/WebGL, and seek-safe GSAP timelines via the open-source `npx hyperframes` core runtime (or standalone headless Chromium + FFmpeg) — bypassing paid `reverse-any-video` Pro walls while keeping every word, hex color, curve, and metric editable.

---

## 1. Intake & Mode Selection

Check the user's request for these four inputs and ask **only** for what is missing in one concise message (stating defaults):

1. **Reference Video (`--ref`)**: Local `.mp4` / `.mov` / `.webm` path (required). If longer than `45s`, confirm whether to clone a target timestamp slice (`start..end`) or the full piece.
2. **Goal Mode**:
   - `remix` *(default & recommended for publishing)*: Clone the exact shot pacing, 3D camera choreography, spring physics, and lighting craft of the reference, then inject the user's own **Product / Topic, Brand Palette, Copy, and Metrics** (`src/theme.json`).
   - `benchmark-clone`: Reconstruct a 1:1 visual & motion replica of the reference clip strictly for technical study or fidelity benchmarking, followed by optional `remix`.
3. **Visual Archetype** *(default: `type-a-tech-launch`)*:
   - `type-a-tech-launch`: **Apple / Linear / Stripe** dark obsidian optical studio (`#05070B`), `1px` specular gradient glass slates with `3°–8°` 3D perspective tilt, glowing SVG beam traces, damped spring Bento cards, and `tabular-nums` counters. Read [references/type-a-tech-promo-grammar.md](references/type-a-tech-promo-grammar.md).
   - `editorial-paper`: Warm tactile editorial grid (`#F4F1EA`), halftone micro-dots, charcoal display typography, highlighter trim-paths, and multi-plane Z-parallax cards.
   - `auto-match`: Sample exact surface palette and typography hierarchy directly from the reference video.
4. **Audio Pipeline**:
   - `foley-pulse` *(default for unnarrated Type A promos)*: Clean studio foley hits (`-50ms` pre-shifted air whooshes, glass micro-clicks, sub-bass impacts) locked to visual peaks + modern electronic pulse bed at `-14.0 LUFS`.
   - `narrated`: Sync visual beats within `<50ms` of voiceover `20ms` RMS waveform transients + vocal-ducked underscore at `-14.0 LUFS`.

Fixed defaults (state, don't ask unless overridden): **`1920×1080` (or match reference aspect), `30 fps` (or match reference FPS), zero static `2.0s` windows, `-14.0 LUFS` broadcast loudness**.

---

## 2. Four-Phase Closed-Loop Workflow

Read [references/type-a-tech-promo-grammar.md](references/type-a-tech-promo-grammar.md) before writing scene code and [references/review-gate.md](references/review-gate.md) before signing off any render.

### Phase 1 — Multimodal Spatiotemporal Forensic Probe

Never guess motion from a single screenshot. Pair automated FFmpeg telemetry with **Gemini 4 Neon's native 1M-context video perception**:

1. Run the bundled zero-dependency forensic probe script on the reference clip:
   ```bash
   python "$SKILL_DIR/scripts/probe_reference.py" --input "<ref.mp4>" --out "./probe"
   ```
   This generates:
   - `probe/metadata.json`: Exact resolution, FPS, duration, scene-cut timestamps, `20ms` audio RMS transient peaks, and per-second dominant Hex colors.
   - `probe/contact_sheet.jpg`: High-density numbered frame grid with burned-in `t=XX.XXs (#frame)` labels (`4 fps` baseline + burst sampling around motion spikes).
   - `probe/keyframes/`: Individual full-resolution reference frames at key transitions and settle points.
2. Inspect **both** the original `<ref.mp4>` video stream and `probe/contact_sheet.jpg` simultaneously with **Gemini 4 Neon**, then write `MOTION_BLUEPRINT.json` documenting every shot (`tStart`, `tEnd`, camera `scale / translate3d / rotateX / rotateY`, background light pools, card bounding boxes in `%`, typography weight/tracking, exact easing curve e.g. `expo.out` / `back.out(1.25)`, and audio cue timestamps).

### Phase 2 — Deterministic Stage Reconstruction (`V1`)

1. Scaffold an open-source HyperFrames composition (`index.html` + `styles.css` + `scene.js` + `src/theme.json`) or standalone deterministic `render(t)` HTML5 stage:
   - Register a single seek-safe GSAP master timeline (paused, driven strictly by composition seek time; **never** use `setInterval`, `requestAnimationFrame` free-running loops, or unseeded `Math.random()`).
   - Keep optical film grain (`#static-grain`) and radial vignette (`#static-vignette`) on **separate stationary layers** so frame-to-frame encoding never strobes.
   - Externalize all brand text, colors, badges, and chart numbers into `src/theme.json` from day one so switching between `1:1 Clone` and `Brand Remix` is instantaneous.
2. Run static and runtime gates when using HyperFrames CLI:
   ```bash
   npx hyperframes lint
   npx hyperframes validate
   ```

### Phase 3 — Side-by-Side Frame-Diff Heatmap Loop (`V1 -> V2 -> V3` Gate)

A single-pass build (`V1`) typically hits only `~60–70%` fidelity (correct text/boxes, wrong easing momentum, flat borders, missing 3D tilt). You **must** execute at least **two visual-diff feedback rounds**:

1. Render a draft MP4 (`v1_draft.mp4`) or capture matching timestamps via `npx hyperframes snapshot --at ...`, then run the bundled frame-diff inspector:
   ```bash
   python "$SKILL_DIR/scripts/compare_frames.py" \
     --ref "<ref.mp4>" \
     --cand "./renders/v1_draft.mp4" \
     --out "./qc/v1_diff"
   ```
   This produces:
   - `qc/v1_diff/diff_sheet.jpg`: 3-column inspection strips (`[ORIGINAL] | [CANDIDATE] | [PIXEL DIFF HEATMAP]`) across key motion midpoints and settle frames.
   - `qc/v1_diff/diff_report.json`: Per-timestamp pixel similarity (`0–100%`), luminance delta, and quadrant divergence flags.
2. **Inspect `diff_sheet.jpg` directly** and iterate:
   - **`V1 -> V2` (Physics, 3D Geometry & Typography Pass)**: Fix mid-transition lag/lead shown in the heatmap by tuning `cubic-bezier` / GSAP `expo.inOut` / `back.out` curves, correcting `perspective` + `rotateX/Y` angles, matching font tracking (`letter-spacing: -0.03em`), and locking Z-parallax travel. Re-run `compare_frames.py` to confirm heatmap error shrinks significantly.
   - **`V2 -> V3` (Optical Materiality, Specular Highlights & `-50ms` Foley Pass)**: Add `1px` specular gradient borders, radial volumetric glow pools, SVG beam bloom tails, continuous subtle camera drift during holds (`static_2s_windows == 0`), and studio foley hits placed `50ms` ahead of visual peaks (`-14.0 LUFS`).

### Phase 4 — One-Command Brand Remix & Final Delivery

1. If running in `remix` mode (or after verifying `V3` structural lock), populate `src/theme.json` with the user's new brand palette, product UI cards, original copy, and SVG marks — preserving 100% of the verified V3 camera choreography and physics curves while ensuring **zero copyrighted third-party text, logos, or screenshots remain**.
2. Render the final `1920×1080 @ 30fps` MP4 (`--quality high`), generate a final 16-frame Contact Sheet (`qc/final_contact_sheet.jpg`), verify against [references/review-gate.md](references/review-gate.md), and deliver:
   - Final rendered `.mp4` (`-14.0 ± 0.8 LUFS`)
   - Editable composition source + `src/theme.json` + `MOTION_BLUEPRINT.json`
   - `qc/v1_v2_v3_evolution.jpg` or `diff_sheet.jpg` visual proof
