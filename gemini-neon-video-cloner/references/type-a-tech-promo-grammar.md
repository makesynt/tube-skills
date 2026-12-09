# Type A Sleek Tech Promo Grammar (`apple-linear-stripe`)

Reference craft manual for reconstructing and remixing **Apple, Linear, Stripe, Vercel, and Raycast** dark-mode product launch & motion-graphics shorts in deterministic HTML5 + CSS 3D + SVG + GSAP.

---

## 1. Obsidian Optical Stage & Anti-Flicker Layering

Never use flat `#000000` or CSS web-page chrome. Build a 4-plane optical darkroom:

1. **Base Abyss (`Z = -200px`)**: `#05070B` to `#090D16` deep slate-obsidian base with a subtle `1px` architectural grid (`rgba(255,255,255,0.028)`, `64px × 64px`) masked radially so edges fade cleanly into darkness.
2. **Volumetric Light Pools (`Z = -120px`)**: 2–3 large blurred radial gradients (`600px–1100px`, `filter: blur(90px)`) in restrained electric cyan (`rgba(56,189,248,0.14)`), indigo (`rgba(99,102,241,0.13)`), or warm amber-gold (`rgba(245,158,11,0.10)`) that drift slowly (`15–30px/s`) to create living atmospheric sheen across glass surfaces.
3. **3D Hero Stage (`Z = 0 .. +120px`)**: `perspective: 1400px; transform-style: preserve-3d;` hosting frameless cinema slates, Bento metric cards, and SVG signal traces.
4. **Stationary Optical Finish (`#static-grain` & `#static-vignette`)**:
   - **Strict Anti-Flicker Rule**: Render micro-grain (`opacity: 0.035`) and peripheral vignette (`radial-gradient(circle at 50% 50%, transparent 58%, rgba(2,4,8,0.68) 100%)`) on **fixed, non-animating top overlays**. Never regenerate random canvas noise per frame.

---

## 2. Frameless Specular Glass Slates (Zero SaaS Boilerplate)

- **Ban Web Chrome**: Never draw fake browser traffic-light bars (`.mon-bar`), sticky top navbars, `// KICKER` monospace micro-tags, or thick solid borders.
- **1px Specular Gradient Hairline**:
  Use dual-background or mask-composite borders so light catches the top-left rim and falls off along the bottom-right:
  ```css
  .glass-slate {
    background:
      linear-gradient(165deg, rgba(22, 27, 38, 0.86) 0%, rgba(10, 13, 20, 0.92) 100%) padding-box,
      linear-gradient(135deg, rgba(255, 255, 255, 0.26) 0%, rgba(255, 255, 255, 0.05) 45%, rgba(56, 189, 248, 0.18) 100%) border-box;
    border: 1px solid transparent;
    border-radius: 20px;
    box-shadow:
      0 30px 80px -20px rgba(0, 0, 0, 0.78),
      0 12px 28px -8px rgba(0, 0, 0, 0.55),
      inset 0 1px 0 0 rgba(255, 255, 255, 0.12);
    backdrop-filter: blur(20px);
  }
  ```
- **Specular Sheen Sweep**: On hero reveals, sweep an angled soft highlight band (`linear-gradient(105deg, transparent 35%, rgba(255,255,255,0.10) 50%, transparent 65%)`) across the card surface over `0.65s`.

---

## 3. Signature Motion Physics & Spatial Choreography

1. **Apple Snap Out (`expo.out` / `cubic-bezier(0.16, 1, 0.3, 1)`)**:
   - Fast initial impulse (`70%` of travel in the first `28%` of duration) followed by a long, velvety deceleration settle. Ideal for hero UI slate entrances (`0.65s–0.85s`).
2. **3D Perspective Pitch-and-Settle**:
   - Enter hero slates from `translate3d(0, 56px, -90px) rotateX(11deg) rotateY(-4deg)` settling smoothly to `translate3d(0, 0, 0) rotateX(2deg) rotateY(-1deg)` — then keep a subtle `±0.8deg` / `12px` inertial float during the hold so the frame stays alive.
3. **Staggered Bento Pop-Out (`back.out(1.25)`)**:
   - Stagger child metric cards by `0.06s–0.09s`. Elevate the active focal card to `translateZ(65px)` while dimming sibling cards to `opacity: 0.42; filter: brightness(0.68)` (Single-Focus Spotlight Law).
4. **SVG Glowing Signal Beams**:
   - Animate `stroke-dashoffset` along rounded orthogonal circuit paths (`rx="12"`), pairing a crisp `1.5px` core stroke (`#E0F2FE`) with a blurred `6px` bloom under-stroke (`#38BDF8`, `filter: blur(5px)`).
5. **Display Typography & Tabular Odometer**:
   - Headlines: `Inter` / `SF Pro Display` / `Plus Jakarta Sans` + `Noto Sans SC`, weight `700–800`, tight tracking `-0.03em` to `-0.04em`, subtle metallic-white gradient fill (`#FFFFFF` to `#CBD5E1`).
   - Metrics: Always enforce `font-variant-numeric: tabular-nums;` so rolling counters never jitter horizontally.

---

## 4. Studio Foley & Beat-Locked Sound Design (`-14.0 LUFS`)

- **Pre-Shift Foley (`-50ms` to `-65ms`)**: Place low-air whooshes (`120–350 Hz` filtered sweep) `60ms` *before* fast camera whip-pans, and subtle damped glass/mechanical clicks `45ms` *before* card settle peaks so motion feels physically weighted.
- **Restrained Underscore**: Use clean, minimal modern electronic micro-pulses (`108–122 BPM`, uncluttered `1.5–3.5 kHz` midrange) rather than bombastic movie-trailer war drums. Calibrate final integrated loudness to **`-14.0 ± 0.8 LUFS`**, true peak `<= -1.0 dBTP`.
