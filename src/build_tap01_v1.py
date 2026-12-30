import pathlib, subprocess, json, math
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance

ROOT = pathlib.Path.home()/"workspace/video-projects/875ed830-801e-5dd9-86c3-0ce5612f0d7d"
REFS, CLIPS, AUDIO, SUBS, OUT = ROOT/"refs", ROOT/"clips", ROOT/"audio", ROOT/"subs", ROOT/"output"
for d in [CLIPS, SUBS, OUT]: d.mkdir(parents=True, exist_ok=True)

gridA = Image.open(REFS/"media-generation-storyboard-sheet-16-9-exactly-0-fffb9c9f-e5f3-4acc-83df-91189c0016ce.webp").convert("RGB")
gridB = Image.open(REFS/"media-generation-storyboard-sheet-16-9-exactly-0-979baae4-a349-46ce-a924-19895f3fc274.webp").convert("RGB")
chars = Image.open(REFS/"characters.webp").convert("RGBA")
cover = Image.open(REFS/"cover.webp").convert("RGB")

def panel(grid, idx):
    w,h = grid.size; pw, ph = w//3, h//2
    x,y = (idx%3)*pw, (idx//3)*ph
    return grid.crop((x+3,y+3,x+pw-3,y+ph-3))

panels = [panel(gridA,i) for i in range(6)] + [panel(gridB,i) for i in range(6)]
# panels: A1 wake A2 town A3 cat A4 promise A5 school A6 spicy(wrong char) B1 hand B2 dinner B3 write B4 read B5 hug B6 morning

# Fix town panel: crop right side to avoid apron-wearing Mít
town = panels[1]; panels[1] = town.crop((int(town.width*0.38),0,town.width,town.height))

# Fix spicy panel: bakery background from left of A6 + Mít cutout from character sheet
bakery = panels[5].crop((0,0,int(panels[5].width*0.62),panels[5].height)).resize((1080,912))
mit = chars.crop((25,65,340,655))
# white -> transparent
data = mit.getdata(); new=[]
for r,g,b,a in data:
    if r>242 and g>242 and b>242: new.append((255,255,255,0))
    else: new.append((r,g,b,255))
mit.putdata(new); mit = mit.resize((520,974))
spicy = bakery.copy()
# warm red glow behind
glow = Image.new("RGBA", spicy.size, (0,0,0,0)); gd=ImageDraw.Draw(glow)
gd.ellipse((430,80,1030,680), fill=(255,60,20,70)); spicy = Image.alpha_composite(spicy.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(60))).convert("RGB")
spicy.paste(mit,(500,20),mit)
d=ImageDraw.Draw(spicy)
font_big=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",90)
for x,y,s in [(560,120,"♨"),(900,90,"♨"),(760,40,"🌶")]:
    try: d.text((x,y),s,font=font_big,fill=(255,255,255),stroke_width=4,stroke_fill=(180,30,0))
    except: pass
panels[5]=spicy

# Fix B4 letter text: cover letter area with cream paper
read_panel = panels[9].copy(); d=ImageDraw.Draw(read_panel)
d.rounded_rectangle((150,430,360,545), radius=8, fill=(252,244,214), outline=(210,190,150), width=3)
for yy in range(455,535,16): d.line((170,yy,340,yy), fill=(170,160,140), width=3)
panels[9]=read_panel

# Scene sequence aligned to 12 narration segments; segment 10 split read/hug handled as two half scenes
scenes = [
    (panels[0], 20), (panels[1], 18), (panels[2], 8), (panels[3], 20),
    (panels[4], 7), (panels[5], 3), (panels[6], 3), (panels[7], 0),
    (panels[8], 0), (panels[9], 0), (panels[10], 0), (panels[11], 3), (cover, 3),
]
# durations: narration + 0.7 pause, seg10 split in two, final cover segment
narr_durs=[]
for i in range(1,13):
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(AUDIO/f"narr-{i:02d}.mp3")]))
    narr_durs.append(dur)
scene_durs=[]
for i,dur in enumerate(narr_durs):
    total=dur+0.7
    if i==9: scene_durs += [total/2, total/2]
    else: scene_durs.append(total)
print("narration",narr_durs,"total scenes",sum(scene_durs))

def composite(img, counter, idx):
    W,H=1080,1920
    bg=img.copy(); bg.thumbnail((1600,1600))
    # cover-crop bg
    scale=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*scale)+1,int(bg.height*scale)+1))
    x=(bg.width-W)//2; y=(bg.height-H)//2; bg=bg.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(35))
    bg=ImageEnhance.Brightness(bg).enhance(0.72)
    main=img.copy(); main.thumbnail((1080,1180))
    if main.width<1080: main=main.resize((1080,int(main.height*1080/main.width)))
    y0=360 if idx<12 else 0
    if idx==12:
        main=cover.resize((1080,1920)); bg=main.copy()
    else:
        # rounded-ish border shadow
        shadow=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shadow)
        sd.rounded_rectangle((18,y0-8,1062,y0+main.height+8),radius=36,fill=(0,0,0,120))
        bg=Image.alpha_composite(bg.convert("RGBA"),shadow.filter(ImageFilter.GaussianBlur(18))).convert("RGB")
        bg.paste(main,((W-main.width)//2,y0))
    return bg

scene_imgs=[]
for idx,((img,counter),dur) in enumerate(zip(scenes,scene_durs)):
    out=CLIPS/f"scene-{idx+1:02d}.png"; composite(img,counter,idx).save(out); scene_imgs.append(out)

# Render each scene with slow zoom/pan
clip_files=[]
for idx,(img,dur) in enumerate(zip(scene_imgs,scene_durs)):
    out=CLIPS/f"scene-{idx+1:02d}.mp4"; frames=int(round(dur*30))
    if idx%2==0:
        zp=f"zoompan=z='min(1+0.00055*on,1.09)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30"
    else:
        zp=f"zoompan=z='max(1.09-0.00055*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30"
    subprocess.run(["ffmpeg","-y","-loop","1","-i",str(img),"-vf",zp+",format=yuv420p","-t",str(dur),"-r","30","-c:v","libx264","-preset","medium","-crf","19",str(out)],check=True,capture_output=True)
    clip_files.append(out)
    print("clip",idx+1,dur)

# Concat video
concat=CLIPS/"concat.txt"; concat.write_text("\n".join(f"file '{p}'" for p in clip_files))
silent=CLIPS/"silent.mp4"
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)],check=True,capture_output=True)

# Narration concat with 0.7s silences
inputs=[]; filters=[]
for i in range(12):
    inputs += ["-i",str(AUDIO/f"narr-{i+1:02d}.mp3")]
    filters.append(f"[{i}:a]aresample=48000,apad=pad_dur=0.7[a{i}]")
filters.append("".join(f"[a{i}]" for i in range(12))+f"concat=n=12:v=0:a=1[narr]")
narr=AUDIO/"narration-full.wav"
subprocess.run(["ffmpeg","-y",*inputs,"-filter_complex",";".join(filters),"-map","[narr]",str(narr)],check=True,capture_output=True)

# Subtitles ASS, phrase timing proportional to length within each narration segment
segments=[
"Ở thị trấn này, mỗi người chỉ được nói hai mươi từ mỗi ngày.",
"Nói hết, miệng vẫn mở được, nhưng chỉ phát ra tiếng “…”. Mít là người nói nhiều nhất thị trấn.",
"Sáng nào cậu cũng tiêu sạch hai mươi từ để kể giấc mơ, chào con mèo và tranh luận với cái chuông báo thức.",
"Một hôm, Mít hứa với mẹ: “Tối nay con sẽ nói một điều rất quan trọng.”",
"Nhưng đến trường, Bơ hỏi mượn cục tẩy. Mít trả lời mất bốn từ. Cô giáo hỏi bài. Mít giải thích mất chín từ.",
"Người bán bánh hỏi ăn cay không. Mít chỉ còn ba từ, nên cậu gật đầu. Bánh cay đến mức cậu muốn hét, nhưng hét cũng tính là một từ.",
"Chiều hôm đó, cả lớp tranh nhau kể chuyện cuối tuần. Mít cố giữ ba từ cuối cùng. Cậu viết lên tay: “Không được nói.” Rồi cậu đọc thành tiếng. Mất thêm ba từ.",
"Tối về, mẹ ngồi chờ trước mâm cơm. Mẹ hỏi: “Điều quan trọng của con là gì?” Mít mở miệng. Trên đầu cậu chỉ còn số không.",
"Cậu chạy vào phòng, lấy giấy bút. Vì luật chỉ giới hạn lời nói, không giới hạn chữ viết. Mít viết thật chậm: “Con xin lỗi vì hôm qua đã cáu với mẹ. Con thương mẹ nhiều lắm.”",
"Mẹ đọc xong, mắt đỏ hoe. Rồi mẹ lấy một tờ giấy khác, viết đáp lại: “Mẹ biết. Nhưng lần sau, để dành cho mẹ vài từ nhé.”",
"Ngày hôm sau, Mít vẫn nói rất nhiều. Nhưng trước khi ra khỏi nhà, cậu luôn giữ lại ba từ cuối cùng. Vì có những điều, nếu không nói hôm nay, ngày mai có thể không còn kịp nữa.",
"Nếu mỗi ngày chỉ có 20 từ, bạn sẽ để dành ba từ cuối cho ai?",
]
def ts(s):
    h=int(s//3600); m=int(s%3600//60); sec=s%60
    return f"{h}:{m:02d}:{sec:05.2f}"
def highlight(text):
    for kw in ["hai mươi từ","20 từ","ba từ","số không","Không được nói","xin lỗi","thương mẹ","để dành","quan trọng","chữ viết"]:
        text=text.replace(kw, r"{\c&H00D7FF&}"+kw+r"{\c&HFFFFFF&}")
    return text
def phrases(text):
    # split into <=7 word chunks at punctuation
    import re
    parts=re.split(r'(?<=[,.!?…:])\s+',text)
    out=[]
    for p in parts:
        words=p.split()
        while len(words)>7:
            out.append(" ".join(words[:7])); words=words[7:]
        if words: out.append(" ".join(words))
    return out

ass_header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans,54,&H00FFFFFF,&H0000D7FF,&H00101830,&H99000000,-1,0,0,0,100,100,0,0,1,5,2,2,70,70,250,1
Style: Title,Noto Sans,76,&H0000D7FF,&H00FFFFFF,&H00101830,&H99000000,-1,0,0,0,100,100,0,0,1,7,3,8,60,60,90,1
Style: Counter,Noto Sans,58,&H00FFFFFF,&H00FFFFFF,&H00101830,&HCC102040,-1,0,0,0,100,100,0,0,3,4,0,8,60,60,205,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
events=[]
events.append(f"Dialogue: 2,{ts(0.1)},{ts(4.8)},Title,,0,0,0,,MỖI NGÀY CHỈ ĐƯỢC NÓI\\N20 TỪ")
# counter events per scene
counters=[20,18,8,20,7,3,3,0,0,0,0,3,3]
t=0
for idx,dur in enumerate(scene_durs):
    c=counters[idx]
    bar="█"*max(0,round(c/2))+"░"*(10-max(0,round(c/2)))
    events.append(f"Dialogue: 1,{ts(t)},{ts(t+dur)},Counter,,0,0,0,,{c} TỪ  {bar}")
    t+=dur
# subtitle events
t=0
for seg,dur in zip(segments,narr_durs):
    ph=phrases(seg); weights=[max(4,len(p)) for p in ph]; total=sum(weights); cur=t
    for p,w in zip(ph,weights):
        d=dur*w/total
        events.append(f"Dialogue: 3,{ts(cur)},{ts(cur+d)},Sub,,0,0,0,,{highlight(p)}")
        cur+=d
    t+=dur+0.7
ass=SUBS/"subtitles.ass"; ass.write_text(ass_header+"\n".join(events),encoding="utf-8")

# Final mix: narration + music ducked low + burned subtitles/counter
final=OUT/"tap-01-moi-ngay-chi-duoc-noi-20-tu.mp4"
total=sum(scene_durs)
fc=(f"[0:v]ass={ass}[v];"
    f"[1:a]volume=1.0[narr];[2:a]atrim=0:{total},volume=0.10,afade=t=in:st=0:d=1.5,afade=t=out:st={total-3}:d=3[mus];"
    f"[narr][mus]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
subprocess.run(["ffmpeg","-y","-i",str(silent),"-i",str(narr),"-i",str(AUDIO/"music.mp3"),
"-filter_complex",fc,"-map","[v]","-map","[a]","-t",str(total),"-r","30",
"-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",
"-c:a","aac","-b:a","192k","-movflags","+faststart",str(final)],check=True)
print(final,total)
