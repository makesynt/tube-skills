#!/usr/bin/env python3
"""检查短片工作台 JSON，导出剪辑标记和试拍检查单。支持按稳定镜头 ID 精准比对返修差异。仅依赖 Python 标准库。"""

import argparse
import csv
import json
import math
import re
from pathlib import Path


PROJECT = dict(
    premise="一句话故事",
    duration="目标秒数",
    fps="帧率",
    aspect="画幅",
    constraints="制作约束",
    music="音乐偏好",
    soundAnchor="必留声音/留白点",
    trial="试拍镜号",
)
DETAIL = dict(
    action="动作",
    camera="机位",
    sound="声音",
    lock="锁定不变项",
    check="关键验证",
    revision="本次修改",
)
SHOT = dict(title="镜头名", frames="帧数", fixed="锁定帧数", **DETAIL)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, low, high, label, integer=False):
    valid = type(value) in (int, float) and low <= value <= high
    if integer:
        valid = valid and int(value) == value
    require(valid, f"{label}须为 {low} 到 {high} 之间的" + ("整数。" if integer else "数值。"))
    return int(value) if integer else value


def text(value, label, limit=2400):
    require(
        isinstance(value, str) and "\x00" not in value and len(value.encode("utf-16-le")) <= 2 * limit,
        f"{label}缺失、类型错误、含无效字符或超过长度上限 {limit}。",
    )
    return value


def nearest_frame(value):
    return math.floor(value) + int(value % 1 >= 0.5)


def read_plan(path):
    with path.open("rb") as stream:
        data = stream.read(36_000_001)
    require(len(data) <= 36_000_000, "请使用不超过 36 MB 的项目。")
    try:
        plan = json.loads(data.decode("utf-8-sig"))
    except (UnicodeError, ValueError, RecursionError):
        raise ValueError("无法读取 UTF-8 JSON，请重新从工作台导出。") from None
    require(
        isinstance(plan, dict) and type(plan.get("version")) in (int, float) and plan["version"] == 1,
        "仅支持版本 1 的项目 JSON。",
    )
    if plan.get("soundAnchor") is None:
        plan["soundAnchor"] = ""
    for key, limit in (
        ("premise", 1000),
        ("constraints", 2400),
        ("music", 2400),
        ("soundAnchor", 2400),
        ("aspect", 24),
    ):
        text(plan.get(key), PROJECT[key], limit)
    require(plan["premise"].strip(), "请在工作台填写一句话故事。")
    require(
        re.fullmatch(r"[1-9][0-9]*(?:\.[0-9]+)?[:：][1-9][0-9]*(?:\.[0-9]+)?", plan["aspect"].strip()),
        "画幅应为 16:9 或 2.39:1 这样的比例。",
    )
    duration = number(plan.get("duration"), 0.01, 3600, "秒数")
    fps = number(plan.get("fps"), 1, 240, "帧率")
    total = nearest_frame(duration * fps)
    require(total > 0, "总时长不足一帧。")
    shots = plan.get("shots")
    require(isinstance(shots, list) and 1 <= len(shots) <= 240, "请先拆镜，支持 1 到 240 镜。")
    plan["trial"] = number(plan.get("trial"), 0, len(shots) - 1, "试拍索引 trial", True)
    pos = 0
    seen_ids = set()
    for i, shot in enumerate(shots, 1):
        prefix = f"第 {i:02} 镜"
        require(isinstance(shot, dict), f"{prefix}格式错误。")
        raw_id = shot.get("id")
        if raw_id is None:
            shot["id"] = ""
        else:
            shot["id"] = text(raw_id, prefix + " ID", 64).strip()
            if shot["id"]:
                require(shot["id"] not in seen_ids, f"{prefix} ID 重复：{shot['id']}。")
                seen_ids.add(shot["id"])
        text(shot.get("title"), prefix + "名称", 100)
        require(isinstance(shot.setdefault("fixed", False), bool), prefix + "锁帧标记应为布尔值。")
        for key, name in DETAIL.items():
            if shot.get(key) is None:
                shot[key] = ""
            text(shot[key], prefix + name)
        shot["frames"] = number(shot.get("frames"), 1, 864000, prefix + "帧数", True)
        shot["start"] = pos
        pos += shot["frames"]
        shot["end"] = pos
    require(pos == total, f"分镜共 {pos} 帧，目标 {total} 帧。请先在工作台「配平总帧」。")
    return plan


def seconds(frame, fps):
    return f"{frame / fps:.6f}".rstrip("0").rstrip(".")


def cell(value):
    if isinstance(value, str) and re.match(r"^(?:'|\s*[=+@-]|[\r\n\t])", value):
        return "'" + value
    return value


def write_markers(path, plan):
    fps = plan["fps"]
    with path.open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        writer.writerow([
            "镜号", "镜头ID", "镜头名", "试拍", "入帧", "出帧（不含）", "帧数", "帧率",
            "入点秒", "出点秒", "动作", "机位", "声音", "锁定不变项", "关键验证", "本次修改", "锁定帧数",
        ])
        for i, shot in enumerate(plan["shots"]):
            row = [
                f"{i+1:02}", shot["id"], shot["title"], "是" if i == plan["trial"] else "否",
                shot["start"], shot["end"], shot["frames"], fps, seconds(shot["start"], fps),
                seconds(shot["end"], fps), *(shot[k] for k in DETAIL), "是" if shot["fixed"] else "否",
            ]
            writer.writerow([cell(value) for value in row])


def difference(old, plan):
    before, after = old["shots"], plan["shots"]
    use_id = all(s["id"] for s in before) and all(s["id"] for s in after)
    lines = [
        "按稳定镜头 ID 精准比较（增删与调序自动对齐）。" if use_id
        else "旧版或新版缺少镜头 ID，退回按镜号位置比较。"
    ]
    fields = [name for key, name in PROJECT.items() if old[key] != plan[key]]
    if fields:
        lines.append("全片改动　" + "、".join(fields))

    if use_id:
        old_map = {s["id"]: (idx + 1, s) for idx, s in enumerate(before)}
        new_ids = {s["id"] for s in after}
        for idx, b in enumerate(after, 1):
            sid = b["id"]
            if sid not in old_map:
                lines.append(f"第 {idx:02} 镜 [{sid}]　新增镜头（{b['title'] or '未命名'}，{b['frames']} 帧）")
                continue
            old_idx, a = old_map[sid]
            changes = []
            if old_idx != idx:
                changes.append(f"位置从第 {old_idx:02} 镜移至第 {idx:02} 镜")
            changes += [name for key, name in SHOT.items() if a[key] != b[key]]
            if a["start"] != b["start"] or a["end"] != b["end"]:
                changes.append(f"帧区间 [{a['start']}, {a['end']}) → [{b['start']}, {b['end']})")
            if a["fixed"] and a["frames"] != b["frames"]:
                changes.append("注意：旧版锁定的帧数发生变化")
            if changes:
                lines.append(f"第 {idx:02} 镜 [{sid}]　" + "、".join(changes))
        for idx, a in enumerate(before, 1):
            if a["id"] not in new_ids:
                lines.append(f"原第 {idx:02} 镜 [{a['id']}]　已删除（{a['title'] or '未命名'}）")
    else:
        for i in range(max(len(before), len(after))):
            prefix = f"第 {i+1:02} 镜　"
            if i >= min(len(before), len(after)):
                lines.append(prefix + ("新版新增位置" if i >= len(before) else "新版缺少此位置"))
                continue
            a, b = before[i], after[i]
            changes = [name for key, name in SHOT.items() if a[key] != b[key]]
            if a["start"] != b["start"] or a["end"] != b["end"]:
                changes.append(f"帧区间 [{a['start']}, {a['end']}) → [{b['start']}, {b['end']})")
            if a["fixed"] and a["frames"] != b["frames"]:
                changes.append("注意：旧版锁定的帧数发生变化")
            if changes:
                lines.append(prefix + "、".join(changes))

    if len(lines) == 1:
        lines.append("工作台字段与帧区间均未改变。")
    return lines


def checklist(plan, old):
    shots, fps, trial = plan["shots"], plan["fps"], plan["trial"]
    total = shots[-1]["end"]
    shot = shots[trial]
    n = nearest_frame(3 * fps)
    lines = [
        f"试拍检查单　{plan['aspect']}　{fps} fps　{len(shots)} 镜　{total} 帧　{seconds(total, fps)} 秒",
        "帧号从 0 起，含入帧，不含出帧。以下项目需对照真实样片逐项确认。",
    ]
    if plan["soundAnchor"].strip():
        lines.append(f"必留声音/留白点　{plan['soundAnchor'].strip()}")
    sid_tag = f" [{shot['id']}]" if shot["id"] else ""
    lines += [
        "", f"第 {trial+1:02} 镜{sid_tag}　{shot['title']}　[{shot['start']}, {shot['end']})",
        f"试拍约 3 秒（{n} 帧）。" + (
            "镜头较短，可带相邻镜头或单独放慢测试，保留正式时长。"
            if shot["frames"] < n else "选变化最难看清的一段。"
        ),
    ]
    for k, label in DETAIL.items():
        if k != "revision" or shot[k]:
            lines.append(f"{label}　{shot[k].strip() or '待补充'}")
    lines += [
        "",
        "[ ] 运行 scripts/inspect_shot.py 检查前/中/后三帧、侧面接触与关键点出框投影。",
        "[ ] 静音、缩至 320px 宽查看画面，主体与因果变化仍能一眼看懂吗？",
        "[ ] 正常速度播放，核对必留声音/留白点与前后两处剪辑衔接。",
        "[ ] 复查锁定项与试拍验收要求，保留旧版工程再作修改。",
    ]
    if old is not None:
        lines += ["", "版本对照", *difference(old, plan)]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="当前项目 JSON")
    parser.add_argument("--out", type=Path, required=True, help="尚不存在的输出目录")
    parser.add_argument("--compare", type=Path, help="可选，旧版项目 JSON")
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan)
        old = read_plan(args.compare) if args.compare is not None else None
        args.out.mkdir(parents=True, exist_ok=False)
        write_markers(args.out / "markers.csv", plan)
        with (args.out / "checklist.txt").open("x", encoding="utf-8") as f:
            f.write(checklist(plan, old))
    except FileExistsError:
        parser.error("输出路径已存在。请换一个新目录，已有文件不会被覆盖。")
    except UnicodeError:
        parser.error("含无效文本编码，请重新导出 UTF-8 JSON。")
    except ValueError as error:
        parser.error(str(error))
    except OSError as error:
        parser.error(f"无法读写文件，请检查路径和权限。{error}")
    print(
        f"计划校验通过，共 {len(plan['shots'])} 镜、{plan['shots'][-1]['end']} 帧。"
        f"请查看 {args.out} 下的 markers.csv 和 checklist.txt。"
    )


if __name__ == "__main__":
    main()
