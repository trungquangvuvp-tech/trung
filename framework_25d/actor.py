"""Nhân vật phẳng tách lớp trong Blender + hoạt hình cơ bản (code tự viết, MIT).

Lớp PNG đặt trên mặt phẳng đứng, neo tại khớp vai/hông/cổ bằng cách dời
đỉnh mesh. Tư thế tính theo thời gian: đi bộ (chân luân phiên, tay ngược
chân, thân nhún), vẫy tay, ngồi, đứng yên thở nhẹ. Badge đếm từ gắn trên đầu.
"""
import json
import math
from pathlib import Path

import bpy

# kích thước nhân vật trong thế giới 3D (mét)
HEAD_W, BODY_W, ARM_W, LEG_W = 0.92, 0.86, 0.30, 0.33
LEG_LEN, BODY_H = 0.78, 0.86


def _image_material(name: str, path: Path):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = 1.0
    # cắt alpha để bóng đổ đúng viền nhân vật, không thành khối chữ nhật
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "DITHERED"
    if hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP"
    return mat


def _layer_plane(name: str, path: Path, width: float, pivot, depth: float):
    """Mặt phẳng ảnh, gốc tọa độ đặt tại điểm neo (pivot) của lớp."""
    img = bpy.data.images.load(str(path))
    aspect = img.size[1] / img.size[0]
    height = width * aspect
    bpy.ops.mesh.primitive_plane_add(location=(0, depth, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width / 2, height / 2, 1)  # mặt phẳng gốc 2x2
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler[0] = math.pi / 2  # dựng đứng, mặt hướng về máy quay (-Y)
    # dời đỉnh để gốc nằm tại pivot: pivot y tính từ mép trên của ảnh
    dx = (0.5 - pivot[0]) * width
    dz = (pivot[1] - 0.5) * height
    for v in obj.data.vertices:
        v.co.x += dx
        v.co.y += dz  # sau khi xoay X 90°, trục Y cục bộ là chiều cao
    obj.data.materials.append(_image_material(name + "_mat", path))
    return obj


def _empty(name: str, parent, loc):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = loc
    return obj


class Actor:
    """Một nhân vật: root -> hông -> thân -> đầu(+mắt/mày/miệng), tay, chân."""

    def __init__(self, char_dir: Path, badge_dir: Path | None = None,
                 name: str = "NhanVat", scale: float = 1.0):
        manifest = json.loads((char_dir / "manifest.json").read_text(encoding="utf-8"))
        piv = manifest["pivots"]
        self.name = name
        self.root = _empty(name + "_root", None, (0, 0, 0))
        self.root.scale = (scale, scale, scale)
        self.hips = _empty(name + "_hips", self.root, (0, 0, LEG_LEN))

        self.leg_l = self._attach("leg", char_dir, piv, self.hips, (-0.20, 0.01, 0), LEG_W)
        self.leg_r = self._attach("leg", char_dir, piv, self.hips, (0.20, 0.01, 0), LEG_W)
        self.body = self._attach("body", char_dir, piv, self.hips, (0, 0, 0), BODY_W)
        shoulder_z = BODY_H * 0.82
        self.arm_l = self._attach("arm", char_dir, piv, self.hips,
                                  (-0.44, -0.02, shoulder_z), ARM_W)
        self.arm_r = self._attach("arm", char_dir, piv, self.hips,
                                  (0.44, -0.02, shoulder_z), ARM_W)
        self.neck = _empty(name + "_neck", self.hips, (0, 0, BODY_H))
        self.head = self._attach("head", char_dir, piv, self.neck, (0, 0, 0), HEAD_W)
        self.face = {}
        for group in ("eyes", "brows", "mouth"):
            for png in sorted(char_dir.glob(f"{group}_*.png")):
                kind = png.stem.split("_", 1)[1]
                obj = self._attach(png.stem, char_dir, piv, self.neck,
                                   (0, -0.012, 0), HEAD_W, pivot_key=group)
                self.face[(group, kind)] = obj
        self.expressions = manifest["expressions"]
        self.set_expression("neutral")

        self.badges = {}
        if badge_dir and badge_dir.exists():
            for png in sorted(badge_dir.glob("badge_*.png")):
                value = int(png.stem.split("_")[1])
                obj = _layer_plane(f"{name}_badge{value}", png, 0.62, (0.5, 0.5), 0)
                obj.parent = self.neck
                obj.location = (0, -0.03, 1.12)
                obj.hide_render = True
                self.badges[value] = obj
        self._badge_value = None

    def _attach(self, layer, char_dir, piv, parent, loc, width, pivot_key=None):
        obj = _layer_plane(f"{self.name}_{layer}_{parent.name}",
                           char_dir / f"{layer}.png", width,
                           piv[pivot_key or layer.split("_")[0]], 0)
        obj.parent = parent
        obj.location = loc
        return obj

    def set_expression(self, expr: str) -> None:
        eyes, brows, mouth = self.expressions[expr]
        for (group, kind), obj in self.face.items():
            want = {"eyes": eyes, "brows": brows, "mouth": mouth}[group]
            obj.hide_render = kind != want

    def set_badge(self, value) -> None:
        for v, obj in self.badges.items():
            obj.hide_render = v != value
        self._badge_value = value

    # ------------------------------------------------------------- tư thế
    def pose(self, t: float, action: str = "idle", speed: float = 1.0) -> None:
        """Đặt tư thế tại thời gian t (giây). Gọi mỗi khung rồi keyframe."""
        swing = math.sin(t * 7.0 * speed)
        self.arm_l.rotation_euler[1] = -0.08
        self.arm_r.rotation_euler[1] = 0.08
        if action == "walk":
            self.leg_l.rotation_euler[0] = math.pi / 2 + 0.55 * swing
            self.leg_r.rotation_euler[0] = math.pi / 2 - 0.55 * swing
            self.arm_l.rotation_euler[0] = math.pi / 2 - 0.45 * swing  # tay ngược chân
            self.arm_r.rotation_euler[0] = math.pi / 2 + 0.45 * swing
            self.hips.location.z = LEG_LEN + 0.045 * abs(math.cos(t * 7.0 * speed))
            self.hips.rotation_euler[2] = 0.04 * swing
            self.neck.rotation_euler[2] = -0.03 * swing
        elif action == "wave":
            self._stand(t)
            self.arm_r.rotation_euler[0] = math.pi / 2
            self.arm_r.rotation_euler[1] = -(2.35 + 0.40 * math.sin(t * 9.0))
        elif action == "sit":
            self.leg_l.rotation_euler[0] = math.pi / 2 - 1.35
            self.leg_r.rotation_euler[0] = math.pi / 2 - 1.35
            self.arm_l.rotation_euler[0] = math.pi / 2 - 0.5
            self.arm_r.rotation_euler[0] = math.pi / 2 - 0.5
            self.hips.location.z = LEG_LEN * 0.52
            self.hips.rotation_euler[2] = 0.0
            self.neck.rotation_euler[2] = 0.03 * math.sin(t * 1.6)
        elif action == "raise":  # giơ tay phát biểu
            self._stand(t)
            self.arm_r.rotation_euler[0] = math.pi / 2
            self.arm_r.rotation_euler[1] = -2.9
        elif action == "jump":  # nhảy tưng vì cay, tay quạt
            self._stand(t)
            self.hips.location.z = LEG_LEN + 0.16 * abs(math.sin(t * 6.0))
            self.arm_l.rotation_euler[1] = -0.9 + 0.5 * math.sin(t * 10.0)
            self.arm_r.rotation_euler[1] = 0.9 - 0.5 * math.sin(t * 10.0)
            self.leg_l.rotation_euler[0] = math.pi / 2 + 0.25
            self.leg_r.rotation_euler[0] = math.pi / 2 - 0.25
        elif action == "write":  # cúi viết thư/viết tay
            self._stand(t)
            self.neck.rotation_euler[0] = 0.35
            self.arm_l.rotation_euler[0] = math.pi / 2 - 0.85
            self.arm_r.rotation_euler[0] = math.pi / 2 - 0.85 + 0.12 * math.sin(t * 8.0)
            self.arm_l.rotation_euler[1] = -0.45
            self.arm_r.rotation_euler[1] = 0.45
        elif action == "hug":  # dang tay ôm
            self._stand(t)
            self.arm_l.rotation_euler[1] = -1.25
            self.arm_r.rotation_euler[1] = 1.25
            self.arm_l.rotation_euler[0] = math.pi / 2 - 0.25
            self.arm_r.rotation_euler[0] = math.pi / 2 - 0.25
        elif action == "nod":  # gật đầu liên tục, không mở miệng
            self._stand(t)
            self.neck.rotation_euler[0] = 0.22 * abs(math.sin(t * 5.0))
        else:  # idle: thở nhẹ, tay đung đưa rất ít
            self._stand(t)
        # badge nảy nhẹ khi vừa đổi số xử lý ở tầng timeline (scale keyframe)

    def _stand(self, t: float) -> None:
        breathe = math.sin(t * 1.8)
        self.leg_l.rotation_euler[0] = math.pi / 2 + 0.03
        self.leg_r.rotation_euler[0] = math.pi / 2 - 0.03
        self.arm_l.rotation_euler[0] = math.pi / 2 + 0.06 * breathe
        self.arm_r.rotation_euler[0] = math.pi / 2 - 0.06 * breathe
        self.arm_l.rotation_euler[1] = -0.10
        self.arm_r.rotation_euler[1] = 0.10
        self.hips.location.z = LEG_LEN + 0.012 * breathe
        self.hips.rotation_euler[2] = 0.0
        self.neck.rotation_euler[0] = 0.0
        self.neck.rotation_euler[2] = 0.04 * math.sin(t * 0.9)

    def keyframe_face_badge(self, frame: int, pop: bool = False, badges: bool = True) -> None:
        """Ghi keyframe ẩn/hiện biểu cảm + badge (đổi số kèm nảy pop)."""
        for obj in self.face.values():
            obj.keyframe_insert("hide_render", frame=frame)
        for value, obj in (self.badges.items() if badges else []):
            obj.keyframe_insert("hide_render", frame=frame)
            if pop and value == self._badge_value:
                obj.scale = (1.45, 1.45, 1.45)
                obj.keyframe_insert("scale", frame=frame)
                obj.scale = (1.0, 1.0, 1.0)
                obj.keyframe_insert("scale", frame=frame + 5)

    def hide(self, frame: int, hidden: bool = True) -> None:
        for obj in [self.body, self.head, self.arm_l, self.arm_r,
                    self.leg_l, self.leg_r, *self.face.values(),
                    *self.badges.values()]:
            obj.hide_render = hidden
            obj.keyframe_insert("hide_render", frame=frame)

    def keyframe_all(self, frame: int) -> None:
        for obj in (self.root, self.hips, self.neck, self.arm_l, self.arm_r,
                    self.leg_l, self.leg_r):
            obj.keyframe_insert("location", frame=frame)
            obj.keyframe_insert("rotation_euler", frame=frame)
