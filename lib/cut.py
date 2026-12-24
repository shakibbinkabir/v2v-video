"""reel.json -> her moving cut-out, the photo clips, the halftone backdrop, assets/voice.wav and cut.json (timings)."""
import array, hashlib, json, math, re, wave
from .util import FPS, MATTE_FILE, ROOT, WIN_H, WIN_W, die, ff, ff_log, hyperframes, load, save

ENDCARD = 3.2
SCALE = 2.6                 # her size: source pixels -> reel pixels, for a 478-pixel-high interview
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
            if p.get('from') is None: continue
            if abs(w / h - WIN_W / WIN_H) > .03: die(f"segment {s['id']}: crop {w}x{h} must have the photo's shape (width = 1.09 x height)")
            if p.get('clean_until', 1e9) <= p['from']: die(f"segment {s['id']}: clean_until is before from")

def head_top(clip):
    """the first row of the cut-out with a real head in it (so a raised hand's fingertip or a stray speck does not count)"""
    tops = sorted(int(t) for t in re.findall(r' y1:(\d+) ', ff_log('-c:v', 'libvpx-vp9', '-i', clip, '-vf', 'alphaextract,format=gray,cropdetect=limit=14:round=2:reset=1:skip=0', '-f', 'null', '-')))
    return tops[len(tops) // 2] if tops else 0

def cutout(d, src, at, m, crop, info):
    """her, without the background, with a white sticker edge and a soft shadow. Kept in work/<video>/matte, so it is only made once."""
    M = d / 'matte'; M.mkdir(exist_ok=True); key = hashlib.sha1(f'{at:.3f} {m} {crop} v1'.encode()).hexdigest()[:10]; out, note = M / f'{key}.webm', M / f'{key}.json'
    if out.exists() and note.exists(): return out, json.loads(note.read_text())
    if not MATTE_FILE.exists(): die('the cut-out model is missing. Run: python v2v.py setup')
    w, h, x, y = crop; k = SCALE * 478 / info['h']; W2, H2 = round(w * k / 2) * 2, round(h * k / 2) * 2; raw, mov = M / f'{key}_in.mp4', M / f'{key}_cut.mov'
    ff('-ss', f'{at:.4f}', '-i', src, '-an', '-vf', f'crop={w}:{h}:{x}:{y},hqdn3d=1.5:1.5:3:3,fps={FPS},setsar=1', '-frames:v', m, '-c:v', 'libx264', '-crf', 8, '-pix_fmt', 'yuv420p', raw)
    r = hyperframes(['remove-background', raw.name, '-o', mov.name], M)
    if not mov.exists(): die('the cut-out failed: ' + (r.stdout + r.stderr)[-400:])
    ff('-i', mov, '-filter_complex', f"[0]scale={W2}:{H2}:flags=lanczos,unsharp=5:5:0.6,format=rgba,split=2[c][a0];[a0]alphaextract,split=2[a1][a2];[a1]lut=y='clip((val-110)*1.9,0,255)'[am];[c][am]alphamerge[her];"
       f"[a2]lut=y='clip((val-110)*1.9,0,255)',gblur=sigma=9,lut=y='clip((val-26)*14,0,255)',gblur=sigma=1,split=2[o][o2];color=white:s={W2}x{H2}:r={FPS},format=rgb24[wh];[wh][o]alphamerge=shortest=1[edge];"
       f"[o2]gblur=sigma=16,lut=y='val*0.38'[sh];color=0x2A1B14:s={W2}x{H2}:r={FPS},format=rgb24[bk];[bk][sh]alphamerge=shortest=1,pad={W2}:{H2 + 14}:0:14:color=black@0,crop={W2}:{H2}:0:0[shadow];[shadow][edge]overlay=shortest=1:format=auto[u];[u][her]overlay=shortest=1:format=auto,format=yuva420p",
       '-frames:v', m, '-c:v', 'libvpx-vp9', '-crf', 18, '-b:v', 0, '-g', 15, '-auto-alt-ref', 0, '-row-mt', 1, '-cpu-used', 4, '-pix_fmt', 'yuva420p', out)
    info2 = {'w': W2, 'h': H2, 'top': head_top(out)}; note.write_text(json.dumps(info2)); raw.unlink(); mov.unlink(); return out, info2

def halftone(d, src, reel, info):
    """the blue dotted photo behind her: one still from the interview or the working footage"""
    b = reel.get('backdrop') or {'at': reel['segments'][0]['in'], 'crop': reel['segments'][0]['picture'][0]['crop']}; w, h, x, y = b['crop']; c = 11
    lum = f'lum(floor(X/{c})*{c}+{c // 2},floor(Y/{c})*{c}+{c // 2})'; dist = f'hypot(mod(X,{c})-{c / 2 - .5},mod(Y,{c})-{c / 2 - .5})'; on = f'clip(({c}*0.80*(1-{lum}/255)-{dist})*1.2+0.5,0,1)'
    mix = lambda a, z: f"'{a}+({z}-{a})*{on.replace('lum(', 'p(').replace('X', 'X').replace('Y', 'Y')}'"
    ff('-ss', b['at'], '-i', src, '-frames:v', 1, '-vf', f"crop={w}:{h}:{x}:{y},scale={WIN_W * 1.0:.0f}:{WIN_H}:force_original_aspect_ratio=increase,crop={WIN_W}:{WIN_H},format=gray,gblur=sigma=5,normalize,format=gbrp,geq=r={mix(232, 94)}:g={mix(239, 130)}:b={mix(246, 176)}", d / 'assets/halftone.png')

def cut(d):
    reel, info = load(d / 'reel.json', 'Write it first (see docs/REEL_JSON.md).'), load(d / 'info.json', 'Run prep first.'); check(reel, info)
    src = ROOT / info['source']; A, S = d / 'assets', d / 'parts'; A.mkdir(exist_ok=True); S.mkdir(exist_ok=True); t = 0; out = []; pics = []; auds = []; halftone(d, src, reel, info)
    for sg in reel['segments']:
        k, a = sg['id'], sg['in']; n = round((sg['out'] - a) * FPS); done = 0
        for j, p in enumerate(sg['picture']):
            m = min(n - done, round(p.get('for', 1e6) * FPS)) if j < len(sg['picture']) - 1 else n - done
            if m <= 0: continue
            pic = {'f': t + done, 'n': m}
            if p.get('from') is None:
                print(f'  cut-out: {k} ({m / FPS:.1f}s)', flush=True); f, i = cutout(d, src, a + done / FPS, m, p['crop'], info); name = f'her_{k}{j}.webm'; (A / name).write_bytes(f.read_bytes()); pic |= {'her': name, **i}
            else:
                need = m / FPS; slow = max(1.0, need / (p.get('clean_until', info['dur']) - p['from'])); name = f'photo_{k}{j}.mp4'; w, h, x, y = p['crop']          # too little clean footage: slow it down, never run past it
                ff('-ss', f"{p['from']:.4f}", '-t', f'{need / slow + .2:.4f}', '-i', src, '-an', '-vf', f'crop={w}:{h}:{x}:{y},hqdn3d=1.5:1.5:3:3,scale={WIN_W}:{WIN_H}:flags=lanczos,unsharp=5:5:0.55,setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},tpad=stop_mode=clone:stop_duration=1,setsar=1',
                   '-frames:v', m, '-c:v', 'libx264', '-crf', 14, '-pix_fmt', 'yuv420p', '-g', 15, A / name); pic['photo'] = name
            pics.append(pic); done += m
        dur = n / FPS; raw, f = S / f'{k}_raw.wav', S / f'{k}.wav'
        ff('-ss', f'{a:.4f}', '-t', f'{dur:.4f}', '-i', src, '-vn', '-ac', 1, '-ar', 48000, '-af', 'highpass=f=95,afftdn=nr=14:nf=-50:tn=1,equalizer=f=3200:t=q:w=1.2:g=2.5,lowpass=f=12000', raw)
        s, _ = samples(raw); blocks = sorted(rms(s[i:i + 960]) for i in range(0, len(s) - 960, 960)); loud = blocks[int(len(blocks) * .6):] or [1]
        gain = max(-12, min(30, -17 - db(sum(loud) / len(loud))))                                        # every line ends up equally loud
        ff('-i', raw, '-af', f'volume={gain:.2f}dB,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,alimiter=limit=0.85,afade=t=in:d=0.03,afade=t=out:st={dur - .04:.4f}:d=0.04,apad,atrim=0:{dur:.5f}', f)
        auds.append(f); out.append({'id': k, 't': round(t / FPS, 4), 'd': round(dur, 4)}); t += n
    tail = round(ENDCARD * FPS); ff('-f', 'lavfi', '-t', tail / FPS, '-i', 'anullsrc=r=48000:cl=mono', S / 'tail.wav')
    (S / 'a.txt').write_text(''.join(f"file '{f.name}'\n" for f in auds + [S / 'tail.wav']), encoding='utf-8'); ff('-f', 'concat', '-safe', 0, '-i', S / 'a.txt', '-c:a', 'pcm_s16le', A / 'voice.wav')
    c = {'segs': out, 'pics': pics, 'speech': round(t / FPS, 4), 'total': round((t + tail) / FPS, 4)}; save(d / 'cut.json', c); return c
