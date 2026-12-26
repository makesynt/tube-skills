# 一张图生成动画 · Image to Animation

一张街景里有行人、车灯和雨。怎样只让雨停下，保留车流和倒影？这个工作流帮你把画面拆成可以单独调整的动作，再把它们拍成连贯的镜头。

| 雨夜都市 | 暮色车站 | 秋日古桥 |
| :---: | :---: | :---: |
| ![黄伞穿过雨夜的路口](assets/scenes/Rain/key.png) | ![暮色里的车站](assets/scenes/station-key.png) | ![红叶与水边的古桥](assets/scenes/bridge-key.png) |
| 让蓝伞挡住镜头时再切换机位 | 列车晚到一秒，鸟群照常飞过 | 叶片碰到水面，第一圈涟漪才出现 |

[使用指南与可复制指令](references/guide.md) · [Skill 工作流](SKILL.md) · [示例工程与离线渲染](assets/scenes/README.md)

## 用自己的图开始

把照片或插画交给能看图、编写代码的助手。安装了技能就用下面这段指令，也可以直接把 [SKILL.md](SKILL.md) 和图片一起发给助手。

> 使用 $image-to-animation，保留原图的光线和人物特征，选一个最值得拍的动作。用三个连续镜头表现它，标出镜头移动的时机和需要补画的部分。先做最难的两秒，给我看同一机位下只改变动作时机的两个版本。

例如，想让窗台上的书翻过一页，可以先试纸边抬起、越过书脊、落回纸堆的两秒。拿两个版本对照，检查书脊有没有滑动、纸张的影子能不能跟上翻页。

工作流提供分镜方法、可修改的示例代码和检查工具。新图片需要重新设计动作和补齐被遮挡的部分，实际绘制和渲染由你选用的工具完成。

## 只获取这个工作流

在准备存放项目的目录运行以下命令。已有整个仓库时，直接进入 `image-to-animation` 即可。

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/makesynt/tube-skills.git
cd tube-skills
git sparse-checkout set image-to-animation
cd image-to-animation
```

要作为技能使用，请将整个 `image-to-animation` 文件夹放进工具的技能目录。以 Codex 为例，个人目录下的路径为 `~/.codex/skills/image-to-animation/SKILL.md`。新会话中输入 `$image-to-animation` 并附上图片。

## 试玩五个镜头实验

在 `image-to-animation` 目录中用 Python 3 运行

```sh
python -m http.server 8080 --bind 127.0.0.1 --directory assets
```

用支持 WebGL 2 的浏览器打开 [本地镜头实验台](http://127.0.0.1:8080/)。选择「路口分层」，把滑块从左拖到右，就能看到空街、黄伞、人群、倒影、车流和雨丝依次出现。其余四个实验可以调整切镜时间、列车进站时间、水面涟漪和站台夜色。

实验台使用三个随附场景，素材和 Three.js 都在本地。体验示例无需上传图片、登录或填写 API 密钥。按 Ctrl+C 停止服务。

## 规划和检查

- [plan.py](scripts/plan.py) 根据你填写的主体、动作和时长，生成 `shots.md`、`plan.json` 和建议检查的帧号。
- [inspect_video.py](scripts/inspect_video.py) 核对视频尺寸、帧数、帧率和可选音轨，标记疑似黑场或长时间静止的片段供复看。

两个脚本使用 Python 3.9 及以上版本。视频检查还要用到 FFmpeg 和 ffprobe，推荐 6.0 或更高版本。[完整命令和检查表](references/guide.md) 中有从原图到验收的实例。
