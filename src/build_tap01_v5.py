"""Dung tap 1 ban 5 (2.5D Blender): timeline tu audio ban 4 (atempo 1.2),
render khung 15fps, ghep FFmpeg 30fps + phu de + nhac.
Chay: python3 build_tap01_v5.py [--stills] [--res 720|1080] [--skip-render]
"""
import json, os, subprocess, sys, glob

ROOT = os.path.expanduser('~/workspace')
PROJ = os.path.join(ROOT, 'video-projects/tap01-v5')
V4AUDIO = os.path.join(ROOT, 'video-projects/tap01-v4/audio')
BLENDER = os.path.join(ROOT, 'tools/blender/blender')
SRC = os.path.dirname(os.path.abspath(__file__))
GAP = 0.3

def dur(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())

def timeline():
    scenes, t = [], 0.0
    for i in range(1, 15):
        d = dur(os.path.join(V4AUDIO, f'narr-{i:02d}.mp3')) / 1.2
        scenes.append({'start': round(t, 3), 'end': round(t + d + GAP, 3)})
        t += d + GAP
    tl = {'duration': round(t, 3), 'scenes': scenes}
    json.dump(tl, open(os.path.join(PROJ, 'timeline.json'), 'w'))
    return tl

def audio_mix(tl):
    inputs, filt = [], []
    for i, s in enumerate(tl['scenes']):
        inputs += ['-i', os.path.join(V4AUDIO, f'narr-{i+1:02d}.mp3')]
        ms = int(s['start'] * 1000)
        filt.append(f'[{i}:a]atempo=1.2,adelay={ms}|{ms}[a{i}]')
    inputs += ['-stream_loop', '-1', '-i', os.path.join(PROJ, 'music.mp3')]
    filt.append(f"[14:a]volume=0.14,atrim=0:{tl['duration']}[mus]")
    mixin = ''.join(f'[a{i}]' for i in range(14)) + '[mus]'
    filt.append(f'{mixin}amix=inputs=15:duration=longest:normalize=0,alimiter=limit=0.95[out]')
    out = os.path.join(PROJ, 'mix.wav')
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(filt),
           '-map', '[out]', '-t', str(tl['duration']), out]
    subprocess.run(cmd, check=True)
    return out

def render(res, stills):
    env = dict(os.environ, TIMELINE=os.path.join(PROJ, 'timeline.json'),
               CHARS=os.path.join(PROJ, 'chars'), RES=str(res),
               OUT=os.path.join(PROJ, 'stills' if stills else 'frames'))
    if stills: env['STILLS'] = '1'
    subprocess.run([BLENDER, '-b', '--python', os.path.join(SRC, 'blender_tap01_v5.py')],
                   env=env, check=True)

def final(tl, res):
    frames = sorted(glob.glob(os.path.join(PROJ, 'frames', 'f_*.png')))
    print('frames', len(frames))
    lst = os.path.join(PROJ, 'frames.txt')
    with open(lst, 'w') as f:
        for p in frames:
            f.write(f"file '{p}'\nduration {2/30:.6f}\n")
        f.write(f"file '{frames[-1]}'\n")
    out = os.path.join(PROJ, 'output', 'tap-01-v5.mp4')
    vf = 'fps=30'
    if res != 1080: vf += ',scale=1080:1920:flags=lanczos'
    vf += f",subtitles={os.path.join(PROJ,'subs.ass')}:fontsdir=/usr/share/fonts/truetype/dejavu"
    vf += f",fade=t=in:st=0:d=0.4,fade=t=out:st={tl['duration']-0.8:.2f}:d=0.8,format=yuv420p"
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst,
           '-i', os.path.join(PROJ, 'mix.wav'), '-vf', vf, '-map', '0:v', '-map', '1:a',
           '-t', str(tl['duration']), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
           '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('OUT', out)

if __name__ == '__main__':
    res = 720
    if '--res' in sys.argv: res = int(sys.argv[sys.argv.index('--res') + 1])
    tl = timeline(); print('duration', tl['duration'])
    if '--stills' in sys.argv:
        render(res, stills=True)
    else:
        audio_mix(tl)
        if '--skip-render' not in sys.argv: render(res, stills=False)
        final(tl, res)
