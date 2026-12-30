"""Dung tap 1 ban 6: timeline tu audio TTS moi (atempo 0.94) + moc chu Whisper,
badge doi khi thoai dem vua dut, phu de cum to vang, SFX badge, loudnorm.
Chay: python3 build_tap01_v6.py [--stills] [--res 720] [--skip-render] [--project-dir DIR]
"""
import argparse, glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tap01_v8_narration import SCENES, COUNTED

ap = argparse.ArgumentParser()
ap.add_argument('--stills', action='store_true')
ap.add_argument('--skip-render', action='store_true')
ap.add_argument('--res', type=int, default=720)
ap.add_argument('--project-dir', default=os.path.expanduser('~/workspace/video-projects/tap01-v8'))
args = ap.parse_args()
PROJ = args.project_dir
SRC = os.path.dirname(os.path.abspath(__file__))
BLENDER = os.environ.get('BLENDER', os.path.expanduser('~/workspace/tools/blender/blender'))
ATEMPO = 1.05
GAP = 0.35

def dur(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())

def words_of(text):
    return re.findall(r"[0-9A-Za-zÀ-ỹ]+(?:'[a-z]+)?", text)

def timeline():
    whisper = {}
    wp = os.path.join(PROJ, 'audio', 'whisper.json')
    if os.path.exists(wp):
        whisper = {int(k): v for k, v in json.load(open(wp, encoding='utf-8')).items()}
    scenes, events, t = [], [], 0.9  # im lang hook dau
    for i, s in enumerate(SCENES):
        d = dur(os.path.join(PROJ, 'audio', f'narr-{i+1:02d}.wav')) / ATEMPO
        scenes.append({'start': round(t, 3), 'end': round(t + d, 3), 'set': s[1], 'badge': s[3]})
        # badge events tu thoai dem: moc cuoi cum thoai theo Whisper (chi so tu)
        for ci, phrase, before, after in COUNTED:
            if ci != i: continue
            text = s[5]
            pos = text.index(phrase) + len(phrase)
            wi = len(words_of(text[:pos])) - 1
            ws = whisper.get(i + 1, [])
            if ws and wi < len(ws):
                et = t + ws[wi]['e'] / ATEMPO
            else:
                et = t + d * pos / len(text)
            events.append({'t': round(et, 3), 'who': 'mit', 'badge': after})
            print(f'badge scene{i+1} {before}->{after} at {et:.2f} (word {wi})')
        t += d + GAP
    # badge me o twist: sau "Me thuong con." ; badge me 3 hien truoc do
    s8 = SCENES[7][5]; st8 = scenes[7]['start']; d8 = scenes[7]['end'] - st8
    ws = whisper.get(8, [])
    for phrase, badge in (('Mẹ thương con.', 0),):
        pos = s8.index(phrase) + len(phrase); wi = len(words_of(s8[:pos])) - 1
        et = st8 + (ws[wi]['e'] / ATEMPO if ws and wi < len(ws) else d8 * pos / len(s8))
        events.append({'t': round(et, 3), 'who': 'me', 'badge': badge})
        # badge me 3 hien ngay truoc cau thoai
        pos0 = s8.index('trên đầu mẹ'); wi0 = len(words_of(s8[:pos0])) - 1
        et0 = et - 4.0  # badge me 3 hien truoc cau 'Me thuong con'
        events.append({'t': round(et0, 3), 'who': 'me', 'badge': 3})
        print(f'badge me 3 at {et0:.2f}, 0 at {et:.2f}')
    total = round(t - GAP + 1.4, 3)  # giu khung cam xuc cuoi
    tl = {'duration': total, 'scenes': scenes, 'events': sorted(events, key=lambda e: e['t'])}
    # assert day dem
    seq = [e['badge'] for e in tl['events'] if e['who'] == 'mit']
    assert seq == [16, 7, 3, 0, 0], seq
    json.dump(tl, open(os.path.join(PROJ, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    print('duration', total, 'scenes', [(s['start'], s['end']) for s in scenes])
    return tl

def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def subtitles(tl):
    """Phu de 76 dong 6-10 tu, trang vien den 48px dai 78-88%, thoai dem bong vang."""
    whisper = {}
    wp = os.path.join(PROJ, 'audio', 'whisper.json')
    if os.path.exists(wp):
        whisper = {int(k): v for k, v in json.load(open(wp, encoding='utf-8')).items()}
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,DejaVu Sans,48,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,2,90,170,240,1
Style: Bubble,DejaVu Sans,50,&H00141414,&H00141414,&H0000D7FF,&H0000D7FF,-1,0,0,0,100,100,0,0,3,14,0,2,90,170,240,1
Style: Title,DejaVu Sans,104,&H0000E5FF,&H00FFFFFF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,7,2,8,70,70,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines=[head, f'Dialogue: 1,{ass_time(0.15)},{ass_time(4.2)},Title,,0,0,0,,Mỗi người chỉ được\\Nnói 20 từ mỗi ngày']
    for i,sc in enumerate(SCENES):
        st=tl['scenes'][i]['start']; en=tl['scenes'][i]['end']
        toks=sc[5].split(); ws=whisper.get(i+1,[])
        if ws and abs(len(ws)-len(toks))<=3:
            times=[(st+w['s']/ATEMPO, st+w['e']/ATEMPO) for w in ws[:len(toks)]]
            while len(times)<len(toks): times.append((en-0.3,en))
        else:
            tc=sum(len(x)+1 for x in toks); acc=0; times=[]
            for tok in toks:
                a=st+(en-st)*acc/tc; acc+=len(tok)+1
                times.append((a, st+(en-st)*acc/tc))
        # map subtitle lines to word ranges proportionally by cumulative words (approx via char share)
        total_sub=sum(len(l.split()) for l in sc[6]); acc=0
        for line in sc[6]:
            n=len(line.split())
            a_idx=min(len(toks)-1, int(acc/total_sub*len(toks)))
            b_idx=min(len(toks)-1, int((acc+n)/total_sub*len(toks))-1) if acc+n<total_sub else len(toks)-1
            acc+=n
            style='Bubble' if any(p in line for p in ('Tối nay chờ con','đáp án là số bảy','Tẩy đây','Không được nói','Con thương mẹ.','Mẹ thương con')) else 'Default'
            lines.append(f'Dialogue: 0,{ass_time(times[a_idx][0])},{ass_time(times[b_idx][1]+0.1)},{style},,0,0,0,,{line}')
    open(os.path.join(PROJ,'subs.ass'),'w',encoding='utf-8').write('\n'.join(lines))
    print('subs ok')

def audio_mix(tl):
    inputs, filt = [], []
    for i, s in enumerate(tl['scenes']):
        inputs += ['-i', os.path.join(PROJ, 'audio', f'narr-{i+1:02d}.wav')]
        ms = int(s['start'] * 1000)
        filt.append(f'[{i}:a]atempo={ATEMPO},adelay={ms}|{ms}[a{i}]')
    n = len(tl['scenes'])
    music = os.path.join(PROJ, 'music.mp3')
    if not os.path.exists(music):
        music = os.path.expanduser('~/workspace/video-projects/tap01-v5/music.mp3')
    inputs += ['-stream_loop', '-1', '-i', music]
    # nhac nho o hook + la thu (im lang so 0)
    filt.append(f"[{n}:a]volume='if(between(t,{tl['scenes'][6]['start']:.1f},{tl['scenes'][6]['end']:.1f}),0.05,0.13)':eval=frame,"
                f"atrim=0:{tl['duration']}[mus]")
    # SFX badge: tieng tach ngan tai moi event + pop so 0 tram hon
    sfx_labels = []
    for j, ev in enumerate(tl['events']):
        freq = 320 if ev['badge'] == 0 else 880
        inputs += ['-f', 'lavfi', '-i', f'sine=frequency={freq}:duration=0.14']
        idx = n + 1 + j; ms = int(ev['t'] * 1000)
        filt.append(f'[{idx}:a]volume=0.22,afade=t=out:st=0.02:d=0.12,adelay={ms}|{ms}[s{j}]')
        sfx_labels.append(f'[s{j}]')
    mixin = ''.join(f'[a{i}]' for i in range(n)) + '[mus]' + ''.join(sfx_labels)
    filt.append(f'{mixin}amix=inputs={n + 1 + len(sfx_labels)}:duration=longest:normalize=0,'
                f'alimiter=limit=0.95[out]')
    out = os.path.join(PROJ, 'mix.wav')
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(filt),
           '-map', '[out]', '-t', str(tl['duration']), out]
    subprocess.run(cmd, check=True)
    return out

FRAMEWORK = os.path.join(os.path.dirname(SRC), "framework_25d")

def make_assets():
    subprocess.run([sys.executable, os.path.join(FRAMEWORK, "make_character.py"),
                    "--project-dir", PROJ], check=True)
    from PIL import Image, ImageDraw, ImageFont
    props = os.path.join(PROJ, "assets", "props")
    os.makedirs(props, exist_ok=True)
    fp = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if not os.path.exists(fp): fp = "C:/Windows/Fonts/arialbd.ttf"
    cards = {"thu_mit": "Con xin lỗi vì tối qua\nđã cáu với mẹ.\nCon thương mẹ nhiều lắm.",
             "thu_me": "Mẹ biết. Nhưng lần sau,\nđể dành cho mẹ\nvài từ nhé.",
             "bang_khong_noi": "KHÔNG\nĐƯỢC NÓI!", "hom_sau": "Hôm sau"}
    for name, text in cards.items():
        img = Image.new("RGBA", (900, 640), (255, 252, 240, 255))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([10, 10, 890, 630], radius=36, outline=(40,32,28,255), width=10)
        font = ImageFont.truetype(fp, 120 if name == "hom_sau" else 52)
        d.multiline_text((450, 320), text, font=font, fill=(40,32,28,255),
                         anchor="mm", align="center", spacing=18)
        img.save(os.path.join(props, f"{name}.png"))
    # vien trang sticker quanh nhan vat (phong cach mau)
    from PIL import ImageFilter
    import glob as _g
    for _p in _g.glob(os.path.join(PROJ,"assets","characters","*","*.png")):
        _im=Image.open(_p).convert("RGBA")
        _dil=_im.split()[3].filter(ImageFilter.MaxFilter(15))
        _w=Image.new("RGBA",_im.size,(255,255,255,0)); _w.putalpha(_dil)
        _w.alpha_composite(_im); _w.save(_p)
    print("assets ok")

def render(stills):
    cmd = [BLENDER, "-b", "--python", os.path.join(FRAMEWORK, "render_episode.py"),
           "--", "--project-dir", PROJ, "--mode", "still" if stills else "sequence",
           "--engine", os.environ.get("ENGINE", "cycles"), "--flat",
           "--width", str(args.res), "--height", str(args.res * 16 // 9)]
    subprocess.run(cmd, check=True)

def final(tl):
    frames = sorted(glob.glob(os.path.join(PROJ, 'frames', 'f_*.png')))
    print('frames', len(frames))
    lst = os.path.join(PROJ, 'frames.txt')
    with open(lst, 'w') as f:
        for p in frames:
            f.write(f"file '{p}'\nduration {2/30:.6f}\n")
        f.write(f"file '{frames[-1]}'\n")
    os.makedirs(os.path.join(PROJ, 'output'), exist_ok=True)
    out = os.path.join(PROJ, 'output', 'tap-01-v8.mp4')
    vf = 'fps=30'
    if args.res != 1080: vf += ',scale=1080:1920:flags=lanczos'
    vf += f",subtitles={os.path.join(PROJ,'subs.ass')}:fontsdir=/usr/share/fonts/truetype/dejavu"
    vf += f",fade=t=in:st=0:d=0.4,fade=t=out:st={tl['duration']-0.8:.2f}:d=0.8,format=yuv420p"
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
           '-i', os.path.join(PROJ, 'mix.wav'), '-vf', vf, '-map', '0:v', '-map', '1:a',
           '-t', str(tl['duration']), '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
           '-r', '30', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('OUT', out, os.path.getsize(out))

if __name__ == '__main__':
    tl = timeline(); subtitles(tl); make_assets()
    if args.stills:
        render(stills=True)
    else:
        audio_mix(tl)
        if not args.skip_render: render(stills=False)
        final(tl)
