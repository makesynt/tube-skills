# Gemini Neon Video Cloner — `V1 -> V2 -> V3` Frame-Diff & Delivery QA Gate

Before delivering any cloned benchmark or brand-remixed MP4, verify all six gates using `scripts/compare_frames.py` and the final 16-frame Contact Sheet:

## 1. Mandatory `V1 -> V2 -> V3` Progression Audit

| Stage | Expected Fidelity | What Must Be Fixed Before Advancing |
| :--- | :--- | :--- |
| **`V1` (Structural Draft)** | `~60% – 70%` | Element hierarchy, timeline cut points, canvas aspect ratio, and `src/theme.json` bindings compile cleanly (`lint` + `validate` = 0 errors). |
| **`V2` (Physics & 3D Lock)** | `~85% – 92%` | Side-by-side `diff_sheet.jpg` confirms card bounding boxes, 3D `rotateX/Y` tilt angles, spring overshoot, and easing velocities match reference mid-transition frames without lag. |
| **`V3` (Optical & Sonic Polish)** | `>= 95%` (Clone) / Studio-Grade (Remix) | `1px` specular glass borders, volumetric light pools, SVG bloom tails, decoupled anti-flicker grain, continuous hold drift, and `-50ms` studio foley at `-14.0 LUFS` verified. |

## 2. Continuous Motion Gate (`static_2s_windows == 0`)

- Scan every consecutive `2.0s` window across the rendered MP4.
- Even during text reading holds, camera or lighting must maintain subtle inertial drift (`3–5%` slow push, Z-parallax float, or specular sweep). Zero frozen slide frames.

## 3. Safe-Margin & Typography Gate (`56px` Inset)

- No headline, Bento card border, numeric counter, or caption may clip or approach within `56px` of the `1920×1080` frame edge at peak 3D tilt or spring overshoot.
- Zero missing CJK/Latin glyphs (`□`) and zero verbatim phrase duplication across simultaneous on-screen elements.

## 4. Anti-Flicker & Seam Purity Gate

- Verify `#static-grain` and `#static-vignette` produce zero frame-to-frame luminance pumping in dark regions.
- Verify deferred/staggered elements start at `opacity: 0` or completely off-canvas prior to their entrance frame (zero `t=0` ghost flashes).

## 5. Broadcast Acoustic Gate (`-14.0 ± 0.8 LUFS`)

- Measure integrated loudness with `ffmpeg -af ebur128`: target `-14.0 ± 0.8 LUFS` and `TP <= -1.0 dBTP`.
- Confirm foley cues align cleanly with visual impacts without harsh digital clipping or synthetic sine-sweep beeps.

## 6. Commercial Remix Originality Gate (For `remix` Deliverables)

- When delivering a remixed promo for publication, confirm **100% of third-party brand names, logos, proprietary UI screenshots, and verbatim copy** have been replaced via `src/theme.json` — retaining only the transformative motion grammar, pacing, and lighting choreography.
