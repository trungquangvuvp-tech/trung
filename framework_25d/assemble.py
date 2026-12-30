"""Ghép chuỗi khung PNG + giọng đọc + phụ đề karaoke thành MP4 dọc.

- Khung render 15fps nhân đôi thành 30fps, upscale 1080x1920 (Lanczos).
- Phụ đề ASS: cụm từ tô vàng theo mốc từng chữ (file JSON [{word,start,end}]).
- Âm lượng chuẩn hoá loudnorm I=-14 LUFS.
Code tự viết cho kênh, giấy phép MIT. Cần FFmpeg trong PATH.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def ass_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int(sec % 3600 // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(words: list[dict], out: Path, per_line: int = 4) -> None:
    """Phụ đề cụm `per_line` từ, từ đang đọc tô vàng (karaoke \\k)."""
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: KeChuyen,Arial,64,&H00FFFFFF,&H0000D7FF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for i in range(0, len(words), per_line):
        chunk = words[i:i + per_line]
        start, end = chunk[0]["start"], chunk[-1]["end"]
        parts = []
        for w in chunk:
            centisec = max(int(round((w["end"] - w["start"]) * 100)), 1)
            parts.append(f"{{\\k{centisec}}}{w['word']}")
        lines.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(end)},KeChuyen,,0,0,0,,"
            + " ".join(parts))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def assemble(project: Path, audio: Path | None, words_json: Path | None,
             out_mp4: Path, music: Path | None = None) -> None:
    frames = project / "frames"
    subs = project / "subs.ass"
    vf = "fps=30,scale=1080:1920:flags=lanczos"
    if words_json and words_json.exists():
        build_ass(json.loads(words_json.read_text(encoding="utf-8")), subs)
        vf += f",ass={subs.as_posix()}"
    cmd = ["ffmpeg", "-y", "-framerate", "15", "-i", str(frames / "f_%05d.png")]
    if audio:
        cmd += ["-i", str(audio)]
    if music:
        cmd += ["-i", str(music)]
    cmd += ["-vf", vf]
    if audio and music:
        cmd += ["-filter_complex",
                "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[voice];"
                "[2:a]volume=0.12[music];[voice][music]amix=inputs=2:duration=first[a]",
                "-map", "0:v", "-map", "[a]"]
    elif audio:
        cmd += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-shortest", str(out_mp4)]
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True)
    print(f"[framework25d] đã ghép {out_mp4}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Ghép video dọc 1080x1920 từ khung PNG")
    ap.add_argument("--project-dir", type=Path, required=True)
    ap.add_argument("--audio", type=Path, help="File giọng đọc (mp3/wav)")
    ap.add_argument("--words", type=Path, help="JSON mốc từng chữ [{word,start,end}]")
    ap.add_argument("--music", type=Path, help="Nhạc nền (tuỳ chọn)")
    ap.add_argument("--out", type=Path, help="MP4 đầu ra (mặc định output/video.mp4)")
    args = ap.parse_args()
    assemble(args.project_dir, args.audio, args.words,
             args.out or args.project_dir / "output" / "video.mp4", args.music)


if __name__ == "__main__":
    main()
