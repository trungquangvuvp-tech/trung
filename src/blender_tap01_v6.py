"""Tap 1 ban 6: 2.5D tach lop (repo hoat-hinh-2.5d-blender), buoc chan that,
badge pop, camera Perspective 55mm. Chay:
  blender -b --python blender_tap01_v6.py -- --project-dir <dir> [--stills] [--res 720]
Env du phong: TIMELINE, CHARS, OUT, RES, STILLS, FSTART, FEND, ENGINE.
Eevee tren VM khong GPU ~61s/khung (360x640) nen mac dinh Cycles CPU 1 sample
emission + bong mem ve san (fallback S6); tren PC co GPU tich hop dung ENGINE=EEVEE.
"""
import bpy, math, os, json, sys, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default
PROJ = arg('--project-dir', os.environ.get('PROJECT_DIR', os.getcwd()))
CHARS = os.environ.get('CHARS', os.path.join(PROJ, 'chars'))
OUT = os.environ.get('OUT', os.path.join(PROJ, 'stills' if ('--stills' in argv or os.environ.get('STILLS')) else 'frames'))
TL = json.load(open(os.environ.get('TIMELINE', os.path.join(PROJ, 'timeline.json')), encoding='utf-8'))
PARTS = json.load(open(os.path.join(CHARS, 'parts.json'), encoding='utf-8'))
FPS = 30
F = lambda t: int(round(t * FPS))
D = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
ENGINE = os.environ.get('ENGINE', 'CYCLES')
if ENGINE == 'EEVEE':
    try: sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception: sc.render.engine = 'BLENDER_EEVEE'
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
else:
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = int(os.environ.get('SAMPLES', '1')); sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0; sc.cycles.diffuse_bounces = 0; sc.cycles.glossy_bounces = 0
    sc.cycles.transparent_max_bounces = 32; sc.cycles.use_light_tree = False
RES = int(arg('--res', os.environ.get('RES', '720')))
sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 16 / 9)
sc.render.resolution_percentage = 100
sc.render.fps = FPS; sc.frame_step = 2
sc.frame_start = int(os.environ.get('FSTART', '0'))
sc.frame_end = int(os.environ.get('FEND', str(F(TL['duration']) - 1)))
sc.render.use_overwrite = False  # chay lai bo qua khung da co (S6/M3)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
world = bpy.data.worlds.new('World'); sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn['Background'].inputs[0].default_value = (0.55, 0.75, 0.95, 1); wn['Background'].inputs[1].default_value = 0.7
COL = sc.collection
NOLINE = bpy.data.collections.new('NOLINE'); COL.children.link(NOLINE)

_mats = {}
def mat(name, color, emit=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    if ENGINE == 'EEVEE':
        bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
        bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Roughness'].default_value = 0.85
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(bs.outputs[0], o.inputs[0])
    else:
        e = nt.nodes.new('ShaderNodeEmission')
        e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = 1.0 + emit
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    _mats[name] = m; return m

def image_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    img = bpy.data.images.load(path, check_existing=True)
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
    if ENGINE == 'EEVEE':
        bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.9
        nt.links.new(tx.outputs['Color'], bs.inputs['Base Color'])
        nt.links.new(tx.outputs['Alpha'], bs.inputs['Alpha'])
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(bs.outputs[0], o.inputs[0])
    else:
        sh = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tx.outputs['Color'], sh.inputs['Color'])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(tx.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(sh.outputs[0], mx.inputs[2])
        o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except AttributeError:
        try: m.blend_method = 'HASHED'
        except Exception: pass
    return m

def link(ob, noline=False):
    (NOLINE if noline else COL).objects.link(ob); return ob

def mesh_obj(name, verts, faces, material=None, noline=False, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if uv:
        lay = me.uv_layers.new()
        for i, l in enumerate(me.loops): lay.data[i].uv = uv[l.vertex_index]
    ob = bpy.data.objects.new(name, me)
    if material: ob.data.materials.append(material)
    return link(ob, noline)

def box(name, size, loc, material, rot=(0, 0, 0)):
    sx, sy, sz = [s / 2 for s in size]
    v = [(-sx,-sy,-sz),(sx,-sy,-sz),(sx,sy,-sz),(-sx,sy,-sz),(-sx,-sy,sz),(sx,-sy,sz),(sx,sy,sz),(-sx,sy,sz)]
    f = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    ob = mesh_obj(name, v, f, material); ob.location = loc; ob.rotation_euler = rot; return ob

def cyl(name, r, h, loc, material, rot=(0,0,0), seg=20, r2=None):
    r2 = r if r2 is None else r2; v, f = [], []
    for i in range(seg):
        a = 2*math.pi*i/seg
        v += [(math.cos(a)*r, math.sin(a)*r, -h/2), (math.cos(a)*r2, math.sin(a)*r2, h/2)]
    for i in range(seg):
        j = (i+1) % seg; f.append((2*i, 2*j, 2*j+1, 2*i+1))
    f.append(tuple(2*i for i in reversed(range(seg)))); f.append(tuple(2*i+1 for i in range(seg)))
    ob = mesh_obj(name, v, f, material); ob.location = loc; ob.rotation_euler = rot
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def sphere(name, r, loc, material, seg=16):
    v, f, rings = [], [], seg//2
    for i in range(rings+1):
        th = math.pi*i/rings
        for j in range(seg):
            ph = 2*math.pi*j/seg
            v.append((r*math.sin(th)*math.cos(ph), r*math.sin(th)*math.sin(ph), r*math.cos(th)))
    for i in range(rings):
        for j in range(seg):
            a = i*seg+j; b = i*seg+(j+1)%seg; f.append((a, b, b+seg, a+seg))
    ob = mesh_obj(name, v, f, material); ob.location = loc
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def img_plane(name, img, w, h, loc, parent=None, rot=(0,0,0)):
    v = [(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)]
    ob = mesh_obj(name, v, [(0,1,2,3)], image_mat('m_'+name, os.path.join(CHARS, img+'.png')), True,
                  uv={0:(0,0),1:(1,0),2:(1,1),3:(0,1)})
    ob.location = loc; ob.rotation_euler = rot; ob.visible_shadow = False
    if parent: ob.parent = parent
    return ob

def empty(name, loc=(0,0,0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; link(e, True)
    if parent: e.parent = parent
    return e

def light(name, kind, loc, energy, color, rot=(0,0,0), size=3.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = loc; ob.rotation_euler = rot; link(ob, True); return ob

def shadow_blob(name, loc, w=1.15, parent=None):
    # bong mem nam ngang duoi chan (tranh bong chu nhat cua PNG trong suot)
    v = [(-w/2,-w*0.16,0),(w/2,-w*0.16,0),(w/2,w*0.16,0),(-w/2,w*0.16,0)]
    ob = mesh_obj(name, v, [(0,1,2,3)], image_mat('m_'+name, os.path.join(CHARS, 'shadow.png')), True,
                  uv={0:(0,0),1:(1,0),2:(1,1),3:(0,1)})
    ob.location = loc; ob.visible_shadow = False
    if parent: ob.parent = parent
    return ob

# ---------------------------------------------------------------- sets
def room(ox, wall_c, floor_c, name, warm=True):
    box(name+'_floor', (16, 10, 0.1), (ox, 1.5, -0.05), mat(name+'fl', floor_c))
    box(name+'_wall', (16, 0.25, 7), (ox, 3.4, 3.5), mat(name+'wa', wall_c))
    # van san tao chieu sau
    for i in range(5):
        box(f'{name}_plank{i}', (16, 0.05, 0.02), (ox, -1.6+i*1.15, 0.012), mat(name+'pl', tuple(c*0.82 for c in floor_c)))
    light(name+'_key', 'AREA', (ox, -3.5, 4.5), 900, (1, 0.95, 0.88) if warm else (0.9,0.95,1),
          rot=(D(60), 0, 0), size=5)
    light(name+'_fill', 'AREA', (ox-3, -2, 3), 300, (0.9, 0.95, 1), rot=(D(70), 0, D(-20)), size=4)
    light(name+'_rim', 'AREA', (ox+2.5, 2.5, 3.6), 350, (1, 0.9, 0.75), rot=(D(-50), 0, D(15)), size=3)

def window(ox, x, z=2.6, night=False):
    c = (0.12, 0.2, 0.45) if night else (0.55, 0.8, 1.0)
    box(f'win{ox}_{x}', (1.5, 0.1, 1.9), (ox+x, 3.25, z), mat('winnight' if night else 'winblue', c, emit=0.25 if night else 0.55))
    if night: sphere(f'moon{ox}', 0.17, (ox+x+0.35, 3.18, z+0.5), mat('moon', (0.95,0.93,0.8), emit=0.9))
    box(f'winf{ox}_{x}', (1.66, 0.08, 0.1), (ox+x, 3.22, z+0.98), mat('white', (0.96,0.96,0.94)))
    box(f'winf2{ox}_{x}', (1.66, 0.08, 0.1), (ox+x, 3.22, z-0.98), mat('white', (0.96,0.96,0.94)))
    box(f'winm{ox}_{x}', (0.07, 0.08, 1.9), (ox+x, 3.22, z), mat('white', (0.96,0.96,0.94)))
    # rem hai ben (lop hau canh)
    box(f'curtL{ox}_{x}', (0.34, 0.07, 2.1), (ox+x-0.85, 3.2, z), mat('curtain', (0.95, 0.6, 0.65)))
    box(f'curtR{ox}_{x}', (0.34, 0.07, 2.1), (ox+x+0.85, 3.2, z), mat('curtain', (0.95, 0.6, 0.65)))

def plant(ox, x, y, s=1.0):
    cyl(f'pot{ox}_{x}', 0.22*s, 0.34*s, (ox+x, y, 0.17*s), mat('pot', (0.85, 0.45, 0.3)))
    sphere(f'plant{ox}_{x}', 0.36*s, (ox+x, y, 0.72*s), mat('leaf', (0.3, 0.72, 0.35)))
    sphere(f'plant2{ox}_{x}', 0.26*s, (ox+x+0.22*s, y, 0.95*s), mat('leaf2', (0.4, 0.8, 0.42)))

# bedroom x=0
room(0, (0.72, 0.85, 0.98), (0.75, 0.58, 0.4), 'bed')
window(0, -1.9)
box('bed_frame', (2.6, 1.3, 0.45), (-1.7, 2.3, 0.28), mat('wood', (0.5, 0.32, 0.18)))
box('bed_matt', (2.5, 1.2, 0.25), (-1.7, 2.3, 0.6), mat('sheet', (0.95, 0.92, 0.85)))
box('bed_blanket', (1.6, 1.24, 0.14), (-1.25, 2.3, 0.76), mat('blanket', (0.35, 0.65, 0.95)))
box('pillow', (0.65, 0.9, 0.18), (-2.65, 2.3, 0.8), mat('white', (0.96,0.96,0.94)))
box('poster', (1.1, 0.06, 1.45), (1.9, 3.24, 2.7), mat('poster', (1.0, 0.75, 0.3), emit=0.25))
sphere('poster_sun', 0.3, (1.9, 3.18, 2.95), mat('sun', (1, 0.55, 0.2), emit=0.7))
box('desk_bed', (1.3, 0.6, 0.08), (2.0, 2.6, 0.85), mat('wood', (0.5, 0.32, 0.18)))
box('clock', (0.5, 0.08, 0.5), (0.4, 3.24, 3.3), mat('clockc', (0.95, 0.4, 0.4), emit=0.3))
plant(0, 2.9, 1.9)
plant(0, -3.1, -0.9, 1.25)  # tien canh

def dining_set(ox, night):
    nm = 'dinN' if night else 'din'
    room(ox, (0.42, 0.34, 0.42) if night else (0.98, 0.85, 0.68),
         (0.45, 0.32, 0.22) if night else (0.72, 0.52, 0.34), nm)
    window(ox, 2.0, night=night)
    box(nm+'table_top', (2.7, 1.15, 0.1), (ox, 1.55, 0.82), mat('wood', (0.5, 0.32, 0.18)))
    for dx in (-1.2, 1.2):
        box(f'{nm}tleg{dx}', (0.12, 0.9, 0.8), (ox+dx, 1.55, 0.4), mat('woodd', (0.4, 0.25, 0.14)))
    for i, dx in enumerate((-0.8, 0, 0.8)):
        cyl(f'{nm}bowl{i}', 0.17, 0.1, (ox+dx, 1.45, 0.93),
            mat(f'bowlc{i}', [(0.95,0.5,0.4),(0.4,0.75,0.95),(0.55,0.85,0.5)][i]))
    cyl(nm+'lamp_shade', 0.16, 0.42, (ox, 1.8, 3.1), mat('lampsh', (1, 0.8, 0.45), emit=1.1 if night else 0.9), r2=0.42)
    cyl(nm+'lamp_cord', 0.02, 1.6, (ox, 1.8, 4.1), mat('black', (0.1,0.1,0.12)))
    if night:
        sphere(nm+'glow', 0.34, (ox, 1.8, 2.82), mat('glow', (1, 0.82, 0.5), emit=1.6))
        light(nm+'warm', 'POINT', (ox, 1.2, 2.7), 60, (1, 0.78, 0.5))
    box(nm+'door', (1.15, 0.12, 2.7), (ox-2.4, 3.22, 1.35), mat('doorc', (0.45, 0.6, 0.85)))
    sphere(nm+'doorknob', 0.06, (ox-1.95, 3.12, 1.3), mat('gold', (0.95, 0.75, 0.3), emit=0.3))
    box(nm+'shelf', (1.5, 0.3, 0.08), (ox-2.2, 3.1, 2.9), mat('wood', (0.5, 0.32, 0.18)))
    for i, c in enumerate([(0.9,0.4,0.4),(0.4,0.6,0.95),(0.5,0.85,0.5)]):
        box(f'{nm}sbook{i}', (0.16, 0.22, 0.5), (ox-2.7+i*0.42, 3.1, 3.19), mat(f'sbook{i}', c))
    plant(ox, 3.0, 2.0)
    # khung cua tien canh hai ben (che nhe, tao sau)
    box(nm+'fgL', (0.35, 0.3, 5.2), (ox-2.55, -1.7, 2.2), mat('fgwood', (0.42, 0.27, 0.16)))
    box(nm+'fgR', (0.35, 0.3, 5.2), (ox+2.55, -1.7, 2.2), mat('fgwood', (0.42, 0.27, 0.16)))
    box(nm+'fgT', (5.5, 0.3, 0.35), (ox, -1.7, 4.55), mat('fgwood', (0.42, 0.27, 0.16)))

dining_set(30, night=False)
dining_set(150, night=True)
# street x=60
room(60, (0.62, 0.82, 0.98), (0.55, 0.57, 0.6), 'str', warm=False)
box('str_sky', (16, 0.25, 7), (60, 3.4, 3.5), mat('sky', (0.62, 0.82, 0.98), emit=0.35))
for i, (dx, w, h, c) in enumerate([(-3.4, 2.6, 3.6, (0.98,0.8,0.6)), (-0.6, 2.8, 4.6, (0.75,0.88,0.98)),
                                   (2.4, 2.6, 3.2, (0.98,0.72,0.72)), (5.0, 2.8, 4.2, (0.82,0.95,0.78))]):
    box(f'house{i}', (w, 0.8, h), (60+dx, 2.9, h/2), mat(f'house{i}', c))
    box(f'hroof{i}', (w+0.4, 1.0, 0.18), (60+dx, 2.9, h+0.25), mat('roof', (0.8, 0.35, 0.3)))
    for wx in (-0.6, 0.6):
        box(f'hwin{i}{wx}', (0.55, 0.06, 0.75), (60+dx+wx, 2.48, h*0.55), mat('winblue', (0.55,0.8,1.0), emit=0.55))
sphere('sun_str', 0.55, (64.6, 3.1, 4.6), mat('sun', (1, 0.8, 0.3), emit=1.2))
for i, dx in enumerate((-2.2, 3.6)):
    cyl(f'trunk{i}', 0.13, 1.5, (60+dx, 2.2, 0.75), mat('trunk', (0.45, 0.3, 0.18)))
    sphere(f'crown{i}', 0.85, (60+dx, 2.2, 2.1), mat('leaf', (0.3, 0.72, 0.35)))
box('road_line', (16, 0.18, 0.02), (60, -0.4, 0.01), mat('white', (0.96,0.96,0.94)))
box('sidewalk', (16, 1.1, 0.09), (60, 1.65, 0.045), mat('sidewalk', (0.78, 0.76, 0.72)))
# cot den + bien hieu tien canh
cyl('lamp_post', 0.06, 3.4, (57.3, -1.1, 1.7), mat('pole', (0.3, 0.32, 0.38)))
sphere('lamp_ball', 0.2, (57.3, -1.1, 3.5), mat('glow', (1, 0.82, 0.5), emit=0.8))
plant(60, 4.4, -1.0, 1.3)
# classroom x=90
room(90, (0.88, 0.95, 0.85), (0.78, 0.62, 0.45), 'cls', warm=False)
box('board', (4.4, 0.12, 2.1), (90, 3.24, 2.55), mat('boardc', (0.16, 0.42, 0.34)))
box('board_frame', (4.6, 0.08, 0.12), (90, 3.22, 3.66), mat('wood', (0.5, 0.32, 0.18)))
for i, dx in enumerate((-1.6, -0.5, 0.7, 1.6)):
    box(f'chalk{i}', (0.75, 0.04, 0.09), (90+dx, 3.16, 2.9-0.35*(i % 2)), mat('white', (0.96,0.96,0.94)))
for i, dx in enumerate((-1.7, 1.7)):
    box(f'sdesk{i}', (1.35, 0.65, 0.08), (90+dx, 1.35, 0.78), mat('deskc', (0.95, 0.78, 0.5)))
    box(f'sdeskleg{i}', (1.2, 0.5, 0.72), (90+dx, 1.35, 0.38), mat('wood', (0.5, 0.32, 0.18)))
    box(f'book{i}', (0.42, 0.3, 0.05), (90+dx, 1.3, 0.85), mat(f'bookc{i}', [(0.9,0.4,0.4),(0.4,0.6,0.95)][i]))
# ban tien canh mo (lop truoc)
for i, dx in enumerate((-2.3, 2.3)):
    box(f'fdesk{i}', (1.7, 0.8, 0.09), (90+dx, -1.5, 0.72), mat('deskc', (0.95, 0.78, 0.5)))
    box(f'fdeskleg{i}', (1.5, 0.6, 0.68), (90+dx, -1.5, 0.35), mat('wood', (0.5, 0.32, 0.18)))
window(90, -3.1)
cyl('cls_clock', 0.34, 0.07, (92.9, 3.2, 3.5), mat('white', (0.96,0.96,0.94)), rot=(D(90), 0, 0))
# stall x=120
room(120, (0.62, 0.82, 0.98), (0.6, 0.58, 0.55), 'stl', warm=False)
box('stl_sky', (16, 0.25, 7), (120, 3.4, 3.5), mat('sky', (0.62, 0.82, 0.98), emit=0.35))
box('stall_counter', (3.0, 0.85, 1.05), (121.6, 2.0, 0.53), mat('wood', (0.55, 0.38, 0.22)))
box('stall_top', (3.2, 1.0, 0.09), (121.6, 2.0, 1.1), mat('woodd', (0.4, 0.25, 0.14)))
box('awning', (3.5, 1.5, 0.09), (121.6, 2.45, 2.85), mat('awningc', (0.95, 0.4, 0.35)), rot=(D(-18), 0, 0))
for i in range(5):
    box(f'awn_stripe{i}', (0.36, 1.52, 0.1), (120.2+i*0.7, 2.45, 2.86), mat('white', (0.96,0.96,0.94)), rot=(D(-18), 0, 0))
for dx in (-1.55, 1.55):
    cyl(f'stpole{dx}', 0.05, 2.8, (121.6+dx, 1.75, 1.4), mat('pole', (0.5, 0.35, 0.2)))
for i in range(6):
    sphere(f'banh{i}', 0.16, (120.6+i*0.42, 1.85, 1.28), mat('banhc', (0.98, 0.78, 0.45)))
    sphere(f'chili{i}', 0.05, (120.6+i*0.42, 1.72, 1.42), mat('chili', (0.9, 0.15, 0.12), emit=0.3))
box('stall_sign', (2.2, 0.08, 0.55), (121.6, 2.6, 3.35), mat('signc', (1, 0.85, 0.35), emit=0.4))
box('crate1', (0.8, 0.7, 0.55), (118.6, -0.8, 0.28), mat('wood', (0.55, 0.38, 0.22)))
box('crate2', (0.7, 0.6, 0.45), (118.65, -0.8, 0.78), mat('woodd', (0.4, 0.25, 0.14)), rot=(0, 0, D(12)))
plant(120, 3.2, -0.9, 1.2)

SETS = {'bedroom': 0, 'dining': 30, 'street': 60, 'classroom': 90, 'stall': 120, 'dining_night': 150}

# ---------------------------------------------------------------- characters (tach lop)
CH_H = {'mit': 1.55, 'me': 1.78, 'bo': 1.5, 'co': 1.78, 'ban': 1.72}
EXPRS = {'mit': ['grin','smile','happy','sad','cry','surprised','flat','neutral','o'],
         'me': ['smile','happy','sad','neutral'], 'bo': ['grin','smile','surprised','neutral'],
         'co': ['smile','surprised','neutral'], 'ban': ['smile','grin','neutral']}

def part_plane(who, part):
    """Plane PNG day du 800x1200, goc toa do tai pivot (vai/hong/co)."""
    name = f'{who}_{part}'
    info = PARTS[name]; px, py = info['pivot']; bx0, by0, bx1, by1 = info['bbox']
    H = CH_H[who]; s = H / 1200.0
    x0, x1 = (bx0 - px) * s, (bx1 - px) * s
    z0, z1 = (py - by1) * s, (py - by0) * s
    v = [(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)]
    ob = mesh_obj(name, v, [(0,1,2,3)], image_mat('m_'+name, os.path.join(CHARS, name+'.png')), True,
                  uv={0:(0,0),1:(1,0),2:(1,1),3:(0,1)})
    ob.visible_shadow = False
    depth = {'legL': 0.035, 'legR': -0.035, 'armL': -0.055, 'armR': 0.055, 'body': 0.0}.get(part, -0.02)
    ob.location = ((px - 400) * s, depth, (1200 - py) * s)
    return ob

def make_char(who):
    root = empty('ROOT_' + who)
    parts = {}
    for part in ('legL', 'legR', 'body', 'armL', 'armR'):
        ob = part_plane(who, part); ob.parent = root; parts[part] = ob
    heads = {}
    for e in EXPRS[who]:
        ob = part_plane(who, f'head_{e}'); ob.parent = root; heads[e] = ob
    parts['heads'] = heads
    shadow_blob(who + '_shadow', (0, 0.05, 0.015), w=CH_H[who]*0.72, parent=root)
    return root, parts

CH = {who: make_char(who) for who in CH_H}
def badges_for(who):
    root = CH[who][0]; H = CH_H[who]
    return {n: img_plane(f'{who}_badge{n}', f'badge_{n}', 0.80, 0.46, (0, -0.08, H + 0.30), parent=root)
            for n in (20, 16, 7, 3, 0)}
BADGES = {'mit': badges_for('mit'), 'me': badges_for('me')}
letters = {nm: img_plane(nm, nm, 1.3, 0.92, (0, 0, 0)) for nm in ('thu_mit', 'thu_me', 'bang_khong_noi')}
card = img_plane('the_hom_sau', 'the_hom_sau', 1.9, 1.35, (0, 0, 0))

def key(ob, path, frame, value):
    setattr(ob, path, value); ob.keyframe_insert(path, frame=frame)

def pose(who, frame, loc, expr=None, armL=0, armR=0, legL=0, legR=0, head_tilt=0, scale=1.0):
    root, parts = CH[who]
    key(root, 'location', frame, Vector(loc))
    key(root, 'scale', frame, Vector((scale, scale, scale)))
    for part, ang in (('armL', armL), ('armR', armR), ('legL', legL), ('legR', legR)):
        key(parts[part], 'rotation_euler', frame, (0, D(ang), 0))
    for e, ob in parts['heads'].items():
        key(ob, 'hide_render', frame, e != expr)
        key(ob, 'rotation_euler', frame, (0, D(head_tilt), 0))

def hide_char(who, frame, ox):
    pose(who, frame, (ox + 7, 2.6, 0), expr=None)

def badge_state(who, frame, n, pop=False):
    for k, ob in BADGES[who].items():
        key(ob, 'hide_render', frame, k != n)
        if k == n and pop:
            key(ob, 'scale', frame, Vector((1.45, 1.45, 1.45)))
            key(ob, 'scale', frame + 5, Vector((1.0, 1.0, 1.0)))
        elif k == n:
            key(ob, 'scale', frame, Vector((1.0, 1.0, 1.0)))

def walk_pose(who, frame, x, y, t, expr, arm_wave=False, speed=0.85):
    """Buoc chan that: chan luan phien, tay nguoc chan, than nhun, chan tru dung yen tuong doi."""
    ph = 2 * math.pi * t / 0.8
    swing = 27 * math.sin(ph)
    bob = 0.035 * abs(math.sin(ph))
    armL = -20 * math.sin(ph); armR = 20 * math.sin(ph)
    if arm_wave: armR = -155 + 22 * math.sin(2 * math.pi * t / 0.45)
    pose(who, frame, (x, y, bob), expr=expr, armL=armL, armR=armR,
         legL=swing, legR=-swing, head_tilt=3 * math.sin(ph))

# ---------------------------------------------------------------- animation
# sub-shots: (frac_start, cam_dx, cam_dist, cam_z, tgt_dx, tgt_z)
SUB = {
 0: [(0.0,-0.5,4.4,1.9,0.0,1.35),(0.38,0.35,3.75,1.75,-0.35,1.45),(0.72,-0.2,3.75,1.8,0.25,1.35)],
 1: [(0.0,-0.6,4.5,1.95,0.0,1.35),(0.45,0.4,3.75,1.8,-0.2,1.4),(0.78,-0.3,3.8,1.85,0.1,1.35)],
 2: [(0.0,-0.4,4.6,1.95,0.0,1.3),(0.5,0.5,3.75,1.8,0.0,1.35)],
 3: [(0.0,-0.5,4.5,1.95,0.0,1.4),(0.42,0.45,3.75,1.8,-0.3,1.45),(0.74,-0.35,3.75,1.85,0.15,1.35)],
 4: [(0.0,-0.5,4.5,1.95,0.1,1.35),(0.5,0.4,3.75,1.8,-0.35,1.4)],
 5: [(0.0,-0.4,4.2,1.9,0.0,1.4),(0.48,0.35,3.75,1.78,-0.25,1.5),(0.8,-0.2,3.75,1.82,0.0,1.4)],
 6: [(0.0,-0.5,4.4,1.9,0.0,1.35),(0.4,0.35,3.75,1.78,0.0,1.45),(0.76,-0.25,3.75,1.82,0.1,1.35)],
 7: [(0.0,-0.4,4.4,1.9,0.0,1.35),(0.35,0.4,3.75,1.78,-0.2,1.45),(0.68,-0.3,3.75,1.8,0.2,1.4),(0.88,0.0,3.9,1.85,0.0,1.35)],
}

def animate_scene(i, t0, t1):
    sdef = TL['scenes'][i]; ox = SETS[sdef['set']]
    dur = t1 - t0
    present = {0:{'mit','me'},1:{'mit','me'},2:{'mit','bo'},3:{'mit','co','bo'},
               4:{'mit','ban'},5:{'mit','co'},6:{'mit','me'},7:{'mit','me'}}[i]
    for who in CH:
        if who not in present: hide_char(who, F(t0), ox)
    steps = max(2, int(dur * 15))
    for k in range(steps + 1):
        u = k / steps; t = t0 + u * dur; fr = F(t); lt = u * dur
        breathe = 0.012 * math.sin(2 * math.pi * lt / 2.4)
        if i == 0:  # hook: badge 0, mo mieng khong tieng
            expr = 'o' if (lt % 1.6) < 0.8 else 'sad'
            pose('mit', fr, (ox-0.55, 0.15, breathe), expr=expr, armL=6, armR=-6, head_tilt=5)
            pose('me', fr, (ox+0.6, 0.5, breathe), expr='sad', armL=14, armR=-24, head_tilt=-4)
        elif i == 1:  # luat + loi hen, Mit di vao roi vay
            if u < 0.3:
                walk_pose('mit', fr, ox-1.05+1.1*u, 0.15, lt, 'grin')
            else:
                wave = -155 + 24 * math.sin(2*math.pi*lt/0.45)
                pose('mit', fr, (ox-0.72, 0.15, abs(breathe)), expr='grin', armR=wave, armL=8)
            pose('me', fr, (ox+0.66, 0.45, breathe), expr='neutral' if u < 0.55 else 'smile',
                 armR=-72 if u > 0.35 else -8, armL=8, head_tilt=-3)
        elif i == 2:  # duong: ca hai di bo, camera tracking theo
            x = ox - 0.82 + 0.62 * lt
            walk_pose('mit', fr, x, 0.1, lt, 'flat', arm_wave=(0.25 < u < 0.55))
            walk_pose('bo', fr, x + 1.08, 0.55, lt + 0.3, 'grin', arm_wave=True)
        elif i == 3:  # lop: gio tay dap, Bo muon tay
            if u < 0.55:
                raise_ = -168 if u > 0.22 else -10
                pose('mit', fr, (ox-0.75, 0.15, 0.05 if 0.22 < u < 0.3 else breathe),
                     expr='surprised' if u < 0.22 else 'grin', armR=raise_, armL=8)
                hide_char('bo', fr, ox)
            else:
                pose('mit', fr, (ox-0.75, 0.15, breathe), expr='neutral', armR=-78, armL=8)
                walk_pose('bo', fr, ox+0.55+0.25*math.sin(lt*2), 0.35, lt, 'grin') if u < 0.68 else \
                    pose('bo', fr, (ox+0.8, 0.35, breathe), expr='smile', armL=70, armR=-10)
            pose('co', fr, (ox+0.88, 0.8, breathe), expr='smile', armR=-80 if u < 0.5 else -15, armL=10)
        elif i == 4:  # hang banh: gat dau, nhay cay
            jump = 0.16 * abs(math.sin(2*math.pi*lt/0.55)) if u > 0.4 else 0
            nod = 9 * math.sin(2*math.pi*lt/0.5) if u < 0.4 else 4
            pose('mit', fr, (ox-0.72, 0.1, jump), expr='neutral' if u < 0.4 else 'cry',
                 armL=38, armR=-38, legL=14 if jump > 0.08 else 0, legR=-14 if jump > 0.08 else 0,
                 head_tilt=nod)
            wave = -150 + 20 * math.sin(2*math.pi*lt/0.5)
            pose('ban', fr, (ox+0.92, 0.95, breathe), expr='smile', armR=wave if u < 0.45 else -72, armL=10)
        elif i == 5:  # viet tay, doc thanh tieng, badge ve 0
            if u < 0.55:
                pose('mit', fr, (ox-0.7, 0.15, breathe), expr='neutral', armL=52, armR=-58, head_tilt=10)
            elif u < 0.72:
                pose('mit', fr, (ox-0.7, 0.15, 0.04), expr='surprised', armL=95, armR=-95, head_tilt=0)
            else:
                pose('mit', fr, (ox-0.7, 0.15, breathe), expr='cry', armL=30, armR=-30, head_tilt=12)
            pose('co', fr, (ox+0.9, 0.8, breathe), expr='surprised' if u > 0.55 else 'smile', armL=10, armR=-12)
        elif i == 6:  # la thu
            if u < 0.42:
                pose('mit', fr, (ox-0.85, 0.15, breathe), expr='sad', armL=48, armR=-48, head_tilt=9)
            else:
                pose('mit', fr, (ox-0.8, 0.15, breathe), expr='sad' if u < 0.8 else 'smile',
                     armL=34, armR=-34, head_tilt=6)
            pose('me', fr, (ox+0.85, 0.5, breathe), expr='sad' if u < 0.62 else 'smile',
                 armL=42, armR=-42, head_tilt=7 if u < 0.75 else -3)
        elif i == 7:  # twist hom sau
            hug = u > 0.82
            pose('mit', fr, (ox-0.62 if not hug else ox-0.42, 0.15, breathe),
                 expr='grin' if u < 0.6 else 'happy',
                 armL=58 if hug else 8, armR=-58 if hug else (-150 + 20*math.sin(2*math.pi*lt/0.5) if u < 0.3 else -8))
            pose('me', fr, (ox+0.72 if not hug else ox+0.45, 0.4, breathe),
                 expr='smile' if u < 0.68 else 'happy',
                 armL=52 if hug else 16, armR=-52 if hug else -20, head_tilt=-4)
    # badge theo events
    badge_state('mit', F(t0), sdef['badge'])
    if i == 0: badge_state('mit', F(t0), 0, pop=True)
    if i == 7:
        # badge chay nhanh 20->16->7->3 dau canh
        for j, n in enumerate((16, 7, 3)):
            badge_state('mit', F(t0 + 0.55 + j*0.42), n, pop=True)
    for ev in TL.get('events', []):
        if t0 <= ev['t'] < t1:
            badge_state(ev['who'], F(ev['t']), ev['badge'], pop=True)
    if i != 7: badge_state('me', F(t0), None)
    # thu / bang / the
    for nm, ob in letters.items(): key(ob, 'hide_render', F(t0), True)
    key(card, 'hide_render', F(t0), True)
    if i == 5:
        ob = letters['bang_khong_noi']
        key(ob, 'hide_render', F(t0 + dur*0.3), False)
        key(ob, 'location', F(t0 + dur*0.3), Vector((ox+0.55, 0.85, 1.9)))
    if i == 6:
        a, b = letters['thu_mit'], letters['thu_me']
        key(a, 'hide_render', F(t0 + dur*0.38), False)
        key(a, 'location', F(t0 + dur*0.38), Vector((ox+0.28, 0.7, 1.95)))
        key(a, 'hide_render', F(t0 + dur*0.72), True)
        key(b, 'hide_render', F(t0 + dur*0.72), False)
        key(b, 'location', F(t0 + dur*0.72), Vector((ox+0.28, 0.7, 1.95)))
    if i == 7:
        key(card, 'hide_render', F(t0), False)
        key(card, 'location', F(t0), Vector((ox, 0.4, 1.85)))
        key(card, 'hide_render', F(t0 + 1.6), True)
    # camera sub-shots
    subs = SUB[i]
    for si, (frac, cdx, dist, cz, tdx, tz) in enumerate(subs):
        st = t0 + frac * dur
        en = t0 + (subs[si+1][0] if si+1 < len(subs) else 1.0) * dur
        cd = bpy.data.cameras.new(f'CAM{i}_{si}'); cd.lens = 55
        cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
        cd.clip_start = 0.05; cd.clip_end = 200
        cam = bpy.data.objects.new(f'CAM{i}_{si}', cd); link(cam, True)
        tgt = empty(f'TGT{i}_{si}')
        con = cam.constraints.new('TRACK_TO'); con.target = tgt
        con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
        track = 0.62 * (st - t0) if i == 2 else 0
        track_e = 0.62 * (en - t0) if i == 2 else 0
        key(cam, 'location', F(st), Vector((ox + cdx*0.55 + track, -dist * 1.62, cz + 0.35)))
        key(cam, 'location', F(en) - 1, Vector((ox + cdx*0.35 + track_e, -dist * 1.62 + 0.55, cz + 0.28)))
        key(tgt, 'location', F(st), Vector((ox + tdx + track, 0.5, tz)))
        key(tgt, 'location', F(en) - 1, Vector((ox + tdx + track_e, 0.5, tz - 0.04)))
        m = sc.timeline_markers.new(f's{i+1}_{si}', frame=F(st)); m.camera = cam
        if i == 0 and si == 0: sc.camera = cam

for i, s in enumerate(TL['scenes']):
    animate_scene(i, s['start'], s['end'])

# freestyle outlines
sc.render.use_freestyle = os.environ.get('FREESTYLE','0') == '1'; sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 2.2 if RES >= 1080 else 1.6
vl = sc.view_layers[0]; fs = vl.freestyle_settings; fs.crease_angle = D(140)
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new('lines')
ls.select_by_visibility = True; ls.select_by_edge_types = True; ls.select_by_collection = True
ls.collection = NOLINE; ls.collection_negation = 'EXCLUSIVE'
ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True
if ls.linestyle is None: ls.linestyle = bpy.data.linestyles.new('outline')
ls.linestyle.color = (0.08, 0.06, 0.1); ls.linestyle.thickness = 1.0

for ob in bpy.data.objects:
    ad = ob.animation_data
    if not ad or not ad.action: continue
    act = ad.action
    fcs = list(getattr(act, 'fcurves', []))
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []): fcs += list(cb.fcurves)
    for fc in fcs:
        interp = 'CONSTANT' if 'hide_render' in fc.data_path else 'LINEAR'
        for kp in fc.keyframe_points: kp.interpolation = interp

# cong kiem tra vung an toan: world_to_camera_view tai cac moc mau
def safe_check():
    marks = sorted(sc.timeline_markers, key=lambda m: m.frame)
    bad = []
    for m in marks:
        sc.camera = m.camera
        for fr in (m.frame, m.frame + 30):
            if fr > sc.frame_end: continue
            sc.frame_set(fr)
            si = int(m.name[1]) - 1
            present = {0:{'mit','me'},1:{'mit','me'},2:{'mit'},3:{'mit'},4:{'mit'},5:{'mit'},6:{'mit','me'},7:{'mit','me'}}[si]
            for who in present:
                root = CH[who][0]
                for label, pt in (('root', root.matrix_world.translation + Vector((0, 0, 0.9))),
                                  ('badge', root.matrix_world.translation + Vector((0, 0, CH_H[who] + 0.3)))):
                    co = world_to_camera_view(sc, sc.camera, pt)
                    if co.z > 0 and not (0.06 <= co.x <= 0.94 and 0.04 <= co.y <= 0.96):
                        bad.append((m.name, fr, who, label, round(co.x, 3), round(co.y, 3)))
    print('SAFE_CHECK bad=', bad[:20], 'count', len(bad))
    return bad

os.makedirs(OUT, exist_ok=True)
if os.environ.get('SAFE_ONLY'):
    safe_check()
elif '--stills' in argv or os.environ.get('STILLS'):
    safe_check()
    marks = sorted(sc.timeline_markers, key=lambda m: m.frame)
    ends = [m.frame for m in marks[1:]] + [sc.frame_end + 1]
    for m, e in zip(marks, ends):
        sc.frame_set((m.frame + e) // 2); sc.camera = m.camera
        sc.render.filepath = os.path.join(OUT, f'still_{m.name}.png')
        t_ = time.time(); bpy.ops.render.render(write_still=True)
        print('STILL', m.name, round(time.time() - t_, 2), 's')
    # doan di bo 2 giay (canh duong) khung lien tiep
    s2 = TL['scenes'][2]
    for j in range(8):
        fr = F(s2['start'] + 2 + j * 0.25)
        sc.frame_set(fr)
        cam = [m for m in marks if m.frame <= fr][-1].camera; sc.camera = cam
        sc.render.filepath = os.path.join(OUT, f'walk_{j}.png')
        bpy.ops.render.render(write_still=True)
    print('WALK TEST DONE')
else:
    safe_check()
    sc.render.filepath = os.path.join(OUT, 'f_')
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.compression = 0
    bpy.ops.render.render(animation=True)
print('RENDER DONE', sc.frame_start, sc.frame_end, ENGINE, RES)
