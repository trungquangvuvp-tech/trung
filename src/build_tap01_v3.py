#!/usr/bin/env python3
"""build_tap01_v3.py - Dung video tap 1 (ban 3): luat 20 tu.
Ban 3 theo yeu cau cua Ha: giong doc nhanh hon 1,15x (atempo), loi ke dai hon,
hinh anh chuyen dong ro hon: zoom/pan manh, xfade giua canh, rung nhe o canh
cay/ doc thanh tieng, so dem pop khi doi so.
Nguon: phat trien tu build_tap01_v2.py do Claude viet.
Chay: python build_tap01_v3.py --export-text
      python build_tap01_v3.py --dry-run --project-dir <thu muc>
      python build_tap01_v3.py --project-dir <thu muc>
"""
import argparse, json, math, re, shutil, subprocess, sys, tempfile
from dataclasses import dataclass
from pathlib import Path

W, H, FPS, GAP, MUSIC_VOL = 1080, 1920, 30, 0.25, 0.10
SPEED, XFADE = 1.15, 0.4
HOOK = r"MỖI NGÀY CHỈ ĐƯỢC NÓI\N{\c&H00FFFF&}20 TỪ!"

@dataclass
class Scene:
    name: str
    image: str
    text: str
    count: int
    fallback: float
    pause_after: float = 0.0
    motion: str = "zoom_in"

RAW = [
    ("Luật", "Ở thị trấn này, mỗi người chỉ được nói hai mươi từ mỗi ngày. "
     "Trên đầu ai cũng có một con số đếm ngược, Nói hết hai mươi từ, miệng vẫn mở được, "
     "nhưng chỉ phát ra tiếng im lặng. Chữ viết thì không tính, nhưng Mít ghét viết.", 20, 14, 0, "zoom_in"),
    ("Mít", "Mít là người nói nhiều nhất thị trấn. Sáng nào cậu cũng tiêu sạch từ trước bữa sáng, để kể giấc mơ, "
     "chào con mèo hàng xóm, và cãi nhau với cái chuông báo thức.", 20, 14, 0, "pan_right"),
    ("Khúc mắc", "Nhưng từ tối qua, mẹ ít nhìn Mít hơn. Hôm qua cậu đã cáu gắt với mẹ. Sáng nay, cậu quyết định phải nói với mẹ một điều rất quan trọng.", 20, 15, 0, "zoom_out"),
    ("Lời hẹn", "Trước khi đi học, cậu đứng ở cửa, hít một hơi thật sâu, rồi dặn mẹ: “Tối nay chờ con!” "
     "Chỉ bốn từ thôi, nhưng Mít tin chắc tối nay mình sẽ nói được điều quan trọng nhất.", 16, 10, 0, "zoom_in"),
    ("Cô giáo", "Đến lớp, cô giáo bất ngờ hỏi bài. Cậu bật dậy đáp: “Thưa cô, con nghĩ đáp án là số bảy.” Trên đầu cậu chỉ còn bảy.", 7, 15, 0, "pan_left"),
    ("Bơ và bánh", "Giờ ra chơi, Bơ chạy tới hỏi mượn cục tẩy. “Tẩy đây, cầm đi.” Lại bốn từ nữa ra đi. "
     "Rồi người bán bánh hỏi ăn cay không. Còn đúng ba từ, Mít không dám mở miệng, chỉ gật đầu. "
     "Bánh cay đến mức nước mắt chảy ròng ròng, cậu muốn hét lên thật to, nhưng hét cũng tính là một từ!", 3, 18, 0, "shake"),
    ("Viết lên tay", "Chiều đó, cả lớp tranh nhau kể chuyện cuối tuần, riêng Mít ngồi im, cố giữ ba từ cuối cùng cho mẹ. Để chắc chắn, cậu lấy bút viết lên tay một lời nhắc thật to.", 3, 14, 0.5, "zoom_in"),
    ("Đọc thành tiếng", "Nhưng vừa viết xong, theo thói quen, cậu đọc thành tiếng: “Không được nói!” "
     "Ba từ cuối cùng biến mất. Mít chết lặng.", 0, 12, 0, "shake"),
    ("Số không", "Tối về, mẹ đã ngồi chờ sẵn bên mâm cơm,Mẹ mỉm cười hỏi: “Rồi, con định nói gì?” "
     "Mít mở miệng. Số không.Cậu chạy vào phòng, lấy giấy bút, cậu viết thật chậm: “Con xin lỗi vì tối qua đã cáu với mẹ. Con thương mẹ nhiều lắm.”", 0, 24, 0.5, "zoom_out"),
    ("Mẹ đọc thư", "Mẹ cầm tờ giấy, đọc đi đọc lại. Mắt mẹ đỏ hoe, nhưng mẹ không khóc. "
     "Rồi mẹ lấy một tờ giấy khác, viết đáp lại cho Mít: “Mẹ biết. Nhưng lần sau, để dành cho mẹ vài từ nhé.”", 0, 14, 0, "pan_right"),
    ("Mẹ viết đáp", "", 0, 0, 0, "zoom_in"),
    ("Từ hôm đó", "Từ hôm đó, Mít vẫn nói rất nhiều, Nhưng tối nào về đến nhà, trên đầu cậu cũng còn đúng số ba,", 3, 15, 0, "pan_left"),
    ("Kết", "Và ba từ ấy, tối nào Mít cũng dành cho mẹ: “Con thương mẹ.” Còn bạn, nếu mỗi ngày chỉ có hai mươi từ, "
     "bạn sẽ để dành ba từ cuối cùng cho ai?", 3, 12, 0, "zoom_in"),
]
scenes = [Scene(n, f"clips/scene-{i:02d}.png", t, c, f, p, m)
          for i, (n, t, c, f, p, m) in enumerate(RAW, 1)]

SPOKEN = ["Tối nay chờ con!", "Thưa cô, con nghĩ đáp án là số bảy.", "Tẩy đây, cầm đi.", "Không được nói"]
KEYWORDS = ["Tối nay chờ con", "Không được nói", "Con thương mẹ", "hai mươi từ", "20 từ",
            "số đếm ngược", "Chữ viết", "Số không", "số ba", "ba từ", "số bảy", "số không"]

def count_words(text):
    return sum(1 for token in text.split() if re.search(r"\w", token))

def validate():
    costs, remain = [count_words(s) for s in SPOKEN], [20]
    for cost in costs:
        remain.append(remain[-1] - cost)
    assert costs == [4, 9, 4, 3] and sum(costs) == 20, f"So tu tung luot sai: {costs}"
    assert remain == [20, 16, 7, 3, 0], f"Day dem sai: {remain}"
    assert [s.count for s in scenes] == [20, 20, 20, 16, 7, 3, 3, 0, 0, 0, 0, 3, 3]
    assert len(scenes) == 13 and sum(bool(s.text) for s in scenes) == 12
    story = " ".join(s.text for s in scenes)
    assert all(line.rstrip(".!") in story for line in SPOKEN)
    assert count_words("Con thương mẹ.") == 3
    return remain

def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"Loi khi chay {cmd[0]}:\n{r.stderr[-2000:]}")
    return r.stdout

def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)])
    return float(json.loads(out)["format"]["duration"])

def timeline(root):
    """Tra ve frames tung canh, danh sach (file, start, dur_da_tang_toc, text), tong giay sau xfade."""
    frames, narrs, i = [], [], 0
    starts = []
    clock = 0.0
    while i < len(scenes):
        j = i + 1
        while j < len(scenes) and not scenes[j].text:
            j += 1
        group = scenes[i:j]
        path = root / f"audio/v3/narr-{len(narrs) + 1:02d}.mp3"
        real = path.is_file() and shutil.which("ffprobe")
        raw = probe(path) if real else sum(s.fallback for s in group) * SPEED
        audio = raw / SPEED
        narrs.append((path, clock, audio, group[0].text))
        for k, s in enumerate(group):
            extra = GAP if k == len(group) - 1 else 0
            dur = audio / len(group) + extra + s.pause_after
            n = max(1, math.ceil(dur * FPS))
            frames.append(n)
            starts.append(clock)
            clock += n / FPS - (XFADE if i + k < len(scenes) - 1 else 0)
        i = j
    total = sum(frames) / FPS - XFADE * (len(scenes) - 1)
    return frames, narrs, starts, total

def stamp(sec):
    cs = round(sec * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"

def chunks(text):
    for sentence in re.findall(r"[^.!?:]+[.!?:]*[”\"]?", text):
        words = sentence.split()
        if not words:
            continue
        size = math.ceil(len(words) / math.ceil(len(words) / 7))
        for k in range(0, len(words), size):
            yield " ".join(words[k:k + size])

def highlight(line):
    pattern = "|".join(map(re.escape, KEYWORDS))
    return re.sub(pattern, lambda m: r"{\c&H00FFFF&}" + m[0] + r"{\r}", line, flags=re.I)

def make_ass(path, frames, narrs, starts):
    out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
           "[V4+ Styles]", "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,"
           "BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding"]
    for name, size, align, margin in [("Hook", 76, 8, 130), ("Count", 190, 8, 370), ("Sub", 68, 2, 430)]:
        out.append(f"Style: {name},Arial,{size},&H00FFFFFF,&H00000000,&H80000000,-1,1,6,2,{align},90,90,{margin},1")
    out += ["", "[Events]", "Format: Layer,Start,End,Style,Text"]
    def add(a, b, style, text):
        out.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},{style},{text}")
    add(0, 3.0, "Hook", HOOK)
    for idx, (s, n, st) in enumerate(zip(scenes, frames, starts)):
        end = st + n / FPS
        pop = r"{\fscx60\fscy60\t(0,180,\fscx115\fscy115)\t(180,320,\fscx100\fscy100)}"
        add(st, end, "Count", pop + str(s.count))
    for _, start, audio, text in narrs:
        parts = list(chunks(text))
        total, t = sum(map(count_words, parts)), start
        for part in parts:
            end = t + audio * count_words(part) / total
            add(t, end, "Sub", highlight(part))
            t = end
    path.write_text("\n".join(out) + "\n", encoding="utf-8-sig")

def scene_filter(s, n):
    # zoom/pan ro hon ban 2: bien do 16-18%
    if s.motion == "zoom_in":
        z, x, y = f"1+0.18*on/{n}", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    elif s.motion == "zoom_out":
        z, x, y = f"1.18-0.18*on/{n}", "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    elif s.motion == "pan_right":
        z, x, y = "1.16", f"(iw-iw/zoom)*on/{n}", "(ih-ih/zoom)/2"
    elif s.motion == "pan_left":
        z, x, y = "1.16", f"(iw-iw/zoom)*(1-on/{n})", "(ih-ih/zoom)/2"
    else:  # shake: zoom + rung ngang/doc nhe
        z = f"1.10+0.06*on/{n}"
        x = "(iw-iw/zoom)/2+sin(on*0.9)*14"
        y = "(ih-ih/zoom)/2+cos(on*1.1)*10"
    return (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
            f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p")

def render(root, frames, narrs, starts, total, output):
    music = root / "audio/music.mp3"
    needed = [root / s.image for s in scenes] + [n[0] for n in narrs] + [music]
    missing = [str(p.relative_to(root)) for p in needed if not p.is_file()]
    if missing:
        sys.exit("Thieu file:\n  " + "\n  ".join(missing))
    output.parent.mkdir(parents=True, exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, (s, n) in enumerate(zip(scenes, frames), 1):
            print(f"Dung canh {i:02d}/13: {s.name} ({s.motion})", flush=True)
            run(["ffmpeg", "-y", "-i", str(root / s.image), "-vf", scene_filter(s, n),
                 "-frames:v", str(n), *enc, str(tmp / f"s{i:02d}.mp4")])
        make_ass(tmp / "subs.ass", frames, narrs, starts)
        cmd = ["ffmpeg", "-y"]
        for i in range(1, 14):
            cmd += ["-i", f"s{i:02d}.mp4"]
        filters = []
        # xfade chain
        offset, prev = 0.0, "0:v"
        for i in range(1, 13):
            offset += frames[i - 1] / FPS - XFADE
            label = f"x{i}"
            filters.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[{label}]")
            prev = label
        filters.append(f"[{prev}]ass=subs.ass[v]")
        labels = ""
        for i, (path, start, _, _) in enumerate(narrs, 1):
            cmd += ["-i", str(path)]
            idx = 12 + i
            filters.append(f"[{idx}:a]aresample=48000,atempo={SPEED},adelay={round(start * 1000)}:all=1[a{i}]")
            labels += f"[a{i}]"
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        filters.append(f"[25:a]aresample=48000,volume={MUSIC_VOL}[bg]")
        filters.append(f"{labels}[bg]amix=inputs={len(narrs) + 1}:duration=longest:normalize=0,"
                       f"alimiter=limit=0.95,atrim=0:{total:.3f}[a]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]", *enc, "-r", str(FPS),
                "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(output)]
        print("Ghep canh xfade, tang toc giong 1.15x, tron am thanh, gan phu de...", flush=True)
        run(cmd, cwd=tmp)

def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Dung tap 1 ban 3")
    ap.add_argument("--project-dir", type=Path, default=Path.cwd())
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--export-text", action="store_true", help="in 12 doan loi ke dang JSON")
    args = ap.parse_args()
    if args.export_text:
        texts = [s.text for s in scenes if s.text]
        print(json.dumps(texts, ensure_ascii=False, indent=1))
        print(f"# Tong so chu: {sum(count_words(t) for t in texts)}", file=sys.stderr)
        return
    root = args.project_dir.resolve()
    try:
        remain = validate()
    except AssertionError as e:
        sys.exit(f"KIEM TRA THAT BAI: {e}")
    if not args.dry_run and not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("Khong tim thay ffmpeg/ffprobe.")
    frames, narrs, starts, total = timeline(root)
    output = root / "output/tap-01-v3.mp4"
    if args.dry_run:
        for i, (s, n) in enumerate(zip(scenes, frames), 1):
            state = "co" if (root / s.image).is_file() else "THIEU"
            print(f"{i:02d} {s.name:<16} so={s.count:<2} {n / FPS:5.1f}s {s.motion:<10} anh={state}")
        for path, *_ in narrs + [(root / "audio/music.mp3",)]:
            print(f"{path.name}: {'co' if path.is_file() else 'THIEU'}")
    else:
        render(root, frames, narrs, starts, total, output)
    texts = [s.text for s in scenes if s.text]
    print(f"\nTong thoi luong uoc tinh: {total:.1f}s ({int(total // 60)}:{int(total % 60):02d})")
    print(f"Tong so chu loi ke: {sum(count_words(t) for t in texts)}")
    print("Day so dem:", " -> ".join(map(str, remain)), "| Giong: atempo", SPEED)
    print("File xuat:", output, "(chua render)" if args.dry_run else "")

if __name__ == "__main__":
    main()
