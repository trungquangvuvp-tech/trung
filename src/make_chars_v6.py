"""Nhan vat tach lop ban 6: head/body/armL/armR/legL/legR rieng (PNG trong suot
800x1200, pivot ghi trong parts.json). Bieu cam ghep tu lop mat/may/mieng tren head.
Chay: python3 make_chars_v6.py <thu_muc_ra>"""
import json, math, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Tai dung Pen/face cua v5 bang cach import khong chay phan ve: doc file va exec phan dau
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_chars_v5.py'), encoding='utf-8').read()
head = src.split('POSES =')[0]
g = {}
exec(head, g)
Pen, P, CX, INK, SKIN, OL = g['Pen'], g['P'], g['CX'], g['INK'], g['SKIN'], g['OL']
# face() cua v5 nam sau POSES; trich rieng
face_src = src.split('def face(p, expr):')[1].split('\ndef draw(')[0]
exec('def face(p, expr):' + face_src, g)
face = g['face']

OUT = sys.argv[1] if len(sys.argv) > 1 else 'chars'
os.makedirs(OUT, exist_ok=True)
parts = {}

def save(p, name, pivot):
    im = p.im.resize((800, 1200), Image.LANCZOS)
    bbox = im.getchannel('A').getbbox()
    im.crop(bbox).save(os.path.join(OUT, name + '.png'))
    parts[name] = {'pivot': pivot, 'bbox': list(bbox)}

def leg(name, lx, pants, dress=False):
    p = Pen(); top = 960 if dress else 880
    if dress:
        p.poly([(lx-36, top), (lx+36, top), (lx+34, 1120), (lx-34, 1120)], SKIN)
        p.ellipse((lx-56, 1104, lx+44, 1162), (90, 50, 60, 255))
    else:
        p.poly([(lx-42, top), (lx+42, top), (lx+40, 1125), (lx-40, 1125)], pants)
        p.ellipse((lx-58, 1106, lx+46, 1164), (35, 32, 42, 255))
    save(p, name, [lx, top])

def arm(name, side, shirt):
    p = Pen(); sh = (CX + side*108, 595); hd = (CX + side*128, 875)
    p.line([sh, (CX + side*122, 740), hd], 56, shirt)
    p.circle(hd[0], hd[1], 33, SKIN, ol=10)
    save(p, name, list(sh))

def body(name, shirt, dress=False, apron=None):
    p = Pen()
    if dress:
        p.poly([(CX-120, 540), (CX+120, 540), (CX+185, 985), (CX-185, 985)], shirt)
    else:
        p.poly([(CX-120, 540), (CX+120, 540), (CX+145, 905), (CX-145, 905)], shirt)
    if apron:
        p.poly([(CX-95, 600), (CX+95, 600), (CX+110, 900), (CX-110, 900)], apron)
    save(p, name, [CX, 905])

def head(name, expr, hat=None, hair=(52, 36, 30, 255), bun=False, glasses=False):
    p = Pen()
    p.circle(CX, 300, 205, SKIN)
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
        bang = [(CX+185, 205), (CX+115, 170), (CX+75, 200), (CX+25, 155), (CX-25, 195),
                (CX-85, 160), (CX-125, 200), (CX-185, 205)]
        p.poly(pts + bang, hair)
    face(p, expr)
    if glasses:
        for ex in (CX-78, CX+78):
            p.d.ellipse([P(ex-62, 238), P(ex+62, 362)], outline=INK, width=int(9*2))
        p.line([(CX-16, 290), (CX+16, 290)], 9, INK, ol=0)
    if hat:
        p.d.pieslice([P(CX-215, 20), P(CX+215, 450)], 180, 360, fill=hat, outline=INK, width=int(OL*2))
        p.ellipse((CX-255, 205, CX+255, 272), hat)
        p.circle(CX, 42, 26, hat)
    save(p, name, [CX, 500])

YELLOW = (250, 195, 40, 255); GREEN = (55, 170, 80, 255); NAVY = (45, 60, 110, 255)
PINK = (245, 130, 160, 255); BLUE = (60, 140, 230, 255); PURPLE = (140, 90, 200, 255)
ORANGE = (245, 130, 50, 255); WHITE = (250, 248, 240, 255)

def char(who, shirt, pants, exprs, hat=None, dress=False, bun=False, glasses=False,
         apron=None, hair=(52, 36, 30, 255)):
    leg(f'{who}_legL', CX-52, pants, dress); leg(f'{who}_legR', CX+52, pants, dress)
    arm(f'{who}_armL', -1, shirt); arm(f'{who}_armR', 1, shirt)
    body(f'{who}_body', shirt, dress, apron)
    for e in exprs:
        head(f'{who}_head_{e}', e, hat=hat, bun=bun, glasses=glasses, hair=hair)

char('mit', YELLOW, NAVY, ['grin','smile','happy','sad','cry','surprised','flat','neutral','o'], hat=GREEN)
char('me', PINK, NAVY, ['smile','happy','sad','neutral'], dress=True, bun=True)
char('bo', BLUE, (60, 60, 70, 255), ['grin','smile','surprised','neutral'])
char('co', PURPLE, NAVY, ['smile','surprised','neutral'], dress=True, bun=True, glasses=True, hair=(35, 30, 40, 255))
char('ban', WHITE, (90, 70, 55, 255), ['smile','grin','neutral'], hat=WHITE, apron=ORANGE)

# badge + thu + bang + the Hom sau + bong do mem
from PIL import Image, ImageDraw, ImageFont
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
    f = ImageFont.truetype(FONT, 62); y = 70
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=f)
        d.text(((900-(bb[2]-bb[0]))/2-bb[0], y), ln, font=f, fill=(40, 35, 50, 255)); y += 105
    im.save(os.path.join(OUT, name + '.png'))
letter('thu_mit', ['Con xin lỗi vì', 'tối qua đã cáu', 'với mẹ.', 'Con thương mẹ', 'nhiều lắm.'])
letter('thu_me', ['Mẹ biết.', 'Nhưng lần sau,', 'để dành cho mẹ', 'vài từ nhé.'])
letter('bang_khong_noi', ['KHÔNG', 'ĐƯỢC NÓI!'])
letter('the_hom_sau', ['HÔM SAU'])
# bong mem duoi chan (ellipse mo)
im = Image.new('RGBA', (512, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for i in range(24, 0, -1):
    a = int(90 * (1 - i/24) + 10)
    d.ellipse([256-230*i/24, 80-62*i/24, 256+230*i/24, 80+62*i/24], fill=(30, 25, 40, a))
im.save(os.path.join(OUT, 'shadow.png'))
json.dump(parts, open(os.path.join(OUT, 'parts.json'), 'w'))
print('chars v6 ok', len(os.listdir(OUT)))
