# cinematic-ai-mv · 电影级 AI 音乐 MV 全流程制作工具包

一套**不绑定具体题材与风格**（古风叙事、都市暴雪、赛博科幻、抒情慢歌均适用）的电影级 AI 音乐 MV（Music Video）制作 Skill 与可复用命令行工具集，沉淀自横竖双版长篇实战排雷经验，覆盖 **声音冷启动锁轴 → 0 点零换脸角色定妆 → 四大物理避坑与 29 镜快切 → 两段式纯干声对口型接力 → 原生 9:16 艺术书法字幕 → 6 重硬性 QA 门禁** 全链路。

## 1 分钟上手

### 安装为 AI Agent Skill
将 `cinematic-ai-mv` 文件夹放到你所使用 Agent 的 Skills 目录即可自动触发：
- **Antigravity / 通用 Agents**：`~/.agents/skills/cinematic-ai-mv` 或项目内 `.agents/skills/cinematic-ai-mv`
- **Codex**：`~/.codex/skills/cinematic-ai-mv`（对话中可直接输入 `$cinematic-ai-mv`）
- **Claude Code**：`~/.claude/skills/cinematic-ai-mv` 或项目内 `.claude/skills/cinematic-ai-mv`

### 依赖说明
- **核心必需**：Python `3.9+`、`ffmpeg` & `ffprobe`（加入系统 `PATH`）
- **轻量图像处理与分析**（按脚本按需使用）：`pip install numpy pillow`
- **可选增强**（仅在需要对应能力时安装）：
  - `fonttools`（艺术字体 100% 缺字扫描与子集化）
  - `demucs`（人声与伴奏高精度分离）
  - `faster-whisper`（干声自动逐字毫秒时间戳对齐）

## 配套命令行工具一览

全部脚本均为跨平台（Windows / macOS / Linux）独立 CLI，零硬编码路径，均支持 `--help` 查看完整参数：

| 脚本 | 作用 | 示例命令 |
|---|---|---|
| `scripts/prep_audio_lock.py` | **高潮冷启动剪裁 + 响度校准 + 干声切片**：精准截取 60–80s 高潮精华母带（`-14.0 LUFS`）、按需调用 Demucs 提取纯干声、切出 `-12 dB` 对口型专用人声片段并可选导出 Whisper 逐字时间轴 | `python scripts/prep_audio_lock.py cut song.wav --start 24.5 --duration 75.5 --out audio/audio_master.wav` |
| `scripts/conform_24fps.py` | **原生 24fps 整帧对齐 + 胶片微调 + FFT 对口型同步**：批量将各模型源片统一为原生 24fps（消除 20% 重复帧卡顿）、统一 Kodak 胶片曲线与颗粒；针对对口型镜头自动用 FFT 互相关测出偏移 `lag_ms` 并精准补偿 | `python scripts/conform_24fps.py clip raw.mp4 --out shots_24fps/S02_24p.mp4 --size 1080x1920 --kodak --sync-ref audio/S02_vocal_boost.wav` |
| `scripts/audit_pacing_and_faces.py` | **节奏动量审计 + 12 帧检视拼图 + 换脸同框放大**：一键扫描过长低动量慢镜（`SLOW+LONG!!`）、生成动作方向/手部逐帧检视图、将补拍镜头与锁定母镜人脸同框放大排雷 | `python scripts/audit_pacing_and_faces.py pacing shots_24fps/ --max-dur 3.8 --min-motion 9.0` |
| `scripts/preview_art_fonts.py` | **开源艺术字体缺字扫描 + 4 宫格安全区横评 + 字体子集化**：自动核验歌词全字表零缺字，在真实剧照与 TikTok/抖音距底 35% 安全区上生成同框对比图，并支持导出精简子集 TTF | `python scripts/preview_art_fonts.py compare --bg masters/hero.jpg --lyrics audio/lyrics.txt --fonts fonts_raw/ --out qc/fonts_compare.jpg` |
| `scripts/verify_mv_qa.py` | **成片 6 重硬性 QA 门禁**：全帧检测重复帧率、零黑/白/平闪帧、零连续 2 秒静帧、音画时长差、AAC 成片 EBU R128 响度（`-14.0 ± 0.8 LUFS` / `TP <= -1.0 dBTP`），并导出全片 `1fps` 分卷审计长图与 `24` 宫格总览图 | `python scripts/verify_mv_qa.py export/final_mv.mp4 --out-dir qc --target-fps 24` |

## 目录结构

```text
cinematic-ai-mv/
├── SKILL.md                           # Agent 核心路由、环境探测、6 关全流程与安全边界
├── README.md                          # 本上手指南
├── agents/
│   └── openai.yaml                    # Agent 展示元数据与默认提示词
├── references/
│   ├── audio-and-cold-start.md        # 第一关：Suno 作曲边界、RVC 取舍、冷启动剪裁与干声锁轴
│   ├── character-and-wardrobe.md      # 第二关：0 点四视图锁脸、穿搭升级、去异物与换脸漂移零容忍
│   ├── physics-and-pacing.md          # 第三关：四大物理避坑（倒走/怪手/梦境光雾/24fps与快切）
│   ├── lipsync-and-subtitles.md       # 第四/五关：两段式纯干声对口型接力、原生 9:16 防遮挡与艺术书法字幕
│   └── qa-gates.md                    # 第六关：代码级合片规范与 6 重自动化门禁验收清单
└── scripts/
    ├── prep_audio_lock.py             # 冷启动剪裁、-14 LUFS 校准、Demucs/Whisper 辅助与 -12 dB 干声切片
    ├── conform_24fps.py               # 原生 24fps 整帧封装、电影曲线微粒与 FFT 对口型延迟校准
    ├── audit_pacing_and_faces.py      # 节奏动量扫描、多帧动作检视条与换脸同框对比
    ├── preview_art_fonts.py           # 歌词全字表缺字校验、4 字体实景安全区横评与字体子集化
    └── verify_mv_qa.py                # 6 重硬性自动化 QA 门禁与 1fps / 24 宫格质检图生成
```
