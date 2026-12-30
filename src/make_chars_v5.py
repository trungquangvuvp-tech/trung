"""Ve nhan vat phang 2.5D cho tap 1 ban 5 (phong cach cut-out cua repo
nocmtriosmith-h1/hoat-hinh-2.5d-blender, nhan vat rieng cua kenh).
Chay: python3 make_chars_v5.py <thu_muc_ra>"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else 'chars'
os.makedirs(OUT, exist_ok=True)
W, H, K = 800, 1200, 2
INK = (30, 26, 36, 255); SKIN = (255, 214, 170, 255); OL = 13
CX = 400

def P(x, y): return (x * K, y * K)

class Pen:
    def __init__(self):
        self.im = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def circle(self, x, y, r, fill, ol=OL):
        if ol: self.d.ellipse([P(x-r-ol/2, y-r-ol/2), P(x+r+ol/2, y+r+ol/2)], fill=INK)
        self.d.ellipse([P(x-r+ol/2, y-r+ol/2), P(x+r-ol/2, y+r-ol/2)], fill=fill)
    def ellipse(self, box, fill, ol=OL):
        x0, y0, x1, y1 = box
        if ol: self.d.ellipse([P(x0-ol/2, y0-ol/2), P(x1+ol/2, y1+ol/2)], fill=INK)
        self.d.ellipse([P(x0+ol/2, y0+ol/2), P(x1-ol/2, y1-ol/2)], fill=fill)
    def line(self, pts, w, fill, ol=OL):
        pts = [P(*p) for p in pts]
        for width, col in ([(w + 2*ol, INK)] if ol else []) + [(w, fill)]:
            self.d.line(pts, fill=col, width=int(width*K), joint='curve')
            for p in pts:
                r = width*K/2; self.d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=col)
    def poly(self, pts, fill, ol=OL):
        pts = [P(*p) for p in pts]
        if ol: self.d.polygon(pts, fill=INK, outline=INK, width=int(ol*2*K))
        self.d.polygon(pts, fill=fill)
    def save(self, name):
        self.im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))

POSES = {
    'relaxed': (((285, 740), (290, 880)), ((515, 740), (510, 880))),
    'waveA':   (((285, 740), (290, 880)), ((610, 560), (660, 400))),
    'waveB':   (((285, 740), (290, 880)), ((620, 580), (725, 445))),
    'raise':   (((285, 740), (290, 880)), ((600, 540), (640, 350))),
    'point':   (((285, 740), (290, 880)), ((600, 640), (725, 620))),
    'write':   (((300, 760), (360, 850)), ((520, 740), (470, 830))),
    'hug':     (((210, 660), (130, 760)), ((590, 660), (670, 760))),
    'cover':   (((300, 700), (360, 480)), ((500, 700), (445, 480))),
    'hold':    (((300, 760), (365, 820)), ((500, 760), (440, 820))),
}

def face(p, expr):
    # eyes
    for ex in (CX-78, CX+78):
        if expr in ('cry', 'sad'):
            p.line([(ex-34, 300), (ex+34, 312)], 11, INK, ol=0)
        elif expr == 'happy':
            p.d.arc([P(ex-40, 272), P(ex+40, 330)], 200, 340, fill=INK, width=int(11*K))
        else:
            r = 52 if expr == 'surprised' else 48
            p.circle(ex, 300, r, (255, 255, 255, 255), ol=10)
            pr = 13 if expr == 'surprised' else 20
            p.d.ellipse([P(ex-pr, 300-pr), P(ex+pr, 300+pr)], fill=INK)
            p.d.ellipse([P(ex-pr*0.4-5, 292), P(ex-pr*0.4+5, 302)], fill=(255, 255, 255, 255))
    # brows
    for side in (-1, 1):
        bx = CX + side*78
        if expr == 'surprised': a, b = (bx-34, 208), (bx+34, 202)
        elif expr in ('sad', 'cry'): a, b = (bx-34*side, 216), (bx+34*side, 234)
        elif expr == 'angry': a, b = (bx-34*side, 236), (bx+34*side, 214)
        else: a, b = (bx-34, 224), (bx+34, 224)
        p.line([a, b], 10, INK, ol=0)
    # cheeks
    for cx_ in (CX-140, CX+140):
        p.ellipse((cx_-34, 368, cx_+34, 408), (255, 160, 150, 160), ol=0)
    y = 415
    if expr in ('smile', 'happy'):
        p.d.arc([P(CX-46, y-42), P(CX+46, y+26)], 15, 165, fill=INK, width=int(11*K))
    elif expr == 'grin':
        p.d.chord([P(CX-54, y-38), P(CX+54, y+42)], 0, 180, fill=INK)
        p.d.chord([P(CX-40, y-6), P(CX+40, y+28)], 0, 180, fill=(225, 95, 95, 255))
    elif expr in ('surprised', 'o'):
        p.ellipse((CX-22, y-20, CX+22, y+30), (130, 45, 45, 255), ol=9)
    elif expr in ('sad', 'cry'):
        p.d.arc([P(CX-40, y-6), P(CX+40, y+52)], 200, 340, fill=INK, width=int(11*K))
        if expr == 'cry':
            for tx in (CX-78, CX+78):
                p.ellipse((tx-13, 330, tx+13, 392), (110, 190, 255, 230), ol=0)
    elif expr == 'flat':
        p.line([(CX-22, y+4), (CX+22, y+4)], 10, INK, ol=0)
    else:
        p.line([(CX-28, y), (CX+28, y)], 10, INK, ol=0)

def draw(name, shirt, pants, pose='relaxed', expr='smile', hat=None, hair=(52, 36, 30, 255),
         dress=False, bun=False, glasses=False, apron=None, scale_h=1.0):
    p = Pen()
    # legs
    if dress:
        p.poly([(CX-120, 560), (CX+120, 560), (CX+185, 980), (CX-185, 980)], shirt)
        for lx in (CX-52, CX+52):
            p.poly([(lx-36, 960), (lx+36, 960), (lx+34, 1120), (lx-34, 1120)], SKIN)
            p.ellipse((lx-56, 1104, lx+44, 1162), (90, 50, 60, 255))
    else:
        for lx in (CX-52, CX+52):
            p.poly([(lx-42, 880), (lx+42, 880), (lx+40, 1125), (lx-40, 1125)], pants)
            p.ellipse((lx-58, 1106, lx+46, 1164), (35, 32, 42, 255))
        p.poly([(CX-120, 540), (CX+120, 540), (CX+145, 905), (CX-145, 905)], shirt)
    if apron:
        p.poly([(CX-95, 600), (CX+95, 600), (CX+110, 900), (CX-110, 900)], apron)
    # arms
    (le, lh), (re, rh) = POSES[pose]
    for sh, el, hd in (((CX-108, 595), le, lh), ((CX+108, 595), re, rh)):
        p.line([sh, el, hd], 56, shirt)
        p.circle(hd[0], hd[1], 33, SKIN, ol=10)
    # head
    p.circle(CX, 300, 205, SKIN)
    # hair sides
    if bun:
        p.circle(CX, 92, 62, hair)
        p.d.pieslice([P(CX-205, 55), P(CX+205, 465)], 180, 360, fill=hair)
        p.ellipse((CX-205, 250, CX-150, 520), hair, ol=0)
        p.ellipse((CX+150, 250, CX+205, 520), hair, ol=0)
    elif not hat:
        pts = []
        for i in range(25):
            a = math.pi * (1.04 + 0.92 * i / 24); r = 214 + (16 if i % 3 == 0 else 0)
            pts.append((CX + math.cos(a)*r, 300 + math.sin(a)*r))
        bang = [(CX+185, 205), (CX+115, 170), (CX+75, 200), (CX+25, 155), (CX-25, 195), (CX-85, 160), (CX-125, 200), (CX-185, 205)]
        p.poly(pts + bang, hair)
    face(p, expr)
    if glasses:
        for ex in (CX-78, CX+78):
            p.d.ellipse([P(ex-62, 238), P(ex+62, 362)], outline=INK, width=int(9*K))
        p.line([(CX-16, 290), (CX+16, 290)], 9, INK, ol=0)
    if hat:
        # cap: dome + brim
        p.d.pieslice([P(CX-215, 20), P(CX+215, 450)], 180, 360, fill=hat, outline=INK, width=int(OL*K))
        p.ellipse((CX-255, 205, CX+255, 272), hat)
        p.circle(CX, 42, 26, hat)
    p.save(name)

YELLOW = (250, 195, 40, 255); GREEN = (55, 170, 80, 255); NAVY = (45, 60, 110, 255)
PINK = (245, 130, 160, 255); BLUE = (60, 140, 230, 255); PURPLE = (140, 90, 200, 255)
ORANGE = (245, 130, 50, 255); WHITE = (250, 248, 240, 255)

# Mit: ao vang mu xanh
for pose, expr in [('relaxed','grin'), ('waveA','grin'), ('waveB','grin'), ('raise','grin'),
                   ('write','neutral'), ('cover','surprised'), ('hug','happy'), ('relaxed','sad'),
                   ('relaxed','cry'), ('relaxed','surprised'), ('point','smile'), ('hold','sad'),
                   ('relaxed','flat'), ('waveA','smile')]:
    draw(f'mit_{pose}_{expr}', YELLOW, NAVY, pose, expr, hat=GREEN)
# Me: vay hong, bui toc
for pose, expr in [('relaxed','smile'), ('point','smile'), ('hold','sad'), ('hold','happy'),
                   ('hug','happy'), ('relaxed','sad'), ('waveA','smile')]:
    draw(f'me_{pose}_{expr}', PINK, NAVY, pose, expr, dress=True, bun=True)
# Bo: ao xanh duong
for pose, expr in [('relaxed','grin'), ('waveA','grin'), ('point','smile'), ('relaxed','surprised')]:
    draw(f'bo_{pose}_{expr}', BLUE, (60, 60, 70, 255), pose, expr)
# Co giao: ao tim, kinh, bui toc
for pose, expr in [('point','smile'), ('relaxed','smile'), ('relaxed','surprised')]:
    draw(f'co_{pose}_{expr}', PURPLE, NAVY, pose, expr, dress=True, bun=True, glasses=True,
         hair=(35, 30, 40, 255))
# Nguoi ban banh: ao trang, tap de cam, mu trang
for pose, expr in [('relaxed','smile'), ('waveA','smile'), ('point','grin')]:
    draw(f'ban_{pose}_{expr}', WHITE, (90, 70, 55, 255), pose, expr, hat=WHITE, apron=ORANGE)

# --- badge so dem + thu co chu + bang "Khong duoc noi" ---
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def badge(n, color):
    im = Image.new('RGBA', (520, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 510, 290], radius=70, fill=color, outline=INK, width=14)
    f1 = ImageFont.truetype(FONT, 150); f2 = ImageFont.truetype(FONT, 54)
    t = str(n); bb = d.textbbox((0, 0), t, font=f1)
    d.text(((520-(bb[2]-bb[0]))/2-bb[0], 18), t, font=f1, fill=(255, 255, 255, 255))
    t2 = 'từ còn lại'; bb = d.textbbox((0, 0), t2, font=f2)
    d.text(((520-(bb[2]-bb[0]))/2-bb[0], 205), t2, font=f2, fill=(255, 255, 255, 255))
    im.save(os.path.join(OUT, f'badge_{n}.png'))
badge(20, (55, 170, 80, 255)); badge(16, (90, 180, 70, 255)); badge(7, (245, 170, 40, 255))
badge(3, (245, 120, 40, 255)); badge(0, (220, 55, 55, 255))

def letter(name, lines):
    im = Image.new('RGBA', (900, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, 892, 632], radius=24, fill=(255, 252, 240, 255), outline=INK, width=10)
    f = ImageFont.truetype(FONT, 62)
    y = 70
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f)
        d.text(((900-(bb[2]-bb[0]))/2-bb[0], y), ln, font=f, fill=(40, 35, 50, 255)); y += 105
    im.save(os.path.join(OUT, name + '.png'))
letter('thu_mit', ['Con xin lỗi vì', 'tối qua đã cáu', 'với mẹ.', 'Con thương mẹ', 'nhiều lắm.'])
letter('thu_me', ['Mẹ biết.', 'Nhưng lần sau,', 'để dành cho mẹ', 'vài từ nhé.'])
letter('bang_khong_noi', ['KHÔNG', 'ĐƯỢC NÓI!'])
print('chars ok', len(os.listdir(OUT)))
