"""Điểm vào render của framework 2.5D của kênh (chạy trong Blender).

Ví dụ trên PC Windows (Blender portable ổ E):
  E:\\KenhStory\\Apps\\Blender\\blender.exe -b --python render_scene.py -- ^
      --project-dir E:/KenhStory --scene street --mode sequence --frames 4500

--mode still    : render vài khung kiểm tra bố cục (stills/)
--mode sequence : render chuỗi PNG 15fps (frames/), bỏ qua khung đã có
Đường dẫn dự án truyền qua --project-dir, không ghi cứng đường dẫn máy nào.
Code tự viết cho kênh, giấy phép MIT.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import actor as actor_mod  # noqa: E402
import stage  # noqa: E402

FPS = 15


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-dir", type=Path, required=True)
    ap.add_argument("--scene", choices=sorted(stage.SCENES), default="street")
    ap.add_argument("--mode", choices=("still", "sequence"), default="still")
    ap.add_argument("--frames", type=int, default=30, help="Số khung 15fps cần render")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--engine", choices=("eevee", "cycles"), default="eevee")
    ap.add_argument("--action", choices=("walk", "wave", "sit", "idle"), default="walk")
    ap.add_argument("--character", default="mit")
    ap.add_argument("--badge", type=int, default=20)
    return ap.parse_args(argv)


def setup_render(scene, args) -> None:
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    if args.engine == "cycles":
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 8
        scene.cycles.device = "CPU"
        scene.cycles.use_denoising = False
    else:
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                scene.render.engine = name
                break
            except TypeError:
                continue
        if hasattr(scene, "eevee"):
            scene.eevee.taa_render_samples = 16


def build(args):
    stage.clear_scene()
    stage.SCENES[args.scene]()
    cam = stage.camera()
    hero = actor_mod.Actor(
        args.project_dir / "assets" / "characters" / args.character,
        args.project_dir / "assets" / "badges",
        name=args.character.capitalize())
    hero.set_expression("smile" if args.action != "sit" else "neutral")
    hero.set_badge(args.badge)
    return cam, hero


def animate(cam, hero, args, total_frames: int) -> None:
    """Nhân vật đi ngang khung (hoặc đứng diễn), máy quay lia nhẹ theo."""
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, total_frames
    for frame in range(1, total_frames + 1):
        t = (frame - 1) / FPS
        if args.action == "walk":
            span = 2.6  # vừa vùng an toàn khung dọc
            progress = (frame - 1) / max(total_frames - 1, 1)
            hero.root.location.x = -span / 2 + span * progress
            hero.root.location.y = 0.4
        else:
            hero.root.location.x = 0.0
            hero.root.location.y = 0.4
        hero.pose(t, args.action)
        hero.keyframe_all(frame)
        # máy quay lia ngang rất nhẹ, giữ nhân vật trong vùng an toàn
        cam.location.x = 0.35 * math.sin(t * 0.5)
        cam.keyframe_insert("location", frame=frame)


def main() -> None:
    args = parse_args()
    scene = bpy.context.scene
    setup_render(scene, args)
    cam, hero = build(args)

    if args.mode == "still":
        out_dir = args.project_dir / "stills"
        out_dir.mkdir(parents=True, exist_ok=True)
        animate(cam, hero, args, 31)
        for frame in (1, 16, 31):
            scene.frame_set(frame)
            scene.render.filepath = str(out_dir / f"{args.scene}_{args.action}_{frame:03d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[framework25d] still {scene.render.filepath}")
        return

    out_dir = args.project_dir / "frames"
    out_dir.mkdir(parents=True, exist_ok=True)
    animate(cam, hero, args, args.frames)
    done = skipped = 0
    for frame in range(1, args.frames + 1):
        target = out_dir / f"f_{frame - 1:05d}.png"
        if target.exists():
            skipped += 1
            continue  # chạy lại không render lại khung đã có
        scene.frame_set(frame)
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        done += 1
    print(f"[framework25d] sequence xong: render {done}, bỏ qua {skipped} khung đã có")


if __name__ == "__main__":
    main()
