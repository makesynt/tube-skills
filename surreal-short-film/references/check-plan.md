# 检查镜头计划（可选）

在工作台填好故事、拆镜并配平总帧后，用「导出 JSON」保存项目。以下命令从工具包根目录运行，需 Python 3.8 或更新版本，无需安装第三方库。把文件名换成自己的项目路径，输出目录请使用新名称。

```sh
python scripts/check_plan.py plan.json --out review
```

- `review/markers.csv` 按顺序列出剪辑入点、出点、帧数、动作、机位和声音建议。帧号从 0 开始，包含入帧，不含出帧。秒数仅供查找，剪辑以帧为准。继续编辑请保留原 JSON。
- `review/checklist.txt` 列出所选试拍镜头的要求和回看要点。画面连贯性和声音同步需要看实际试片来判断。

返修后可同时提供旧计划。检查单会优先按镜头稳定 ID（无 ID 时退回按镜号位置）比对改动，清晰标出新增、删减、调序、字段变更、帧区间偏移及已锁定帧数的变化。

```sh
python scripts/check_plan.py revised.json --compare plan.json --out review-v2
```

成功返回 0。输入不合法、总帧不匹配、输出目录已存在或无法读写时返回 2，并提示原因。工具不会修改输入文件。

## 成片封装与交付核验（`scripts/check_media.py`）

渲染完逐帧 PNG 与等长音轨后，或需要验收任意已有成片时，可用 `scripts/check_media.py` 核对分辨率、帧率、总帧数、音画时长同步与 EBU R128 响度：

```sh
# 仅校验既有视频（结合 plan.json 校验总帧、帧率与画幅比例，并测量响度）
python scripts/check_media.py --check export/film.mp4 --plan plan.json --require-audio --loudness

# 将 frame_0001.png… 序列与多条等长分轨封装为 H.264 48kHz MP4 并自动复检
python scripts/check_media.py --frames work/frames/all --audio work/audio/stems/env.wav --audio work/audio/stems/music.wav --plan plan.json --out export/film.mp4 --loudness
```
