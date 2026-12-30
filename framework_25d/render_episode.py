"""Render một tập phim theo timeline.json bằng framework 2.5D của kênh.

Timeline: {"duration": giây, "scenes": [{"start","end","set","badge"}...],
           "events": [{"t","who","badge"}...]}
Cảnh (set): room, room_night, street, classroom, stall — mỗi cảnh dựng ở
một mốc x riêng, máy quay nhảy theo cảnh, sub-shot 8–14 giây lia chậm.
Nhân vật: mit, me, bo, co, ban (assets/characters), badge assets/badges,
đạo cụ chữ assets/props (thu_mit, thu_me, bang_khong_noi, hom_sau).
Chạy: blender -b --python render_episode.py -- --project-dir DIR
      [--mode still|sequence] [--engine cycles|eevee] [--width 720]
Code tự viết cho kênh của Vũ Quang Trung, giấy phép MIT.
"""
import argparse
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import actor as actor_mod  # noqa: E402
import stage  # noqa: E402

FPS = 15
SET_MAP = {"bedroom": "room", "dining": "room", "dining_night": "room_night",
           "street": "street", "classroom": "classroom", "stall": "stall"}
# ai xuất hiện ở cảnh nào (theo thứ tự cảnh của tập 1)
PRESENT = [{0: ("mit", "me"), 1: ("mit", "me"), 2: ("mit", "bo"),
            3: ("mit", "co", "bo"), 4: ("mit", "ban"), 5: ("mit", "co"),
            6: ("mit", "me"), 7: ("mit", "me")}]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-dir", type=Path, required=True)
    ap.add_argument("--mode", choices=("still", "sequence"), default="sequence")
    ap.add_argument("--width", type=int, default=720)
    ap.add_argument("--height", type=int, default=1280)
    ap.add_argument("--engine", choices=("eevee", "cycles"), default="cycles")
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--flat", action="store_true", help="Vật liệu emission phẳng, render CPU nhanh")
    return ap.parse_args(argv)


def frame_of(t):
    return max(1, int(round(t * FPS)) + 1)


def build_sets(timeline):
    """Dựng mỗi cảnh ở mốc x riêng, trả về danh sách mốc x theo cảnh."""
    offsets = []
    for i, sc in enumerate(timeline["scenes"]):
        before = set(bpy.data.objects)
        stage.SCENES[SET_MAP[sc["set"]]]()
        ox = i * 40.0
        for obj in set(bpy.data.objects) - before:
            obj.location.x += ox
        offsets.append(ox)
    return offsets


def prop_plane(name, path, width):
    obj = actor_mod._layer_plane(name, path, width, (0.5, 0.5), 0)
    obj.hide_render = True
    return obj


def place(actor, ox, x, y=0.4):
    actor.root.location = (ox + x, y, 0)


def scene_pose(i, u, lt, actors, ox):
    """Đặt tư thế + biểu cảm mọi nhân vật của cảnh i tại tiến độ u (0..1)."""
    mit, me, bo, co, ban = (actors[k] for k in ("mit", "me", "bo", "co", "ban"))
    if i == 0:  # hook chủ đề: Mít đi vào, vẫy tay, badge 20
        if u < 0.35:
            place(mit, ox, -1.35 + 2.0 * u); mit.pose(lt, "walk"); mit.set_expression("happy")
        else:
            place(mit, ox, -0.65); mit.pose(lt, "wave"); mit.set_expression("happy")
        place(me, ox, 0.9, 0.7); me.pose(lt, "idle")
        me.set_expression("neutral" if u < 0.6 else "sad")
    elif i == 1:  # lời hẹn buổi sáng
        if u < 0.3:
            place(mit, ox, -1.3 + 1.9 * u); mit.pose(lt, "walk"); mit.set_expression("smile")
        else:
            place(mit, ox, -0.72); mit.pose(lt, "wave"); mit.set_expression("smile")
        place(me, ox, 0.85, 0.7); me.pose(lt, "idle")
        me.set_expression("sad" if u < 0.55 else "smile")
    elif i == 2:  # đường đi học: đi thật, máy quay tracking
        x = -6.0 + 0.32 * lt
        place(mit, ox, x, 0.25); mit.pose(lt, "walk"); mit.set_expression("neutral")
        place(bo, ox, x + 1.35, 0.75); bo.pose(lt + 0.3, "wave" if 0.25 < u < 0.6 else "walk")
        bo.set_expression("happy")
    elif i == 3:  # lớp học: cô gọi, đáp, Bơ mượn tẩy
        place(mit, ox, -0.8, 0.3)
        if u < 0.15:
            mit.pose(lt, "idle"); mit.set_expression("surprised")
        elif u < 0.55:
            mit.pose(lt, "raise"); mit.set_expression("smile")
        else:
            mit.pose(lt, "idle"); mit.set_expression("neutral")
        place(co, ox, 1.55, 1.15); co.pose(lt, "wave" if u < 0.5 else "idle")
        co.set_expression("smile")
        if u > 0.6:
            bx = 2.3 - 3.5 * (u - 0.6) if u < 0.75 else 0.75
            place(bo, ox, bx, 0.55)
            bo.pose(lt, "walk" if u < 0.75 else "idle"); bo.set_expression("happy")
    elif i == 4:  # hàng bánh cay
        place(mit, ox, -0.95, 0.25)
        if u < 0.4:
            mit.pose(lt, "nod"); mit.set_expression("neutral")
        else:
            mit.pose(lt, "jump"); mit.set_expression("cry")
        place(ban, ox, 1.55, 1.95); ban.pose(lt, "wave" if u < 0.45 else "idle")
        ban.set_expression("smile")
    elif i == 5:  # viết lên tay, đọc thành tiếng
        place(mit, ox, -0.75, 0.3)
        if u < 0.55:
            mit.pose(lt, "write"); mit.set_expression("neutral")
        elif u < 0.72:
            mit.pose(lt, "raise"); mit.set_expression("surprised")
        else:
            mit.pose(lt, "idle"); mit.set_expression("cry")
        place(co, ox, 1.45, 1.15); co.pose(lt, "idle")
        co.set_expression("smile" if u < 0.55 else "surprised")
    elif i == 6:  # lá thư buổi tối
        place(mit, ox, -0.9, 0.3)
        if u < 0.45:
            mit.pose(lt, "write"); mit.set_expression("sad")
        else:
            mit.pose(lt, "idle"); mit.set_expression("sad" if u < 0.8 else "smile")
        place(me, ox, 0.95, 0.7)
        me.pose(lt, "write" if 0.62 < u < 0.8 else "idle")
        me.set_expression("sad" if u < 0.62 else "smile")
    else:  # hôm sau: twist + ôm
        hug = u > 0.82
        place(mit, ox, -0.45 if hug else -0.68, 0.3)
        mit.pose(lt, "hug" if hug else ("wave" if u < 0.3 else "idle"))
        mit.set_expression("happy" if u > 0.6 else "smile")
        place(me, ox, 0.5 if hug else 0.8, 0.6)
        me.pose(lt, "hug" if hug else "idle")
        me.set_expression("happy" if u > 0.68 else "smile")


def animate(timeline, actors, props, offsets, cam, target):
    scene = bpy.context.scene
    total = frame_of(timeline["duration"])
    scene.frame_start, scene.frame_end = 1, total
    events = sorted(timeline.get("events", []), key=lambda e: e["t"])
    for i, sc in enumerate(timeline["scenes"]):
        ox, t0, t1 = offsets[i], sc["start"], sc["end"]
        dur = t1 - t0
        present = PRESENT[0].get(i, ("mit",))
        f0, f1 = frame_of(t0), frame_of(t1)
        for name, actor in actors.items():
            actor.hide(f0, hidden=name not in present)
            if name in present:
                actor.set_badge(sc["badge"] if name == "mit" else None)
                actor.keyframe_face_badge(f0, pop=(i == 0 and name == "mit"))
        # badge chạy nhanh 20->16->7->3 đầu cảnh cuối (hôm sau)
        if i == 7:
            for j, n in enumerate((16, 7, 3)):
                actors["mit"].set_badge(n)
                actors["mit"].keyframe_face_badge(frame_of(t0 + 0.55 + j * 0.42), pop=True)
            actors["mit"].set_badge(3)
        for ev in events:
            if t0 <= ev["t"] < t1 and ev["who"] in actors:
                actors[ev["who"]].set_badge(ev["badge"])
                actors[ev["who"]].keyframe_face_badge(frame_of(ev["t"]), pop=True)
        # đạo cụ chữ
        for name, obj in props.items():
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=f0)
        def show_prop(name, at, until, x, y=-0.25, z=2.0):
            obj = props.get(name)
            if not obj:
                return
            obj.location = (ox + x, y, z)
            obj.keyframe_insert("location", frame=frame_of(at))
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=frame_of(at))
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=frame_of(until))
        if i == 5:
            show_prop("bang_khong_noi", t0 + dur * 0.3, t1, 0.75)
        if i == 6:
            show_prop("thu_mit", t0 + dur * 0.38, t0 + dur * 0.72, 0.12, z=2.15)
            show_prop("thu_me", t0 + dur * 0.72, t1, 0.12, z=2.15)
        if i == 7:
            show_prop("hom_sau", t0, t0 + 1.8, 0.0, y=-0.25, z=2.1)
        # tư thế từng khung
        last_expr = {}
        for frame in range(f0, f1 + 1):
            t = (frame - 1) / FPS
            u = min(1.0, max(0.0, (t - t0) / dur))
            scene_pose(i, u, t - t0, actors, ox)
            for name in present:
                actors[name].keyframe_all(frame)
                expr = actors[name].expressions  # biểu cảm hiện tại qua face ẩn/hiện
                state = tuple(sorted(k for k, o in actors[name].face.items()
                                       if not o.hide_render))
                if last_expr.get(name) != state:
                    actors[name].keyframe_face_badge(frame, badges=False)
                    last_expr[name] = state
        # máy quay: cắt nhanh 1-2 giây/cú (phong cách mẫu), trong cú dolly chậm
        n_sub = max(2, round(dur / 1.8))
        for si in range(n_sub):
            st = t0 + dur * si / n_sub
            en = t0 + dur * (si + 1) / n_sub
            dx = (-0.35, 0.3, -0.2, 0.2)[si % 4]
            dist = (8.6, 7.6, 8.2, 7.4)[si % 4]
            track = (lambda tt: -6.0 + 0.32 * (tt - t0)) if i == 2 else (lambda tt: 0.0)
            for tt, dolly in ((st, 0.0), (en, 0.55)):
                cam.location = (ox + dx + track(tt), -dist + dolly, 2.65)
                cam.keyframe_insert("location", frame=frame_of(tt))
                target.location = (ox + dx * 0.4 + track(tt), 0.5, 1.5)
                target.keyframe_insert("location", frame=frame_of(tt))
    # nội suy tuyến tính, ẩn/hiện nhảy bậc
    for obj in bpy.data.objects:
        ad = obj.animation_data
        if not ad or not ad.action:
            continue
        fcs = list(getattr(ad.action, "fcurves", []))
        for layer in getattr(ad.action, "layers", []):
            for strip in layer.strips:
                for cb in getattr(strip, "channelbags", []):
                    fcs += list(cb.fcurves)
        for fc in fcs:
            interp = "CONSTANT" if "hide_render" in fc.data_path else "LINEAR"
            for kp in fc.keyframe_points:
                kp.interpolation = interp
    return total


def safe_check(timeline, actors, cam):
    scene = bpy.context.scene
    bad = []
    for i, sc in enumerate(timeline["scenes"]):
        for frac in (0.1, 0.5, 0.9):
            frame = frame_of(sc["start"] + (sc["end"] - sc["start"]) * frac)
            scene.frame_set(frame)
            root = actors["mit"].root.matrix_world.translation
            for label, pt in (("root", root + Vector((0, 0, 0.9))),
                              ("badge", root + Vector((0, 0, 2.85)))):
                co = world_to_camera_view(scene, cam, pt)
                if co.z > 0 and not (0.05 <= co.x <= 0.95 and 0.03 <= co.y <= 0.97):
                    bad.append((i + 1, frac, label, round(co.x, 3), round(co.y, 3)))
    print(f"[framework25d] SAFE_CHECK bad={bad} count={len(bad)}")
    return bad


def flatten_materials():
    """Đổi mọi vật liệu thành emission phẳng (giữ màu/texture + alpha).

    Render Cycles CPU 1 sample rất nhanh, hình phẳng sáng kiểu hoạt hình;
    bóng đổ mềm mất đi nhưng nhân vật tách khỏi nền bằng viền đen sẵn có.
    """
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        tex = next((n for n in nodes if n.type == "TEX_IMAGE"), None)
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        color = tuple(bsdf.inputs["Base Color"].default_value) if bsdf else (1, 1, 1, 1)
        img = tex.image if tex else None
        nodes.clear()
        out = nodes.new("ShaderNodeOutputMaterial")
        emit = nodes.new("ShaderNodeEmission")
        emit.inputs["Strength"].default_value = 1.0
        if img:
            t = nodes.new("ShaderNodeTexImage")
            t.image = img
            links.new(t.outputs["Color"], emit.inputs["Color"])
            transp = nodes.new("ShaderNodeBsdfTransparent")
            mix = nodes.new("ShaderNodeMixShader")
            links.new(t.outputs["Alpha"], mix.inputs["Fac"])
            links.new(transp.outputs[0], mix.inputs[1])
            links.new(emit.outputs[0], mix.inputs[2])
            links.new(mix.outputs[0], out.inputs["Surface"])
        else:
            emit.inputs["Color"].default_value = color
            links.new(emit.outputs[0], out.inputs["Surface"])


def main():
    import json
    args = parse_args()
    proj = args.project_dir
    timeline = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))
    scene = bpy.context.scene
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.compression = 15
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    if args.engine == "cycles":
        scene.render.engine = "CYCLES"
        scene.cycles.samples = args.samples
        scene.cycles.device = "CPU"
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 0
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0
    else:
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                scene.render.engine = name
                break
            except TypeError:
                continue
        if hasattr(scene, "eevee"):
            scene.eevee.taa_render_samples = 16
    stage.clear_scene()
    flat = args.flat
    offsets = build_sets(timeline)
    cam = stage.camera()
    target = bpy.data.objects.new("CamTarget", None)
    bpy.context.collection.objects.link(target)
    con = cam.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    actors = {}
    for name in ("mit", "me", "bo", "co", "ban"):
        actors[name] = actor_mod.Actor(
            proj / "assets" / "characters" / name,
            proj / "assets" / "badges", name=name.capitalize(),
            scale=1.12 if name in ("me", "co", "ban") else 1.0)
    props = {}
    for name, w in (("thu_mit", 1.5), ("thu_me", 1.5),
                    ("bang_khong_noi", 1.4), ("hom_sau", 1.7)):
        path = proj / "assets" / "props" / f"{name}.png"
        if path.exists():
            props[name] = prop_plane(name, path, w)
    if flat:
        flatten_materials()
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
    total = animate(timeline, actors, props, offsets, cam, target)
    safe_check(timeline, actors, cam)
    if args.mode == "still":
        out = proj / "stills"
        out.mkdir(parents=True, exist_ok=True)
        marks = [0.5] + [(s["start"] + s["end"]) / 2 for s in timeline["scenes"]]
        for j, t in enumerate(marks):
            scene.frame_set(frame_of(t))
            scene.render.filepath = str(out / f"still_{j:02d}_t{t:.0f}.png")
            t_start = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"[framework25d] still {j} t={t:.1f} {time.time()-t_start:.2f}s")
        return
    out = proj / "frames"
    out.mkdir(parents=True, exist_ok=True)
    done = skipped = 0
    t_start = time.time()
    for frame in range(1, total + 1):
        target_file = out / f"f_{frame - 1:05d}.png"
        if target_file.exists():
            skipped += 1
            continue
        scene.frame_set(frame)
        scene.render.filepath = str(target_file)
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 300 == 0:
            print(f"[framework25d] {done} khung, {time.time()-t_start:.0f}s", flush=True)
    print(f"[framework25d] sequence xong: render {done}, bỏ qua {skipped}, "
          f"tổng {total} khung, {time.time()-t_start:.0f}s")


if __name__ == "__main__":
    main()
