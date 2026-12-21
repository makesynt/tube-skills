# surreal-short-film · 通用超现实短片制作工具包

这是一套**不绑定具体题材**的超现实动画短片制作 Skill 与轻量工具集，覆盖从一句话创意、按帧分镜、Blender 三维制作与自动验收、音频倒序剪辑到成片合规核验的完整链路。

## 1 分钟上手

### 方式一：零命令行，直接打开离线镜头工作台
1. 解压本压缩包，用浏览器直接双击打开 `assets/index.html`。
2. 点击顶部「载入示例」体验，或填好你的**一句话故事、秒数、帧率、画幅**后点击「按帧拆镜」。
3. 支持镜头上下调序、中间插镜、锁帧配平、标记试拍镜与声音留白点。
4. 点击「复制完整指令」或「复制单镜指令」，粘贴给你常用的 AI 创作助手即可推进；关闭前导出 `plan.json` 方便随时续作。

### 方式二：安装为 AI Agent Skill
将解压后的 `surreal-short-film` 文件夹放到你所使用工具的 Skills 目录中即可自动加载：
- **Antigravity / 通用 Agents**：`~/.agents/skills/surreal-short-film` 或项目内 `.agents/skills/surreal-short-film`
- **Codex**：`~/.codex/skills/surreal-short-film`（对话中可用 `$surreal-short-film` 触发）
- **Claude Code**：`~/.claude/skills/surreal-short-film` 或项目内 `.claude/skills/surreal-short-film`

## 配套命令行工具一览

全部脚本仅依赖 **Python 3.8+ 标准库**（无需 `pip install` 第三方包）；三维验收按需调用本机 **Blender 4.x**，音视频处理按需调用 **FFmpeg / FFprobe**。

| 脚本 | 作用 | 示例命令 |
|---|---|---|
| `scripts/check_plan.py` | 校验工作台导出的 `plan.json`，导出剪辑表 `markers.csv`、试拍检查单 `checklist.txt`，支持按稳定镜头 ID 对比新旧版本改动 | `python scripts/check_plan.py plan.json --out review` |
| `scripts/inspect_shot.py` | **Blender 后台三维验收**：导出动作前/中/后关键帧、自动绕侧面检查接触穿插、计算任意 3D 物体在相机画框内是否出框或贴边 | `blender -b shot.blend --disable-autoexec -P scripts/inspect_shot.py -- --frames 10,18,28 --side-frame 18 --side-target Hero --track Lamp --margin 0.05 --out check` |
| `scripts/music_fit.py` | **歌曲倒序剪辑助手**：输入目标片长、需钉死的尾句时间与需留空的风声/静音区间，输出精确裁剪方案并可用 FFmpeg 生成平滑淡入淡出音轨 | `python scripts/music_fit.py song.wav --target 100 --anchor-src 110.02 --anchor-dst 86.57 --silence 63.8:67.7 --out film_music.wav` |
| `scripts/check_media.py` | **成片封装与硬指标验收**：把逐帧 PNG 与多条等长音轨封装为 MP4，或校验既有成片的分辨率、帧率、总帧数、音画同步与 EBU R128 响度 | `python scripts/check_media.py --check export/film.mp4 --plan plan.json --require-audio --loudness` |

## 目录结构

```text
surreal-short-film/
├── SKILL.md                   # Agent 核心工作流、环境探测与目录约定
├── README.md                  # 本上手指南
├── agents/openai.yaml         # Agent 展示元数据
├── assets/index.html          # 离线镜头工作台（零外链、支持 JSON/CSV 导入导出）
├── references/
│   ├── production.md          # 分镜表、最小试拍与单变量返修模板
│   ├── blender-3d.md          # 代码驱动 Blender/Cycles 质感、微表演与验收规范
│   ├── music.md               # 声音留白、原创歌曲、Suno 授权协作与倒序剪辑
│   └── check-plan.md          # 镜头计划校验说明
└── scripts/
    ├── check_plan.py          # 分镜 JSON 校验与按 ID 版本对比
    ├── inspect_shot.py        # Blender 关键帧、侧面视角与 3D 投影出框检测
    ├── music_fit.py           # 歌曲倒序对齐与留白空档裁剪工具
    └── check_media.py         # PNG+分轨封装及视频/响度综合验收
```
