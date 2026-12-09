# Gemini 4 Neon — 零配置视频复刻与换壳二创总控提示词（Copy-Paste Master Prompt）

如果你尚未安装 `gemini-neon-video-cloner` 技能目录，可直接打开 **Google Antigravity**（模型选择 **`Gemini 4 Neon`**，思考档位设为 **`high` 或 `xhigh`**），拖入你的参考视频文件，复制粘贴下方完整提示词即可直接跑通 **「时空解剖 → 确定性代码重建 → V1/V2/V3 抽帧找茬闭环 → 一键换壳成片」**。

---

## 🇨🇳 中文实战旗舰版（专为 A 类 Apple / Linear / Stripe 丝滑科技短片调优）

```text
请使用 Gemini 4 Neon 原生多模态视频理解与确定性前端图形代码能力，帮我复刻（并支持一键换壳二创）我提供的参考视频——全程严禁调用任何文生视频或文生图扩散模型，100% 由可编辑、帧级可控的 HTML5 + CSS 3D + SVG + GSAP（或开源 HyperFrames 核心）确定性代码渲染成 1920x1080@30fps MP4。请严格按以下四阶闭环执行：

【0. 开工前极速确认】
仅针对我未说明的缺失项用一句话向我确认（其余直接按默认值执行）：
- 参考视频路径（必填）与目标截取片段（默认：全片）；
- 交付模式：A.「1:1 复刻基准验证 + 换壳二创成片」（默认推荐） | B.「直接套用我的新产品/品牌信息做同款运镜大片」；
- 视觉母版预设：默认采用【Type A · Apple / Linear / Stripe 暗调光学科技演播室】。

【1. 第一阶：FFmpeg 物理取证 + 原生视频双目精读（严禁凭单张截图盲猜）】
1) 先运行 FFmpeg / ffprobe 对参考视频做自动化取证：探测精确帧率、时长、转场切点、20ms 音频 RMS 能量瞬态峰值，并生成一张带精确 `t=XX.XXs (#frame)` 时间戳烙印的高密度关键帧接触表（每秒至少 4 帧，高速运动与转场处加密至 8-10 帧）。
2) 同时结合【参考视频原文件】与【关键帧接触表】跨模态精读，输出结构化 `MOTION_BLUEPRINT.json`，逐镜头精确记录：
   - 起止时间（精确到 0.03s）、背景径向体积光池色值（Hex）与移动轨迹；
   - 每个 UI 视窗 / Bento 卡片的屏幕占比（%）、圆角半径、三维透视倾角（`perspective`, `rotateX`, `rotateY`, `translateZ`）；
   - 运动物理曲线（明确区分急推缓停 `cubic-bezier(0.16, 1, 0.3, 1)`、`expo.inOut` 蓄力甩移、`back.out(1.25)` 微弹落位，严禁对核心元素使用机械匀速平移）；
   - SVG 流光路径描边（`stroke-dashoffset`）、数字滚轮（`tabular-nums`）与声效提前触发点。

【2. 第二阶：Type A 院线级确定性画布构建（V1 初稿）】
使用开源 `npx hyperframes` 基础渲染框架（通过 `lint` 与 `validate` 零报错校验）或单文件寻址式 `render(t)` HTML5+GSAP 主时间轴构建工程：
- 抗闪烁铁律：将细腻光学颗粒（`#static-grain`）与暗角（`#static-vignette`）独立固定在静止图层，严禁随帧重绘随机噪点导致编码闪烁；
- 光学玻璃质感：卡片采用多层深邃投影 + `1px` 锥形/线性高光渐变边框（`rgba(255,255,255,0.24) -> rgba(255,255,255,0.03)`）+ 柔和毛玻璃背板，彻底剔除廉价网页导航条、浏览器假顶栏或生硬纯白粗框；
- 零死帧铁律：在阅读停顿期保持摄影机 `3%–5%` 的平滑惯性推拉或微视差漂移，确保全片任意连续 2.0 秒窗口无完全静止死帧；
- 参数化抽离：将品牌名称、主副色板、标题文案、图表指标全部抽离至 `src/theme.json`，方便后续一键换壳。

【3. 第三阶：强制两轮「原片 vs 渲染帧」像素差热力图自检闭环（V1 -> V2 -> V3）】
严禁写完第一版代码就直接交付！必须编写或运行抽帧对比脚本，在至少 8 个关键动作中点与落定帧截取渲染画面，与原片同时间戳画面拼合成 `[原片帧 | 当前渲染帧 | 像素差对比图]` 并亲自审视迭代：
- V1 -> V2（物理动量与三维几何校准）：对照帧差修正卡片进出场时序滞后、弹簧回弹幅度、3D 倾角回正角度与字重字距（紧凑负字距 `-0.03em`）；
- V2 -> V3（光学辉光与声画锁相封神）：补齐局部聚光灯明暗对比、SVG 激光拖尾辉光，并在每次镜头甩移、卡片剥离、数字定格前 `50ms` 挂载干净的物理采样拟音（低频空气掠过、清脆玻璃/机械微响）与电子微脉冲铺底，混音校准至 `-14.0 LUFS`。

【4. 第四阶：一键留骨换魂（Brand Remix）与终检交付】
若我提供了新产品/新主题信息，在完全保留 V3 镜头语言与弹簧曲线的前提下，更新 `src/theme.json` 导出 100% 原创无侵权成片；最后导出 16 宫格全片终检联系表逐帧核验无文字裁切、无重叠后再交付最终 1080p@30fps MP4 与完整可编辑工程源码。

我的参考视频与定制需求如下：
- 参考视频路径：
- 新主题 / 品牌换壳需求（可选）：
```

---

## 🌐 English Universal Edition (Antigravity · Gemini 4 Neon `high` / `xhigh`)

```text
Use Gemini 4 Neon's native multimodal video understanding and deterministic web-graphics coding to reverse-engineer (and optionally brand-remix) my reference video. Strictly ZERO text-to-video or image diffusion models — render 100% from deterministic, frame-accurate HTML5 + CSS 3D + SVG + GSAP (or open-source HyperFrames core) to a 1920x1080@30fps MP4. Execute this exact 4-phase closed loop:

1. FORENSIC PROBE + NATIVE VIDEO DUAL PASS
- Run ffprobe/ffmpeg to extract exact FPS, duration, scene cuts, 20ms audio RMS transient peaks, and a timestamped keyframe contact sheet (`t=XX.XXs (#frame)` at >=4fps, denser on fast transitions).
- Inspect BOTH the raw video stream and the contact sheet simultaneously to write `MOTION_BLUEPRINT.json`: exact shot bounds, volumetric hex palettes, bounding boxes (%), CSS `perspective` / `rotateX` / `rotateY` tilts, exact physical curves (`cubic-bezier(0.16, 1, 0.3, 1)`, `expo.inOut`, `back.out(1.25)` — never robotic linear easing), SVG path traces, and tabular counters.

2. TYPE-A SLEEK OPTICAL STAGE BUILD (V1)
- Author a seek-safe paused GSAP master timeline (via open-source `npx hyperframes` passing `lint` + `validate`, or standalone deterministic `render(t)` HTML) externalizing all copy, colors, and metrics into `src/theme.json`.
- Enforce Apple / Linear / Stripe optical craft: obsidian volumetric lighting, `1px` specular gradient glass hairlines, deep multi-layer shadows, stationary decoupled `#static-grain` & `#static-vignette` (zero frame-to-frame flicker), and continuous micro-drift during holds (zero static 2.0s windows).

3. MANDATORY V1 -> V2 -> V3 SIDE-BY-SIDE FRAME-DIFF LOOP
- Never deliver V1 directly. Capture matching timestamps from the candidate render and composite `[Original | Candidate | Pixel Diff Heatmap]` strips across >=8 action midpoints and settle frames.
- V1 -> V2: Inspect the diff strips to fix timing lag, spring overshoot, 3D tilt recovery, and display typography tracking (`-0.03em`).
- V2 -> V3: Refine volumetric light pools, SVG bloom tails, and pre-shift clean studio foley (`-50ms` ahead of motion peaks) mixed to `-14.0 LUFS`.

4. ONE-COMMAND BRAND REMIX & CONTACT-SHEET QA
- If remix details are provided, swap `src/theme.json` to produce a 100% original IP promo inheriting V3's exact choreography. Verify a 16-frame contact sheet for zero text clipping or overlap before delivering the final 1080p@30fps MP4 + editable source.

Reference video & brief:
- Reference video path:
- Brand remix brief (optional):
```
