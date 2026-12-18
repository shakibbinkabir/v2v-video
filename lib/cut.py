"""reel.json -> assets/plate.mp4 (the 1080x860 picture), assets/voice.wav and cut.json (timings + voice levels for the bars)."""
import array, json, math, wave
from .util import FPS, ROOT, WIN_H, WIN_W, die, ff, load, save

ENDCARD = 2.9
def samples(p):
    x = wave.open(str(p)); return array.array('h', x.readframes(x.getnframes())), x.getframerate()
def rms(s): return math.sqrt(sum(v * v for v in s) / max(1, len(s)))
def db(v): return 20 * math.log10(max(1, v) / 32768)

def pauses(wav, a, b, win=3):
    """the quietest moments between a and b: safe places to cut"""
    s, sr = samples(wav); h = sr // 100; lo, hi = max(0, int(a * 100) - 12), min(len(s) // h, int(b * 100) + 12); env = {i: db(rms(s[i * h:(i + 1) * h])) for i in range(lo, hi)}
    sm = {i: sum(env.get(j, -20) for j in range(i - win, i + win + 1)) / (2 * win + 1) for i in range(int(a * 100), min(hi, int(b * 100)))}
    out = []
    for v, i in sorted((round(v), i) for i, v in sm.items() if v == min(sm.get(j, 99) for j in range(i - 8, i + 9))):
        if all(abs(i - j) >= 15 for _, j in out): out.append((v, i))          # one answer per pause
    return [(v, i / 100) for v, i in out[:6]]

def check(reel, info):
    """stop on anything that would render wrong"""
    if not reel.get('segments'): die('reel.json has no segments')
    ids = [s['id'] for s in reel['segments']]
    if len(set(ids)) != len(ids): die('two segments share an id')
    for s in reel['segments']:
        if not 0 <= s['in'] < s['out'] <= info['dur'] + .05: die(f"segment {s['id']}: in/out {s['in']}-{s['out']} is outside the video (0-{info['dur']:.1f})")
        for p in s['picture']:
            w, h, x, y = p['crop']
            if x < 0 or y < 0 or x + w > info['w'] or y + h > info['h']: die(f"segment {s['id']}: crop {p['crop']} leaves the {info['w']}x{info['h']} picture")
            if abs(w / h - WIN_W / WIN_H) > .03: die(f"segment {s['id']}: crop {w}x{h} must have the window's shape (width = 1.256 x height)")
            if p.get('from') is not None and p.get('clean_until', 1e9) <= p['from']: die(f"segment {s['id']}: clean_until is before from")

def cut(d):
    reel, info = load(d / 'reel.json', 'Write it first (see docs/REEL_JSON.md).'), load(d / 'info.json', 'Run prep first.'); check(reel, info)
    src = ROOT / info['source']; A, S = d / 'assets', d / 'parts'; A.mkdir(exist_ok=True); S.mkdir(exist_ok=True); t = 0; out = []; vids = []; auds = []
    for sg in reel['segments']:
        k, a = sg['id'], sg['in']; n = round((sg['out'] - a) * FPS); done = 0
        for j, p in enumerate(sg['picture']):
            m = min(n - done, round(p.get('for', 1e6) * FPS)) if j < len(sg['picture']) - 1 else n - done
            if m <= 0: continue
            sync = p.get('from') is None; at = a + done / FPS if sync else p['from']; need = m / FPS
            slow = 1.0 if sync else max(1.0, need / (p.get('clean_until', info['dur']) - at))          # too little clean footage: slow it down, never run past it
            grade = 'eq=contrast=1.04:saturation=1.05' if sync else 'eq=contrast=1.02:saturation=0.97:gamma=0.97'; f = S / f'{k}{j}.mp4'; w, h, x, y = p['crop']
            ff('-ss', f'{at:.4f}', '-t', f'{need / slow + .2:.4f}', '-i', src, '-an', '-vf', f'crop={w}:{h}:{x}:{y},hqdn3d=1.5:1.5:3:3,scale={WIN_W}:{WIN_H}:flags=lanczos,unsharp=5:5:0.55,{grade},setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},tpad=stop_mode=clone:stop_duration=1,setsar=1',
               '-frames:v', m, '-c:v', 'libx264', '-crf', 12, '-pix_fmt', 'yuv420p', '-g', 15, f)
            vids.append(f); done += m
        dur = n / FPS; raw, f = S / f'{k}_raw.wav', S / f'{k}.wav'
        ff('-ss', f'{a:.4f}', '-t', f'{dur:.4f}', '-i', src, '-vn', '-ac', 1, '-ar', 48000, '-af', 'highpass=f=95,afftdn=nr=14:nf=-50:tn=1,equalizer=f=3200:t=q:w=1.2:g=2.5,lowpass=f=12000', raw)
        s, _ = samples(raw); blocks = sorted(rms(s[i:i + 960]) for i in range(0, len(s) - 960, 960)); loud = blocks[int(len(blocks) * .6):] or [1]
        gain = max(-12, min(30, -17 - db(sum(loud) / len(loud))))                                        # every line ends up equally loud
        ff('-i', raw, '-af', f'volume={gain:.2f}dB,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,alimiter=limit=0.85,afade=t=in:d=0.03,afade=t=out:st={dur - .04:.4f}:d=0.04,apad,atrim=0:{dur:.5f}', f)
        auds.append(f); out.append({'id': k, 't': round(t / FPS, 4), 'd': round(dur, 4)}); t += n
    tail = round(ENDCARD * FPS)
    ff('-sseof', '-0.1', '-i', vids[-1], '-vf', f'tpad=stop_mode=clone:stop_duration={ENDCARD + 1},fps={FPS}', '-frames:v', tail, '-c:v', 'libx264', '-crf', 12, '-pix_fmt', 'yuv420p', '-g', 15, S / 'tail.mp4')
    ff('-f', 'lavfi', '-t', tail / FPS, '-i', 'anullsrc=r=48000:cl=mono', S / 'tail.wav')
    for name, fs in (('v', vids + [S / 'tail.mp4']), ('a', auds + [S / 'tail.wav'])): (S / f'{name}.txt').write_text(''.join(f"file '{f.name}'\n" for f in fs), encoding='utf-8')
    ff('-f', 'concat', '-safe', 0, '-i', S / 'v.txt', '-c:v', 'libx264', '-crf', 13, '-pix_fmt', 'yuv420p', '-r', FPS, '-g', 15, '-movflags', '+faststart', A / 'plate.mp4')
    ff('-f', 'concat', '-safe', 0, '-i', S / 'a.txt', '-c:a', 'pcm_s16le', A / 'voice.wav')
    s, sr = samples(A / 'voice.wav'); hop = sr // FPS; env = [rms(s[i:i + hop]) for i in range(0, len(s) - hop, hop)]; top = sorted(env)[int(len(env) * .97)] or 1
    c = {'segs': out, 'speech': round(t / FPS, 4), 'total': round((t + tail) / FPS, 4), 'env': [round(min(1, e / top) ** .8, 3) for e in env]}
    save(d / 'cut.json', c); return c
