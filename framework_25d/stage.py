"""Dựng bối cảnh 3D đơn giản trong Blender bằng Python (code tự viết, MIT).

Ba lớp sâu: tiền cảnh (khung cửa/cây gần máy quay), trung cảnh (nhân vật,
đạo cụ), hậu cảnh (tường/cửa sổ/phố). Hàm dựng khối cơ bản: box, cyl,
plane, light, camera. Chạy trong Blender: import stage.
"""
import math

import bpy


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
                  bpy.data.lights):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def _material(name: str, color, roughness: float = 0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def box(name, loc, size, color, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = size
    obj.rotation_euler[2] = rot_z
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(_material(name + "_mat", color))
    return obj


def cyl(name, loc, radius, depth, color, rot_x=0.0):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=radius, depth=depth)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler[0] = rot_x
    obj.data.materials.append(_material(name + "_mat", color))
    return obj


def plane(name, loc, size, color, rot_x=0.0):
    bpy.ops.mesh.primitive_plane_add(location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = (size[0], size[1], 0)
    obj.rotation_euler[0] = rot_x
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(_material(name + "_mat", color))
    return obj


def light(name, loc, energy=600.0, color=(1.0, 0.95, 0.88), size=3.0):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (math.radians(55), 0, 0)
    return obj


def camera(loc=(0, -9.5, 2.6), lens=55.0, look_z=1.7):
    data = bpy.data.cameras.new("CamChinh")
    data.lens = lens
    obj = bpy.data.objects.new("CamChinh", data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    # nhìn về điểm (loc.x, 0, look_z): góc chúc xuống nhẹ
    dy = abs(loc[1])
    obj.rotation_euler = (math.pi / 2 - math.atan2(loc[2] - look_z, dy), 0, 0)
    bpy.context.scene.camera = obj
    return obj


def world(color=(0.85, 0.9, 0.95), strength=0.55):
    w = bpy.data.worlds.new("World") if not bpy.data.worlds else bpy.data.worlds[0]
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1.0)
    bg.inputs[1].default_value = strength


# ---------------------------------------------------------------- bối cảnh
def room(wall=(0.98, 0.92, 0.82), floor=(0.78, 0.62, 0.45)):
    """Phòng ăn/phòng ngủ: sàn, tường sau, cửa sổ, bàn, đèn treo, khung cửa tiền cảnh."""
    plane("San", (0, 1.5, 0), (14, 11), floor)
    box("TuongSau", (0, 3.4, 2.6), (14, 0.3, 5.2), wall)
    box("TuongTrai", (-4.6, 0.5, 2.6), (0.3, 6.5, 5.2), tuple(c * 0.94 for c in wall))
    box("TuongPhai", (4.6, 0.5, 2.6), (0.3, 6.5, 5.2), tuple(c * 0.94 for c in wall))
    # cửa sổ hậu cảnh + rèm
    box("CuaSo", (-2.2, 3.2, 3.1), (2.0, 0.12, 2.2), (0.75, 0.88, 0.98))
    box("KhungCuaSo", (-2.2, 3.14, 3.1), (2.2, 0.1, 0.16), (1, 1, 1))
    box("RemTrai", (-3.35, 3.1, 3.1), (0.35, 0.14, 2.3), (0.95, 0.65, 0.7))
    box("RemPhai", (-1.05, 3.1, 3.1), (0.35, 0.14, 2.3), (0.95, 0.65, 0.7))
    # tranh treo tường
    box("Tranh", (2.4, 3.2, 3.3), (1.5, 0.1, 1.1), (0.65, 0.85, 0.7))
    # bàn ăn trung cảnh
    box("MatBan", (0.9, 0.9, 1.05), (3.2, 1.5, 0.14), (0.62, 0.45, 0.3))
    for dx, dy in ((-1.4, -0.6), (1.4, -0.6), (-1.4, 0.6), (1.4, 0.6)):
        cyl("ChanBan", (0.9 + dx, 0.9 + dy, 0.5), 0.07, 1.0, (0.5, 0.36, 0.24))
    cyl("BatCom", (0.4, 0.8, 1.22), 0.28, 0.18, (1, 1, 1))
    cyl("DiaThucAn", (1.5, 1.0, 1.16), 0.36, 0.08, (0.95, 0.8, 0.55))
    # đèn treo + tiền cảnh khung cửa
    cyl("DayDen", (0, 0.6, 4.6), 0.03, 1.0, (0.3, 0.3, 0.3))
    cyl("ChaoDen", (0, 0.6, 4.05), 0.55, 0.45, (0.98, 0.8, 0.45))
    box("KhungCuaTienCanh", (-1.95, -3.2, 2.4), (0.35, 0.35, 4.8), (0.55, 0.4, 0.28))
    light("DenChinh", (2.5, -3.5, 5.5), 220)
    light("DenPhu", (-3.5, -2.0, 4.0), 80, (1.0, 0.9, 0.8))
    light("DenBan", (0, 0.6, 3.8), 70, (1.0, 0.85, 0.6), size=1.2)
    world((0.95, 0.9, 0.82), 0.35)


def street():
    """Đường thị trấn: mặt đường, vỉa hè, nhà hai bên, cây, cột đèn."""
    plane("Duong", (0, 1.0, 0), (16, 10), (0.62, 0.66, 0.7))
    box("ViaHe", (0, 2.6, 0.09), (16, 2.2, 0.18), (0.85, 0.82, 0.78))
    house_colors = [(0.98, 0.85, 0.7), (0.8, 0.9, 0.98), (0.98, 0.8, 0.82), (0.85, 0.95, 0.8)]
    for i, x in enumerate((-9.0, -5.4, -1.9, 1.9, 5.4, 9.0)):
        c = house_colors[i % len(house_colors)]
        box(f"Nha{i}", (x, 4.6, 2.0), (3.2, 1.6, 4.0), c)
        box(f"MaiNha{i}", (x, 4.6, 4.25), (3.6, 2.0, 0.5), (0.75, 0.42, 0.35))
        box(f"CuaNha{i}", (x - 0.7, 3.75, 1.1), (0.9, 0.12, 2.2), (0.5, 0.36, 0.24))
        box(f"CuaSoNha{i}", (x + 0.8, 3.75, 2.4), (1.0, 0.12, 1.1), (0.78, 0.9, 0.98))
    for x in (-6.5, -2.0, 2.0, 6.5):
        cyl("ThanCay", (x, 2.2, 0.9), 0.16, 1.8, (0.5, 0.36, 0.24))
        bpy.ops.mesh.primitive_uv_sphere_add(location=(x, 2.2, 2.6), radius=1.05)
        crown = bpy.context.active_object
        crown.name = "TanCay"
        crown.data.materials.append(_material("TanCay_mat", (0.45, 0.75, 0.45)))
    cyl("CotDen", (-1.55, -1.6, 1.9), 0.07, 3.8, (0.35, 0.38, 0.42))  # tiền cảnh
    light("NangChinh", (4, -4, 7), 300, (1.0, 0.97, 0.9))
    light("NangPhu", (-4, -3, 5), 100)
    world((0.75, 0.86, 0.98), 0.6)


def classroom():
    """Lớp học: bảng xanh, bàn ghế học sinh, cửa sổ, đồng hồ."""
    plane("SanLop", (0, 1.5, 0), (14, 11), (0.82, 0.72, 0.58))
    box("TuongLop", (0, 3.4, 2.6), (14, 0.3, 5.2), (0.96, 0.94, 0.86))
    box("BangXanh", (0, 3.2, 2.9), (5.6, 0.14, 2.3), (0.22, 0.45, 0.38))
    box("KhungBang", (0, 3.14, 2.9), (5.9, 0.1, 0.18), (0.62, 0.45, 0.3))
    cyl("DongHo", (3.6, 3.2, 4.0), 0.42, 0.1, (1, 1, 1), rot_x=math.pi / 2)
    for row, y in enumerate((1.6, 0.2)):
        for x in (-2.6, 0.0, 2.6):
            box("BanHoc", (x, y, 0.95), (1.9, 0.9, 0.12), (0.78, 0.6, 0.4))
            box("GheHoc", (x, y - 0.85, 0.55), (1.1, 0.55, 0.1), (0.65, 0.48, 0.32))
            for dx in (-0.8, 0.8):
                cyl("ChanBanHoc", (x + dx, y, 0.45), 0.06, 0.9, (0.45, 0.45, 0.48))
    box("CuaSoLop", (-4.4, 3.2, 3.0), (1.6, 0.12, 2.2), (0.78, 0.9, 0.98))
    light("DenLopChinh", (2.5, -3.5, 5.5), 220)
    light("DenLopPhu", (-3.5, -2, 4), 80)
    world((0.94, 0.93, 0.88), 0.4)


def stall():
    """Hàng bánh vỉa hè: quầy, mái che, khay bánh, phố phía sau."""
    plane("DuongHang", (0, 1.0, 0), (16, 10), (0.66, 0.68, 0.72))
    box("ViaHeHang", (0, 2.4, 0.09), (16, 2.4, 0.18), (0.87, 0.84, 0.8))
    for i, x in enumerate((-4.5, 0.0, 4.5)):
        box(f"NhaHang{i}", (x, 5.0, 2.0), (3.6, 1.6, 4.0),
            [(0.98, 0.88, 0.72), (0.82, 0.9, 0.98), (0.98, 0.82, 0.84)][i])
        box(f"MaiHang{i}", (x, 5.0, 4.25), (4.0, 2.0, 0.5), (0.75, 0.42, 0.35))
    # quầy bánh trung cảnh phải
    box("QuayBanh", (1.55, 1.15, 0.75), (2.6, 1.1, 1.5), (0.72, 0.5, 0.34))
    box("MatQuay", (1.55, 1.05, 1.55), (2.8, 1.3, 0.12), (0.85, 0.66, 0.44))
    for dx in (-1.25, 1.25):
        cyl("CotMai", (1.55 + dx, 0.75, 2.2), 0.06, 3.0, (0.5, 0.36, 0.24))
    box("MaiChe", (1.55, 1.0, 3.55), (3.1, 1.7, 0.14), (0.92, 0.45, 0.38))
    for i, dx in enumerate((-0.85, 0.0, 0.85)):
        cyl(f"KhayBanh{i}", (1.55 + dx, 0.95, 1.68), 0.34, 0.09, (0.95, 0.85, 0.6))
        cyl(f"Banh{i}", (1.55 + dx, 0.95, 1.78), 0.22, 0.14, (0.98, 0.78, 0.45))
    cyl("ThanCayHang", (-2.4, 2.2, 0.9), 0.16, 1.8, (0.5, 0.36, 0.24))
    bpy.ops.mesh.primitive_uv_sphere_add(location=(-2.4, 2.2, 2.6), radius=1.05)
    crown = bpy.context.active_object
    crown.name = "TanCayHang"
    crown.data.materials.append(_material("TanCayHang_mat", (0.45, 0.75, 0.45)))
    light("NangHang", (4, -4, 7), 300, (1.0, 0.97, 0.9))
    light("NangHangPhu", (-4, -3, 5), 100)
    world((0.75, 0.86, 0.98), 0.6)


def room_night():
    """Phòng ăn buổi tối: tường trầm, đèn vàng ấm dồn vào bàn ăn."""
    room(wall=(0.55, 0.48, 0.55), floor=(0.45, 0.36, 0.3))
    world((0.25, 0.25, 0.38), 0.22)


SCENES = {"room": room, "street": street, "classroom": classroom,
          "stall": stall, "room_night": room_night}
