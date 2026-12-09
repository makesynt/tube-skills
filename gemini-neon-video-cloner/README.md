# `gemini-neon-video-cloner` — Gemini 4 Neon 确定性视频复刻与换壳二创技能包

面向 **Google Antigravity**（及 Claude Code / Codex / Cursor）的纯代码级视频逆向复刻与品牌换壳 Agent Skill。

- **100% 确定性代码渲染（零文生视频抽卡）**：基于 HTML5 + CSS `preserve-3d` + SVG + GSAP（兼容开源 `npx hyperframes` 渲染底座），不调用任何视频扩散模型，每一个像素、曲线、色值与文字 100% 可编辑。
- **内置 Type A（Apple / Linear / Stripe）光学演播室规范**：包含 `1px` 高光渐变无框玻璃视窗、径向体积冷光池、静止解耦抗闪烁胶片颗粒（`#static-grain`）与物理加减速弹簧曲线规范。
- **自动化 `V1 -> V2 -> V3` 帧差热力图自检闭环**：自带零第三方 Python 依赖取证与帧差对比脚本（仅需 Python 3.10+ 与 FFmpeg）。

## 目录结构

```text
gemini-neon-video-cloner/
├── SKILL.md                                  # Agent 技能主协议（四阶闭环工作流）
├── agents/openai.yaml                        # 跨平台 Agent 技能清单配置
├── prompts/copy-paste-prompt.md              # 零安装版：直接复制粘贴进 Antigravity 即可运行的总控提示词（中/英）
├── references/
│   ├── type-a-tech-promo-grammar.md          # Apple / Linear / Stripe 暗调科技大片视觉与物理动效规范
│   └── review-gate.md                        # V1->V2->V3 帧差热力图与 -14 LUFS 交付六重门禁
├── scripts/
│   ├── probe_reference.py                    # 第一阶：FFmpeg 毫秒级关键帧接触表 + 音频瞬态 + 色板取证脚本
│   └── compare_frames.py                     # 第三阶：[原片 | 渲染帧 | 像素差热力图] 三联图与九宫格误差评分脚本
└── template/
    ├── index.html                            # Type A 光学玻璃舞台参数化起始模板（兼容 HyperFrames）
    └── src/theme.json                        # 一键换壳品牌色板、文案与指标配置文件
```

## 快速使用方式

### 方式一：在 Google Antigravity 中作为 Skill 挂载
将 `gemini-neon-video-cloner` 文件夹放入全局或工作区技能目录（如 `~/.gemini/config/skills/gemini-neon-video-cloner`），在 Antigravity 中选择 **`Gemini 4 Neon` (`high` / `xhigh`)**，输入：

> 使用 `gemini-neon-video-cloner` 复刻 `./ref.mp4` 的全套三维运镜与弹簧节奏，并将主题换壳为我的新产品（详见下方简介）。

### 方式二：零安装直接复制提示词
直接打开 [prompts/copy-paste-prompt.md](prompts/copy-paste-prompt.md)，复制其中的 **中文实战旗舰版提示词**，连同参考视频一起拖入 Google Antigravity 对话框发送即可。
