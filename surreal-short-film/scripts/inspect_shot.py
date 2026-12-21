#!/usr/bin/env python3
"""Blender 后台三维镜头验收脚本（通用，零外部依赖）。

功能：
1. 导出指定关键帧的低采样快速预览图（如动作前、中、后三帧）；
2. 自动建立侧面观察机位，在指定帧绕主体侧面渲染接触/穿插验收图；
3. 计算具名 3D 物体在相机画框内的归一化投影坐标，自动判定「通过 / 贴边 / 出框 / 深度越界」；
4. 在输出目录生成离线 preview.html（含全尺寸与 320px 缩略图检查）与 JSON/文本报告。

用法示例：
  blender -b shot.blend --disable-autoexec --python-exit-code 1 -P scripts/inspect_shot.py -- \\
    --frames 10,18,28 --side-frame 18 --side-target Hero --track LampA --margin 0.05 --out check
"""

import argparse
import html
import json
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description="Blender 镜头关键帧、侧面接触与 3D 出框自动验收工具。")
    p.add_argument("--frames", required=True, help="逗号分隔的帧号，例如 10,18,28")
    p.add_argument("--out", type=Path, required=True, help="尚不存在的输出目录")
    p.add_argument("--camera", help="指定相机物体名；留空则使用场景当前活动相机")
    p.add_argument("--track", action="append", default=[], help="需检查出框/贴边的 3D 物体名（可重复指定）")
    p.add_argument("--margin", type=float, default=0.05, help="安全边距比例，默认 0.05（每边 5%）")
    p.add_argument("--strict", action="store_true", help="任一追踪点出框/贴边/越界时返回非零退出码")
    p.add_argument("--side-frame", type=int, help="可选：绕到侧面检查接触的帧号")
    p.add_argument("--side-target", help="可选：侧面机位围绕的物体名（默认取第一个 --track 或相机注视点）")
    p.add_argument("--side-angle", type=float, default=75.0, help="侧面机位相对主相机的水平绕转角度（度），默认 75")
    p.add_argument("--side-zoom", type=float, default=0.85, help="侧面机位距离系数（<1 更近），默认 0.85")
    p.add_argument("--width", type=int, default=640, help="预览图宽度，默认 640")
    p.add_argument("--samples", type=int, default=16, help="Cycles 预览采样数，默认 16")
    p.add_argument("--no-render", action="store_true", help="仅做 3D 坐标出框计算，不渲染预览图")
    return p.parse_args(argv)


def parse_frames(spec, start, end):
    items = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        f = int(tok)
        if f < start or f > end:
            print(f"提示：第 {f} 帧超出场景时间线范围 [{start}, {end}]，仍按请求采样。")
        if f not in items:
            items.append(f)
    if not items:
        raise ValueError("至少需要提供一个有效帧号。")
    return items


def world_center(obj_eval):
    if obj_eval.type == "MESH" and obj_eval.bound_box:
        pts = [obj_eval.matrix_world @ Vector(corner) for corner in obj_eval.bound_box]
        return sum(pts, Vector()) / len(pts)
    return obj_eval.matrix_world.translation.copy()


def classify(x, y, z, near, far, margin):
    if not all(math.isfinite(v) for v in (x, y, z)):
        return "无效"
    if not (near <= z <= far):
        return "深度越界"
    edge = min(x, 1.0 - x, y, 1.0 - y)
    if edge < 0.0:
        return "出框"
    return "贴边" if edge < margin else "通过"


def configure_preview_render(scene, width, samples):
    aspect = scene.render.resolution_y / max(1, scene.render.resolution_x)
    scene.render.resolution_x = max(160, width)
    scene.render.resolution_y = max(90, int(round(width * aspect / 2) * 2))
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.use_file_extension = True
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = max(4, samples)
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.use_denoising = True


def create_side_camera(scene, main_cam, target_pos, angle_deg, zoom):
    cam_pos = main_cam.matrix_world.translation.copy()
    offset = cam_pos - target_pos
    dist = max(0.05, offset.length) * zoom
    horiz = Vector((offset.x, offset.y, 0.0))
    if horiz.length < 1e-4:
        horiz = Vector((0.0, -1.0, 0.0))
    rad = math.radians(angle_deg)
    rot_xy = Vector((
        horiz.x * math.cos(rad) - horiz.y * math.sin(rad),
        horiz.x * math.sin(rad) + horiz.y * math.cos(rad),
        offset.z * 0.65,
    ))
    side_pos = target_pos + rot_xy.normalized() * dist

    data = main_cam.data.copy()
    data.name = "_InspectSideCamData"
    data.dof.use_dof = False  # 侧面验接触需全清晰，关闭景深虚化
    cam_obj = bpy.data.objects.new("_InspectSideCam", data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = side_pos
    direction = (target_pos - side_pos).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return cam_obj


def write_html(out_dir, rendered, side_file, rows, margin, cam_name):
    cards = []
    for label, fname in rendered:
        esc = html.escape(label)
        cards.append(
            f'<figure><img src="{html.escape(fname)}" alt="{esc}">'
            f'<figcaption>{esc}</figcaption></figure>'
        )
    if side_file:
        cards.append(
            f'<figure class="side"><img src="{html.escape(side_file)}" alt="侧面接触检查">'
            f'<figcaption>侧面接触检查 · {html.escape(side_file)}</figcaption></figure>'
        )
    thumb_cards = "".join(
        f'<div class="thumb"><img src="{html.escape(fname)}" alt="{html.escape(label)}">'
        f'<span>{html.escape(label)}</span></div>'
        for label, fname in rendered
    )
    table_rows = []
    for r in rows:
        cls = "ok" if r["status"] == "通过" else "bad"
        table_rows.append(
            f'<tr class="{cls}"><td>F{r["frame"]:04d}</td><td>{html.escape(r["object"])}</td>'
            f'<td>{r["x"]:.3f}</td><td>{r["y"]:.3f}</td><td>{r["depth"]:.3f}</td>'
            f'<td><b>{r["status"]}</b></td></tr>'
        )
    table_html = (
        f'<h2>3D 相机投影检查（机位：{html.escape(cam_name)} · 安全边距 {margin:.1%}）</h2>'
        f'<table><thead><tr><th>帧号</th><th>追踪物体</th><th>X (0..1)</th><th>Y (0..1)</th>'
        f'<th>深度</th><th>判定</th></tr></thead><tbody>{"".join(table_rows)}</tbody></table>'
        if rows else ""
    )
    doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>三维镜头验收报告</title>
<style>
body{{margin:0;padding:28px;background:#0a141a;color:#eef4f1;font:15px/1.6 system-ui,-apple-system,sans-serif}}
h1,h2{{margin:0 0 12px;font-weight:700}} h2{{margin-top:28px;font-size:18px;color:#fed38b}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}}
figure{{margin:0;background:#12222b;border:1px solid #263d4a;border-radius:10px;overflow:hidden}}
figure.side{{border-color:#fed38b}}
img{{display:block;width:100%;height:auto}} figcaption{{padding:8px 12px;font-size:13px;color:#b8cdd8}}
.thumbs{{display:flex;flex-wrap:wrap;gap:14px}}
.thumb{{width:320px;background:#12222b;border:1px solid #263d4a;border-radius:8px;overflow:hidden}}
.thumb span{{display:block;padding:4px 8px;font-size:12px;color:#9ab5c2}}
table{{border-collapse:collapse;width:100%;max-width:860px;background:#101f27;border:1px solid #263d4a}}
th,td{{padding:8px 12px;border-bottom:1px solid #1e3340;text-align:left;font-variant-numeric:tabular-nums}}
tr.ok td b{{color:#8ddbc5}} tr.bad td b{{color:#ff9e85}}
</style></head><body>
<h1>三维镜头验收报告</h1>
<p>先静音看因果，再看 320px 缩略图验证主体可读性，最后核对侧面接触与投影安全边距。</p>
<div class="grid">{"".join(cards)}</div>
{('<h2>320px 缩略图可读性检查</h2><div class="thumbs">' + thumb_cards + '</div>') if thumb_cards else ''}
{table_html}
</body></html>"""
    (out_dir / "preview.html").write_text(doc, encoding="utf-8")


def main():
    args = parse_args()
    if not (0.0 <= args.margin < 0.5):
        raise SystemExit("错误：--margin 须位于 [0, 0.5) 之间。")
    if args.out.exists():
        raise SystemExit(f"错误：输出目录已存在（{args.out}），请更换新目录以免覆盖旧检查结果。")

    scene = bpy.context.scene
    cam = bpy.data.objects.get(args.camera) if args.camera else scene.camera
    if cam is None or cam.type != "CAMERA":
        raise SystemExit(f"错误：找不到有效相机（{args.camera or 'scene.camera'}）。")

    frames = parse_frames(args.frames, scene.frame_start, scene.frame_end)
    for name in args.track:
        if bpy.data.objects.get(name) is None:
            raise SystemExit(f"错误：场景中找不到追踪物体：{name}")

    args.out.mkdir(parents=True, exist_ok=False)
    if not args.no_render:
        configure_preview_render(scene, args.width, args.samples)

    depsgraph = bpy.context.evaluated_depsgraph_get()
    rows = []
    rendered = []
    scene.camera = cam

    for f in frames:
        scene.frame_set(f)
        depsgraph.update()
        cam_eval = cam.evaluated_get(depsgraph)
        near, far = cam_eval.data.clip_start, cam_eval.data.clip_end

        for name in args.track:
            obj_eval = bpy.data.objects[name].evaluated_get(depsgraph)
            pos = obj_eval.matrix_world.translation
            co = world_to_camera_view(scene, cam_eval, pos)
            status = classify(co.x, co.y, co.z, near, far, args.margin)
            rows.append({
                "camera": cam.name,
                "frame": f,
                "object": name,
                "x": round(float(co.x), 4),
                "y": round(float(co.y), 4),
                "depth": round(float(co.z), 4),
                "near": round(float(near), 4),
                "far": round(float(far), 4),
                "status": status,
            })

        if not args.no_render:
            fname = f"frame_{f:04d}.png"
            scene.render.filepath = str((args.out / fname).resolve())
            bpy.ops.render.render(write_still=True)
            rendered.append((f"主视角 · F{f:04d}", fname))

    side_file = None
    if args.side_frame is not None and not args.no_render:
        scene.frame_set(args.side_frame)
        depsgraph.update()
        cam_eval = cam.evaluated_get(depsgraph)
        target_name = args.side_target
        if target_name:
            if bpy.data.objects.get(target_name) is None:
                raise SystemExit(f"错误：找不到侧面观察目标物体：{target_name}")
            target_pos = world_center(bpy.data.objects[target_name].evaluated_get(depsgraph))
        else:
            focus_dist = max(0.3, cam_eval.data.dof.focus_distance if cam_eval.data.dof.use_dof else 2.0)
            forward = cam_eval.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))
            target_pos = cam_eval.matrix_world.translation + forward * focus_dist

        side_cam = create_side_camera(scene, cam_eval, target_pos, args.side_angle, args.side_zoom)
        scene.camera = side_cam
        side_file = f"side_F{args.side_frame:04d}.png"
        scene.render.filepath = str((args.out / side_file).resolve())
        bpy.ops.render.render(write_still=True)
        scene.camera = cam
        bpy.data.objects.remove(side_cam, do_unlink=True)

    (args.out / "projection_report.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    summary_lines = [
        f"三维镜头验收摘要  相机：{cam.name}  帧列表：{frames}  安全边距：{args.margin:.1%}",
        f"已导出预览帧：{len(rendered)} 张  侧面检查图：{side_file or '未启用'}",
    ]
    failed = [r for r in rows if r["status"] != "通过"]
    if rows:
        summary_lines.append("")
        for r in rows:
            summary_lines.append(
                f"F{r['frame']:04d}  {r['object']:<20}  X={r['x']:.3f}  Y={r['y']:.3f}  Z={r['depth']:.3f}  [{r['status']}]"
            )
        summary_lines.append(f"\n投影通过：{len(rows) - len(failed)} / {len(rows)}")
    report_txt = "\n".join(summary_lines) + "\n"
    (args.out / "inspection_report.txt").write_text(report_txt, encoding="utf-8")
    write_html(args.out, rendered, side_file, rows, args.margin, cam.name)
    print(report_txt)

    if args.strict and failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
