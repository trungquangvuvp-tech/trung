#!/usr/bin/env python3
"""build_tap01_v4.py - Tap 1 ban 4: 3D Blender chuyen dong that, giong 1.2x, 3-5 phut.
Render Blender 540x960 @20fps (Cycles 1 sample, emission shading) roi upscale 1080x1920@30.
Chay: python3 build_tap01_v4.py --project-dir <tap01-v4> [--skip-render]
"""
import argparse, json, math, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from tap01_v4_narration import SCENES, SPOKEN

FPS_RENDER, SPEED, GAP = 20, 1.2, 0.30
BLENDER = Path.home() / "workspace/tools/blender/blender"

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"Loi {cmd[0]}:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r.stdout

def probe(p):
    return float(json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                  "-of", "json", str(p)]))["format"]["duration"])

def cw(t):
    return sum(1 for x in t.split() if re.search(r"\w", x))

def stamp(s):
    return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-dir", required=True)
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    root = Path(a.project_dir)
    assert [cw(s) for s in SPOKEN] == [4, 9, 4, 3]
    assert [s[3] for s in SCENES] == [20, 20, 20, 16, 16, 7, 3, 3, 3, 0, 0, 0, 3, 3]
    words = sum(cw(s[4]) for s in SCENES)
    durs, starts, t = [], [], 0.0
    for i, s in enumerate(SCENES, 1):
        d = probe(root / f"audio/narr-{i:02d}.mp3") / SPEED
        starts.append(t); durs.append(d); t += d + GAP
    total = t - GAP + 0.6
    frames = [math.ceil((d + GAP) * FPS_RENDER) for d in durs]
    frames[-1] = math.ceil((durs[-1] + 0.6) * FPS_RENDER)
    print(f"Chu: {words} | tong du kien {total:.1f}s | frames {sum(frames)}")
    for i, s in enumerate(SCENES, 1):
        print(f"{i:02d} {s[0]:<16} dem={s[3]:<2} {durs[i-1]:5.1f}s frames={frames[i-1]}")

    if not a.skip_render:
        def render_scene(i):
            outdir = root / f"render/scene-{i:02d}"; outdir.mkdir(parents=True, exist_ok=True)
            have = len(list(outdir.glob("f_*.jpg")))
            if have >= frames[i-1]:
                return f"scene {i} skip ({have})"
            run([str(BLENDER), "-b", "--python", str(Path(__file__).parent / "blender_tap01_v4.py"),
                 "--", str(i-1), str(frames[i-1]), str(outdir / "f_")])
            return f"scene {i} done"
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            for msg in ex.map(render_scene, range(1, len(SCENES) + 1)):
                print(msg, flush=True)

    # phu de ASS
    lines = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             "Style: Sub,DejaVu Sans,64,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,300,1",
             "Style: Hook,DejaVu Sans,92,&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,2,8,50,50,150,1",
             "", "[Events]", "Format: Layer, Start, End, Style, Text"]
    lines.append(f"Dialogue: 0,{stamp(0)},{stamp(3.2)},Hook,MỖI NGÀY CHỈ ĐƯỢC NÓI\\N{{\\c&H00FFFF&}}20 TỪ!")
    for i, s in enumerate(SCENES):
        parts = [p.strip() for p in re.findall(r"[^.!?:]+[.!?:]*[”\"]?", s[4]) if p.strip()]
        tw = sum(cw(p) for p in parts); tt = starts[i]
        for p in parts:
            dur = durs[i] * cw(p) / tw
            txt = p.replace("“", "").replace("”", "")
            for kw in ("Con thương mẹ", "Không được nói", "Tối nay chờ con", "hai mươi từ", "số không", "số ba"):
                txt = txt.replace(kw, "{\\c&H00FFFF&}" + kw + "{\\c&HFFFFFF&}")
            lines.append(f"Dialogue: 0,{stamp(tt)},{stamp(tt+dur)},Sub,{txt}")
            tt += dur
    ass = root / "subs.ass"; ass.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")

    # ghep video tung canh -> segment, roi concat + audio
    segdir = root / "render/segments"; segdir.mkdir(parents=True, exist_ok=True)
    segs = []
    for i in range(1, len(SCENES) + 1):
        seg = segdir / f"seg-{i:02d}.mp4"; segs.append(seg)
        if seg.exists() and probe(seg) > frames[i-1] / FPS_RENDER - 0.2:
            continue
        run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS_RENDER),
             "-i", str(root / f"render/scene-{i:02d}/f_%04d.jpg"),
             "-vf", "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(seg)])
    lst = root / "render/concat.txt"
    lst.write_text("".join(f"file '{s}'\n" for s in segs))
    music = Path.home() / "workspace/video-projects/tap01-v3/audio/music.mp3"
    inputs = ["-f", "concat", "-safe", "0", "-i", str(lst)]
    for i in range(1, len(SCENES) + 1):
        inputs += ["-i", str(root / f"audio/narr-{i:02d}.mp3")]
    inputs += ["-stream_loop", "-1", "-i", str(music)]
    fc = [f"[0:v]ass={ass}[v]"]
    labels = ""
    for i in range(len(SCENES)):
        fc.append(f"[{i+1}:a]atempo={SPEED},adelay={int(starts[i]*1000)}|{int(starts[i]*1000)}[a{i}]")
        labels += f"[a{i}]"
    fc.append(f"[{len(SCENES)+1}:a]volume=0.10,atrim=0:{total:.2f}[bg]")
    fc.append(f"{labels}[bg]amix=inputs={len(SCENES)+1}:duration=longest:normalize=0,"
              f"alimiter=limit=0.95,atrim=0:{total:.2f}[a]")
    out = root / "output/tap-01-v4.mp4"; out.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", "[v]", "-map", "[a]", "-t", f"{total:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)])
    print("OUTPUT", out, f"{probe(out):.2f}s", out.stat().st_size)

if __name__ == "__main__":
    main()
