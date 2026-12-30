"""Tap 1 ban 5: 2.5D (nhan vat phang PNG trong boi canh 3D), phong cach khung
nocmtriosmith-h1/hoat-hinh-2.5d-blender. Chay:
  blender -b --python blender_tap01_v5.py   (env: TIMELINE=json, CHARS=dir, OUT=dir, RES=720|1080, STILLS=1)
"""
import bpy, math, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CHARS = os.environ.get('CHARS', os.path.join(HERE, 'chars'))
OUT = os.environ.get('OUT', os.path.join(HERE, 'frames'))
TL = json.load(open(os.environ['TIMELINE'], encoding='utf-8'))
FPS = 30
F = lambda t: int(round(t * FPS))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 1; sc.cycles.use_denoising = False
sc.cycles.max_bounces = 0; sc.cycles.diffuse_bounces = 0; sc.cycles.glossy_bounces = 0
sc.cycles.transparent_max_bounces = 4; sc.cycles.use_light_tree = False
RES = int(os.environ.get('RES', '720'))
sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 16 / 9)
sc.render.resolution_percentage = 100
sc.render.fps = FPS; sc.frame_step = 2
sc.frame_start = int(os.environ.get('FSTART', '0'))
sc.frame_end = int(os.environ.get('FEND', str(F(TL['duration']) - 1)))
try: sc.eevee.taa_render_samples = 4
except Exception: pass
try: sc.eevee.use_shadows = True
except Exception: pass
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
world = bpy.data.worlds.new('World'); sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wn['Background'].inputs[0].default_value = (0.55, 0.75, 0.95, 1); wn['Background'].inputs[1].default_value = 0.7
COL = sc.collection
NOLINE = bpy.data.collections.new('NOLINE'); COL.children.link(NOLINE)

_mats = {}
def mat(name, color, rough=0.85, emit=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = 1.0 + emit
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    _mats[name] = m; return m

def image_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    img = bpy.data.images.load(path, check_existing=True)
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = img; tx.interpolation = 'Cubic'
    sh = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tx.outputs['Color'], sh.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tx.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(sh.outputs[0], mx.inputs[2])
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], o.inputs[0])
    try: m.surface_render_method = 'DITHERED'
    except AttributeError: m.blend_method = 'HASHED'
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

def img_plane(name, img, w, h, loc, parent=None):
    v = [(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)]
    ob = mesh_obj(name, v, [(0,1,2,3)], image_mat('m_'+name, os.path.join(CHARS, img+'.png')), True,
                  uv={0:(0,0),1:(1,0),2:(1,1),3:(0,1)})
    ob.location = loc; ob.visible_shadow = False
    if parent: ob.parent = parent
    return ob

def empty(name, loc=(0,0,0)):
    e = bpy.data.objects.new(name, None); e.location = loc; link(e, True); return e

def light(name, kind, loc, energy, color, rot=(0,0,0), size=3.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    ob = bpy.data.objects.new(name, ld); ob.location = loc; ob.rotation_euler = rot; link(ob, True); return ob

# ---------------------------------------------------------------- sets (x offset each)
def room(ox, wall_c, floor_c, name):
    box(name+'_floor', (16, 10, 0.1), (ox, 1.5, -0.05), mat(name+'fl', floor_c))
    box(name+'_wall', (16, 0.25, 7), (ox, 3.4, 3.5), mat(name+'wa', wall_c))
    light(name+'_key', 'AREA', (ox, -3.5, 4.5), 900, (1, 0.95, 0.88), rot=(math.radians(60), 0, 0), size=5)
    light(name+'_fill', 'AREA', (ox-3, -2, 3), 300, (0.9, 0.95, 1), rot=(math.radians(70), 0, math.radians(-20)), size=4)

def window(ox, x, z=2.6):
    box(f'win{x}', (1.5, 0.1, 1.9), (ox+x, 3.25, z), mat('winblue', (0.55, 0.8, 1.0), emit=0.55))
    box(f'winf{x}', (1.66, 0.08, 0.1), (ox+x, 3.22, z+0.98), mat('white', (0.96,0.96,0.94)))
    box(f'winf2{x}', (1.66, 0.08, 0.1), (ox+x, 3.22, z-0.98), mat('white', (0.96,0.96,0.94)))
    box(f'winm{x}', (0.07, 0.08, 1.9), (ox+x, 3.22, z), mat('white', (0.96,0.96,0.94)))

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
# dining x=30
room(30, (0.98, 0.85, 0.68), (0.72, 0.52, 0.34), 'din')
window(30, 2.0)
box('table_top', (2.7, 1.15, 0.1), (30, 1.55, 0.82), mat('wood', (0.5, 0.32, 0.18)))
for dx in (-1.2, 1.2):
    box(f'tleg{dx}', (0.12, 0.9, 0.8), (30+dx, 1.55, 0.4), mat('woodd', (0.4, 0.25, 0.14)))
for i, dx in enumerate((-0.8, 0, 0.8)):
    cyl(f'bowl{i}', 0.17, 0.1, (30+dx, 1.45, 0.93), mat(f'bowlc{i}', [(0.95,0.5,0.4),(0.4,0.75,0.95),(0.55,0.85,0.5)][i]))
cyl('lamp_shade', 0.16, 0.42, (30, 1.8, 3.1), mat('lampsh', (1, 0.8, 0.45), emit=0.9), r2=0.42)
cyl('lamp_cord', 0.02, 1.6, (30, 1.8, 4.1), mat('black', (0.1,0.1,0.12)))
box('door', (1.15, 0.12, 2.7), (27.6, 3.22, 1.35), mat('doorc', (0.45, 0.6, 0.85)))
sphere('doorknob', 0.06, (28.05, 3.12, 1.3), mat('gold', (0.95, 0.75, 0.3), emit=0.3))
# street x=60
room(60, (0.62, 0.82, 0.98), (0.55, 0.57, 0.6), 'str')
box('str_wall', (16, 0.25, 7), (60, 3.4, 3.5), mat('sky', (0.62, 0.82, 0.98), emit=0.35))
for i, (dx, w, h, c) in enumerate([(-3.4, 2.6, 3.6, (0.98,0.8,0.6)), (-0.6, 2.8, 4.6, (0.75,0.88,0.98)),
                                   (2.4, 2.6, 3.2, (0.98,0.72,0.72)), (5.0, 2.8, 4.2, (0.82,0.95,0.78))]):
    box(f'house{i}', (w, 0.8, h), (60+dx, 2.9, h/2), mat(f'house{i}', c))
    box(f'hroof{i}', (w+0.4, 1.0, 0.18), (60+dx, 2.9, h+0.25), mat('roof', (0.8, 0.35, 0.3)), rot=(0, 0, 0))
    for wx in (-0.6, 0.6):
        box(f'hwin{i}{wx}', (0.55, 0.06, 0.75), (60+dx+wx, 2.48, h*0.55), mat('winblue', (0.55,0.8,1.0), emit=0.55))
sphere('sun_str', 0.55, (64.6, 3.1, 4.6), mat('sun', (1, 0.8, 0.3), emit=1.2))
for i, dx in enumerate((-2.2, 3.6)):
    cyl(f'trunk{i}', 0.13, 1.5, (60+dx, 2.2, 0.75), mat('trunk', (0.45, 0.3, 0.18)))
    sphere(f'crown{i}', 0.85, (60+dx, 2.2, 2.1), mat('leaf', (0.3, 0.72, 0.35)))
box('road_line', (16, 0.18, 0.02), (60, -0.4, 0.01), mat('white', (0.96,0.96,0.94)))
# classroom x=90
room(90, (0.88, 0.95, 0.85), (0.78, 0.62, 0.45), 'cls')
box('board', (4.4, 0.12, 2.1), (90, 3.24, 2.55), mat('boardc', (0.16, 0.42, 0.34)))
box('board_frame', (4.6, 0.08, 0.12), (90, 3.22, 3.66), mat('wood', (0.5, 0.32, 0.18)))
for i, dx in enumerate((-1.6, -0.5, 0.7, 1.6)):
    box(f'chalk{i}', (0.75, 0.04, 0.09), (90+dx, 3.16, 2.9-0.35*(i % 2)), mat('white', (0.96,0.96,0.94)))
for i, dx in enumerate((-1.7, 1.7)):
    box(f'sdesk{i}', (1.35, 0.65, 0.08), (90+dx, 1.35, 0.78), mat('deskc', (0.95, 0.78, 0.5)))
    box(f'sdeskleg{i}', (1.2, 0.5, 0.72), (90+dx, 1.35, 0.38), mat('wood', (0.5, 0.32, 0.18)))
    box(f'book{i}', (0.42, 0.3, 0.05), (90+dx, 1.3, 0.85), mat(f'bookc{i}', [(0.9,0.4,0.4),(0.4,0.6,0.95)][i]))
window(90, -3.1)
# stall x=120
room(120, (0.62, 0.82, 0.98), (0.6, 0.58, 0.55), 'stl')
box('stl_sky', (16, 0.25, 7), (120, 3.4, 3.5), mat('sky', (0.62, 0.82, 0.98), emit=0.35))
box('stall_counter', (3.0, 0.85, 1.05), (121.6, 2.0, 0.53), mat('wood', (0.55, 0.38, 0.22)))
box('stall_top', (3.2, 1.0, 0.09), (121.6, 2.0, 1.1), mat('woodd', (0.4, 0.25, 0.14)))
# awning cao, khong che mat nguoi ban (mat o z~1.9, mai z=2.75 nghieng ra sau)
box('awning', (3.5, 1.5, 0.09), (121.6, 2.45, 2.85), mat('awningc', (0.95, 0.4, 0.35)), rot=(math.radians(-18), 0, 0))
for i in range(5):
    box(f'awn_stripe{i}', (0.36, 1.52, 0.1), (120.2+i*0.7, 2.45, 2.86), mat('white', (0.96,0.96,0.94)), rot=(math.radians(-18), 0, 0))
for dx in (-1.55, 1.55):
    cyl(f'stpole{dx}', 0.05, 2.8, (121.6+dx, 1.75, 1.4), mat('pole', (0.5, 0.35, 0.2)))
for i in range(6):
    sphere(f'banh{i}', 0.16, (120.6+i*0.42, 1.85, 1.28), mat('banhc', (0.98, 0.78, 0.45)))
    sphere(f'chili{i}', 0.05, (120.6+i*0.42, 1.72, 1.42), mat('chili', (0.9, 0.15, 0.12), emit=0.3))
box('stall_sign', (2.2, 0.08, 0.55), (121.6, 2.6, 3.35), mat('signc', (1, 0.85, 0.35), emit=0.4))

SETS = {'bedroom': 0, 'dining': 30, 'door': 30, 'street': 60, 'schoolyard': 60, 'classroom': 90, 'stall': 120}

# ---------------------------------------------------------------- characters
CH_H = {'mit': 1.55, 'me': 1.78, 'bo': 1.5, 'co': 1.78, 'ban': 1.72}
def make_char(who, imgs):
    root = empty('ROOT_' + who)
    planes = {}
    h = CH_H[who]
    for img in imgs:
        planes[img] = img_plane(who + '_' + img, img, h * 2/3, h, (0, 0, 0), parent=root)
    return root, planes

MIT_IMGS = ['mit_relaxed_grin','mit_waveA_grin','mit_waveB_grin','mit_raise_grin','mit_write_neutral',
            'mit_cover_surprised','mit_hug_happy','mit_relaxed_sad','mit_relaxed_cry','mit_relaxed_surprised',
            'mit_point_smile','mit_hold_sad','mit_relaxed_flat','mit_waveA_smile']
mit, mit_p = make_char('mit', MIT_IMGS)
me, me_p = make_char('me', ['me_relaxed_smile','me_point_smile','me_hold_sad','me_hold_happy','me_hug_happy','me_relaxed_sad','me_waveA_smile'])
bo, bo_p = make_char('bo', ['bo_relaxed_grin','bo_waveA_grin','bo_point_smile','bo_relaxed_surprised'])
co, co_p = make_char('co', ['co_point_smile','co_relaxed_smile','co_relaxed_surprised'])
ban, ban_p = make_char('ban', ['ban_relaxed_smile','ban_waveA_smile','ban_point_grin'])
CHARS_ALL = {'mit': (mit, mit_p), 'me': (me, me_p), 'bo': (bo, bo_p), 'co': (co, co_p), 'ban': (ban, ban_p)}
badges = {n: img_plane(f'badge{n}', f'badge_{n}', 0.92, 0.53, (0, -0.06, 1.72), parent=mit) for n in (20, 16, 7, 3, 0)}
letters = {nm: img_plane(nm, nm, 1.55, 1.1, (0, 0, 0)) for nm in ('thu_mit', 'thu_me', 'bang_khong_noi')}

def key(ob, path, frame, value):
    setattr(ob, path, value); ob.keyframe_insert(path, frame=frame)

def state(who, frame, loc, img=None, scale=1.0):
    root, planes = CHARS_ALL[who]
    key(root, 'location', frame, Vector(loc))
    key(root, 'scale', frame, Vector((scale, scale, scale)))
    for nm, ob in planes.items(): key(ob, 'hide_render', frame, nm != img)

def badge_state(frame, n):
    for k, ob in badges.items(): key(ob, 'hide_render', frame, k != n)

def letter_state(frame, name, loc=None):
    for nm, ob in letters.items():
        key(ob, 'hide_render', frame, nm != name)
        if nm == name and loc: key(ob, 'location', frame, Vector(loc))

# scene table: (set, mit_img, mit_dx, motion, others[(who,img,dx,y)], badge, badge2@frac, letter)
SC = [
 ('street',    'mit_waveA_grin',      -0.7, 'walk', [('bo','bo_waveA_grin',1.35,0.55), ('me','me_waveA_smile',-1.5,0.7)], 20, None, None),
 ('bedroom',   'mit_waveA_grin',      -0.55,'wave', [('me','me_point_smile',1.05,0.35)], 20, None, None),
 ('dining',    'mit_relaxed_sad',     -0.85,'idle', [('me','me_relaxed_sad',0.95,0.5)], 20, None, None),
 ('door',      'mit_waveA_smile',     -0.8, 'wave', [('me','me_relaxed_smile',0.75,0.45)], 20, (16, 0.55), None),
 ('street',    'mit_relaxed_flat',    -0.7, 'walk', [('bo','bo_waveA_grin',1.4,0.6)], 16, None, None),
 ('classroom', 'mit_raise_grin',      -0.75,'idle', [('co','co_point_smile',1.0,0.75)], 16, (7, 0.72), None),
 ('schoolyard','mit_relaxed_surprised',-0.8,'idle', [('bo','bo_point_smile',0.85,0.3)], 7, (3, 0.6), None),
 ('stall',     'mit_relaxed_cry',     -0.95,'jump', [('ban','ban_waveA_smile',1.3,0.85)], 3, None, None),
 ('classroom', 'mit_cover_surprised', -0.7, 'idle', [('co','co_relaxed_smile',1.15,0.8)], 3, None, 'bang'),
 ('classroom', 'mit_relaxed_cry',     -0.7, 'idle', [('co','co_relaxed_surprised',1.15,0.8)], 3, (0, 0.45), 'bang'),
 ('dining',    'mit_hold_sad',        -0.95,'idle', [('me','me_relaxed_smile',1.0,0.55)], 0, None, 'thu_mit'),
 ('dining',    'mit_hug_happy',       -0.95,'idle', [('me','me_hold_happy',0.95,0.5)], 0, None, 'thu_me'),
 ('street',    'mit_waveA_smile',     -0.7, 'walk', [('bo','bo_waveA_grin',1.35,0.55)], 3, None, None),
 ('dining',    'mit_hug_happy',       -0.55,'idle', [('me','me_hug_happy',0.62,0.25)], 3, None, None),
]
scenes = TL['scenes']
assert len(scenes) == len(SC)
for i, (sdef, t0, t1) in enumerate(zip(SC, [s['start'] for s in scenes], [s['end'] for s in scenes])):
    setname, mit_img, mdx, motion, others, badge, badge2, letter = sdef
    ox = SETS[setname]; a, b = F(t0), F(t1); mdx += 0.32
    present = {'mit'} | {o[0] for o in others}
    for who in CHARS_ALL:
        if who not in present:
            state(who, a, (ox + 6, 2.5, 0), img=None)
    # Mit
    y = 0.15
    state('mit', a, (ox + mdx, y, 0), img=mit_img)
    if motion == 'walk':
        steps = max(4, int((t1 - t0) / 0.45))
        for k in range(1, steps + 1):
            f = a + int((b - a) * k / steps)
            x = ox + mdx + 1.15 * k / steps
            z = 0.055 if k % 2 else 0.0
            img = 'mit_waveB_grin' if (mit_img == 'mit_waveA_grin' and k % 2) else mit_img
            state('mit', min(f, b - 1), (x, y, z), img=img)
    elif motion == 'wave':
        steps = max(4, int((t1 - t0) / 0.5))
        for k in range(1, steps + 1):
            f = a + int((b - a) * k / steps)
            img = 'mit_waveB_grin' if k % 2 else mit_img
            state('mit', min(f, b - 1), (ox + mdx, y, 0.03 if k % 2 else 0), img=img)
    elif motion == 'jump':
        steps = max(6, int((t1 - t0) / 0.42))
        for k in range(1, steps + 1):
            f = a + int((b - a) * k / steps)
            state('mit', min(f, b - 1), (ox + mdx, y, 0.17 if k % 2 else 0), img=mit_img)
    else:
        mid = (a + b) // 2
        state('mit', mid, (ox + mdx, y, 0.025), img=mit_img)
        state('mit', b - 1, (ox + mdx, y, 0), img=mit_img)
    badge_state(a, badge)
    if badge2:
        badge_state(a + int((b - a) * badge2[1]), badge2[0])
    for who, img, dx, oy in others:
        state(who, a, (ox + dx, oy, 0), img=img)
        state(who, (a + b) // 2, (ox + dx, oy, 0.025), img=img)
        state(who, b - 1, (ox + dx, oy, 0), img=img)
    if letter == 'bang':
        letter_state(a + int((b - a) * 0.35), 'bang_khong_noi', (ox + 0.55, 0.9, 1.55))
    elif letter:
        letter_state(a + int((b - a) * 0.3), letter, (ox + 0.05, 0.75, 1.95))
    else:
        letter_state(a, None)
    # camera: dolly/pan moi canh
    cd = bpy.data.cameras.new(f'CAM{i}'); cd.lens = 34; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.clip_start = 0.05; cd.clip_end = 200
    cam = bpy.data.objects.new(f'CAM{i}', cd); link(cam, True)
    tgt = empty(f'TGT{i}')
    con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    wide = 4.6 if i in (0, 12) else 3.85
    sway = 0.55 if i % 2 == 0 else -0.55
    key(cam, 'location', a, Vector((ox + sway, -wide, 1.72)))
    key(cam, 'location', b - 1, Vector((ox - sway * 0.6, -wide + 0.7, 1.62)))
    key(tgt, 'location', a, Vector((ox, 0.6, 1.32)))
    key(tgt, 'location', b - 1, Vector((ox + 0.15, 0.6, 1.26)))
    m = sc.timeline_markers.new(f's{i+1:02d}', frame=a); m.camera = cam
    if i == 0: sc.camera = cam

# freestyle outlines
sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'
sc.render.line_thickness = 2.2 if RES >= 1080 else 1.6
vl = sc.view_layers[0]; fs = vl.freestyle_settings; fs.crease_angle = math.radians(140)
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

os.makedirs(OUT, exist_ok=True)
if os.environ.get('STILLS'):
    ms = sorted(sc.timeline_markers, key=lambda m: m.frame)
    ends = [m.frame for m in ms[1:]] + [sc.frame_end + 1]
    for m, e in zip(ms, ends):
        sc.frame_set((m.frame + e) // 2); sc.camera = m.camera
        sc.render.filepath = os.path.join(OUT, f'still_{m.name}.png')
        bpy.ops.render.render(write_still=True)
        print('STILL', m.name)
else:
    sc.render.filepath = os.path.join(OUT, 'f_')
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(animation=True)
print('RENDER DONE', sc.frame_start, sc.frame_end)
