#!/usr/bin/env python3
"""build_tap01_v2.py - Dựng video tập 1 (bản 2): luật 20 từ.
Code do Claude viết theo yêu cầu của Hạ, Muse chạy thử và kiểm chứng.
Chạy: python build_tap01_v2.py --dry-run  |  python build_tap01_v2.py --project-dir <thư mục chứa clips/ audio/>
"""
import argparse, json, math, re, shutil, subprocess, sys, tempfile
from dataclasses import dataclass
from pathlib import Path

W, H, FPS, GAP, MUSIC_VOL = 1080, 1920, 30, 0.25, 0.12
HOOK = r"MỖI NGÀY CHỈ ĐƯỢC NÓI\N{\c&H00FFFF&}20 TỪ!"

@dataclass
class Scene:
    name: str
    image: str
    text: str
    count: int
    fallback: float
    pause_after: float = 0.0

RAW = [
    ("Luật", "Ở thị trấn này, mỗi người chỉ được nói hai mươi từ mỗi ngày. Trên đầu ai cũng có số đếm ngược. "
     "Chữ viết thì không tính, nhưng Mít ghét viết.", 20, 9.0, 0),
    ("Mít", "Mít là người nói nhiều nhất thị trấn. Sáng nào cậu cũng tiêu sạch từ để kể giấc mơ, "
     "chào mèo và cãi nhau với cái chuông báo thức.", 20, 8.0, 0),
    ("Khúc mắc", "Nhưng từ tối qua, mẹ ít nhìn Mít hơn. Sáng nay, cậu quyết định phải nói với mẹ một điều rất quan trọng.", 20, 6.5, 0),
    ("Lời hẹn", "Trước khi đi học, cậu dặn: “Tối nay chờ con!”", 16, 3.5, 0),
    ("Cô giáo", "Đến lớp, cô giáo hỏi bài. Mít đáp: “Thưa cô, con nghĩ đáp án là số bảy.”", 7, 5.5, 0),
    ("Bơ và bánh", "Bơ hỏi mượn cục tẩy. “Tẩy đây, cầm đi.” Người bán bánh hỏi ăn cay không. Còn ba từ, Mít gật đầu. "
     "Bánh cay đến muốn hét, nhưng hét cũng tính!", 3, 11.0, 0),
    ("Viết lên tay", "Chiều đó, cả lớp tranh nhau kể chuyện cuối tuần. Mít cố giữ ba từ cuối. Cậu viết lên tay một lời nhắc.", 3, 6.5, 0.5),
    ("Đọc thành tiếng", "Rồi cậu đọc thành tiếng: “Không được nói!”", 0, 3.5, 0),
    ("Số không", "Tối về, mẹ ngồi chờ bên mâm cơm. “Rồi, con định nói gì?” Mít mở miệng. Số không. Cậu chạy đi lấy giấy, viết thật chậm: "
     "“Con xin lỗi vì tối qua đã cáu với mẹ. Con thương mẹ nhiều lắm.”", 0, 14.0, 0.5),
    ("Mẹ đọc thư", "Mẹ đọc, mắt đỏ hoe, rồi viết đáp: “Mẹ biết. Nhưng lần sau, để dành cho mẹ vài từ nhé.”", 0, 7.5, 0),
    ("Mẹ viết đáp", "", 0, 0.0, 0),
    ("Từ hôm đó", "Từ hôm đó, Mít vẫn nói rất nhiều. Nhưng tối nào về đến nhà, trên đầu cậu cũng còn đúng số ba.", 3, 6.5, 0),
    ("Kết", "“Con thương mẹ.” Còn bạn, nếu mỗi ngày chỉ có hai mươi từ, bạn sẽ để dành ba từ cuối cho ai?", 3, 7.0, 0),
]
scenes = [Scene(n, f"clips/scene-{i:02d}.png", t, c, f, p) for i, (n, t, c, f, p) in enumerate(RAW, 1)]

SPOKEN = ["Tối nay chờ con!", "Thưa cô, con nghĩ đáp án là số bảy.", "Tẩy đây, cầm đi.", "Không được nói"]
KEYWORDS = ["Tối nay chờ con", "Không được nói", "Con thương mẹ", "hai mươi từ", "20 từ",
            "số đếm ngược", "Chữ viết", "Số không", "số ba", "ba từ"]

def count_words(text):
    return sum(1 for token in text.split() if re.search(r"\w", token))

def validate():
    costs, remain = [count_words(s) for s in SPOKEN], [20]
    for cost in costs:
        remain.append(remain[-1] - cost)
    assert costs == [4, 9, 4, 3] and sum(costs) == 20, f"Số từ từng lượt sai: {costs}"
    assert remain == [20, 16, 7, 3, 0], f"Dãy đếm sai: {remain}"
    assert [s.count for s in scenes] == [20, 20, 20, 16, 7, 3, 3, 0, 0, 0, 0, 3, 3], "Số đếm theo cảnh sai"
    assert len(scenes) == 13 and sum(bool(s.text) for s in scenes) == 12, "Cần 13 cảnh và 12 đoạn giọng"
    story = " ".join(s.text for s in scenes)
    assert all(line.rstrip(".!") in story for line in SPOKEN), "Giọng kể thiếu lời thoại đã đếm"
    assert count_words("Con thương mẹ.") == 3, "Câu kết phải đúng 3 từ"
    return remain

def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"Lỗi khi chạy {cmd[0]}:\n{r.stderr[-2000:]}")
    return r.stdout

def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)])
    return float(json.loads(out)["format"]["duration"])

def timeline(root):
    frames, narrs, i, clock = [], [], 0, 0
    while i < len(scenes):
        j = i + 1
        while j < len(scenes) and not scenes[j].text:
            j += 1
        group, path = scenes[i:j], root / f"audio/narr-{len(narrs) + 1:02d}.mp3"
        real = path.is_file() and shutil.which("ffprobe")
        audio = probe(path) if real else sum(s.fallback for s in group)
        narrs.append((path, clock / FPS, audio, group[0].text))
        for k, s in enumerate(group):
            extra = GAP if k == len(group) - 1 else 0
            n = math.ceil((audio / len(group) + extra + s.pause_after) * FPS)
            frames.append(n)
            clock += n
        i = j
    return frames, narrs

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

def make_ass(path, frames, narrs):
    out = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
           "[V4+ Styles]", "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,"
           "BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding"]
    for name, size, align, margin in [("Hook", 76, 8, 130), ("Count", 190, 8, 370), ("Sub", 68, 2, 430)]:
        out.append(f"Style: {name},Arial,{size},&H00FFFFFF,&H00000000,&H80000000,-1,1,6,2,{align},90,90,{margin},1")
    out += ["", "[Events]", "Format: Layer,Start,End,Style,Text"]
    def add(a, b, style, text):
        out.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},{style},{text}")
    add(0, 3.0, "Hook", HOOK)
    clock = 0
    for s, n in zip(scenes, frames):
        add(clock / FPS, (clock + n) / FPS, "Count", str(s.count))
        clock += n
    for _, start, audio, text in narrs:
        parts = list(chunks(text))
        total, t = sum(map(count_words, parts)), start
        for part in parts:
            end = t + audio * count_words(part) / total
            add(t, end, "Sub", highlight(part))
            t = end
    path.write_text("\n".join(out) + "\n", encoding="utf-8-sig")

def render(root, frames, narrs, output):
    music = root / "audio/music.mp3"
    needed = [root / s.image for s in scenes] + [n[0] for n in narrs] + [music]
    missing = [str(p.relative_to(root)) for p in needed if not p.is_file()]
    if missing:
        sys.exit("Thiếu file:\n  " + "\n  ".join(missing))
    output.parent.mkdir(parents=True, exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for i, (s, n) in enumerate(zip(scenes, frames), 1):
            z, x = [(f"1+0.08*on/{n}", "(iw-iw/zoom)/2"), (f"1.08-0.08*on/{n}", "(iw-iw/zoom)/2"),
                    ("1.08", f"(iw-iw/zoom)*on/{n}")][i % 3]
            vf = (f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                  f"zoompan=z='{z}':x='{x}':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS},setsar=1")
            print(f"Dựng cảnh {i:02d}/13: {s.name}", flush=True)
            run(["ffmpeg", "-y", "-i", str(root / s.image), "-vf", vf, "-frames:v", str(n), *enc, str(tmp / f"s{i:02d}.mp4")])
        (tmp / "list.txt").write_text("".join(f"file 's{i:02d}.mp4'\n" for i in range(1, 14)), encoding="utf-8")
        make_ass(tmp / "subs.ass", frames, narrs)
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt"]
        filters, labels = ["[0:v]ass=subs.ass[v]"], ""
        for i, (path, start, _, _) in enumerate(narrs, 1):
            cmd += ["-i", str(path)]
            filters.append(f"[{i}:a]aresample=48000,adelay={round(start * 1000)}:all=1[a{i}]")
            labels += f"[a{i}]"
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        total = sum(frames) / FPS
        filters.append(f"[{len(narrs) + 1}:a]aresample=48000,volume={MUSIC_VOL}[bg]")
        filters.append(f"{labels}[bg]amix=inputs={len(narrs) + 1}:duration=longest:normalize=0,"
                       f"alimiter=limit=0.95,atrim=0:{total:.3f}[a]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]", *enc, "-r", str(FPS),
                "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(output)]
        print("Ghép cảnh, trộn âm thanh, gắn phụ đề...", flush=True)
        run(cmd, cwd=tmp)

def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Dựng tập 1 bản 2")
    ap.add_argument("--project-dir", type=Path, default=Path.cwd())
    ap.add_argument("--dry-run", action="store_true", help="chỉ kiểm tra và in kế hoạch")
    args = ap.parse_args()
    root = args.project_dir.resolve()
    try:
        remain = validate()
    except AssertionError as e:
        sys.exit(f"KIỂM TRA THẤT BẠI: {e}")
    if not args.dry_run and not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("Không tìm thấy ffmpeg/ffprobe. Hãy cài FFmpeg và thêm vào PATH.")
    frames, narrs = timeline(root)
    output = root / "output/tap-01-v2.mp4"
    if args.dry_run:
        for i, (s, n) in enumerate(zip(scenes, frames), 1):
            state = "có" if (root / s.image).is_file() else "THIẾU"
            print(f"{i:02d} {s.name:<16} số={s.count:<2} {n / FPS:5.1f}s lặng={s.pause_after}s ảnh={state}")
        for path, *_ in narrs + [(root / "audio/music.mp3",)]:
            print(f"{path.name}: {'có' if path.is_file() else 'THIẾU'}")
    else:
        render(root, frames, narrs, output)
    print(f"\nTổng thời lượng ước tính: {sum(frames) / FPS:.1f}s")
    print("Dãy số đếm:", " → ".join(map(str, remain)))
    print("File xuất:", output, "(chưa render)" if args.dry_run else "")

if __name__ == "__main__":
    main()
