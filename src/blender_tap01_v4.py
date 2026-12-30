#!/usr/bin/env python3
"""Blender headless: dung canh 3D blocky co chuyen dong that cho tap 1 ban 4.
Chay: blender -b --python blender_tap01_v4.py -- <scene_index> <frames> <out_prefix>
Render Cycles 1 sample, vat lieu emission + shading theo normal (nhanh, van co chieu sau 3D).
"""
import bpy, math, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
IDX, FRAMES, OUT = int(argv[0]), int(argv[1]), argv[2]
FPS = 20

# (boi canh, hanh dong, so dem) khop tap01_v4_narration.SCENES
PLAN = [
    ("street", "walk", 20), ("bedroom", "wave", 20), ("dining", "idle", 20),
    ("door", "wave", 16), ("street", "walk", 16), ("classroom", "raise", 7),
    ("schoolyard", "run", 3), ("stall", "shake", 3), ("classroom", "write", 3),
    ("classroom", "stand", 0), ("dining", "write", 0), ("dining", "letter", 0),
    ("street", "walk", 3), ("dining", "hug", 3),
]
SET, ACTION, COUNT = PLAN[IDX]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

MATS = {}
def mat(name, rgb):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"
    vm.inputs[1].default_value = (0.35, -0.55, 0.76)
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = -1; ramp.inputs["From Max"].default_value = 1
    ramp.inputs["To Min"].default_value = 0.55; ramp.inputs["To Max"].default_value = 1.12
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1
    mix.inputs[1].default_value = (*rgb, 1)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Normal"], vm.inputs[0])
    nt.links.new(vm.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], mix.inputs[2])
    nt.links.new(mix.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    MATS[name] = m; return m

def box(name, loc, scale, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if parent: o.parent = parent
    return o

def cyl(name, loc, radius, depth, material, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=radius, depth=depth, rotation=rot, vertices=14)
    o = bpy.context.object; o.name = name
    if material: o.data.materials.append(material)
    if parent: o.parent = parent
    return o

def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

SKIN = mat("skin", (1.0, 0.80, 0.60)); DARK = mat("dark", (0.08, 0.08, 0.10))
WHITE = mat("white", (0.96, 0.96, 0.94))

def character(name, x, y, shirt, pants, hat=None, hair=(0.15, 0.10, 0.08), scale=1.0, dress=None):
    root = empty(name, (x, y, 0))
    body_c = dress or shirt
    torso = box(name+"_torso", (0, 0, 1.02*scale), (0.62*scale, 0.34*scale, 0.72*scale), mat(name+"_shirt", body_c), root)
    head = box(name+"_head", (0, 0, 1.68*scale), (0.52*scale, 0.48*scale, 0.52*scale), SKIN, root)
    box(name+"_hair", (0, 0.03*scale, 1.97*scale), (0.56*scale, 0.52*scale, 0.14*scale), mat(name+"_hair", hair), root)
    for sx in (-1, 1):
        box(name+f"_eye{sx}", (0.13*sx*scale, -0.25*scale, 1.72*scale), (0.07*scale, 0.02, 0.10*scale), DARK, root)
    box(name+"_mouth", (0, -0.25*scale, 1.52*scale), (0.16*scale, 0.02, 0.035*scale), mat("mouth", (0.55, 0.25, 0.2)), root)
    if hat:
        box(name+"_hat", (0, 0, 2.02*scale), (0.60*scale, 0.56*scale, 0.16*scale), mat(name+"_hat", hat), root)
        box(name+"_brim", (0, -0.36*scale, 1.96*scale), (0.56*scale, 0.24*scale, 0.05*scale), mat(name+"_hat", hat), root)
    parts = {"root": root, "head": head, "torso": torso}
    for side, sx in (("L", -1), ("R", 1)):
        sh = empty(name+"_sh"+side, (0.40*sx*scale, 0, 1.30*scale), root)
        box(name+"_arm"+side, (0.05*sx*scale, 0, -0.30*scale), (0.20*scale, 0.22*scale, 0.62*scale), mat(name+"_shirt", body_c), sh)
        box(name+"_hand"+side, (0.05*sx*scale, 0, -0.66*scale), (0.19*scale, 0.20*scale, 0.16*scale), SKIN, sh)
        hip = empty(name+"_hip"+side, (0.17*sx*scale, 0, 0.68*scale), root)
        box(name+"_leg"+side, (0, 0, -0.30*scale), (0.24*scale, 0.26*scale, 0.62*scale), mat(name+"_pants", pants), hip)
        box(name+"_shoe"+side, (0, -0.05*scale, -0.64*scale), (0.26*scale, 0.36*scale, 0.12*scale), WHITE, hip)
        parts["arm"+side], parts["leg"+side] = sh, hip
    return parts

# ---------- boi canh ----------
def ground(color, wall=None):
    box("ground", (0, 2, -0.05), (16, 14, 0.1), mat("ground"+str(color), color))
    if wall:
        box("wall", (0, 4.2, 2.6), (16, 0.2, 5.4), mat("wall"+str(wall), wall))

def tree(x, y, s=1.0):
    cyl("trunk", (x, y, 0.7*s), 0.14*s, 1.4*s, mat("trunk", (0.45, 0.30, 0.18)))
    box("leaf", (x, y, 1.9*s), (1.3*s, 1.3*s, 1.3*s), mat("leaf", (0.25, 0.65, 0.30)))
    box("leaf2", (x, y, 2.7*s), (0.9*s, 0.9*s, 0.9*s), mat("leaf2", (0.32, 0.72, 0.34)))

def house(x, y, c, roof):
    box("house", (x, y, 1.1), (2.4, 1.6, 2.2), mat("house"+str(c), c))
    box("roof", (x, y, 2.45), (2.8, 1.9, 0.5), mat("roof"+str(roof), roof), rot=(0, 0.0, 0))
    box("win", (x-0.55, y-0.82, 1.35), (0.55, 0.05, 0.7), mat("win", (0.65, 0.85, 0.95)))
    box("door", (x+0.55, y-0.82, 0.75), (0.6, 0.05, 1.5), mat("doorc", (0.5, 0.32, 0.18)))

def build_set():
    if SET in ("street", "schoolyard"):
        ground((0.55, 0.78, 0.45))
        box("road", (0, 0.4, 0.01), (16, 2.6, 0.04), mat("road", (0.62, 0.62, 0.66)))
        for i in range(-3, 4):
            box("dash", (i*2.0, 0.4, 0.04), (0.9, 0.14, 0.02), WHITE)
        house(-3.4, 3.4, (1.0, 0.85, 0.6), (0.85, 0.35, 0.3))
        house(0.2, 3.8, (0.75, 0.88, 1.0), (0.3, 0.45, 0.8))
        house(3.6, 3.4, (1.0, 0.75, 0.8), (0.55, 0.35, 0.75))
        tree(-2.2, 2.0); tree(2.6, 1.8, 0.85); tree(-4.6, 1.2, 0.8)
        cyl("sun", (-3.6, 5.5, 4.6), 0.55, 0.1, mat("sun", (1.0, 0.85, 0.25)), rot=(math.pi/2, 0, 0))
        for cx, cz in ((2.8, 4.4), (-0.8, 5.0)):
            box("cloud", (cx, 5.5, cz), (1.7, 0.3, 0.5), WHITE)
            box("cloud2", (cx+0.5, 5.5, cz+0.35), (1.1, 0.3, 0.45), WHITE)
    elif SET == "bedroom":
        ground((0.85, 0.70, 0.52), (0.72, 0.85, 0.95))
        box("bed", (-1.7, 1.6, 0.35), (2.6, 1.5, 0.5), mat("bed", (0.35, 0.55, 0.9)))
        box("blanket", (-1.45, 1.6, 0.65), (2.0, 1.55, 0.18), mat("blanket", (0.95, 0.55, 0.35)))
        box("pillow", (-2.7, 1.6, 0.68), (0.6, 1.0, 0.22), WHITE)
        box("winf", (1.8, 4.05, 2.9), (1.7, 0.1, 1.7), mat("win", (0.75, 0.92, 1.0)))
        box("desk", (2.2, 2.2, 0.55), (1.6, 0.9, 0.12), mat("wood", (0.65, 0.45, 0.28)))
        box("clock", (0.2, 4.05, 3.6), (0.7, 0.08, 0.7), mat("clock", (1.0, 0.8, 0.3)))
    elif SET == "classroom":
        ground((0.88, 0.80, 0.65), (0.95, 0.92, 0.82))
        box("board", (0, 4.05, 2.7), (4.6, 0.1, 2.0), mat("board", (0.16, 0.42, 0.32)))
        for i, dx in enumerate((-1.6, -0.5, 0.7, 1.7)):
            box("chalk", (dx, 3.98, 2.9 - (i % 2) * 0.55), (0.8, 0.04, 0.09), WHITE)
        for dx in (-2.3, 2.3):
            for dy in (0.6, 2.2):
                box("desk", (dx, dy, 0.62), (1.5, 0.85, 0.12), mat("wood", (0.70, 0.50, 0.30)))
                box("deskleg", (dx, dy, 0.3), (1.3, 0.7, 0.55), mat("wood2", (0.55, 0.38, 0.22)))
    elif SET == "stall":
        ground((0.80, 0.72, 0.58))
        house(-3.6, 3.6, (1.0, 0.85, 0.6), (0.85, 0.35, 0.3)); tree(3.8, 2.2)
        box("stall", (1.5, 1.9, 0.75), (2.6, 1.1, 1.5), mat("stall", (0.85, 0.45, 0.25)))
        box("awning", (1.5, 1.7, 2.25), (3.1, 1.7, 0.14), mat("awning", (0.95, 0.30, 0.30)), rot=(0.28, 0, 0))
        for i in range(5):
            cyl("cake", (0.55 + i*0.48, 1.28, 1.62), 0.17, 0.16, mat("cake", (1.0, 0.72, 0.35)))
        cyl("sun", (-3.6, 5.5, 4.6), 0.55, 0.1, mat("sun", (1.0, 0.85, 0.25)), rot=(math.pi/2, 0, 0))
    elif SET == "door":
        ground((0.85, 0.72, 0.55), (1.0, 0.88, 0.72))
        box("doorframe", (1.3, 4.0, 1.7), (1.7, 0.18, 3.4), mat("doorc", (0.45, 0.65, 0.85)))
        box("doorin", (1.3, 3.9, 1.6), (1.3, 0.1, 3.0), mat("doorin", (0.65, 0.85, 0.95)))
        box("rug", (0.4, 1.2, 0.03), (3.4, 2.2, 0.05), mat("rug", (0.85, 0.40, 0.45)))
    else:  # dining
        ground((0.87, 0.74, 0.58), (1.0, 0.90, 0.76))
        box("table", (0.9, 1.5, 0.72), (2.7, 1.5, 0.14), mat("wood", (0.62, 0.42, 0.25)))
        box("tableleg", (0.9, 1.5, 0.35), (2.3, 1.1, 0.66), mat("wood2", (0.5, 0.34, 0.2)))
        for dx, c in ((0.15, (1, 1, 1)), (0.9, (1, 0.6, 0.4)), (1.65, (0.6, 0.9, 0.6))):
            cyl("bowl", (dx, 1.35, 0.86), 0.24, 0.14, mat("bowl"+str(c), c))
        box("lamp", (0.9, 1.5, 3.6), (0.8, 0.8, 0.5), mat("lamp", (1.0, 0.82, 0.4)))
        box("pic", (-2.4, 4.05, 2.9), (1.5, 0.08, 1.1), mat("pic", (0.55, 0.8, 0.95)))

build_set()
mit = character("Mit", -0.9, 0, (1.0, 0.78, 0.15), (0.25, 0.45, 0.9), hat=(0.25, 0.75, 0.35))
others = []
if SET == "dining" or ACTION in ("idle", "hug", "letter"):
    others.append(("mom", character("Me", 1.15, 0.35, (0.95, 0.45, 0.55), (0.5, 0.3, 0.6),
                                    hair=(0.25, 0.15, 0.1), scale=1.12, dress=(0.95, 0.45, 0.55))))
if ACTION == "run":
    others.append(("bo", character("Bo", 1.6, 0.5, (0.3, 0.8, 0.75), (0.9, 0.5, 0.25), hat=(0.9, 0.35, 0.3))))
if SET == "classroom":
    others.append(("teacher", character("Co", 2.35, 2.6, (0.55, 0.4, 0.85), (0.3, 0.3, 0.45),
                                        hair=(0.1, 0.08, 0.08), scale=1.1, dress=(0.55, 0.4, 0.85))))
    others.append(("bo", character("Bo", -2.35, 1.1, (0.3, 0.8, 0.75), (0.9, 0.5, 0.25), hat=(0.9, 0.35, 0.3))))
if SET == "stall":
    others.append(("seller", character("Ban", 1.5, 2.15, (0.95, 0.6, 0.25), (0.4, 0.4, 0.4), scale=1.08)))
if SET == "door":
    others.append(("mom", character("Me", 1.15, 1.6, (0.95, 0.45, 0.55), (0.5, 0.3, 0.6),
                                    hair=(0.25, 0.15, 0.1), scale=1.12, dress=(0.95, 0.45, 0.55))))
if IDX == 0:
    others.append(("bo", character("Bo", 1.7, 0.9, (0.3, 0.8, 0.75), (0.9, 0.5, 0.25), hat=(0.9, 0.35, 0.3))))
    others.append(("mom", character("Me", 3.0, 1.6, (0.95, 0.45, 0.55), (0.5, 0.3, 0.6), scale=1.1, dress=(0.95, 0.45, 0.55))))

# so dem tren dau Mit (text object 3D)
bpy.ops.object.text_add(location=(-0.9, -0.15, 2.45), rotation=(math.pi/2, 0, 0))
txt = bpy.context.object; txt.data.body = str(COUNT); txt.data.size = 0.85
txt.data.align_x = "CENTER"; txt.data.extrude = 0.04
txt.data.materials.append(mat("count", (1.0, 0.25, 0.2) if COUNT == 0 else (1.0, 0.85, 0.1)))
txt.parent = mit["root"]; txt.location = (0, -0.15, 2.45)

paper = None
if ACTION in ("write", "letter"):
    paper = box("paper", (-0.9, -0.55, 1.05), (0.75, 0.04, 0.95), WHITE, rot=(0.5, 0, 0))

# ---------- hoat hinh ----------
def key(obj, frame):
    obj.keyframe_insert("location", frame=frame)
    obj.keyframe_insert("rotation_euler", frame=frame)

def animate(p, action, phase=0.0, x0=None, x1=None):
    root = p["root"]
    if x0 is None: x0 = root.location.x
    if x1 is None: x1 = x0
    for f in range(1, FRAMES + 1, 2):
        t = (f - 1) / FPS; u = (f - 1) / max(FRAMES - 1, 1)
        s = math.sin(t * 7 + phase); s2 = math.sin(t * 7 + phase + math.pi)
        root.location.x = x0 + (x1 - x0) * u
        root.location.z = 0
        p["armL"].rotation_euler = (0.12 * s, 0, 0.10)
        p["armR"].rotation_euler = (0.12 * s2, 0, -0.10)
        p["legL"].rotation_euler = (0, 0, 0); p["legR"].rotation_euler = (0, 0, 0)
        p["head"].rotation_euler = (0, 0, 0.05 * math.sin(t * 2 + phase))
        if action in ("walk", "run"):
            amp = 0.75 if action == "run" else 0.55
            p["legL"].rotation_euler = (amp * s, 0, 0); p["legR"].rotation_euler = (amp * s2, 0, 0)
            p["armL"].rotation_euler = (amp * 0.8 * s2, 0, 0.12); p["armR"].rotation_euler = (amp * 0.8 * s, 0, -0.12)
            root.location.z = abs(math.cos(t * 7 + phase)) * (0.10 if action == "run" else 0.06)
        elif action == "wave":
            p["armR"].rotation_euler = (-2.7 + 0.45 * math.sin(t * 9), 0, -0.35)
            root.location.z = abs(math.sin(t * 3.5)) * 0.05
        elif action == "raise":
            p["armR"].rotation_euler = (-3.0, 0, -0.15)
            root.location.z = abs(math.sin(t * 5)) * 0.09
        elif action == "shake":
            root.location.x += 0.07 * math.sin(t * 26)
            root.location.z = abs(math.sin(t * 13)) * 0.16
            p["armL"].rotation_euler = (-1.6 + 0.5 * math.sin(t * 20), 0, 0.7)
            p["armR"].rotation_euler = (-1.6 + 0.5 * math.cos(t * 20), 0, -0.7)
            p["head"].rotation_euler = (0, 0, 0.22 * math.sin(t * 18))
        elif action == "write":
            p["armR"].rotation_euler = (-0.95 + 0.13 * math.sin(t * 10), 0, -0.25)
            p["armL"].rotation_euler = (-0.75, 0, 0.3)
            p["head"].rotation_euler = (0.38, 0, 0.06 * math.sin(t * 5))
        elif action == "stand":
            p["armL"].rotation_euler = (-1.5, 0, 0.5); p["armR"].rotation_euler = (-1.5, 0, -0.5)
            p["head"].rotation_euler = (0.25 * math.sin(t * 3), 0, 0.15 * math.sin(t * 2.2))
            if u > 0.55: root.location.z = 0.0
        elif action == "hug":
            p["armL"].rotation_euler = (-1.35, 0, 0.85); p["armR"].rotation_euler = (-1.35, 0, -0.85)
            root.location.z = abs(math.sin(t * 3)) * 0.04
        elif action == "letter":
            p["armL"].rotation_euler = (-0.8, 0, 0.3); p["armR"].rotation_euler = (-0.8, 0, -0.3)
            p["head"].rotation_euler = (0.30, 0, 0.05 * math.sin(t * 2.5))
        for k in ("root", "armL", "armR", "legL", "legR", "head"):
            key(p[k], f)

if ACTION == "walk":
    animate(mit, "walk", x0=-2.6, x1=1.4)
elif ACTION == "run":
    animate(mit, "idle")
else:
    animate(mit, ACTION)
for name, p in others:
    if name == "bo" and ACTION == "run":
        animate(p, "run", phase=1.2, x0=3.4, x1=0.6)
    elif name == "mom" and ACTION == "hug":
        animate(p, "hug", phase=0.6, x0=1.5, x1=0.55)
    elif name == "mom" and ACTION == "letter":
        animate(p, "letter", phase=0.4)
    else:
        animate(p, "idle", phase=1.0)

# may quay di chuyen trong khong gian 3D
bpy.ops.object.camera_add()
cam = bpy.context.object; scene.camera = cam; cam.data.lens = 40
target = empty("camtarget", (0.1, 0.6, 1.45))
con = cam.constraints.new("TRACK_TO"); con.target = target
con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
cam_keys = [(-2.2, -7.8, 2.7), (0.4, -6.6, 2.2), (2.4, -7.6, 3.0)]
for i, pos in enumerate(cam_keys):
    f = 1 + i * (FRAMES - 1) // 2
    cam.location = pos; cam.keyframe_insert("location", frame=f)
    target.location = (0.1 + (i - 1) * 0.5, 0.6, 1.45); target.keyframe_insert("location", frame=f)

w = bpy.data.worlds.new("W"); w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.45, 0.75, 1.0, 1) if SET in ("street", "schoolyard", "stall") else (1.0, 0.93, 0.82, 1)
bg.inputs[1].default_value = 1.0
scene.world = w
scene.render.engine = "CYCLES"
scene.cycles.samples = 1; scene.cycles.use_denoising = False
scene.cycles.max_bounces = 0; scene.cycles.use_adaptive_sampling = False
scene.render.resolution_x = 540; scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.frame_start = 1; scene.frame_end = FRAMES
scene.render.image_settings.file_format = "JPEG"; scene.render.image_settings.quality = 92
scene.render.filepath = OUT
scene.render.use_persistent_data = True
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.15
bpy.ops.render.render(animation=True)
print("DONE", IDX, FRAMES)
