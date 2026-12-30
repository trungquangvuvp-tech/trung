"""Vẽ nhân vật phẳng tách lớp bằng Pillow cho kênh của Vũ Quang Trung.

Mỗi nhân vật gồm các lớp PNG trong suốt riêng: đầu, mắt, mày, miệng,
thân, tay trái/phải, chân trái/phải. Biểu cảm ghép từ lớp mắt/mày/miệng.
Kèm manifest.json ghi điểm neo (pivot) của từng lớp để Blender xoay đúng khớp.
Code tự viết cho kênh, giấy phép MIT (xem LICENSE).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 4  # vẽ lớn gấp 4 rồi thu nhỏ cho nét mịn
INK = (38, 32, 40, 255)


def _canvas(w: int, h: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def _save(img: Image.Image, path: Path) -> None:
    img.resize((img.width // S, img.height // S), Image.LANCZOS).save(path)


def _capsule(d: ImageDraw.ImageDraw, box, fill, width: int = 6) -> None:
    d.rounded_rectangle([c * S for c in box], radius=(box[2] - box[0]) * S // 2,
                        fill=fill, outline=INK, width=width * S)


def draw_head(skin, hair, hat=None) -> Image.Image:
    img, d = _canvas(220, 220)
    d.ellipse([20 * S, 30 * S, 200 * S, 210 * S], fill=skin, outline=INK, width=6 * S)
    # tóc mái
    d.pieslice([20 * S, 18 * S, 200 * S, 150 * S], 180, 360, fill=hair)
    d.rectangle([20 * S, 78 * S, 200 * S, 92 * S], fill=hair)
    if hat:
        d.pieslice([8 * S, 2 * S, 212 * S, 120 * S], 180, 360, fill=hat, outline=INK, width=6 * S)
        d.rounded_rectangle([2 * S, 56 * S, 218 * S, 80 * S], radius=12 * S,
                            fill=hat, outline=INK, width=6 * S)
    # má hồng
    for x in (48, 150):
        d.ellipse([x * S, 138 * S, (x + 26) * S, 158 * S], fill=(255, 170, 165, 160))
    return img


def draw_eyes(kind: str) -> Image.Image:
    img, d = _canvas(220, 220)
    for cx in (78, 142):
        if kind == "happy":      # mắt cười cong
            d.arc([(cx - 16) * S, 104 * S, (cx + 16) * S, 136 * S], 200, 340,
                  fill=INK, width=7 * S)
        elif kind == "closed":
            d.line([(cx - 15) * S, 122 * S, (cx + 15) * S, 122 * S], fill=INK, width=7 * S)
        elif kind == "wide":     # ngạc nhiên
            d.ellipse([(cx - 14) * S, 104 * S, (cx + 14) * S, 140 * S],
                      fill=(255, 255, 255, 255), outline=INK, width=5 * S)
            d.ellipse([(cx - 5) * S, 116 * S, (cx + 5) * S, 130 * S], fill=INK)
        else:                    # normal
            d.ellipse([(cx - 9) * S, 106 * S, (cx + 9) * S, 134 * S], fill=INK)
            d.ellipse([(cx - 3) * S, 110 * S, (cx + 4) * S, 119 * S], fill=(255, 255, 255, 255))
    return img


def draw_brows(kind: str) -> Image.Image:
    img, d = _canvas(220, 220)
    tilt = {"sad": 10, "angry": -10}.get(kind, 0)
    for cx, sgn in ((78, 1), (142, -1)):
        y = 96
        d.line([(cx - 18) * S, (y + tilt * sgn) * S, (cx + 18) * S, (y - tilt * sgn) * S],
               fill=INK, width=7 * S)
    return img


def draw_mouth(kind: str) -> Image.Image:
    img, d = _canvas(220, 220)
    if kind == "smile":
        d.arc([82 * S, 128 * S, 138 * S, 172 * S], 15, 165, fill=INK, width=7 * S)
    elif kind == "grin":
        d.pieslice([80 * S, 130 * S, 140 * S, 180 * S], 0, 180,
                   fill=(140, 60, 60, 255), outline=INK, width=5 * S)
    elif kind == "o":
        d.ellipse([98 * S, 142 * S, 122 * S, 170 * S], fill=(140, 60, 60, 255),
                   outline=INK, width=5 * S)
    elif kind == "sad":
        d.arc([86 * S, 150 * S, 134 * S, 186 * S], 195, 345, fill=INK, width=7 * S)
    elif kind == "dots":         # hết từ: dấu ba chấm
        for x in (92, 110, 128):
            d.ellipse([(x - 5) * S, 150 * S, (x + 5) * S, 160 * S], fill=INK)
    else:                        # flat
        d.line([92 * S, 156 * S, 128 * S, 156 * S], fill=INK, width=7 * S)
    return img


def draw_body(shirt, collar=(255, 255, 255, 255)) -> Image.Image:
    img, d = _canvas(200, 210)
    d.rounded_rectangle([30 * S, 10 * S, 170 * S, 200 * S], radius=34 * S,
                        fill=shirt, outline=INK, width=6 * S)
    d.pieslice([70 * S, -30 * S, 130 * S, 40 * S], 0, 180, fill=collar, outline=INK, width=5 * S)
    return img


def draw_arm(skin, sleeve) -> Image.Image:
    """Tay vẽ dọc xuống, điểm neo vai ở mép trên giữa."""
    img, d = _canvas(70, 190)
    _capsule(d, (14, 6, 56, 150), skin)
    d.rounded_rectangle([8 * S, 2 * S, 62 * S, 66 * S], radius=24 * S,
                        fill=sleeve, outline=INK, width=6 * S)
    d.ellipse([12 * S, 140 * S, 58 * S, 186 * S], fill=skin, outline=INK, width=6 * S)
    return img


def draw_leg(pants, shoe) -> Image.Image:
    """Chân vẽ dọc xuống, điểm neo hông ở mép trên giữa."""
    img, d = _canvas(76, 190)
    _capsule(d, (16, 4, 60, 150), pants)
    d.rounded_rectangle([8 * S, 142 * S, 72 * S, 182 * S], radius=18 * S,
                        fill=shoe, outline=INK, width=6 * S)
    return img


EXPRESSIONS = {
    "neutral": ("normal", "flat", "flat"),
    "smile": ("normal", "flat", "smile"),
    "happy": ("happy", "flat", "grin"),
    "surprised": ("wide", "flat", "o"),
    "sad": ("normal", "sad", "sad"),
    "cry": ("closed", "sad", "sad"),
    "silent": ("normal", "sad", "dots"),
}

# pivot: (x, y) theo tỉ lệ 0..1 tính từ góc trái-trên của ảnh lớp
PIVOTS = {
    "head": (0.5, 0.92), "eyes": (0.5, 0.92), "brows": (0.5, 0.92),
    "mouth": (0.5, 0.92), "body": (0.5, 0.96),  # gốc thân ở hông, thân vươn lên
    "arm": (0.5, 0.05), "leg": (0.5, 0.04),
}


def make_character(out: Path, name: str, skin, hair, shirt, pants,
                   hat=None, shoe=(240, 240, 240, 255)) -> Path:
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    layers = {"head": draw_head(skin, hair, hat), "body": draw_body(shirt),
              "arm": draw_arm(skin, shirt), "leg": draw_leg(pants, shoe)}
    for kind in ("normal", "happy", "wide", "closed"):
        layers[f"eyes_{kind}"] = draw_eyes(kind)
    for kind in ("flat", "sad", "angry"):
        layers[f"brows_{kind}"] = draw_brows(kind)
    for kind in ("flat", "smile", "grin", "o", "sad", "dots"):
        layers[f"mouth_{kind}"] = draw_mouth(kind)
    for key, img in layers.items():
        _save(img, folder / f"{key}.png")
    manifest = {"name": name, "pivots": PIVOTS, "expressions": EXPRESSIONS,
                "sizes": {k: [v.width // S, v.height // S] for k, v in layers.items()}}
    (folder / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return folder


def make_badge(out: Path, value: int, color) -> Path:
    """Badge đếm từ: viên bo góc, viền đen, số lớn ở giữa."""
    img, d = _canvas(200, 130)
    d.rounded_rectangle([8 * S, 8 * S, 192 * S, 122 * S], radius=44 * S,
                        fill=color, outline=INK, width=8 * S)
    font = None
    for cand in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "C:/Windows/Fonts/arialbd.ttf"):
        if Path(cand).exists():
            font = ImageFont.truetype(cand, 72 * S)
            break
    d.text((100 * S, 66 * S), str(value), font=font, fill=(255, 255, 255, 255),
           stroke_width=3 * S, stroke_fill=INK, anchor="mm")
    path = out / f"badge_{value}.png"
    _save(img, path)
    return path


BADGE_COLORS = {20: (76, 175, 80, 255), 16: (76, 175, 80, 255),
                7: (245, 197, 66, 255), 3: (245, 140, 50, 255), 0: (226, 65, 55, 255)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Tạo nhân vật tách lớp + badge cho kênh")
    ap.add_argument("--project-dir", type=Path, required=True,
                    help="Thư mục dự án (trên PC truyền ổ E, ví dụ E:/KenhStory)")
    args = ap.parse_args()
    chars = args.project_dir / "assets" / "characters"
    skin = (255, 214, 178, 255)
    make_character(chars, "mit", skin, (60, 45, 35, 255), (250, 197, 66, 255),
                   (70, 110, 190, 255), hat=(76, 175, 80, 255))
    make_character(chars, "me", skin, (40, 35, 40, 255), (244, 160, 180, 255),
                   (120, 90, 160, 255))
    make_character(chars, "bo", (240, 195, 155, 255), (45, 40, 38, 255),
                   (90, 150, 235, 255), (80, 90, 110, 255))
    make_character(chars, "co", skin, (70, 45, 30, 255), (155, 110, 210, 255),
                   (90, 70, 140, 255))
    make_character(chars, "ban", (240, 195, 155, 255), (50, 40, 35, 255),
                   (245, 140, 60, 255), (110, 85, 60, 255),
                   hat=(235, 90, 80, 255))
    badge_dir = args.project_dir / "assets" / "badges"
    badge_dir.mkdir(parents=True, exist_ok=True)
    for value, color in BADGE_COLORS.items():
        make_badge(badge_dir, value, color)
    print(f"Đã tạo nhân vật + badge tại {args.project_dir / 'assets'}")


if __name__ == "__main__":
    main()
